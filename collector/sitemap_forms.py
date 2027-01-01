"""Reconcile live form evidence with current sitemap jobs. No HTTP or page cache."""
import re
from urllib.parse import urljoin, urlsplit

from .applications import ensure_open_document
from .classify import fold, plain
from .route_signals import CTA
from .universal import Document, named_vacancy_closed
from .verification import expired, verified_job
from .watched_inline import form_proof

ADAPTERS = ('employer-sitemap', 'sitemap-jobposting')


class SitemapProofs:
    """Ephemeral observations, limited to unresolved URLs in the previous catalog."""

    def __init__(self, targets, stamp):
        self.targets = targets
        self.stamp = stamp
        self.pages = {}
        self.children = {}
        self.forms = {}

    def observe(self, url, response):
        if url not in self.targets and url not in self.children:
            return
        # A later conflicting read invalidates earlier evidence for that address.
        self.forms.pop(url, None)
        self.pages.pop(url, None)
        try:
            raw, status, final = response
            if status != 200 or final != url or not isinstance(raw, bytes) or len(raw) > 2_000_000:
                return
            parts = urlsplit(url)
            if (parts.scheme != 'https' or parts.netloc != parts.hostname or parts.fragment
                    or parts.query or re.search(r'%2f|%5c|%2e|%25|\\|\s', url, re.I)
                    or re.search(rb'<base\b', raw, re.I)):
                return
            doc = Document(raw, url)
            ensure_open_document(doc)
            if len(doc.h1) != 1 or any(urljoin(url, h) != url for h in doc.canonical_links):
                return
            title = fold(plain(doc.h1[0]))
            if named_vacancy_closed(doc, doc.h1[0]) or re.search(
                    r'applications? (?:are )?closed|no longer accepting|bewerbung nicht mehr|'
                    r'candidatures? (?:sont )?fermées|sollicitatie gesloten|vacante cerrada',doc.text,re.I):
                return
            posts = doc.jobposts()
            if url in self.targets:
                if len(posts) != 1:
                    return
                post = posts[0]
                ident = post.get('identifier')
                ident = ident.get('value') if isinstance(ident, dict) else ident
                if (not isinstance(ident, (str,int)) or not re.fullmatch(r'[A-Za-z0-9][^<>\x00-\x1f]{2,149}', str(ident))
                        or not title or fold(plain(post.get('title'))) != title
                        or post.get('url',url) != url or expired(post.get('validThrough'), self.stamp)):
                    return
                ident = str(ident)
                links = {urljoin(url,h) for h,label in doc.entry_links if CTA.search(label)}
                child = None
                if len(links) == 1:
                    target = links.pop()
                    if target in {url.rstrip('/') + suffix for suffix in ('/apply','/application','/applications/new','/solliciteer')}:
                        child = target
                        self.children[child] = (url,title,ident)
                        self.forms.pop(child, None)
                self.pages[url] = (title,ident,child)
            else:
                parent, expected, ident = self.children[url]
                if posts or title != expected or self.pages.get(parent) != (title,ident,url):
                    return
            if form_proof(url,'generic',ident,raw):
                self.forms[url] = (title,ident)
        except (TypeError, ValueError, AttributeError, AssertionError, RecursionError, OverflowError):
            return

    def apply(self, source, jobs):
        """Only promote independently verified listings from this exact collection."""
        reviewed = source.get('access_review') == 'allowed' or (
            source['adapter'] == 'employer-sitemap' and 'access_review' not in source
            and source.get('permission_basis') and source.get('reviewed_on'))
        if not reviewed or not source.get('enabled'):
            return 0
        confirmed = 0
        for job in jobs:
            url = job['url']
            if (source['adapter'] not in ADAPTERS
                    or source.get('slow_collection_lane') or source.get('collection_activation_hold')
                    or job.get('source_type') != source['adapter'] or job.get('source_id') != source['id']
                    or job.get('application_verification') or job.get('notice_only')
                    or job.get('last_verified_at') != self.stamp or not verified_job(job,self.stamp)
                    or job['verification'].get('checked_at') != self.stamp
                    or job['verification'].get('reason') != 'official-sitemap-live-jobposting'
                    or url not in self.pages or urlsplit(url).hostname not in source['allowed_hosts']):
                continue
            failure = job['verification'].get('application_reason')
            if failure and failure not in ('No available vacancy-specific application entry established',
                                            'Application link lacks a matching vacancy identifier'):
                continue
            title,ident,child = self.pages[url]
            # A missing catalog ID is acceptable only when the exact posting ID is a URL segment.
            known = job.get('source_posting_id')
            if title != fold(plain(job['title'])):
                continue
            if known and str(known) != ident:
                continue
            if not known and not (ident.isdecimal() and len(ident) >= 4 and ident in urlsplit(url).path.split('/')):
                continue
            try:
                if expired(job.get('valid_through'), self.stamp):
                    continue
            except (TypeError, ValueError, OverflowError):
                continue
            target = url if self.forms.get(url) == (title,ident) else child
            if target == child and failure:
                continue
            if not target or self.forms.get(target) != (title,ident):
                continue
            method = ('same-vacancy-applicant-form' if target == url else 'linked-same-vacancy-applicant-form')
            job['apply_url'] = target
            job['application_verification'] = dict(url=target, method=method,
                checked_at=self.stamp, valid_through=job.get('valid_through'))
            job['verification'].pop('application_reason',None)
            job['verification']['reason'] = method
            confirmed += 1
        return confirmed
