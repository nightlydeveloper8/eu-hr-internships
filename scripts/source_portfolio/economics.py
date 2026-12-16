"""Cost and yield per source and family. Missing measurements stay missing."""
from __future__ import annotations

import statistics
from collections import defaultdict

from .history import FEEDS, days_between, direct
from .overlap import attribution

DECOMPOSED = ('detail_attempts', 'sitemaps_read', 'pages_read', 'agency_renewals_due', 'records_inspected', 'http_429')


def family(source):
    if source.get('adapter') in FEEDS:
        return 'public feed'
    if source.get('staffing_agency') or source.get('agency_slug_country') or source['id'] in ('employer-adecco-group', 'held-staffpoint-fi', 'held-uniflex-se'):
        return 'agency'
    if source.get('adapter') == 'universal-employer':
        return 'generic crawler'
    return 'employer: ' + str(source.get('adapter'))


def ratio(a, b, scale=1.0, digits=2):
    return None if not b or a is None else round(a / b * scale, digits)


def total(runs, field):
    """(sum, runs that report the field). The second number is the denominator to quote."""
    values = [r[field] for _, r in runs if isinstance(r.get(field), (int, float))]
    return (sum(values) if values else None), len(values)


def survival(ledger, ids):
    """Kaplan-Meier median of observable days until closure. Open and lost records are censored."""
    end, closed_on, seen_on = ledger.last_day, {}, {}
    for day, jobs in sorted(ledger.days.items()):
        for i in ids:
            if i in jobs:
                if jobs[i]['status'] == 'closed':
                    closed_on.setdefault(i, day)
                elif jobs[i]['status'] == 'open':
                    seen_on[i] = day
    data = []
    for i in ids:
        job = ledger.last.get(i)
        if job and i in seen_on:
            start = job['first_discovered_at'][:10]
            data.append((max(0, days_between(start, closed_on.get(i, seen_on[i] if job['status'] != 'open' else end))), i in closed_on))
    alive, median = 1.0, None
    for t in sorted({d for d, event in data if event}):
        at_risk = sum(d >= t for d, _ in data)
        alive *= 1 - sum(d == t and event for d, event in data) / at_risk
        if alive <= .5:
            median = t
            break
    return dict(records=len(data), closures=sum(e for _, e in data), median_days=median)


def new_exclusive(ledger, moves, start):
    """Entries of the window that no other source carried in the same window."""
    pool = {}
    for _, stamp, jobs in ledger.snapshots:
        if stamp[:10] >= start:
            pool.update((i, j) for i, j in jobs.items() if j['status'] == 'open')
    rel = attribution(pool)['relations']
    twin = {i for kind in ('certain', 'probable') for a, b in rel[kind] if pool[a]['source_id'] != pool[b]['source_id'] for i in (a, b)}
    folded = {i for i, j in pool.items() if j.get('duplicate_source_ids')}
    repeat = {b for _, b in rel['repost']}
    return {s: set(m['entered']) - twin - folded - repeat for s, m in moves.items()}


def per_source(ledger, moves, value, start):
    fresh = new_exclusive(ledger, moves, start)
    rows = {}
    for sid in sorted(set(ledger.sources) | set(moves)):
        source, runs, m = ledger.sources.get(sid, {'id': sid}), ledger.window(sid, start), moves.get(sid, defaultdict(set))
        if not runs and not m['ever_open']:
            continue
        now = [j for j in ledger.last.values() if j['source_id'] == sid and j['status'] == 'open']
        stock = [sum(j['source_id'] == sid and j['status'] == 'open' for j in jobs.values()) for d, jobs in sorted(ledger.days.items()) if d >= start] if m['ever_open'] else []
        gets, with_gets = total(runs, 'requests')
        size, _ = total(runs, 'bytes_read')
        seconds, with_seconds = total(runs, 'duration_seconds')
        exclusive = value['sources'].get(sid, {})
        n = len(runs)
        rows[sid] = dict(
            employer=source.get('employer'), family=family(source), adapter=source.get('adapter'), enabled=bool(source.get('enabled')),
            open_now=len(now), direct_now=sum(direct(j) for j in now), countries=sorted({c for j in now for c in j['countries']}),
            ever_open=len(m['ever_open']), backlog=len(m['backlog']), entered=len(m['entered']), entered_exclusive=len(fresh.get(sid, ())),
            recovered=len(m['recovered']), renewals=len(m['renewals']), closed=len(m['closed']), lost_freshness=len(m['lost_freshness']), lost_evidence=len(m['lost_evidence']), vanished=len(m['vanished']),
            exclusive=[exclusive.get(k, 0) for k in ('exclusive_min', 'exclusive_likely', 'exclusive_max')],
            runs=n, runs_with_requests=with_gets, requests=gets, megabytes=None if size is None else round(size / 1e6, 1), seconds=None if seconds is None else round(seconds), runs_with_seconds=with_seconds,
            requests_per_run=ratio(gets, with_gets), failed_rate=ratio(sum(r['status'] == 'failed' for _, r in runs), n), incomplete_rate=ratio(sum(r['status'] != 'ok' for _, r in runs), n),
            open_per_100_get=ratio(len(now), ratio(gets, with_gets, 1, 6), 100), new_exclusive_per_100_get=ratio(len(fresh.get(sid, ())), gets, 100, 3),
            renewals_per_100_get=ratio(len(m['renewals']), gets, 100), direct_per_100_get=ratio(sum(direct(j) for j in now), ratio(gets, with_gets, 1, 6), 100),
            mb_per_new_exclusive=ratio(None if size is None else size / 1e6, len(fresh.get(sid, ())), 1, 1), seconds_per_new_exclusive=ratio(seconds, len(fresh.get(sid, ())), 1, 0),
            stock_volatility=ratio(statistics.pstdev(stock), statistics.mean(stock)) if len(stock) > 2 and any(stock) else None)
    return rows


