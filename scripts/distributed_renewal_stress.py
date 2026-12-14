"""Offline stress model, not a prediction of production HTTP or publication."""
import hashlib
import json
from collections import defaultdict
from copy import deepcopy
from datetime import datetime, timedelta, timezone

from collector.pipeline import agency_sitemap_due, agency_checkpoint
from scripts.agency_renewal_replay import snapshot, FAILED_RUN

START = datetime(2026, 12, 12, 19, 30, tzinfo=timezone.utc)
CYCLES = range(0, 109, 6)  # Explicit stress assumption, not the real daily schedule.


def offset(url):
    return int(hashlib.sha256(url.encode()).hexdigest()[:8], 16) % 9


def cohort():
    before = snapshot('3358cb4', 'catalog')['jobs']
    after = {x['id']: x for x in snapshot('38bba36', 'catalog')['jobs']}
    return [x for x in before if x['status'] == 'open' and x['source_id'] in FAILED_RUN
            and after[x['id']]['status'] == 'unverified' and after[x['id']]['link_status'] == 'stale']


def run(strategy, items=None, cycles=CYCLES, missed_hour=30):
    jobs = deepcopy(items if items is not None else cohort())
    reg = {s['id']: s for s in snapshot('38bba36', 'sources')}
    state = {j['url']: {'checked_at': j['last_verified_at']} for j in jobs}
    proofs = {j['url']: j['last_verified_at'] for j in jobs}
    published = {sid: (START - timedelta(hours=20)).isoformat() for sid in FAILED_RUN}
    grouped = defaultdict(list)
    for j in jobs:
        grouped[j['source_id']].append(j)
    discoveries = defaultdict(list)
    metrics = defaultdict(int)
    cycle_requests = []
    for cycle in cycles:
        now = START + timedelta(hours=cycle)
        stamp = now.isoformat()
        # Model a missed run at 30h; a failed publication at 24h; subsequent recovery.
        if cycle == missed_hour:
            metrics['missed'] += 1
            continue
        failed_publish = cycle == 24
        pending_proofs = {}
        request_count = 0
        for sid, rows in sorted(grouped.items()):
            # Fixed synthetic request ceiling below each real source maximum. Inventory
            # overhead is 3 GET; no bandwidth/latency claims are made from this.
            ceiling = min(reg[sid]['max_requests'], 13)
            slots = max(0, ceiling - 3)
            request_count += min(3, ceiling)
            discoveries[sid].extend(f'{sid}:{cycle}:{i}' for i in range(2))
            records = [{'url': j['url']} for j in rows]
            known = {j['url'] for j in rows}
            due = agency_sitemap_due(records, state, known, stamp, proofs, published[sid])
            if strategy == 'distributed':
                due = [r for r in due if (now - datetime.fromisoformat(proofs[r['url']])).total_seconds() >= (20 + offset(r['url'])) * 3600
                       or (now - datetime.fromisoformat(proofs[r['url']])).total_seconds() >= 36 * 3600]
                due.sort(key=lambda r: (datetime.fromisoformat(proofs[r['url']]) + timedelta(hours=20 + offset(r['url'])), r['url']))
            elif strategy == 'dynamic':
                due.sort(key=lambda r: (datetime.fromisoformat(proofs[r['url']]), r['url']))
            if strategy == 'dynamic':
                urgent = [r for r in due if (now - datetime.fromisoformat(proofs[r['url']])).total_seconds() >= 36 * 3600]
                ordinary = [r for r in due if r not in urgent]
                # One discovery slot reserved if possible, except urgent renewals.
                prefix = urgent[:slots]
                remaining = slots - len(prefix)
                discovery_count = min(1, remaining, len(discoveries[sid]))
                chosen = prefix + ordinary[:remaining-discovery_count]
                discovery_count = min(slots - len(chosen), len(discoveries[sid]))
            else:
                chosen = due[:slots]
                discovery_count = min(slots - len(chosen), len(discoveries[sid]))
            metrics['selected'] += len(due)
            metrics['possible'] += len(chosen)  # Assumes each simulated GET succeeds.
            metrics['discovery_served'] += discovery_count
            del discoveries[sid][:discovery_count]
            request_count += len(chosen) + discovery_count
            for r in chosen:
                u = r['url']
                state[u] = agency_checkpoint(r, stamp, proofs, state[u])
                pending_proofs[u] = stamp
            if not failed_publish:
                published[sid] = stamp
        if not failed_publish:
            proofs.update(pending_proofs)
        metrics['expired_observations'] += sum((now-datetime.fromisoformat(x)).total_seconds() >= 48*3600 for x in proofs.values())
        metrics['expired_peak'] = max(metrics['expired_peak'], sum((now-datetime.fromisoformat(x)).total_seconds() >= 48*3600 for x in proofs.values()))
        metrics['requests'] += request_count
        cycle_requests.append(request_count)
    metrics['peak_requests'] = max(cycle_requests)
    metrics['discovery_backlog'] = sum(map(len, discoveries.values()))
    metrics['sources_with_backlog'] = sum(bool(v) for v in discoveries.values())
    metrics['jobs'] = len(jobs)
    metrics['cycles_executed'] = len(cycle_requests)
    metrics['bytes_duration'] = 'unavailable: source costs per detail and overhead unknown'
    return dict(metrics)


def slow_host_scenario():
    """Independent stress fixture: three proven and 36 unproven indexed URLs.

    No lane changes; assumed scheduling and arrivals, not reconstructed outcomes.
    """
    from collector.pipeline import slow_listing_queue
    records = [{'url': f'https://slow.invalid/{i}', 'agency_sitemap_current': True} for i in range(39)]
    proven = {r['url'] for r in records[:3]}
    state = {r['url']: {'checked_at': (START-timedelta(hours=24)).isoformat()} for r in records}
    last_proof = {u: START-timedelta(hours=24) for u in proven}
    counts = {'selected': 0, 'possible': 0, 'requests': 0, 'deferred_discoveries': 0,
              'expired_observations': 0, 'executions': 0}
    for hour in (0, 24, 48, 72, 96):
        if hour == 48:  # missed independent run
            continue
        now = START + timedelta(hours=hour)
        due = sorted(records, key=lambda r: (state[r['url']]['checked_at'], r['url']))
        ordered = slow_listing_queue(records, due, state, proven, now.isoformat(), 15)
        chosen = ordered[:15]
        counts['selected'] += sum(r['url'] in proven for r in ordered)
        counts['possible'] += sum(r['url'] in proven for r in chosen)
        counts['deferred_discoveries'] += sum(r['url'] not in proven for r in ordered[15:])
        counts['requests'] += 3 + len(chosen)  # assumed inventory overhead
        counts['executions'] += 1
        for r in chosen:
            state[r['url']]['checked_at'] = now.isoformat()
            if r['url'] in proven and hour != 24:  # failed publication
                last_proof[r['url']] = now
        counts['expired_observations'] += sum((now-t).total_seconds() >= 48*3600 for t in last_proof.values())
    return counts


if __name__ == '__main__':
    print(json.dumps({'ordinary': {s: run(s) for s in ('current', 'distributed', 'dynamic')},
                      'daily_stress': {s: run(s, cycles=range(0, 145, 24), missed_hour=48)
                                       for s in ('current', 'distributed', 'dynamic')},
                      'independent_slow_host_same_for_all': slow_host_scenario()}, indent=2))
