"""Public JobPosting data feed served by softgarden career sites.

Each softgarden career site (``<tenant>.career.softgarden.de`` or a reviewed
custom domain) publishes ``/jobs.feed.json``: a schema.org DataFeed whose
elements are the site's current JobPosting objects. One robots.txt read and
one feed GET per source; no vacancy pages, forms or logins.
"""
import json
import re
from urllib.error import HTTPError
from urllib.parse import urlsplit

from .adapters import _record
from .classify import country_codes, plain
from .robots_access import robots_response
from .runtime import BudgetClient
from .sitemap_jobposting import robots_allows, robots_policy
from .universal import Inventory

FEED_PATH = '/jobs.feed.json'
JOB_PATH = re.compile(r'/jobs?/(\d+)/[^/?#]*/?')
# Older tenants link jobs on <tenant>.softgarden.io with a tracking parameter.
JOB_QUERY = re.compile(r'(?:jobDbPVId=\d+)?')


def places(item):
    locations = item.get('jobLocation') or []
    if isinstance(locations, dict):
        locations = [locations]
    if not isinstance(locations, list):
        raise ValueError('Invalid softgarden job location')
    out = []
    for place in locations:
        address = (place or {}).get('address') or {}
        if not isinstance(address, dict):
            raise ValueError('Invalid softgarden address')
        country = address.get('addressCountry') or ''
        if isinstance(country, dict):
            country = country.get('name') or ''
        city = address.get('addressLocality') or ''
        out.append((str(country).strip(), '' if city.strip() in ('', '-') else plain(city)))
    return out


def posting(source, item, hosts):
    if not isinstance(item, dict) or item.get('@type') != 'JobPosting':
        raise ValueError('Unexpected softgarden feed element')
    identifier = (item.get('identifier') or {}).get('value')
    if type(identifier) is not int or identifier <= 0:
        raise ValueError('Invalid softgarden job ID')
    url = item.get('url') or ''
    parsed = urlsplit(url)
    match = JOB_PATH.fullmatch(parsed.path)
    if (parsed.scheme != 'https' or parsed.netloc not in hosts or not JOB_QUERY.fullmatch(parsed.query)
            or parsed.fragment or not match or int(match.group(1)) != identifier):
        raise ValueError('softgarden job URL outside the reviewed host or ID')
    locations = places(item)
    countries = sorted({code for country, _ in locations for code in country_codes('', country or '?')})
    cities = list(dict.fromkeys(city for _, city in locations if city))
    return _record(source, identifier, plain(item.get('title') or ''), ', '.join(cities),
                   item.get('description') or '', url, url, posting_identifier=str(identifier),
                   countries=countries, employment=item.get('employmentType') or '',
                   published_at=item.get('datePosted'), valid_through=item.get('validThrough'))


def collect_records(source, client):
    if not isinstance(client, BudgetClient):
        raise ValueError('softgarden requires a BudgetClient')
    host, *job_hosts = source['allowed_hosts']
    if any(not h.endswith('.softgarden.io') for h in job_hosts):
        raise ValueError('Extra softgarden hosts must be tenant softgarden.io hosts')
    if source.get('access_review') != 'allowed':
        raise ValueError('softgarden requires a reviewed career host')
    base = f'https://{host}'
    previous_scope = getattr(client, 'redirect_scope_allowed', None)
    preserve = client.preserve_request_url
    client.preserve_request_url = True
    client.set_host_delays({host: max(2, client.delay)})
    try:
        client.redirect_scope_allowed = lambda target: False
        try:
            body, status, _ = client.request(base + '/robots.txt', robots=False, accept='text/plain')
            text = body.decode('utf-8-sig', 'replace')
            decision = robots_response(status, text, client.response_challenge)
        except HTTPError as exc:
            text = exc.read(512_000).decode('utf-8', 'replace') if exc.fp else ''
            decision = robots_response(exc.code, text)
        if decision == 'stop':
            raise ValueError('softgarden robots.txt unavailable')
        rules, _, delay = robots_policy(text if decision == 'parse' else '')
        client.set_host_delays({host: max(2, delay or 0)})
        url = base + FEED_PATH
        if not robots_allows(rules, url):
            raise ValueError('softgarden robots.txt disallows the job feed')
        body, status, final = client.request(url, robots=False, accept='application/json')
        if status != 200 or final != url or client.response_challenge:
            raise ValueError('Unexpected softgarden feed response')
        payload = json.loads(body)
        elements = payload.get('dataFeedElement')
        if payload.get('@type') != 'DataFeed' or not isinstance(elements, list):
            raise ValueError('Expected a softgarden DataFeed')
        if payload.get('numberOfItems') not in (None, len(elements)):
            raise ValueError('Incomplete softgarden feed')
        records, seen = [], set()
        for element in elements:
            record = posting(source, (element or {}).get('item'), {host, *job_hosts})
            if record['external_id'] in seen:
                raise ValueError('Duplicate softgarden job ID')
            seen.add(record['external_id'])
            records.append(record)
    finally:
        client.redirect_scope_allowed = previous_scope
        client.preserve_request_url = preserve
    return Inventory(records, dict(complete=True, closure_complete=False, pages_read=1, feed_records=len(records)))
