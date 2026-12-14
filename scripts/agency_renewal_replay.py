"""Offline scheduling replay. Never infer a live outcome from a scheduled read."""
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
import re
import subprocess

from collector.pipeline import agency_sitemap_due

ROOT = Path(__file__).resolve().parents[1]


def snapshot(revision, name):
    if not re.fullmatch('[0-9a-f]{7,40}', revision):
        raise ValueError('Use a commit hash')
    return json.loads(subprocess.check_output(
        ['git', 'show', f'{revision}:data/{name}.json'], cwd=ROOT))


# Source check times from run 49128840506. Only public timing metadata,
# never a substitute for a successful publication or new vacancy evidence.
FAILED_RUN = {
    'held-youngcapital-nl-jobposting': '15:40:09',
    'held-adecco-it-jobposting': '15:40:06',
    'held-randstad-it-jobposting': '15:39:49',
    'held-adecco-es-jobposting': '15:39:34',
    'held-synergie-it-jobposting': '15:39:34',
    'held-tempo-team-nl-jobposting': '15:40:12',
    'paesi-piccoli-byd-hungary': '15:39:42',
    'held-grupo-ras-es-jobposting': '15:39:42',
    'held-randstad-nl-jobposting': '16:30:17',
    'paesi-piccoli-jks-dk': '15:39:44',
}


def compare(rows, reports, last_published=None):
    totals = Counter()
    for job in rows:
        url = job['url']
        stamp = reports[job['source_id']]['checked_at']
        proof = job['last_verified_at']
        cached = proof
        published = None
        if last_published:
            cached = '2026-12-13T' + FAILED_RUN[job['source_id']] + '+00:00'
            published = last_published[job['source_id']]['checked_at']
        checked = datetime.fromisoformat(cached)
        if checked > datetime.fromisoformat(stamp):
            raise ValueError('Future simulated read')
        state = {url: {'checked_at': checked.isoformat()}}
        args = ([{'url': url}], state, {url}, stamp)
        totals['baseline'] += len(agency_sitemap_due(*args))
        totals['proposal'] += len(agency_sitemap_due(*args, proofs={url: proof}, published_check=published))
    return dict(totals)


def replay():
    before = snapshot('3358cb4', 'catalog')['jobs']
    after = {j['id']: j for j in snapshot('38bba36', 'catalog')['jobs']}
    rows = [j for j in before if j['status'] == 'open' and
            after[j['id']]['status'] == 'unverified' and after[j['id']]['link_status'] == 'stale']
    sources = {j['source_id'] for j in rows}
    registry = {s['id']: s for s in snapshot('38bba36', 'sources')}
    for sid in sources:
        source = registry[sid]
        if (source['adapter'] != 'employer-sitemap' or not source['enabled']
                or source.get('slow_collection_lane')
                or not (source.get('agency_slug_country') or source.get('italian_agency_slug_triage'))):
            raise ValueError('Source outside the normal agency queue')
    output = {}
    for ref in ('bf23d49', 'bfca18b', 'fdaf9bc', '31dee41', '53853c9', '9249ac6', '38bba36'):
        reports = {s['id']: s for s in snapshot(ref, 'coverage')['sources'] if s['id'] in sources}
        stats = {key: round(sum(s[key] for s in reports.values()), 2)
                 for key in ('matching', 'requests', 'bytes_read', 'duration_seconds')}
        if ref != 'bf23d49':
            stats['cache_at_proof'] = compare(rows, reports)
        if ref == '31dee41':
            last_published = reports
        if ref == '53853c9':
            # The subsequent report proves this detail was actually attempted.
            # A failed read without a checkpoint must not count as a new retry.
            errors = {(sid, e['url']) for sid, report in reports.items()
                      for e in report.get('page_errors', [])}
            cached = [j for j in rows if (j['source_id'], j['url']) not in errors]
            stats['observed_detail_errors'] = len(rows) - len(cached)
            stats['failed_run_cache'] = compare(cached, reports, last_published)
        output[ref] = stats
    return dict(ids=len(rows), by_country=Counter(j['country'] for j in rows), runs=output)


if __name__ == '__main__':
    print(json.dumps(replay(), indent=2))
