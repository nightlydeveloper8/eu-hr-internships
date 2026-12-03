"""Corroborate permanent withdrawal on two reviewed agency vacancy routes."""

from datetime import datetime, timedelta
import re
from urllib.error import HTTPError
from urllib.parse import urlsplit

from .classify import canonical_url


REVIEWED_ROUTES = {
    'held-grupo-ras-es-jobposting': ('empleo.gruporas.es', re.compile(r'^/jobs/([0-9]+)-[^/]+/?$')),
    'held-randstad-it-jobposting': ('www.randstad.it', re.compile(
        r'^/offerte-lavoro/[^/]+_([0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12})/?$')),
}


def withdrawal_identity(source_id, url):
    route = REVIEWED_ROUTES.get(source_id)
    if route:
        host, pattern = route
        parsed = urlsplit(url)
        if parsed.hostname == host and not parsed.query:
            match = pattern.fullmatch(parsed.path)
            if match:
                return match[1]
    return None


def withdrawn_detail(record, error):
    """Require a completed sitemap read and a 410 on this exact vacancy."""
    return (
        record.get('agency_sitemap_identity_present') is False
        and isinstance(error, HTTPError)
        and error.code == 410
        and canonical_url(error.geturl()) == canonical_url(record['url'])
    )


def apply_withdrawal_checks(jobs, reports, prior_reports):
    """Close after three dated confirmations spanning at least 48 hours."""
    candidates = {}
    for job in jobs:
        if (job['source_id'] in REVIEWED_ROUTES and job['status'] != 'closed'
                and job.get('last_verified_at') and not job.get('ownership_risk')):
            candidates.setdefault(job['source_id'], {})[canonical_url(job['url'])] = job

    for report in reports:
        if 'vacancy_withdrawal_checks' not in report or report['status'] not in ('ok', 'partial'):
            continue
        source_id = report['id']
        previous = prior_reports.get(source_id, {})
        stamp = report['checked_at']
        checked = datetime.fromisoformat(stamp)
        old_streaks = previous.get('vacancy_withdrawal_streaks', {})
        if previous.get('checked_at') and checked <= datetime.fromisoformat(previous['checked_at']):
            report['vacancy_withdrawal_streaks'] = old_streaks
            continue
        streaks = {}
        checks = report['vacancy_withdrawal_checks']
        for url, job in candidates.get(source_id, {}).items():
            last_seen = datetime.fromisoformat(job['last_seen_at'])
            old = old_streaks.get(url)
            if old and last_seen >= datetime.fromisoformat(old['first_at']):
                old = None
            if url not in checks or (old and checked <= datetime.fromisoformat(old['last_at'])):
                if old:
                    streaks[url] = old
                continue
            if not checks[url] or last_seen >= checked:
                continue
            first, count = stamp, 1
            if old:
                first = old['first_at']
                count = old['count'] + (checked.date() > datetime.fromisoformat(old['last_at']).date())
            if count >= 3 and checked - datetime.fromisoformat(first) >= timedelta(hours=48):
                reason = 'Official vacancy repeatedly returned HTTP 410 and was absent from its sitemap'
                job.update(status='closed', link_status='closed', closure_reason=reason,
                           verification=dict(state='closed', checked_at=stamp, policy_version=2, reason=reason))
            else:
                streaks[url] = dict(first_at=first, last_at=stamp, count=count)
        report['vacancy_withdrawal_streaks'] = streaks
