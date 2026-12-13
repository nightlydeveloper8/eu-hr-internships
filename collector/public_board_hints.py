"""Read-only aggregation. No outgoing requests or application links in output."""
from collections import Counter
import re

from .ats_channel_discovery import identify_channel, safe_url
from .classify import classify_role


def board(raw):
    if not isinstance(raw, str) or len(raw) > 4096:
        return None
    url = safe_url(raw)
    if not url:
        return None
    host = url.hostname
    if re.fullmatch(r'web[0-9]{1,5}\.reachmee\.com', host):
        match = re.fullmatch(r'/ext/(I[0-9]{3})/([0-9]{1,10})/main/?', url.path)
        if match:
            return 'reachmee', host + '/' + '/'.join(match.groups())
    if re.fullmatch(r'[a-z0-9][a-z0-9-]{0,62}\.(varbi|teamtailor)\.com', host):
        if host.split('.')[0] not in {'www', 'app', 'api', 'test', 'demo', 'support', 'admin'}:
            return host.split('.')[1], host
    item = identify_channel(raw)
    if item and item['gate'] == 'review-required':
        tenant = item['tenant']
        if host in {'boards.eu.greenhouse.io', 'jobs.eu.lever.co'}:
            tenant = 'eu/' + tenant
        return item['adapter'], tenant
    return None


def aggregate(records):
    counts, matches = Counter(), Counter()
    seen = set()
    for record in records:
        identifier = record.get('external_id')
        if not identifier or identifier in seen:
            continue
        seen.add(identifier)
        key = board(record.get('external_application_url'))
        if not key:
            continue
        counts[key] += 1
        if classify_role(record.get('title') or ''):
            matches[key] += 1
    return [dict(ats=k[0], tenant=k[1], ads=counts[k], hr_titles=matches[k])
            for k in sorted(counts, key=lambda x: (-matches[x], -counts[x], x))]


def unresolved_hr_ids(records):
    """Only public ad IDs, never a custom domain, redirect, token or contact."""
    return sorted({r['external_id'] for r in records
                   if re.fullmatch(r'[0-9]{1,20}', r.get('external_id', ''))
                   and classify_role(r.get('title') or '')
                   and safe_url(r.get('external_application_url'))
                   and not board(r['external_application_url'])})
