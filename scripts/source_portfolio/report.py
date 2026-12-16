"""Assemble the analysis and render it. Output contains source-level facts, never personal data."""
from __future__ import annotations

from . import agencies, allocation, economics, groups, quality
from .history import FEEDS, direct, timelines
from .overlap import attribution

START = '2026-11-25'  # first day after the generic crawlers were pruned and the agency sources activated
AGENCIES = ('employer-adecco-group', 'held-adecco-it-jobposting', 'held-randstad-it-jobposting', 'held-synergie-it-jobposting', 'held-grupo-ras-es-jobposting',
            'held-tempo-team-nl-jobposting', 'held-randstad-pl-jobposting', 'held-gi-group-it-jobposting', 'held-randstad-nl-jobposting', 'held-adecco-es-jobposting',
            'held-youngcapital-nl-jobposting', 'paesi-piccoli-jks-dk')
FRACTIONS = (1.5, 1.25, 1.0, .75, .5, .25, .1, .05, .02)


def headroom(distinct, reserve, found):
    """Evidence-based ceiling for known sources. Upper bounds are added, so the sum is generous."""
    share = found['active_open'] / found['active_signals'] if found and found['active_signals'] else None
    untried = [h for h in found['hosts'] if not h['tried_without_yield']] if found else []
    raw = sum(h['candidates'] for h in untried)
    largest = max((h['candidates'] for h in untried), default=0)
    out = dict(distinct_open=distinct, returned_without_evidence=reserve['returned_on_last_day'], slow_lane_never_verified=reserve['slow_lane_never_verified'], signals_without_source=raw,
               largest_single_host=largest, signal_to_listing=None if share is None else round(share, 2))
    out['ceiling_known_sources'] = round(distinct + reserve['returned_on_last_day'] + reserve['slow_lane_never_verified'] + raw * (share or 0))
    return out


def build(ledger, *, start=START, scan=None, registry=None, splits=()):
    value, moves, evidence = attribution(ledger.last), timelines(ledger, start), agencies.load_evidence()
    rows = economics.per_source(ledger, moves, value, start)
    relations = value.pop('relations')
    twins = {i for kind in ('certain', 'probable') for pair in relations[kind] for i in pair}
    exclusive = {i for i, j in ledger.last.items() if j['status'] == 'open' and i not in twins and not j.get('duplicate_source_ids')}
    matrix = agencies.matrix(ledger, value, evidence)
    hosts = {r['host'].split('/')[0] for r in matrix if r.get('host')}
    hosts |= {h for h, e in evidence['employer_hosts'].items() if e['access'] in ('excluded', 'blocked')}
    found = groups.signals(scan, ledger, registry, hosts) if scan else None
    reserve = quality.reservoir(ledger)
    producers = groups.producers(ledger, evidence)
    live = [j for j in ledger.last.values() if j['status'] == 'open']
    out = dict(
        window=dict(first=ledger.snapshots[0][1], regime_start=start, last=ledger.snapshots[-1][1], publications=len(ledger.snapshots), days=len(ledger.days), runs=len(ledger.runs),
                    runs_in_regime=sum(t[:10] >= start for _, t in ledger.runs)),
        totals=dict(open=len(live), direct=sum(map(direct, live)), feeds=sum(j['source_type'] in FEEDS for j in live), distinct=value['opportunities'], pairs=value['pairs'],
                    producing_sources=len({j['source_id'] for j in live}), ids=len(ledger.last)),
        sources=rows, families=economics.per_family(ledger, rows, moves), request_types=economics.request_types(ledger, start), passes=economics.passes(ledger, start, moves), flows=economics.flows(ledger, start),
        exclusivity=value['sources'], agencies=agencies.profile(ledger.last, [s for s in AGENCIES if s in ledger.sources], ledger.last_day), matrix=matrix,
        interventions=agencies.interventions(matrix, found['hosts'] if found else [], evidence['employer_hosts']), groups=producers, sectors=groups.by_sector(producers), scan=groups.scan_traits(scan) if scan else None, signals=found,
        eligibility=quality.eligibility(ledger.last, ledger.sources, exclusive), reservoir=reserve, headroom=headroom(value['opportunities']['likely'], reserve, found),
        allocation=[allocation.backtest(ledger, start, split, end, FRACTIONS) for split, end in splits])
    value['relations'] = relations
    out['anomalies'] = quality.anomalies(ledger.last, value, ledger.sources, ledger.last_day)
    return out


def table(head, rows):
    cell = lambda v: '–' if v is None else ('%g' % v if isinstance(v, float) else str(v)).replace('|', '/')
    return ['| ' + ' | '.join(head) + ' |', '|' + ' --- |' * len(head)] + ['| ' + ' | '.join(cell(v) for v in r) + ' |' for r in rows] + ['']


