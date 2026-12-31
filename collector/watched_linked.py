"""Opt-in, second pass over approved, observed vacancy-specific application links."""
import re
from urllib.parse import urljoin, urlsplit

from .classify import fold, plain
from .runtime import CollectionBudgetExceeded
from .universal import Document, named_vacancy_closed, CHALLENGE
from .watched_inline import posting_url, same_page, form_proof

CHILDREN = {'teamtailor':('/applications/new',), 'softgarden':('/apply',),
            'personio':('/apply','/application')}
CTA = re.compile(r'\b(apply|solliciteer|bewerben|bewirb|postuler|candidati|aplicar|inscríbete|postula)\b', re.I)
INVALID = (OSError, ValueError, TypeError, AttributeError, AssertionError, RecursionError, CollectionBudgetExceeded)


def observed(source, row, doc, post, body):
    url = row['url']
    target = source['reviewed_application_pages'].get(url)
    route = posting_url(url)
    if (not target or not route or route[0] not in CHILDREN or row.get('notice_title')
            or re.search(rb'<base\b', body, re.I) or len(doc.jobposts()) != 1):
        return None
    platform, number = route
    value = post.get('identifier')
    if str(value.get('value') if isinstance(value, dict) else value) != number:
        return None
    title = fold(plain(row['title']))
    if [fold(plain(h)) for h in doc.h1] != [title] or fold(plain(post['title'])) != title:
        return None
    if any(not same_page(url, link) for link in doc.canonical_links + [post.get('url',url)]):
        return None
    a, b = urlsplit(url), urlsplit(target)
    if (b.scheme!='https' or b.netloc!=a.netloc or b.fragment or b.query
            or b.path.removesuffix('/') not in {a.path.removesuffix('/') + suffix for suffix in CHILDREN[platform]}):
        return None
    links = {urljoin(url, href) for href,label in doc.entry_links if CTA.search(label)}
    return target if links == {target} else None


def verify_remaining(records, client):
    # Do not reduce coverage of listings. One attempt per approved host per run.
    seen = set()
    for record in records:
        target = record.pop('_observed_target', None)
        if not target or len(seen)>=3:
            continue
        host = urlsplit(target).hostname
        if host in seen or client.requests >= client.max_requests or client.remaining() < 15:
            continue
        seen.add(host)
        try:
            body,status,final = client.request(target,robots=True,attempts=1,accept='text/html')
            if status!=200 or final!=target or client.response_challenge:
                continue
            doc = Document(body,target)
            if CHALLENGE.search(doc.text) or re.search(
                    r'no longer (?:accepting|available)|applications? (?:are )?closed|bewerbung nicht mehr|'
                    r'candidatures? (?:sont )?fermées|sollicitatie gesloten|vacante cerrada',doc.text,re.I):
                continue
            if doc.jobposts() or named_vacancy_closed(doc,record['title']):
                continue
            if [fold(plain(h)) for h in doc.h1] != [fold(plain(record['title']))]:
                continue
            if any(not same_page(target,c) for c in doc.canonical_links):
                continue
            platform,number = posting_url(record['url'])
            if form_proof(target,platform,number,body):
                record['linked_form_confirmed'] = target
        except INVALID:
            # A failure on the form must never close the vacancy.
            continue
