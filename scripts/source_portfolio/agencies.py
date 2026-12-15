"""Agency networks: what their listings are, and the documented group-by-country matrix."""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from collector.classify import fold
from scripts.candidate_verification import STAGING_ADAPTERS
from scripts.discovery_registry import DEFAULT_DIR

from .history import FEEDS, days_between
from .overlap import places, words

EVIDENCE = DEFAULT_DIR / 'engine/agency-countries.json'
INTERNAL = re.compile(r'\b(?:organico interno|staff interno|interno|interna|filiale|sede di|per la sede|tempo team|randstad|adecco|synergie|gi group)\b')
CLIENT = re.compile(r'\b(?:azienda|cliente|client|per conto|opdrachtgever|multinazionale)\b')


def load_evidence(path=EVIDENCE):
    return json.loads(Path(path).read_text())


def plain(name):
    return ' ' + re.sub(r'[^a-z0-9]+', ' ', fold(str(name or ''))).strip() + ' '


def group_of(name, groups):
    text = plain(name)
    return next((g for g, patterns in groups.items() if any(' ' + p + ' ' in text or text.startswith(' ' + p) for p in patterns)), None)


def role(job):
    """Title without place, gender marks and agency name: the repeated job behind branch adverts."""
    return ' '.join(sorted(words(job['title']) - places(job) - {'randstad', 'adecco', 'synergie', 'tempo', 'team'}))


def profile(jobs, source_ids, day):
    out = {}
    for sid in source_ids:
        rows = [j for j in jobs.values() if j['source_id'] == sid and j['status'] == 'open']
        ages = sorted(days_between(str(j['published_at'])[:10], day) for j in rows if re.match(r'^\d{4}-\d{2}-\d{2}', str(j.get('published_at') or '')))
        markers = Counter('internal' if INTERNAL.search(fold(j['title'])) else 'client' if CLIENT.search(fold(j['title'])) else 'not stated' for j in rows)
        out[sid] = dict(open=len(rows), cities=len({fold(j.get('city') or '') for j in rows}), roles=len({role(j) for j in rows}), role_and_city=len({(role(j), fold(j.get('city') or '')) for j in rows}),
                        title_markers=dict(markers), median_age_days=ages[len(ages) // 2] if ages else None, older_than_90=sum(a > 90 for a in ages))
    return out


def matrix(ledger, value, evidence):
    """One row per documented group, country and host, completed with measured facts."""
    groups = evidence['groups']
    ever, now, feed, feed_now = (defaultdict(set) for _ in range(4))
    for _, _, jobs in ledger.snapshots:
        for i, j in jobs.items():
            if j['source_type'] in FEEDS:
                g = group_of(j['employer'], groups)
                for c in j['countries'] if g else ():
                    feed[(g, c)].add(i)
            elif j['status'] == 'open':
                ever[j['source_id']].add(i)
    for i, j in ledger.last.items():
        if j['status'] == 'open':
            g = group_of(j['employer'], groups) if j['source_type'] in FEEDS else None
            for c in j['countries'] if g else ():
                feed_now[(g, c)].add(i)
            now[j['source_id']].add(i)
    rows, covered = [], set()
    for row in evidence['rows']:
        host = row['host'].split('/')[0]
        linked = [s for s in ledger.sources.values() if s['id'] != 'x' and (host in (s.get('allowed_hosts') or ()))
                  and (row['country'] in (s.get('target_countries') or ()) or row['country'] == '*') and ('/' not in row['host'] or row['host'].split('/')[1] in json.dumps([s.get('career_url'), s.get('job_url_pattern')]))]
        if row['access'] == 'excluded':
            linked = []
        active = [s['id'] for s in linked if s.get('enabled')]
        key = (row['group'], row['country'])
        covered.add(key)
        adapter = row['adapter'] or next((s['adapter'] for s in linked if s.get('adapter') != 'universal-employer'), None)
        rows.append(dict(
            row, active_sources=active, disabled_sources=[s['id'] for s in linked if not s.get('enabled')], own_hr_listings_ever=len(set().union(*(ever[s['id']] for s in linked))) if linked else 0,
            own_hr_listings_open=sum(len(now[s]) for s in active), feed_hr_listings_ever=len(feed[key]), feed_hr_listings_open=len(feed_now[key]),
            shared_with_other_sources=sum(value['sources'].get(s, {}).get('shared', 0) for s in active),
            pp16=('not applicable' if row['access'] in ('excluded', 'blocked') else 'already active' if active else 'adapter ready for staging' if adapter in STAGING_ADAPTERS
                  else 'production adapter %s not accepted by PP-16' % adapter if adapter else 'no adapter demonstrated'),
            pp30=row['access'] == 'uncertain'))
    extra = [dict(group=g, country=c, host=None, access='unknown', reason='seen only in public feeds', dossier='catalog history', feed_hr_listings_ever=len(ids), feed_hr_listings_open=len(feed_now[(g, c)]), active_sources=[], pp30=True)
             for (g, c), ids in sorted(feed.items()) if (g, c) not in covered]
    return rows + extra


def interventions(rows, signals, known=None):
    """Order admissible expansions by demonstrated evidence. Exclusions never enter.

    Key: an earlier dedicated source without any listing goes last, then HR
    internship addresses read on the host, HR precedents in the public feeds and
    a prepared source. Belonging to a productive group gives no position.
    """
    known, out = known or {}, []
    for r in rows:
        if r['access'] in ('excluded', 'blocked') or r.get('active_sources') or not r.get('host') or r['host'].endswith('mirror'):
            continue
        out.append(dict(target='%s %s' % (r['group'], r['country']), host=r['host'], kind='agency', hr_signals=r.get('hr_slug_candidates'), feed_precedents=r['feed_hr_listings_ever'],
                        prepared=bool(r.get('disabled_sources')), tried_without_yield=False, next_step='PP-30 access check' if r['pp30'] else 'PP-16 staging', note=r.get('note') or r['reason']))
    for s in signals:
        extra = known.get(s['host'], {})
        if extra.get('access') in ('excluded', 'blocked'):
            continue
        out.append(dict(target=s['host'], host=s['host'], kind='employer', hr_signals=s['candidates'], feed_precedents=0, prepared=s['prepared'], tried_without_yield=s['tried_without_yield'], next_step=s['next_step'], note=extra.get('note') or s['reason']))
    out.sort(key=lambda x: (x['tried_without_yield'], -min(x['hr_signals'] or 0, 10), -x['feed_precedents'], -x['prepared'], x['target']))
    return out
