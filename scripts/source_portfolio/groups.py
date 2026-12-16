"""Large employers: who produces, where, and which measurable traits go with it."""
from __future__ import annotations

from collections import Counter, defaultdict

from .agencies import group_of, plain
from .economics import family
from .history import FEEDS

BUCKETS = ((0, 99), (100, 499), (500, 1999), (2000, 9999), (10000, 10 ** 9))


def sector_of(name, sectors):
    text = plain(name)
    return next((v for k, v in sorted(sectors.items(), key=lambda x: -len(x[0])) if ' ' + k.strip() in text), 'not classified')


def producers(ledger, evidence):
    """Non-agency employers that ever had an open HR internship, with simultaneous and cumulative size."""
    rows = {}
    peak = defaultdict(Counter)
    for day, jobs in ledger.days.items():
        for j in jobs.values():
            source = ledger.sources.get(j['source_id'], {'id': j['source_id'], 'adapter': j['source_type']})
            if j['status'] != 'open' or j['source_type'] in FEEDS or family(source) == 'agency' or group_of(j['employer'], evidence['groups']):
                continue
            row = rows.setdefault(j['source_id'], dict(employer=source.get('employer') or j['employer'], adapter=source.get('adapter'), ids=set(), countries=set(), cities=set()))
            row['ids'].add(j['id'])
            row['countries'].update(j['countries'])
            row['cities'].add(j.get('city'))
            peak[j['source_id']][day] += 1
    now = Counter(j['source_id'] for j in ledger.last.values() if j['status'] == 'open')
    out = [dict(source=s, employer=r['employer'], adapter=r['adapter'], sector=sector_of(r['employer'], evidence['sectors']), open_now=now[s], peak=max(peak[s].values()),
                ever_open=len(r['ids']), countries=len(r['countries']), cities=len(r['cities'])) for s, r in rows.items()]
    return sorted(out, key=lambda r: (-r['open_now'], -r['ever_open'], r['source']))


def by_sector(rows):
    out = defaultdict(lambda: dict(employers=0, producing_now=0, open_now=0, ever_open=0, several_countries=0))
    for r in rows:
        o = out[r['sector']]
        o['employers'] += 1
        o['producing_now'] += r['open_now'] > 0
        o['open_now'] += r['open_now']
        o['ever_open'] += r['ever_open']
        o['several_countries'] += r['countries'] > 1
    return dict(sorted(out.items(), key=lambda x: -x[1]['open_now']))


def scan_traits(scan):
    """Share of readable sitemaps naming an HR internship, by inventory size and by platform."""
    read = {h: v for h, v in scan.items() if isinstance(v.get('urls'), int) and v['urls'] > 0}
    size = []
    for low, high in BUCKETS:
        part = [v for v in read.values() if low <= v['urls'] <= high]
        hit = sum((v.get('candidates') or 0) > 0 for v in part)
        size.append(dict(urls='%d-%s' % (low, high if high < 10 ** 9 else ''), hosts=len(part), with_signal=hit, share=round(hit / len(part), 3) if part else None, signals=sum(v.get('candidates') or 0 for v in part)))
    platform = defaultdict(lambda: [0, 0])
    for v in read.values():
        platform[v.get('platform') or 'not identified'][0] += 1
        platform[v.get('platform') or 'not identified'][1] += (v.get('candidates') or 0) > 0
    return dict(hosts=len(scan), readable=len(read), by_size=size, by_platform={k: dict(hosts=a, with_signal=b) for k, (a, b) in sorted(platform.items(), key=lambda x: -x[1][1])})


def signals(scan, ledger, registry, agency_hosts=()):
    """Hosts with HR internship addresses and no active source, plus the observed signal-to-listing ratio."""
    owners = defaultdict(list)
    for s in ledger.sources.values():
        for h in s.get('allowed_hosts') or ():
            owners[h].append(s)
    now = Counter(j['source_id'] for j in ledger.last.values() if j['status'] == 'open')
    ever = {j['source_id'] for jobs in ledger.days.values() for j in jobs.values() if j['status'] == 'open'}
    out, read, listed = [], 0, 0
    for host, v in sorted(scan.items()):
        n = v.get('candidates') or 0
        # Agencies have their own matrix; documented exclusions never become candidates.
        if not n or host in agency_hosts or (registry.exclusion([host], [], [], []) or {}).get('kind') == 'exclusion':
            continue
        reviewed = [s for s in owners[host] if s.get('enabled') and s.get('adapter') != 'universal-employer']
        if reviewed:
            read += n
            listed += sum(now[s['id']] for s in {s['id']: s for s in reviewed}.values() if len(s.get('allowed_hosts') or ()) <= 3)
            continue
        step = 'PP-30 access check' if 'Termini' in v['reason'] or not v.get('platform') else 'PP-16 staging'
        tried = [s['id'] for s in owners[host] if s.get('adapter') != 'universal-employer' and len(ledger.by_source.get(s['id'], ())) >= 14 and s['id'] not in ever]
        out.append(dict(host=host, tried_without_yield=bool(tried), candidates=n, urls=v.get('urls'), platform=v.get('platform'), reason=v['reason'], next_step=step, prepared=any(not s.get('enabled') and s.get('adapter') != 'universal-employer' for s in owners[host]),
                        generic_crawler=any(s.get('enabled') for s in owners[host])))
    out.sort(key=lambda r: (r['tried_without_yield'], -r['candidates'], r['host']))
    return dict(hosts=out, inactive_signals=sum(r['candidates'] for r in out), active_signals=read, active_open=listed)
