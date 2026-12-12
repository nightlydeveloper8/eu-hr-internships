"""Read-only Dutch government inventory. Never follow outbound application links."""
import json
import re
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from collector.classify import classify_role, fold, plain, stable_id
from collector.runtime import BudgetClient
from collector.sitemap_jobposting import candidate
from collector.universal import Document
from collector.verification import verify_vacancy, POLICY_VERSION

HOST = 'www.werkenvoornederland.nl'
ROOT = 'https://' + HOST
MAP = ROOT + '/sitemap-vacatures.xml'
NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'


def shortlist(body):
    if len(body) >= 20_000_000 or re.search(br'<!DOCTYPE|<!ENTITY', body, re.I):
        raise ValueError('Unsafe sitemap')
    tree = ET.fromstring(body)
    if tree.tag != NS + 'urlset':
        raise ValueError('Unexpected sitemap')
    urls = list(dict.fromkeys(el.findtext(NS + 'loc', '') for el in tree.findall(NS + 'url')))
    if not urls:
        raise ValueError('Empty sitemap')
    hits = []
    for url in urls:
        match = re.fullmatch(re.escape(ROOT) + r'/vacatures/([a-zA-Z0-9-]+)', url)
        if not match:
            continue
        slug = match[1].lower()
        if re.search(r'(^|-)(mbo|communicatie)(-|$)', slug):
            continue
        if candidate(slug.replace('-', ' ')) or re.search(r'stage-personeel-organisatie-', slug):
            hits.append(url)
    return len(urls), hits


class OnePage:
    def __init__(self, url, body):
        self.url = url
        self.body = body

    def request(self, url, **kwargs):
        if url != self.url:
            raise ValueError('External requests disabled')
        return self.body, 200, self.url


def inspect(url, body, stamp):
    doc = Document(body, url)
    posts = doc.jobposts()
    if len(posts) != 1:
        return None
    post = posts[0]
    title = plain(post.get('title'))
    key = str((post.get('identifier') or {}).get('value') or '')
    employer = plain((post.get('hiringOrganization') or {}).get('name'))
    address = (post.get('jobLocation') or {}).get('address') or {}
    try:
        posted = datetime.fromisoformat(post['datePosted']).date()
        deadline = datetime.fromisoformat(post['validThrough']).date()
    except (KeyError, ValueError, TypeError):
        return None
    if not posted <= datetime.fromisoformat(stamp).date() < deadline:
        return None
    if (not key or not employer or not title or address.get('addressCountry') != 'NL'
            or post.get('employmentType') != 'INTERN' or not post.get('validThrough')
            or not classify_role(title, post.get('description', ''))
            or re.search(r'\b(?:mbo|communicatie)\b', fold(title))
            or not re.search(r'\b(?:hbo|universitair|wo)\b', fold(doc.text))):
        return None
    record = dict(url=url, external_id=url, posting_identifier=key, title=title,
                  agency_sitemap_current=True)
    source = dict(id='staging-nl-public', adapter='employer-sitemap', allowed_hosts=[HOST])
    evidence = {}
    try:
        verify_vacancy(record, source, OnePage(url, body), stamp, evidence)
    except ValueError:
        # Application proof is separate. Only accept explicit official listing evidence.
        pass
    listing = evidence.get('current_listing')
    if not listing or not listing.get('valid_through'):
        return None
    return dict(id=stable_id(source['id'], url), url=url, title=title, employer=employer,
                city=address.get('addressLocality'), checked_at=stamp, policy=POLICY_VERSION,
                listing=listing, direct=False)


def run(client, jobs):
    client.redirect_scope_allowed = lambda _: False

    def get(url):
        if urlsplit(url).netloc != HOST or not client.permitted(url):
            raise ValueError('Host or robots restriction')
        body, status, final = client.request(url, timeout=25)
        if final != url or status != 200 or client.response_challenge:
            raise ValueError('Unexpected response')
        return body

    total, hits = shortlist(get(MAP))
    observed = []
    known = {j['url'] for j in jobs}
    titles = {fold(j['title']) for j in jobs if 'NL' in j['countries']}
    # Rotate the daily window when the shortlist exceeds the detail budget.
    if len(hits) > 10:
        hits.sort()
        offset = (datetime.now(timezone.utc).date().toordinal() * 10) % len(hits)
        hits = hits[offset:] + hits[:offset]
    for url in hits[:10]:
        body = get(url)
        row = inspect(url, body, datetime.now(timezone.utc).isoformat())
        if row:
            row['possible_duplicate'] = url in known or fold(row['title']) in titles
            observed.append(row)
    return dict(inventory=total, shortlisted=len(hits), deferred=max(0, len(hits)-10),
                observations=observed)


if __name__ == '__main__':
    client = BudgetClient(seconds=160, max_requests=12, delay=3)
    start = time.monotonic()
    report = run(client, json.loads(Path('data/catalog.json').read_text())['jobs'])
    report.update(requests=client.requests, bytes=client.bytes, seconds=round(time.monotonic()-start, 3))
    print(json.dumps(report, indent=2, ensure_ascii=False))
