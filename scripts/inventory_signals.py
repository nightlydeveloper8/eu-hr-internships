"""Offline diagnostic for the existing daily summary. Never fetch or enable a board."""
from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path

from scripts.lead_conversion_audit import reason_category
from collector.enterprise_identity import board_hint
from collector.ats_channel_discovery import identify_channel, _registered_keys


def partial_expirations(jobs, reports):
    """Match only exact detail errors. An absent observation never proves closure."""
    partial = {r['id']: {e.get('url'): e.get('error', '') for e in r.get('page_errors', [])}
               for r in reports if r.get('status') == 'partial'}
    result = []
    for job in jobs:
        sid = job['source_id']
        if (sid not in partial or job['status'] != 'unverified'
                or reason_category(job) != 'expired-verification'):
            continue
        error = partial[sid].get(job['url'], '')
        code = next((n for n in (404, 410) if error.startswith(f'HTTP Error {n}:')), None)
        result.append(dict(source=sid, id=job['id'], http=code, matched_error=bool(error)))
    return result


def signals(registry, jobs, before, after, companies=()):
    active = {s['id']: s for s in registry if s.get('enabled')}
    registered = set()
    for source in registry:
        registered.update(_registered_keys(source))
        if source.get('adapter') != 'universal-employer':
            for url in [source.get('career_url'), source.get('feed_url'), *source.get('feed_urls', [])]:
                hint = board_hint(url)
                if hint:
                    registered.add(hint)
        for url in source.get('feed_urls', []):
            registered.update(_registered_keys(dict(source, feed_url=url)))
    old = {r['id']: r for r in before['sources']}
    clock = datetime.fromisoformat(after['generated_at'])
    by_source = defaultdict(list)
    for job in jobs:
        if job['status'] != 'closed' and job.get('student_eligibility') != 'excluded':
            by_source[job['source_id']].append(job)
    changes, boards = [], defaultdict(set)
    for record in after['sources']:
        sid = record['id']
        source = active.get(sid)
        if not source or source['adapter'] != record.get('adapter'):
            continue
        prior = old.get(sid, {})
        try:
            checked = datetime.fromisoformat(record['checked_at'])
            if not 0 <= (clock-checked).total_seconds() <= 48*3600:
                continue
        except (ValueError, KeyError, TypeError):
            continue
        live = by_source[sid]
        if source['adapter'] == 'employer-sitemap':
            previous = prior.get('sitemap_matches', 0)
            matches = record.get('sitemap_matches')
            missing = record.get('error', '').startswith('No matching job URLs;')
            if prior.get('checked_at') == record['checked_at']:
                continue
            if missing or (matches is not None and previous >= 20 and matches*5 < previous*2):
                changes.append(dict(source=sid, nonclosed=len(live), previous=previous or None,
                                    matched=0 if missing else matches,
                                    diagnostic=record['error'][:180] if missing else 'matched URLs down over 60%',
                                    unmatched_uuid=record.get('unmatched_uuid')))
        if source['adapter'] != 'universal-employer':
            continue
        for key in record.get('observed_ats_boards', []):
            if key not in registered:
                boards[key, sid].add('page-link')
        for host in record.get('allowed_hosts', []):
            item = identify_channel('https://' + host)
            if item and item['gate'] == 'review-required' and item['channel_key'] not in registered:
                boards[item['channel_key'], sid].add('host-hint')
        for job in live:
            item = identify_channel(job['url'])
            if item and item['gate'] == 'review-required' and item['channel_key'] not in registered:
                boards[item['channel_key'], sid].add('catalog-' + job['status'])
    owners = defaultdict(set)
    for key, sid in boards:
        owners[key].add(sid)
    review = []
    for (key, sid), evidence in boards.items():
        source = active[sid]
        tenant = key.partition(':')[2]
        reviewed = tenant in source.get('allowed_hosts', [])
        review.append(dict(source=sid, board=key, evidence=sorted(evidence),
                           scope=source.get('target_countries', []),
                           exact_tenant_host=reviewed, shared=len(owners[key]) > 1,
                           enabled=False))
    review.sort(key=lambda r: (r['shared'], 'catalog-unverified' not in r['evidence'],
                               'page-link' not in r['evidence'], not r['exact_tenant_host'], r['board'], r['source']))
    # Registry URLs are historical, never count them as current page observations.
    history = defaultdict(set)
    for company in companies:
        for field in ('career_url', 'website_url', 'evidence_url'):
            hint = board_hint(company.get(field))
            if hint and hint not in registered and hint not in owners:
                history[hint].add(company['id'])
    historical = [dict(board=k, companies=sorted(v), enabled=False) for k,v in sorted(history.items())]
    return dict(historical=historical, expired_partial=partial_expirations(jobs, after['sources']),
                generated_at=after['generated_at'], changes=sorted(changes, key=lambda x: -x['nonclosed']),
                distinct_boards=len(owners), review=review)


if __name__ == '__main__':
    def read(name):
        return json.loads(Path(name).read_text())
    out = Path('.staging/metrics')
    report = signals(read('data/sources.json'), read('data/catalog.json')['jobs'],
                     read(out/'coverage.json'), read('data/coverage.json'), read('data/companies.json'))
    (out/'inventory-signals.json').write_text(json.dumps(report, indent=2))
    print('### Inventory checks')
    print(f"\n{len(report['changes'])} sitemap warnings. "
          f"{report['distinct_boards']} ATS board hints for review. No new hosts authorized.\n")
    stale = report['expired_partial']
    print(f"{len(report['historical'])} additional registry hints. {len(stale)} expired checks on partial sources, "
          f"{sum(bool(r['http']) for r in stale)} with exact 404/410 detail errors.")
    for row in report['changes'][:10]:
        print(f"- `{row['source']}` — {row['matched']} matching URLs, {row['nonclosed']} nonclosed records.")
