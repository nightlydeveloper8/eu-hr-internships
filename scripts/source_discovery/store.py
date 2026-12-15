"""Private, incremental observation state (SQLite, standard library).

The database must live outside the repository. Content is stored once per
distinct version of a vacancy and one small row per vacancy and cycle, so the
derived view does not depend on import order and re-imports change nothing.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from scripts.discovery_registry import ROOT

from .observe import ELIGIBILITY, SCHEMA, normalise

STATE_VERSION = 1
CONTENT = ('countries', 'place', 'employer', 'site', 'channels', 'title', 'hr', 'internship', 'joint', 'eligibility', 'language', 'published_on')
REVIEW_STATES = ('accepted', 'rejected', 'unproductive', 'excluded', 'reopened')
DDL = """
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS imports(digest TEXT PRIMARY KEY) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS cycle(id INTEGER PRIMARY KEY, name TEXT UNIQUE, observed_on TEXT);
CREATE TABLE IF NOT EXISTS vacancy(id INTEGER PRIMARY KEY, ns TEXT, vid TEXT, UNIQUE(ns, vid));
CREATE TABLE IF NOT EXISTS version(vacancy INTEGER, hash TEXT, first_on TEXT, last_on TEXT, data TEXT, PRIMARY KEY(vacancy, hash)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS sighting(vacancy INTEGER, cycle INTEGER, PRIMARY KEY(vacancy, cycle)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS review(entity TEXT, reviewed_on TEXT, state TEXT, reason TEXT, evidence TEXT, PRIMARY KEY(entity, reviewed_on)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS surfaced(entity TEXT PRIMARY KEY, fingerprint TEXT, surfaced_on TEXT) WITHOUT ROWID;
"""


def private_path(path):
    """Refuse any location inside a Git working tree: this repository is public."""
    path = Path(path).expanduser().resolve()
    for parent in [path, *path.parents]:
        if parent == ROOT or (parent / '.git').exists():
            raise SystemExit('Refusing private discovery data inside a Git repository: use an external path')
    return path


class Store:
    def __init__(self, path):
        if str(path) != ':memory:':
            path = private_path(path)
            path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            if not path.exists():
                os.close(os.open(path, os.O_CREAT | os.O_WRONLY, 0o600))
        self.path = path
        self.db = sqlite3.connect(str(path))
        self.db.executescript(DDL)
        row = self.db.execute("SELECT value FROM meta WHERE key='state_version'").fetchone()
        if row and int(row[0]) != STATE_VERSION:
            raise SystemExit('Unsupported discovery state version')
        self.db.execute("INSERT OR IGNORE INTO meta VALUES('state_version', ?)", (str(STATE_VERSION),))
        self.db.commit()

    def close(self):
        self.db.close()

    def add(self, rows, digest=None):
        """Import raw observations in one transaction. A malformed row is counted, never fatal."""
        stats, rejected = Counter(rows=0, accepted=0, new_vacancies=0, new_versions=0, new_sightings=0), Counter()
        if digest and self.db.execute('SELECT 1 FROM imports WHERE digest=?', (digest,)).fetchone():
            return dict(stats, skipped=True, rejected={})
        cycles = {n: (i, d) for i, n, d in self.db.execute('SELECT id, name, observed_on FROM cycle')}
        with self.db:
            for raw in rows:
                stats['rows'] += 1
                try:
                    obs = normalise(raw)
                except (ValueError, TypeError, AttributeError, KeyError, RecursionError) as exc:
                    rejected[str(exc)[:40] if type(exc) is ValueError else 'malformed-row'] += 1
                    continue
                stats['accepted'] += 1
                cid = cycles.get(obs['cycle'])
                if cid is None:
                    cur = self.db.execute('INSERT INTO cycle(name, observed_on) VALUES(?,?)', (obs['cycle'], obs['observed_on']))
                    cid = cycles[obs['cycle']] = (cur.lastrowid, obs['observed_on'])
                elif obs['observed_on'] < cid[1]:
                    self.db.execute('UPDATE cycle SET observed_on=? WHERE id=?', (obs['observed_on'], cid[0]))
                    cid = cycles[obs['cycle']] = (cid[0], obs['observed_on'])
                cur = self.db.execute('INSERT OR IGNORE INTO vacancy(ns, vid) VALUES(?,?)', (obs['ns'], obs['vid']))
                if cur.rowcount:
                    stats['new_vacancies'] += 1
                    vid = cur.lastrowid
                else:
                    vid = self.db.execute('SELECT id FROM vacancy WHERE ns=? AND vid=?', (obs['ns'], obs['vid'])).fetchone()[0]
                data = json.dumps({k: obs[k] for k in CONTENT}, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
                key = hashlib.sha256(data.encode()).hexdigest()[:16]
                old = self.db.execute('SELECT first_on, last_on FROM version WHERE vacancy=? AND hash=?', (vid, key)).fetchone()
                if old is None:
                    self.db.execute('INSERT INTO version VALUES(?,?,?,?,?)', (vid, key, obs['observed_on'], obs['observed_on'], data))
                    stats['new_versions'] += 1
                elif not old[0] <= obs['observed_on'] <= old[1]:
                    self.db.execute('UPDATE version SET first_on=?, last_on=? WHERE vacancy=? AND hash=?',
                                    (min(old[0], obs['observed_on']), max(old[1], obs['observed_on']), vid, key))
                stats['new_sightings'] += self.db.execute('INSERT OR IGNORE INTO sighting VALUES(?,?)', (vid, cid[0])).rowcount
            if digest:
                self.db.execute('INSERT OR IGNORE INTO imports VALUES(?)', (digest,))
        return dict(stats, skipped=False, rejected=dict(sorted(rejected.items())))

    def add_file(self, path):
        """Import one JSONL batch. Unparseable lines are isolated."""
        raw = Path(path).read_bytes()

        def rows():
            for line in raw.splitlines():
                if line.strip():
                    try:
                        yield json.loads(line)
                    except (ValueError, RecursionError):
                        yield None
        return self.add(rows(), hashlib.sha256(raw).hexdigest())

    def vacancies(self, until=None):
        """Merged, order-independent view of every vacancy, sorted by namespace and id."""
        seen = {}
        for vid, name, day in self.db.execute('SELECT s.vacancy, c.name, c.observed_on FROM sighting s JOIN cycle c ON c.id=s.cycle'):
            if until is None or day <= until:
                seen.setdefault(vid, set()).add((day, name))
        versions = {}
        for vid, first, last, data in self.db.execute('SELECT vacancy, first_on, last_on, data FROM version'):
            if until is None or first <= until:
                versions.setdefault(vid, []).append((last if until is None else min(last, until), data, first))
        for vid, ns, ident in self.db.execute('SELECT id, ns, vid FROM vacancy ORDER BY ns, vid').fetchall():
            if vid not in versions:
                continue
            rows = [(last, data, first, json.loads(data)) for last, data, first in sorted(versions[vid], key=lambda r: (r[0], r[1]))]
            out = dict(ns=ns, vid=ident, first_on=min(r[2] for r in rows), last_on=rows[-1][0], sightings=seen.get(vid, set()))
            for field in CONTENT:
                values = [r[3][field] for r in rows if r[3][field] not in (None, [], '')]
                out[field] = values[-1] if values else rows[-1][3][field]
            for field in ('hr', 'internship', 'joint'):
                out[field] = any(r[3][field] for r in rows)
            out['channels'] = sorted({c for r in rows for c in r[3]['channels']})
            # An explicit exclusion in any version wins over weaker readings.
            out['eligibility'] = min((r[3]['eligibility'] for r in rows), key=ELIGIBILITY.index)
            yield out

    def review(self, entity, state, reviewed_on, reason, evidence):
        if state not in REVIEW_STATES:
            raise ValueError('Unknown review state')
        date.fromisoformat(reviewed_on)
        if not reason:
            raise ValueError('A review needs a reason')
        with self.db:
            self.db.execute('INSERT OR REPLACE INTO review VALUES(?,?,?,?,?)',
                            (entity, reviewed_on, state, reason[:300], json.dumps(evidence, sort_keys=True)))

    def reviews(self, until=None):
        out = {}
        for entity, day, state, reason, evidence in self.db.execute('SELECT * FROM review ORDER BY entity, reviewed_on'):
            if until is None or day <= until:
                out[entity] = dict(state=state, reviewed_on=day, reason=reason, evidence=json.loads(evidence))
        return out

    def surfaced(self):
        return {e: (f, d) for e, f, d in self.db.execute('SELECT * FROM surfaced')}

    def mark_surfaced(self, rows, day):
        with self.db:
            self.db.executemany('INSERT INTO surfaced VALUES(?,?,?) ON CONFLICT(entity) DO UPDATE SET '
                                'surfaced_on=CASE WHEN fingerprint=excluded.fingerprint THEN surfaced_on ELSE excluded.surfaced_on END, '
                                'fingerprint=excluded.fingerprint', [(e, f, day) for e, f in rows])

    def expire(self, as_of, days):
        """Controlled deletion: vacancies not seen for ``days``. Reviews are kept."""
        cutoff = (date.fromisoformat(as_of) - timedelta(days=days)).isoformat()
        with self.db:
            gone = [r[0] for r in self.db.execute('SELECT vacancy FROM version GROUP BY vacancy HAVING MAX(last_on) < ?', (cutoff,))]
            for table, column in (('version', 'vacancy'), ('sighting', 'vacancy'), ('vacancy', 'id')):
                self.db.executemany('DELETE FROM %s WHERE %s=?' % (table, column), [(g,) for g in gone])
            # Forget digests too: a deliberately re-imported batch must not be skipped silently.
            if gone:
                self.db.execute('DELETE FROM imports')
        self.db.execute('VACUUM')
        return len(gone)

    def dump(self):
        """Logical content without internal row ids, for equality checks."""
        return json.dumps([dict(v, sightings=sorted(v['sightings'])) for v in self.vacancies()], sort_keys=True, ensure_ascii=False)


def write_batch(path, observations):
    """Write one private JSONL batch with owner-only permissions."""
    path = private_path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    data = ''.join(json.dumps(dict(o, schema=SCHEMA), sort_keys=True, ensure_ascii=False) + '\n' for o in observations)
    tmp = path.with_name(path.name + '.part')
    with os.fdopen(os.open(tmp, os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o600), 'w', encoding='utf-8') as handle:
        handle.write(data)
    os.replace(tmp, path)
    return path