def markdown(d, top=40):
    """Full tables for the maintainer. A dash means not measured, never zero."""
    t, lines = d['totals'], ['# Source portfolio', '', 'Window %s to %s, %d publications, %d runs. Regime from %s. A dash means not measured.' % (
        d['window']['first'][:10], d['window']['last'][:10], d['window']['publications'], d['window']['runs'], d['window']['regime_start']), '']
    lines += ['%d open records, %s distinct opportunities (likely; at least %s), %d with a verified application route.' % (t['open'], t['distinct']['likely'], t['distinct']['min'], t['direct']), '']
    ranked = sorted(d['sources'].items(), key=lambda x: (-x[1]['open_now'], -x[1]['ever_open'], x[0]))[:top]
    lines += ['## 1. Productivity by source', ''] + table(('Source', 'Family', 'Open', 'Direct', 'Ever open', 'Backlog', 'Entered', 'Closed', 'Lost freshness', 'Recovered', 'Volatility'), [
        (s, r['family'], r['open_now'], r['direct_now'], r['ever_open'], r['backlog'], r['entered'], r['closed'], r['lost_freshness'], r['recovered'], r['stock_volatility']) for s, r in ranked])
    lines += ['## 2. Exclusivity, leave one out', ''] + table(('Source', 'Attributed', 'Exclusive min', 'likely', 'max', 'Shared', 'Direct exclusive', 'Left without it'), [
        (s, r['attributed'], r['exclusive_min'], r['exclusive_likely'], r['exclusive_max'], r['shared'], r['direct_exclusive'], r['remaining_without']) for s, r in sorted(d['exclusivity'].items(), key=lambda x: -x[1]['attributed'])[:top]])
    lines += ['## 3. Agency by country', ''] + table(('Group', 'Country', 'Host', 'Access', 'Addresses', 'HR signals', 'Read on', 'Own HR ever', 'open', 'Feed HR ever', 'Active', 'Disabled', 'PP-16', 'PP-30'), [
        (r['group'], r['country'], r['host'], r['access'], r.get('inventory'), r.get('hr_slug_candidates'), r.get('inventory_on'), r.get('own_hr_listings_ever'), r.get('own_hr_listings_open'), r['feed_hr_listings_ever'],
         len(r['active_sources']), len(r.get('disabled_sources') or ()), r.get('pp16'), 'needed' if r['pp30'] else 'no') for r in d['matrix']])
    lines += ['## 4. Next sources to examine', ''] + table(('#', 'Target', 'HR signals', 'Feed precedents', 'Prepared', 'Next step', 'Note'), [
        (i, x['target'], x['hr_signals'], x['feed_precedents'], 'yes' if x['prepared'] else 'no', x['next_step'], x['note']) for i, x in enumerate(d['interventions'][:20], 1)])
    lines += ['## 5. Cost by family', ''] + table(('Family', 'Sources', 'Producing', 'Open', 'Entered exclusive', 'GET', 'GET without yield', 'MB', 'New exclusive / 100 GET', 'MB / new exclusive', 'Incomplete runs'), [
        (k, r['sources_run'], r['producing'], r['open_now'], r['entered_exclusive'], r['requests'], r['requests_on_sources_without_yield'], r['megabytes'], r['new_exclusive_per_100_get'], r['mb_per_new_exclusive'], r['incomplete_rate']) for k, r in d['families'].items()])
    lines += table(('Source', 'GET per run', 'Open / 100 GET', 'Renewals / 100 GET', 'Direct / 100 GET', 'New exclusive / 100 GET', 'MB / new', 's / new', 'Failed', 'Incomplete'), [
        (s, r['requests_per_run'], r['open_per_100_get'], r['renewals_per_100_get'], r['direct_per_100_get'], r['new_exclusive_per_100_get'], r['mb_per_new_exclusive'], r['seconds_per_new_exclusive'], r['failed_rate'], r['incomplete_rate']) for s, r in ranked])
    e = d['eligibility']
    lines += ['## 6. Student eligibility', ''] + table(('Decision branch / value', 'Open'), sorted(e['branches'].items(), key=lambda x: -x[1])) + table(('Stored evidence of records without the field', 'Open'), e['stored_evidence'].items())
    lines += table(('Cumulative filter', 'Catalog field', 'With stored evidence'), [(a, n, m) for (a, n), (_, m) in zip(e['catalog']['cumulative'], e['with_stored_evidence']['cumulative'])])
    lines += ['## 7. Allocation strategies', '']
    for b in d['allocation']:
        lines += ['Planned on %s to %s, tested on %s to %s: %d sources, %.2f passes and %d GET a day.' % (*b['train'], *b['test'], b['sources'], b['passes_per_day'], b['requests_per_day']), '']
        lines += table(('Budget', 'Strategy', 'Listing-days kept', 'New found', 'Direct kept', 'Weak countries kept', 'Countries', 'GET', 'MB', 'Concentration', 'Unused'), [
            (f, s, o['listing_days'], o['new_listings'], o['direct_listing_days'], o['weak_country_listing_days'], o['countries_kept'], o['requests'], o['megabytes'], o['concentration'], o['unused_budget']) for f, row in b['results'].items() for s, o in row.items()])
    lines += ['## 8. Data anomalies', ''] + table(('Anomaly', 'Open records'), d['anomalies']['counts'].items())
    return '\n'.join(lines) + '\n'
