"""Public job RSS feed of Teamtailor career sites.

Every Teamtailor career site (``<tenant>.teamtailor.com`` or a reviewed custom
domain) declares ``/jobs.rss`` as ``<link rel="alternate">`` on its public job
list. The feed returns at most 100 items per page and accepts ``offset``; pages
are read until one comes back short. One robots.txt read plus one GET per
100 jobs; no vacancy pages, forms, apps or logins.
"""
import re
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError
from urllib.parse import urlsplit

from .adapters import _record
from .classify import country_codes, plain
from .robots_access import robots_response
from .runtime import BudgetClient
from .sitemap_jobposting import robots_allows, robots_policy
from .universal import Inventory

FEED_PATH = '/jobs.rss'
PAGE_SIZE = 100
TT = '{https://teamtailor.com/locations}'
JOB_PATH = re.compile(r'/jobs/(\d+)(?:-[^/?#]*)?/?')


def published(value):
    try:
        return parsedate_to_datetime(value).isoformat() if value else None
    except (TypeError, ValueError) as exc:
        raise ValueError('Invalid Teamtailor publication date') from exc


def posting(source, item, host):
    url = (item.findtext('link') or '').strip()
    parsed = urlsplit(url)
    match = JOB_PATH.fullmatch(parsed.path)
    if parsed.scheme != 'https' or parsed.netloc != host or parsed.query or parsed.fragment or not match:
        raise ValueError('Teamtailor job URL outside the reviewed host')
    identifier = match.group(1)
    places = item.findall(f'{TT}locations/{TT}location')
    countries = sorted({code for place in places
                        for code in country_codes('', (place.findtext(f'{TT}country') or '?').strip())})
    cities = list(dict.fromkeys(plain(place.findtext(f'{TT}city') or '') for place in places))
    return _record(source, identifier, plain(item.findtext('title') or ''), ', '.join(c for c in cities if c),
                   item.findtext('description') or '', url, url, posting_identifier=identifier,
                   countries=countries, employment='', work_mode=(item.findtext('remoteStatus') or '').strip(),
                   published_at=published((item.findtext('pubDate') or '').strip()), valid_through=None)


def collect_records(source, client):
    if not isinstance(client, BudgetClient):
        raise ValueError('Teamtailor requires a BudgetClient')
    if source.get('access_review') != 'allowed' or len(source['allowed_hosts']) != 1:
        raise ValueError('Teamtailor requires one reviewed career host')
    host = source['allowed_hosts'][0]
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
            raise ValueError('Teamtailor robots.txt unavailable')
        rules, _, delay = robots_policy(text if decision == 'parse' else '')
        client.set_host_delays({host: max(2, delay or 0)})
        records, seen, pages, offset = [], set(), 0, 0
        while True:
            url = base + FEED_PATH + (f'?offset={offset}' if offset else '')
            if not robots_allows(rules, url):
                raise ValueError('Teamtailor robots.txt disallows the job feed')
            if client.requests >= client.max_requests:
                raise ValueError('Teamtailor request budget exhausted before the feed ended')
            body, status, final = client.request(url, robots=False, accept='application/rss+xml')
            if status != 200 or final != url or client.response_challenge:
                raise ValueError('Unexpected Teamtailor feed response')
            channel = ET.fromstring(body).find('channel')
            if channel is None:
                raise ValueError('Expected a Teamtailor RSS channel')
            items = channel.findall('item')
            pages += 1
            for item in items:
                record = posting(source, item, host)
                if record['external_id'] in seen:
                    raise ValueError('Duplicate Teamtailor job ID')
                seen.add(record['external_id'])
                records.append(record)
            if len(items) < PAGE_SIZE:
                break
            offset += PAGE_SIZE
    finally:
        client.redirect_scope_allowed = previous_scope
        client.preserve_request_url = preserve
    return Inventory(records, dict(complete=True, closure_complete=False, pages_read=pages, feed_records=len(records)))
