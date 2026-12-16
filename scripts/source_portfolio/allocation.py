"""Replay request budgets on real runs, with separate training and test windows.

Reducing a budget is observable: skipping some of the passes that were really
made delays discovery and lets proofs expire after 48 hours. Increasing it is
not observable, so a larger budget is reported as unused above the passes that
happened, and any gain belongs to ``synthetic_gain``, labelled as such.
"""
from __future__ import annotations

from collections import Counter, defaultdict

from scripts.vacancy_index import rank as volume_rank

from .history import FEEDS, days_between, direct
from .overlap import attribution

STRATEGIES = ('A current', 'B volume', 'C exclusive', 'D direct', 'E balanced')
EXPLORATION = 0.10
WEAK_COUNTRY = 10
FRESH_DAYS = 2


def plan(train, budget, strategy, cost, limit):
    """Passes per day and source. Decisions use the training ledger only."""
    pool = sorted(cost)
    if strategy.startswith('A'):
        scale = min(1.0, budget / (sum(cost[s] * limit[s] for s in pool) or 1))
        return {s: limit[s] * scale for s in pool}
    value = attribution(train.last)['sources']
    live = [j for j in train.last.values() if j['status'] == 'open' and j['source_id'] in cost]
    volume = Counter(j['source_id'] for j in live)
    proofs = Counter(j['source_id'] for j in live if direct(j))
    exclusive = Counter({s: value.get(s, {}).get('exclusive_likely', 0) for s in pool})
    order = {s: i for i, s in enumerate(volume_rank([dict(id=s, enabled=True, adapter='') for s in pool], train.last.values()))}
    primary = {'B': volume, 'C': exclusive, 'D': proofs, 'E': exclusive}[strategy[0]]
    per_country = Counter(c for j in train.last.values() if j['status'] == 'open' for c in j['countries'])
    weak = {j['source_id'] for j in live if any(per_country[c] <= WEAK_COUNTRY for c in j['countries'])}
    ranked = sorted(pool, key=lambda s: (-(strategy[0] == 'E' and s in weak), -primary[s], -volume[s], order[s]))
    out, left = dict.fromkeys(pool, 0.0), budget
    quiet = [s for s in pool if not volume[s]]
    if strategy[0] == 'E' and quiet:
        # A fixed share keeps testing sources without current yield, spread evenly.
        share = min(min(limit[s] for s in quiet), EXPLORATION * budget / (sum(cost[s] for s in quiet) or 1))
        for s in quiet:
            out[s] = share
            left -= share * cost[s]
    # First the passes that keep 48-hour proofs alive, then extra passes, best first.
    for level in (1 / FRESH_DAYS, 1.0, None):
        for s in ranked:
            target = min(limit[s], limit[s] if level is None else level)
            step = max(0.0, target - out[s])
            if step and cost[s]:
                step = min(step, max(0.0, left) / cost[s])
                out[s] += step
                left -= step * cost[s]
    return out


def outcome(ledger, start, end, passes, cost, megabytes):
    """Expected coverage of what was really observed between ``start`` and ``end``."""
    days = [d for d in sorted(ledger.days) if start <= d <= end]
    known = {i for d, jobs in ledger.days.items() if d < start for i, j in jobs.items() if j['status'] == 'open'}
    total, kept, by_source, weak_total, weak_kept, proof_total, proof_kept = 0, 0.0, Counter(), 0, 0.0, 0, 0.0
    size = {d: Counter(c for j in ledger.days[d].values() if j['status'] == 'open' for c in j['countries']) for d in days}
    life, country_total, country_kept = defaultdict(list), Counter(), Counter()
    for d in days:
        for i, j in ledger.days[d].items():
            if j['status'] != 'open' or j['source_id'] not in passes:
                continue
            share = min(1.0, FRESH_DAYS * passes[j['source_id']])
            total += 1
            kept += share
            by_source[j['source_id']] += share
            if any(size[d][c] <= WEAK_COUNTRY for c in j['countries']):
                weak_total += 1
                weak_kept += share
            if direct(j):
                proof_total += 1
                proof_kept += share
            for c in j['countries']:
                country_total[c] += 1
                country_kept[c] += share
            if i not in known:
                life[(i, j['source_id'])].append(d)
    found = sum(min(1.0, passes[s] * (days_between(seen[0], seen[-1]) + 1)) for (_, s), seen in life.items())
    span = days_between(start, end) + 1
    return dict(listing_days=round(kept / total, 3) if total else None, new_listings='%.1f of %d' % (found, len(life)), direct_listing_days=round(proof_kept / proof_total, 3) if proof_total else None,
                weak_country_listing_days=round(weak_kept / weak_total, 3) if weak_total else None, countries_kept='%d of %d' % (sum(country_kept[c] >= .5 * country_total[c] for c in country_total), len(country_total)),
                requests=round(sum(passes[s] * cost[s] for s in passes) * span), megabytes=round(sum(passes[s] * megabytes[s] for s in passes) * span),
                concentration=round(sum((v / kept) ** 2 for v in by_source.values()), 3) if kept else None)


def backtest(ledger, train_start, split, end, fractions):
    """Plan on ``train_start``..``split``; evaluate on the following days."""
    train = ledger.until(split)
    start = min(d for d in ledger.days if d > split)
    span = days_between(start, end) + 1
    cost, megabytes, limit, real, real_mb = {}, {}, {}, {}, {}
    for sid, source in ledger.sources.items():
        if source.get('adapter') in FEEDS:
            continue  # the feeds share one host with its own delay: not transferable
        past, test = train.window(sid, train_start), ledger.window(sid, start, end)
        if not test or not past:
            continue
        mean = lambda rows, key: sum(r.get(key) or 0 for _, r in rows) / len(rows)
        cost[sid], real[sid], real_mb[sid] = mean(past, 'requests') or 1, mean(test, 'requests'), mean(test, 'bytes_read') / 1e6
        limit[sid] = len(test) / span  # never more passes than really happened
    actual = sum(real[s] * limit[s] for s in cost)
    planned = sum(cost[s] * limit[s] for s in cost)
    result = {}
    for fraction in fractions:
        row = {}
        for strategy in STRATEGIES:
            passes = plan(train, planned * fraction, strategy, cost, limit)
            row[strategy] = outcome(ledger, start, end, passes, real, real_mb)
            row[strategy]['unused_budget'] = round(max(0.0, 1 - sum(passes[s] * cost[s] for s in cost) / (planned * fraction)), 3)
        result['%d%%' % round(fraction * 100)] = row
    return dict(train=[train_start, split], test=[start, end], sources=len(cost), passes_per_day=round(sum(limit.values()) / len(limit), 2), requests_per_day=round(actual), results=result)


def synthetic_gain(extra_requests, new_per_request, half_saturation):
    """SYNTHETIC. Concave return of extra requests; both parameters are assumptions to be measured."""
    return new_per_request * half_saturation * extra_requests / (half_saturation + extra_requests)
