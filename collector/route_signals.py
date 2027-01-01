"""Passive route signals. No requests, submitted fields, page storage or publication."""
import re
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit

CTA = re.compile(r'\b(apply|solliciteer|bewerben|postuler|candidati|candidatar|solliciteren|aplicar)\b',re.I)
BLOCK = re.compile(r'login|sign.in|captcha|newsletter|talent.pool|job.alert|register|authentic',re.I)


def route(source, target):
    a,b=urlsplit(source),urlsplit(urljoin(source,target))
    if b.scheme!='https' or not b.hostname or b.username or b.password or b.port not in (None,443):
        return 'blocked'
    if BLOCK.search(b.path) or b.path.strip('/')=='':
        return 'blocked'
    x,y=a.path.strip('/').split('/'),b.path.strip('/').split('/')
    if a.hostname!=b.hostname:
        return 'external-review'
    if a.query or b.query or not x[-1]:
        return 'identity-review'
    if a.hostname=='jobs.lever.co' and len(x)==2 and re.fullmatch(r'[0-9a-fA-F-]{36}',x[-1]) and y==x+['apply']:
        return 'lever'
    if a.hostname.endswith('.recruitee.com') and len(x)==2 and x[0]=='o' and y==x+['c','new']:
        return 'recruitee'
    if a.hostname.endswith(('.jobs.personio.de','.jobs.personio.com')) and len(x)==2 and x[0]=='job' and x[1].isdigit() and y==x+['application']:
        return 'personio'
    if a.hostname in ('boards.greenhouse.io','job-boards.greenhouse.io') and len(x)==3 and x[1]=='jobs' and x[2].isdigit() and x==y and b.fragment=='app':
        return 'greenhouse'
    return 'identity-review'


class Signals(HTMLParser):
    def __init__(self,url):
        super().__init__()
        self.url=url
        self.form=self.link=None
        self.hints=set()
        self.base=False

    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=='base':
            self.base=True
        if tag=='a':
            self.link=[d.get('href'),d.get('aria-label') or ''] if 'disabled' not in d else None
        if tag=='form':
            self.form=set()
            if BLOCK.search(str(d)):
                self.form.add('blocked')
        if self.form is None or 'disabled' in d or 'hidden' in d or d.get('aria-disabled')=='true':
            return
        kind=(d.get('type') or '').lower()
        if tag=='input' and kind=='email':
            self.form.add('email')
        if tag=='input' and kind=='file':
            self.form.add('file')
        if tag=='input' and kind=='password' or BLOCK.search(d.get('class') or ''):
            self.form.add('blocked')
        if tag in ('button','input') and (kind=='submit' or tag=='button' and not kind):
            self.form.add('submit')

    def handle_data(self,data):
        if self.link:
            self.link[1]=(self.link[1]+data)[:180]
        if self.form is not None and BLOCK.search(data):
            self.form.add('blocked')

    def handle_endtag(self,tag):
        if tag=='form':
            if self.form=={'email','file','submit'}:
                self.hints.add('inline-review')
            self.form=None
        if tag=='a' and self.link:
            href,label=self.link
            if href and CTA.search(label):
                self.hints.add(route(self.url,href))
            self.link=None


def inspect(url,body):
    try:
        p=Signals(url)
        p.feed(body)
        p.close()
        return sorted(p.hints) if not p.base else ['base-review']
    except (ValueError,AssertionError,RecursionError):
        return ['parse-review']


class RouteObserver:
    """Prior inventory only. Output is keyed by existing IDs, never by personal fields."""
    def __init__(self, source_id, jobs):
        self.targets = {j['url']: j['id'] for j in jobs
                        if j.get('source_id') == source_id and j.get('status') == 'open'
                        and not j.get('application_verification') and j.get('url') and j.get('id')}
        self.results = {}

    def observe(self, method, url, response):
        if method == 'GET' and getattr(self, 'sitemap_proofs', None) is not None:
            self.sitemap_proofs.observe(url, response)
        if method != 'GET' or url not in self.targets:
            return
        raw, status, final = response
        if status != 200 or final != url or not isinstance(raw, bytes):
            return
        identifier = self.targets[url]
        if len(raw) > 2_000_000:
            self.results[identifier] = ['size-limit']
            return
        try:
            self.results[identifier] = inspect(url, raw.decode('utf-8', 'replace'))
        except Exception:
            self.results[identifier] = ['parse-review']
