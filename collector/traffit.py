"""Recruitment inventory served by the public Traffit career widget."""
from datetime import datetime, timezone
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

PAGE_SIZE = 100


def tenant_url(url, host, path):
    parsed = urlsplit(url or '')
    if (parsed.netloc != host or parsed.scheme != 'https' or parsed.fragment
            or not re.fullmatch(path, parsed.path)):
        raise ValueError('Unexpected Traffit URL')
    return url


def timestamp(value):
    if value is None:
        return None
    if type(value) is not int or value <= 0:
        raise ValueError('Invalid Traffit publication timestamp')
    return datetime.fromtimestamp(value, timezone.utc).isoformat()


def posting(source, item, host):
    identifier = item['advertPublishId']
    if type(identifier) is not int or identifier <= 0:
        raise ValueError('Invalid Traffit publication ID')
    vacancy = tenant_url(item['url'], host, r'/public/an/[\w=%-]+')
    application = item.get('applicationForm')
    if application:
        tenant_url(application, host, r'/public/form/(?:a/)?[\w=%-]+')
    locations = item['locations']
    if not isinstance(locations, list):
        raise ValueError('Invalid Traffit locations')
    countries = sorted({code for loc in locations
                        for code in country_codes('', loc.get('iso') or loc.get('country') or '?')})
    cities = list(dict.fromkeys(plain(loc['locality']) for loc in locations if loc.get('locality')))
    description = ' '.join(item.get(field) or '' for field in ('description', 'requirements', 'responsibilities'))
    return _record(source, identifier, plain(item['title']), ', '.join(cities), description,
                   vacancy, application, posting_identifier=str(identifier), countries=countries,
                   language=item.get('language'), employment='',
                   published_at=timestamp(item.get('validStart')), valid_through=timestamp(item.get('validEnd')))


def preflight(client, url, allow_redirect):
    client.redirect_scope_allowed = allow_redirect
    try:
        body, status, _ = client.request(url, robots=False, accept='text/plain')
        text = body.decode('utf-8-sig', 'replace')
        decision = robots_response(status, text, client.response_challenge)
    except HTTPError as exc:
        text = exc.read(512_000).decode('utf-8', 'replace') if exc.fp else ''
        decision = robots_response(exc.code, text, bool(exc.headers and exc.headers.get('CF-Mitigated')))
    if decision == 'stop':
        raise ValueError('Traffit robots.txt unavailable')
    rules, _, delay = robots_policy(text if decision == 'parse' else '')
    return rules, delay


def collect_records(source, client):
    if not isinstance(client, BudgetClient):
        raise ValueError('Traffit requires a BudgetClient')
    host, = source['allowed_hosts']
    if source.get('access_review') != 'allowed' or not re.fullmatch(r'[a-z0-9-]+\.traffit\.com', host):
        raise ValueError('Traffit requires a reviewed tenant host')
    base = f'https://{host}'
    previous_scope = getattr(client, 'redirect_scope_allowed', None)
    preserve = client.preserve_request_url

    def allow_robots_redirect(target):
        if previous_scope is not None and not previous_scope(target):
            return False
        client.check()
        client.requests += 1
        return True

    records = []
    seen = set()
    total = None
    offset = 0
    pages = 0
    client.preserve_request_url = True
    client.set_host_delays({host: max(2, client.delay)})
    try:
        rules, delay = preflight(client, base + '/robots.txt', allow_robots_redirect)
        client.set_host_delays({host: delay})
        client.redirect_scope_allowed = lambda target: False
        while total is None or offset < total:
            url = f'{base}/public/an/list/?limit={PAGE_SIZE}&offset={offset}'
            if not robots_allows(rules, url):
                raise ValueError('Traffit robots.txt disallows the feed')
            body, status, final = client.request(url, robots=False, accept='application/json')
            if status != 200 or final != url or client.response_challenge:
                raise ValueError('Unexpected Traffit feed response')
            payload = json.loads(body)
            items = payload['items']
            count = payload['count']
            if (type(count) is not int or count < offset or not isinstance(items, list)
                    or len(items) != min(count - offset, PAGE_SIZE)
                    or (total is not None and total != count)):
                raise ValueError('Incomplete or changing Traffit inventory')
            total = count
            pages += 1
            for item in items:
                identifier = item['advertPublishId']
                if identifier in seen:
                    raise ValueError('Duplicate Traffit publication ID')
                seen.add(identifier)
                if not item.get('confidential'):
                    records.append(posting(source, item, host))
            offset += len(items)
    finally:
        client.redirect_scope_allowed = previous_scope
        client.preserve_request_url = preserve
    return Inventory(records, dict(complete=True, closure_complete=False,
                                   pages_read=pages, feed_records=total))
