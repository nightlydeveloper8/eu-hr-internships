"""Identity, title triage and application evidence for Workday career boards."""
from functools import lru_cache
import json
from pathlib import Path
import re
from urllib.parse import unquote, urljoin, urlsplit

from .applications import ensure_open_document
from .classify import (VOCABULARY, excluded_german_title, excluded_placement_title,
                       fold, plain, vocabulary_pattern)
from .employer_pages import slug_title
from .sf_rmk import HR, STAGE
from .verification import applicant_form, expired, same_requisition, same_title

LOCALE = r'(?:[a-z]{2}(?:-[a-z]{2})?/)?'
POSTING_PATH = re.compile(r'/' + LOCALE + r'(?P<site>[^/]+)/job/(?:[^/]+/)*'
                          r'(?P<slug>[^/]+)_(?P<id>[a-z0-9][a-z0-9-]*)', re.I | re.ASCII)
SITEMAP_PATH = re.compile(r'/' + LOCALE + r'(?P<site>[^/]+)/(?:[^/]+/)*[^/]+\.xml(?:\.gz)?', re.I)
APPLY_LABEL = re.compile(r'\b(?:apply|bewerben|postuler|candidati|candidatar|solliciteer|inscribirse|aplicar)\b')
SEARCH = VOCABULARY.get('search', {})
PLACEMENT_TERMS = vocabulary_pattern([
    *(term for terms in SEARCH.get('placement_terms', {}).values() for term in terms),
    *VOCABULARY.get('workday_placement_terms', []),
])
HR_TERMS = vocabulary_pattern([
    *(term for terms in SEARCH.get('hr_terms', {}).values() for term in terms),
    *VOCABULARY.get('workday_hr_terms', []),
])


@lru_cache(maxsize=1)
def excluded_hosts():
    path = Path(__file__).resolve().parents[1] / 'data' / 'workday-access-exclusions.json'
    return frozenset(row['host'] for row in json.loads(path.read_text(encoding='utf-8')))


def reviewed_board(host, site):
    return (re.fullmatch(r'[a-z0-9][a-z0-9-]*\.wd\d+\.myworkdayjobs\.com', host or '')
            and re.fullmatch(r'[a-zA-Z0-9_-]+', site or ''))


def sitemap_path(url, site):
    match = SITEMAP_PATH.fullmatch(unquote(urlsplit(url).path))
    return bool(match and match['site'].casefold() == site.casefold())


def posting_path(url, site):
    match = POSTING_PATH.fullmatch(unquote(urlsplit(url).path).rstrip('/'))
    return match if match and match['site'].casefold() == site.casefold() else None


def posting_id(url, site):
    match = posting_path(url, site)
    return match['id'] if match else None


def candidate_title(url, site):
    match = posting_path(url, site)
    if not match:
        return None
    title = slug_title('/' + match['slug'].replace('_', '-'))
    normalized = fold(title).replace('ł', 'l')
    if excluded_german_title(normalized) or excluded_placement_title(normalized):
        return None
    if re.search(r'\b(?:graduate|alternance|alternant\w*|apprenticeship)\b', normalized):
        return None
    hr_title = re.sub(r'\bcompensation\b(?!\s+(?:and|&)\s+benefits)', '', normalized)
    placement = (STAGE.search(normalized) or PLACEMENT_TERMS.search(normalized)
                 or normalized == 'undergraduate hr')
    hr = HR.search(hr_title) or (HR_TERMS and HR_TERMS.search(hr_title))
    return title if placement and hr else None


def check_identifier(posting, expected):
    value = posting.get('identifier')
    if isinstance(value, dict):
        value = value.get('value')
    if value is None or value == '':
        return
    if not isinstance(value, (str, int)):
        raise ValueError('Malformed Workday JobPosting identifier')
    value = str(value).strip().casefold()
    expected = expected.casefold()
    if value != expected and not re.fullmatch(re.escape(value) + r'-\d+', expected):
        raise ValueError('Workday JobPosting identifier differs from the listed posting')


def catalog_identity(url):
    parsed = urlsplit(url)
    match = POSTING_PATH.fullmatch(unquote(parsed.path).rstrip('/'))
    if match and reviewed_board(parsed.hostname, match['site']):
        return f'{parsed.hostname}:{match["site"].casefold()}:{match["id"]}'
    return None


def application_entry(doc, scan, identifier):
    targets = set()
    for href, label, _ in doc.links:
        if not APPLY_LABEL.search(fold(label)):
            continue
        try:
            target = urljoin(doc.url, href)
            parsed = urlsplit(target)
            path = parsed.path.rstrip('/')
            if (not parsed.query and path.endswith('/apply') and scan.scoped(target)
                    and posting_id(path.removesuffix('/apply'), scan.workday_site) == identifier):
                targets.add(target)
        except ValueError:
            continue
    if not targets:
        return None
    return min(targets, key=lambda target: (not same_requisition(doc.url, target), target))


def verify_application(record, scan, stamp):
    target = record['workday_application_entry']
    if not target or not scan.permitted(target):
        return None
    from .universal import Document
    body = scan.get(target, follow_redirects=False)
    doc = Document(body, target)
    ensure_open_document(doc)
    expected = record['posting_identifier']
    posts = doc.jobposts()
    links = list(doc.canonical_links) + [post['url'] for post in posts if post.get('url')]
    for link in links:
        canonical = urljoin(target, link)
        detail = urlsplit(canonical).path.rstrip('/').removesuffix('/apply')
        if not scan.scoped(canonical) or posting_id(detail, scan.workday_site) != expected:
            raise ValueError('Workday application canonical points to another posting')
    for post in posts:
        check_identifier(post, expected)
        if (fold(plain(post.get('title'))) != fold(record['title'])
                or expired(post.get('validThrough'), stamp)):
            raise ValueError('Workday application identifies another or expired vacancy')
    if not same_title(doc, record['title']):
        return None
    if not applicant_form(body, strict=True):
        return None
    return dict(url=target, method='workday-same-posting-visible-form', vacancy_match='workday-posting-id',
                inventory='official-sitemap-live-jobposting', valid_through=record.get('valid_through'))
