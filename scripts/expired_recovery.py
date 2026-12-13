"""Offline recovery cohorts and a non-publishing RMK probe for reviewed sources."""
import json
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit

from collector import sf_rmk
from collector.ats_channel_discovery import safe_url
from collector.verification import expired, verified_job
from scripts.lead_conversion_audit import reason_category


def cohort(jobs, reports):
    by_source = {r['id']: r for r in reports}
    for job in jobs:
        if job['status'] != 'unverified':
            continue
        category = reason_category(job)
        if category == 'expired-verification':
            report = by_source.get(job['source_id'], {})
            errors = {p['url']: p['error'] for p in report.get('page_errors', [])}
            if report.get('status') == 'failed':
                category = 'source-failed'
            elif job['url'] in errors:
                category = 'detail-error'
            elif report.get('status') in ('ok', 'partial'):
                category = 'expired-' + report['status']
            else:
                category = 'no-report'
        yield job, category


def transitions(before, reports, after):
    """Count each baseline ID once. Refreshed proof must postdate the baseline."""
    counts = Counter()
    current = {j['id']: j for j in after['jobs']}
    cutoff = datetime.fromisoformat(before['updated_at'])
    for job, category in cohort(before['jobs'], reports):
        new = current.get(job['id'])
        outcome = 'missing-id' if not new else 'unresolved'
        if new and new['status'] == 'closed':
            outcome = 'closed'
        if (new and verified_job(new, after['updated_at'])
                and datetime.fromisoformat(new['last_verified_at']) > cutoff):
            outcome = 'reverified'
        counts[category, outcome] += 1
    return dict(sorted(('/'.join(key), count) for key, count in counts.items()))


def shortlist(source, jobs, stamp):
    if (source.get('adapter') != 'sf-rmk' or source.get('enabled') is not True
            or source.get('status') != 'reviewed-active' or source.get('collection_activation_hold') or source.get('slow_collection_lane')):
        return []
    host = urlsplit(source['sitemaps'][0]).hostname
    candidates = []
    for job in jobs:
        if (job['source_id'] != source['id'] or job['status'] != 'unverified'
                or reason_category(job) != 'expired-verification'):
            continue
        url = safe_url(job['url'])
        if not url or url.hostname != host or host not in source['allowed_hosts'] or url.fragment:
            continue
        try:
            age = datetime.fromisoformat(stamp) - datetime.fromisoformat(job['last_verified_at'])
            if not timedelta(hours=48) < age <= timedelta(days=14) or expired(job.get('valid_through'), stamp):
                continue
        except (ValueError, TypeError):
            continue
        if sf_rmk.candidate(job['url']) and sf_rmk.path_match(job['url'])['id'] == job['source_posting_id']:
            candidates.append(job)
    return sorted(candidates, key=lambda j: (datetime.fromisoformat(j['last_verified_at']), j['id']), reverse=True)


def probe(source, jobs, client, stamp):
    """One diagnostic only, never produce a listing or a closure decision."""
    queue = shortlist(source, jobs, stamp)
    if not queue:
        return None
    inventory = sf_rmk.collect_records(source, client)
    seen = {record['external_id'] for record in inventory}
    for job in queue:
        if job['source_posting_id'] in seen:
            continue
        record = sf_rmk.job_record({'url': job['url']}, source, client)
        consistent = (record['external_id'] == job['source_posting_id']
                      and record['sf_rmk_listing'] and job['country'] in record['countries']
                      and not expired(record.get('valid_through'), stamp)
                      and sf_rmk.role_for_posting(record['title'], record['text'], record['employment']))
        if consistent:
            countries, _ = sf_rmk.student_scope([job['country']], record, consistent)
            consistent = bool(countries)
        return {'id': job['id'], 'review_only': bool(consistent)}
    return None


if __name__ == '__main__':
    data = Path(__file__).resolve().parents[1] / 'data'
    current = json.loads((data / 'catalog.json').read_text())
    if len(sys.argv) == 3:
        print(json.dumps(transitions(json.loads(Path(sys.argv[1]).read_text()),
                                     json.loads(Path(sys.argv[2]).read_text())['sources'], current), indent=2))
    else:
        reports = json.loads((data / 'coverage.json').read_text())['sources']
        print(json.dumps([dict(id=j['id'], source=j['source_id'], reason=c)
                          for j, c in cohort(current['jobs'], reports)], indent=2))
