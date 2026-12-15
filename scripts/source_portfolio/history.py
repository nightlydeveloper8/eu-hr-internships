"""Published catalogs and per-source run reports as one ledger.

One run is one ``(source, checked_at)``: a report carried forward into later
publications is counted once. Runs that were never published are unknown.
"""
from __future__ import annotations

import json
import subprocess
from collections import defaultdict
from datetime import date, datetime

from scripts.discovery_registry import ROOT

FEEDS = ('eures-search', 'jobtech-search')


def git(*args):
    return subprocess.run(['git', '-C', str(ROOT), *args], check=True, capture_output=True).stdout


def instant(value):
    return datetime.fromisoformat(value.replace('Z', '+00:00'))


def days_between(a, b):
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


class Ledger:
    """``snapshots``: [(commit, updated_at, {id: job})]; ``runs``: {(source, checked_at): report}."""

    def __init__(self, snapshots, runs, sources):
        self.snapshots, self.runs = sorted(snapshots, key=lambda s: s[1]), runs
        self.sources = {s['id']: s for s in sources}
        self.days = {}
        for _, stamp, jobs in self.snapshots:
            self.days[stamp[:10]] = jobs  # last publication of the day
        self.by_source = defaultdict(list)
        for (source, stamp), report in sorted(runs.items(), key=lambda r: (r[0][1], r[0][0])):
            self.by_source[source].append((stamp, report))

    @classmethod
    def load(cls, ref='origin/main'):
        snapshots, runs = [], {}
        lines = git('log', '--reverse', '--first-parent', '--format=%H', ref, '--', 'data/catalog.json', 'data/coverage.json')
        for commit in lines.decode().split():
            catalog = json.loads(git('show', commit + ':data/catalog.json'))
            snapshots.append((commit, catalog['updated_at'], {j['id']: j for j in catalog['jobs']}))
            for row in json.loads(git('show', commit + ':data/coverage.json'))['sources']:
                runs.setdefault((row['id'], row['checked_at']), {
                    k: v for k, v in row.items() if not isinstance(v, (list, dict)) or k in ('verification_states', 'candidate_filter_reasons')})
        return cls(snapshots, runs, json.loads(git('show', ref + ':data/sources.json')))

    @property
    def last(self):
        return self.snapshots[-1][2]

    @property
    def last_day(self):
        return self.snapshots[-1][1][:10]

    def until(self, day):
        """The same ledger as it was known at the end of ``day``."""
        return Ledger([s for s in self.snapshots if s[1][:10] <= day], {k: v for k, v in self.runs.items() if k[1][:10] <= day}, self.sources.values())

    def window(self, source, start, end='9999'):
        return [(t, r) for t, r in self.by_source.get(source, ()) if start <= t[:10] <= end]


def direct(job):
    """Open with a verified application route (policy v2 proof stored on the record)."""
    return job['status'] == 'open' and job.get('link_status') == 'verified' and bool(job.get('application_verification'))


def timelines(ledger, start='0000'):
    """Per source: every distinct id ever open, entries, exits and their causes.

    Stock is what is open at once, flow is what enters, turnover is what leaves.
    Entries in the first two days after a source first shows an open listing are
    its onboarding backlog and are kept apart from the later flow.
    """
    out, previous, first_day = {}, {}, {}
    for stamp, jobs in ((s[1], s[2]) for s in ledger.snapshots):
        day = stamp[:10]
        for jid, job in jobs.items():
            if job['status'] == 'open':
                first_day.setdefault(job['source_id'], day)
        for jid in set(previous) | set(jobs):
            old, new = previous.get(jid), jobs.get(jid)
            was, now = bool(old) and old['status'] == 'open', bool(new) and new['status'] == 'open'
            if not (was or now):
                continue
            row = out.setdefault((new or old)['source_id'], defaultdict(set))
            if now:
                row['ever_open'].add(jid)
                if direct(new):
                    row['ever_direct'].add(jid)
            if day < start:
                continue
            if now and not was:
                if old is None or jid not in out.get('_seen', ()):
                    backlog = days_between(first_day[new['source_id']], day) <= 1
                    row['backlog' if backlog else 'entered'].add(jid)
                else:
                    row['recovered'].add(jid)
            elif was and now and new.get('last_verified_at') != old.get('last_verified_at'):
                row['renewals'].add((jid, new['last_verified_at']))
            elif was and not now:
                if new is None:
                    row['vanished'].add(jid)
                elif new['status'] == 'closed':
                    row['closed'].add(jid)
                elif new.get('link_status') == 'stale' or 'older than 48 hours' in str((new.get('verification') or {}).get('reason')):
                    row['lost_freshness'].add((jid, stamp))
                else:
                    row['lost_evidence'].add((jid, stamp))
            if was and now and old['source_id'] != new['source_id']:
                out.setdefault(old['source_id'], defaultdict(set))['moved_out'].add(jid)
        out.setdefault('_seen', set()).update(j for j, v in jobs.items() if v['status'] == 'open')
        previous = jobs
    out.pop('_seen', None)
    return out
