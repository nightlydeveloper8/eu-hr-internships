"""Conservative, offline comparison of staging inventories; never promotes jobs."""
from urllib.parse import urlsplit, urlunsplit

from collector.classify import fold


def clean_url(url):
    parts = urlsplit(url or '')
    if parts.scheme not in ('http', 'https') or not parts.hostname:
        return ''
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip('/'), parts.query, ''))


def compare(rows, previous, catalog):
    """Compare only complete snapshots. Missing entries are unknown, never closed."""
    current = {row['id']: row for row in rows}
    if len(current) != len(rows):
        raise ValueError('Duplicate inventory ID')
    catalog_urls = {clean_url(job.get('url')) for job in catalog}
    catalog_urls.update(clean_url(job.get('apply_url')) for job in catalog)
    catalog_urls.discard('')
    identities = {}
    for job in catalog:
        key = tuple(fold(job.get(k) or '') for k in ('employer', 'title', 'city'))
        if all(key):
            identities.setdefault(key, []).append(job['id'])
    reference_index = {}
    for job in catalog:
        issuer = fold(job.get('identifier_issuer') or '')
        reference = fold(job.get('posting_identifier') or '')
        if issuer and reference:
            reference_index.setdefault((issuer, reference), []).append(job['id'])
    result = []
    for key, row in current.items():
        old = previous.get(key)
        state = 'new' if old is None else ('unchanged' if old.get('digest') == row.get('digest') else 'changed')
        url = clean_url(row.get('url'))
        fingerprint = tuple(fold(row.get(k) or '') for k in ('employer', 'title', 'city'))
        matches = identities.get(fingerprint, []) if all(fingerprint) else []
        reference = (fold(row.get('identifier_issuer') or ''), fold(row.get('posting_identifier') or ''))
        exact_reference = reference_index.get(reference, []) if all(reference) else []
        exact_url = bool(url and url in catalog_urls)
        result.append(dict(id=key, change=state, exact_url=bool(url and url in catalog_urls),
                           possible_duplicates=matches, exact_reference=exact_reference,
                           identity=('certain' if exact_url or exact_reference else
                                     'probable' if matches else 'unresolved')))
    return dict(rows=result, missing_ids=sorted(set(previous) - set(current)))


def evidence_status(*, university='unknown', hr='unknown', checked_at=None,
                    now=None, opening='unknown', application='unknown'):
    """Independent evidence axes; old evidence never renews itself."""
    freshness = 'unknown'
    if checked_at is not None and now is not None:
        age = (now - checked_at).total_seconds()
        freshness = 'fresh' if 0 <= age <= 48 * 3600 else 'stale'
    if freshness != 'fresh':
        application = 'unknown'
    return dict(university=university, hr=hr, freshness=freshness,
                opening=opening if freshness == 'fresh' else 'unknown', application=application)


def closure_status(*, missing=False, same_vacancy=False, explicit_closed=False):
    """Missing from a feed is not a verified closure."""
    if same_vacancy and explicit_closed:
        return 'confirmed_closed'
    return 'unknown'
