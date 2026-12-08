"""Public vacancy list embedded in Homerun career pages.

A Homerun career page (``<tenant>.homerun.co`` or a reviewed custom domain)
renders its vacancy list from JSON embedded in the public page itself, in the
``v-bind`` attribute of the ``<job-list>`` element. One robots.txt read and one
career-page GET per source; vacancy pages are read only for titles that pass a
broad internship/HR triage, within the source request budget. No apply forms,
widgets, APIs or logins.

Homerun pages expose no publication date, so records carry none; the pipeline
treats presence in the live official list as current-listing evidence.
"""
import html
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

JOB_LIST = re.compile(r"<job-list\s+v-bind='([^']*)'")
JOB_PATH = re.compile(r'/[a-z0-9][a-z0-9-]*(?:/[a-z]{2})?/?')
# Broad triage only: the shared classifier decides what is an HR student role.
TRIAGE = re.compile(r'stag|intern|prakti|afstud|trainee|hr\b|human|personeel|p&o|p\s*&\s*o|recruit|talent|people',
                    re.I)
NOISE = re.compile(r'<(script|style|noscript|svg|header|footer|nav)\b.*?</\1>', re.S | re.I)


def job_list(page):
    matches = JOB_LIST.findall(page)
    if len(matches) != 1:
        raise ValueError('Expected one Homerun job list')
    content = json.loads(html.unescape(matches[0])).get('content')
    if not isinstance(content, dict) or not isinstance(content.get('vacancies'), list):
        raise ValueError('Unexpected Homerun job list')
    return content


def page_text(page):
    text = NOISE.sub(' ', page)
    return plain(re.sub(r'<[^>]+>', ' ', text))[:20_000]


def posting(source, item, locations, departments, host):
    if not isinstance(item, dict):
        raise ValueError('Unexpected Homerun vacancy')
    identifier = item.get('id')
    if type(identifier) is not int or identifier <= 0:
        raise ValueError('Invalid Homerun job ID')
    url = item.get('url') or ''
    parsed = urlsplit(url)
    if (parsed.scheme != 'https' or parsed.netloc != host or parsed.query or parsed.fragment
            or not JOB_PATH.fullmatch(parsed.path)):
        raise ValueError('Homerun job URL outside the reviewed host')
    place = locations.get(item.get('location_id')) or {}
    country = place.get('country') or ''
    countries = sorted(country_codes('', country)) if country else []
    city = plain(place.get('locality') or place.get('name') or '')
    department = departments.get(item.get('department_id'), '')
    employer = (source.get('department_employers') or {}).get(department)
    record = _record(source, identifier, plain(item.get('title') or ''), city, '', url, url,
                     posting_identifier=str(identifier), countries=countries, employment='', published_at=None,
                     valid_through=None)
    if employer:
        record['employer'] = employer
    return record


def collect_records(source, client):
    if not isinstance(client, BudgetClient):
        raise ValueError('Homerun requires a BudgetClient')
    if source.get('access_review') != 'allowed' or len(source['allowed_hosts']) != 1:
        raise ValueError('Homerun requires one reviewed career host')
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
            raise ValueError('Homerun robots.txt unavailable')
        rules, _, delay = robots_policy(text if decision == 'parse' else '')
        client.set_host_delays({host: max(2, delay or 0)})
        url = base + '/'
        if not robots_allows(rules, url):
            raise ValueError('Homerun robots.txt disallows the career page')
        body, status, final = client.request(url, robots=False, accept='text/html')
        if status != 200 or final != url or client.response_challenge:
            raise ValueError('Unexpected Homerun career page response')
        content = job_list(body.decode('utf-8', 'replace'))
        locations = {p.get('id'): p for p in content.get('locations') or [] if isinstance(p, dict)}
        departments = {d.get('id'): d.get('name') or '' for d in content.get('departments') or []
                       if isinstance(d, dict)}
        records, seen, details = [], set(), 0
        for item in content['vacancies']:
            record = posting(source, item, locations, departments, host)
            if record['external_id'] in seen:
                raise ValueError('Duplicate Homerun job ID')
            seen.add(record['external_id'])
            if TRIAGE.search(record['title']):
                if client.requests >= client.max_requests:
                    raise ValueError('Homerun request budget exhausted before vacancy pages')
                if not robots_allows(rules, record['url']):
                    raise ValueError('Homerun robots.txt disallows a vacancy page')
                page, status, final = client.request(record['url'], robots=False, accept='text/html')
                if status != 200 or final != record['url'] or client.response_challenge:
                    raise ValueError('Unexpected Homerun vacancy page response')
                record['text'] = page_text(page.decode('utf-8', 'replace'))
                details += 1
            records.append(record)
    finally:
        client.redirect_scope_allowed = previous_scope
        client.preserve_request_url = preserve
    return Inventory(records, dict(complete=True, closure_complete=False, pages_read=1 + details,
                                   feed_records=len(records)))