def per_family(ledger, rows, moves):
    out = {}
    for name in sorted({r['family'] for r in rows.values()}):
        ids = [s for s, r in rows.items() if r['family'] == name]
        part = [rows[s] for s in ids]
        gets = sum(r['requests'] or 0 for r in part)
        new = sum(r['entered_exclusive'] for r in part)
        zero = [r for r in part if not r['open_now'] and not r['entered']]
        out[name] = dict(
            sources_run=sum(bool(r['runs']) for r in part), producing=sum(bool(r['open_now']) for r in part), open_now=sum(r['open_now'] for r in part), direct_now=sum(r['direct_now'] for r in part),
            entered=sum(r['entered'] for r in part), entered_exclusive=new, requests=gets, megabytes=round(sum(r['megabytes'] or 0 for r in part)), seconds=sum(r['seconds'] or 0 for r in part),
            requests_on_sources_without_yield=sum(r['requests'] or 0 for r in zero), new_exclusive_per_100_get=ratio(new, gets, 100, 3), mb_per_new_exclusive=ratio(sum(r['megabytes'] or 0 for r in part), new, 1, 0),
            incomplete_rate=ratio(sum((r['incomplete_rate'] or 0) * r['runs'] for r in part), sum(r['runs'] for r in part)),
            survival=survival(ledger, {i for s in ids for i in moves.get(s, {}).get('entered', ())}))
    return out


def request_types(ledger, start):
    """How far the historical reports separate requests by purpose."""
    runs = [r for (s, t), r in ledger.runs.items() if t[:10] >= start]
    return dict(runs=len(runs), with_total=sum('requests' in r for r in runs),
                **{f: dict(runs_reporting=sum(isinstance(r.get(f), int) for r in runs), total=sum(r.get(f) or 0 for r in runs if isinstance(r.get(f), int))) for f in DECOMPOSED})


def passes(ledger, start, moves):
    """New listings by order of publication within a day: the observed return of an extra pass.

    Onboarding backlogs are excluded, because a push that activates sources is
    itself an extra pass. Days with more passes are not a random sample.
    """
    entered = {i for m in moves.values() for i in m['entered']}
    seen, per_day, out = set(), defaultdict(int), defaultdict(lambda: dict(passes=0, employers_and_agencies=0, feeds=0))
    for _, stamp, jobs in ledger.snapshots:
        day, current = stamp[:10], {i for i, j in jobs.items() if j['status'] == 'open'}
        if day >= start:
            per_day[day] += 1
            slot = out[min(per_day[day], 4)]
            slot['passes'] += 1
            for i in (current - seen) & entered:
                slot['feeds' if jobs[i]['source_type'] in FEEDS else 'employers_and_agencies'] += 1
        seen |= current
    return {('%d' % k if k < 4 else '4+'): v for k, v in sorted(out.items())}


def flows(ledger, start):
    """Daily stock and flow of the whole portfolio."""
    days = sorted(d for d in ledger.days if d >= start)
    rows, seen = [], {i for d, jobs in ledger.days.items() if d <= days[0] for i, j in jobs.items() if j['status'] == 'open'}
    for a, b in zip(days, days[1:]):
        before, after = ({i for i, j in ledger.days[d].items() if j['status'] == 'open'} for d in (a, b))
        new = after - before - seen
        rows.append(dict(day=b, gap=days_between(a, b), open=len(after), new=len(new), new_feed=sum(ledger.days[b][i]['source_type'] in FEEDS for i in new), back=len(after - before) - len(new),
                         closed=sum(ledger.days[b].get(i, {}).get('status') == 'closed' for i in before - after), unverified=sum(ledger.days[b].get(i, {}).get('status') == 'unverified' for i in before - after)))
        seen |= after
    return rows
