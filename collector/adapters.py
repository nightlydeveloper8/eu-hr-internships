"""Public recruiting interfaces and employer-published job metadata; unauthenticated reads only."""
import json
import logging
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit, quote
from urllib.request import Request, build_opener, HTTPRedirectHandler
from .robots_access import ConservativeRobotFileParser as RobotFileParser
from .classify import plain
from .robots_access import CHALLENGE as ROBOTS_CHALLENGE, robots_response

LOG = logging.getLogger(__name__)
AGENT = 'PeoplePlacementBot/1.0 (public HR internship discovery; source: README.md)'

class ScopedRedirect(ValueError):
    def __init__(self, status, target, retry_after=None):
        super().__init__("Redirect outside approved source scope")
        self.status, self.target = status, target
        self.retry_after = retry_after


def require_workday_host_allowed(url):
    host = urlsplit(url).hostname or ''
    if host.endswith('.myworkdayjobs.com'):
        from .workday import excluded_hosts
        if host in excluded_hosts():
            raise ValueError('Workday host excluded by recorded employer terms')


class CheckedRedirect(HTTPRedirectHandler):
    def __init__(self, client, robots=True, robots_request=False):
        self.client,self.robots=client,robots
        self.robots_request=robots_request
        if robots_request: self.max_redirections = 5
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if self.robots_request:
            redirect_body = fp.read(100_000).decode('utf-8', 'replace') if fp is not None else ''
            if headers.get('CF-Mitigated') or ROBOTS_CHALLENGE.search(redirect_body):
                raise ValueError('robots.txt returned an access challenge')
        if self.client.single_http_attempt:
            raise ScopedRedirect(code, newurl, headers.get('Retry-After'))
        from .classify import canonical_url
        canonical_url(newurl)
        require_workday_host_allowed(newurl)
        # Optional stricter per-client redirect scope. This also applies to
        # robots.txt fetches (robots=False), before any redirect is followed.
        scope = getattr(self.client, "redirect_scope_allowed", None)
        if scope is not None and not scope(newurl):
            raise ScopedRedirect(code, newurl, headers.get('Retry-After'))
        # Check destination robots before urllib follows, including same-host redirects.
        if self.robots and not self.client.permitted(newurl):raise ValueError('robots.txt disallows redirect '+newurl)
        host=urlsplit(newurl).netloc
        self.client.pause(max(0,self.client.host_delays.get(host,self.client.delay)-(time.monotonic()-self.client.last.get(host,0))))
        self.client.last[host]=time.monotonic()
        return super().redirect_request(req,fp,code,msg,headers,newurl)

class Client:
    single_http_attempt = False

    def __init__(self, delay=0.35):
        self.delay, self.last, self.robots = delay, {}, {}
        self.host_delays = {}

    def pause(self,seconds):time.sleep(seconds)

    def check(self):
        """Unbudgeted clients have no time or request limit to enforce."""

    def request(self, url, method='GET', robots=True, timeout=35, attempts=3, accept=None, body=None, content_type=None):
        require_workday_host_allowed(url)
        host = urlsplit(url).netloc
        # Some career CMSs return an API fragment whenever JSON appears in
        # Accept, even at a lower weight. Document requests must prefer HTML;
        # explicit JSON readers below retain their API representation.
        headers={'User-Agent':AGENT,'Accept':accept or 'text/html,application/xhtml+xml;q=0.9,*/*;q=0.8'}
        headers.update(getattr(self, 'conditional_get_headers', {}))
        if body is not None: headers['Content-Type']=content_type or 'application/json'
        if robots and not self.permitted(url): raise ValueError('robots.txt disallows '+url)
        for attempt in range(attempts):
            if not self.single_http_attempt:
                self.pause(max(0,self.host_delays.get(host,self.delay)-(time.monotonic()-self.last.get(host,0))))
                self.last[host]=time.monotonic()
            try:
                with build_opener(CheckedRedirect(self,robots,not robots and urlsplit(url).path == '/robots.txt')).open(Request(url,data=body,headers=headers,method=method),timeout=timeout) as response:
                    self.response_challenge = bool(getattr(response, 'headers', {}).get('CF-Mitigated'))
                    if self.single_http_attempt:
                        self.single_response = response.url, response.status, response.headers.get('Retry-After')
                    if urlsplit(response.url).scheme != 'https': raise ValueError('Unsafe redirect')
                    if getattr(self, 'conditional_get_headers', None) is not None:
                        self.response_validators = {key: response.headers[key]
                                                    for key in ('ETag', 'Last-Modified') if key in response.headers}
                    return response.read(20_000_000), response.status, response.url
            except HTTPError as exc:
                if exc.code not in (429,500,502,503,504) or attempt==attempts-1: raise
                retry = exc.headers.get('Retry-After','')
                pause = min(60,int(retry)) if retry.isdigit() else 2**(attempt+1)
                LOG.warning('Retry HTTP %s: %s',exc.code,host)
                self.pause(pause)
            except (URLError,TimeoutError) as exc:
                if any(error in str(exc) for error in ('TLSV1_ALERT_PROTOCOL_VERSION','TLSV1_ALERT_INTERNAL_ERROR')):
                    if body is not None or self.single_http_attempt: raise
                    from .tls_transport import request as modern_tls_request
                    return modern_tls_request(url,method,headers,timeout,client=self,robots=robots)
                if attempt==attempts-1: raise
                self.pause(2**(attempt+1))

    def permitted(self,url):
        p=urlsplit(url); origin=p.scheme+'://'+p.netloc
        if origin not in self.robots:
            parser=RobotFileParser()
            try:
                body,_,_=self.request(origin+'/robots.txt',robots=False,accept='text/plain',attempts=1)
                robots_text=body.decode('utf-8','replace')
                if robots_response(200, robots_text, getattr(self, 'response_challenge', False)) == 'stop': raise ValueError('robots.txt returned an access challenge')
                if re.search(r'<(?:!doctype|html)\b',robots_text,re.I):
                    title=re.search(r'<title[^>]*>(.*?)</title>',robots_text,re.I|re.S)
                    challenge=(title.group(1) if title else '')+' '+plain(robots_text[:3500])
                    if re.search(r'access denied|just a moment|verify (?:you are|that you are) human|making sure you|security verification|anubis|cdn-cgi/challenge-platform',challenge,re.I):raise ValueError('robots.txt returned an access challenge')
                    # RFC 9309 sections 2.3.1.1 and 2.3.1.5 require following
                    # parseable directives; malformed lines are not a disallow.
                    LOG.warning('robots.txt has invalid HTML lines: %s; parsing valid directives',origin)
                parser.parse(robots_text.splitlines())
            except HTTPError as exc:
                if exc.code == 429 or exc.code >= 500:
                    raise ValueError('robots.txt unavailable: '+str(exc.code))
                error_body = exc.read(100_000).decode('utf-8', 'replace') if exc.fp else ''
                challenge_header = bool(exc.headers and exc.headers.get('CF-Mitigated'))
                if robots_response(exc.code, error_body, challenge_header) == 'allow':
                    LOG.warning('robots.txt HTTP %s treated as unrestricted: %s', exc.code, origin)
                    parser.parse([])
                else: raise ValueError('robots.txt unavailable: '+str(exc.code))
            self.robots[origin]=parser
        parser=self.robots[origin]
        delay=parser.crawl_delay(AGENT) or parser.crawl_delay('*')
        if delay: self.host_delays[p.netloc]=max(self.host_delays.get(p.netloc,0),self.delay,delay)
        return parser.can_fetch(AGENT,url)

    def json(self,url):
        body,_,_=self.request(url,accept='application/json')
        return json.loads(body)

    def post_json(self,url,payload):
        # Read-only search endpoints that take their query as a JSON body.
        body,_,_=self.request(url,method='POST',accept='application/json',body=json.dumps(payload).encode(),content_type='application/json')
        return json.loads(body)

def _record(source, job_id,title,location,text,url,apply=None,**extra):
    if not job_id or not title or not url: raise ValueError('Malformed source record')
    return dict(source_id=source['id'],external_id=str(job_id),employer=source['employer'],title=plain(title),location=plain(location),text=plain(text),url=url,apply_url=apply or url,inventory_evidence='current-employer-feed',**extra)

def collect(source,client,*,staging=False):
    held_staging = (staging and source.get('enabled') is False
                    and source['adapter'] in ('sitemap-jobposting', 'workday', 'traffit', 'softgarden', 'homerun', 'teamtailor', 'watched-vacancy'))
    if source.get('collection_activation_hold') and not held_staging:
        raise ValueError('Source is on collection activation hold: '+source['id'])
    kind,board=source['adapter'],quote(source.get('board',''),safe='')
    out=[]
    if kind=='hlb-index':
        from .flevoland import hlb_records
        return hlb_records(source,client)
    if kind=='amazon-search':
        from .amazon import search_records
        return search_records(source,client)
    if kind=='universal-employer':
        from .universal import collect_universal
        return collect_universal(source,client)
    from .public_sources import PUBLIC_API_ADAPTERS
    if kind in PUBLIC_API_ADAPTERS:
        from .public_sources import collect_public
        return collect_public(source,client)
    if kind=='workable-public':
        from .workable_public import workable_public_records
        return workable_public_records(source,client)
    if kind in ('personio-xml','recruitee'):
        from .public_feeds import personio_records,recruitee_records
        reader=personio_records if kind=='personio-xml' else recruitee_records
        if not source.get('feed_urls'):return reader(source,client)
        records=[]
        for url in source['feed_urls']:
            rows=reader(dict(source,feed_url=url),client)
            for row in rows:row['external_id']=urlsplit(url).hostname+':'+row['external_id']
            records.extend(rows)
        return records
    if kind in ('sitemap-jobposting', 'workday'):
        from .sitemap_jobposting import collect_records
        return collect_records(source, client)
    if kind=='traffit':
        from .traffit import collect_records
        return collect_records(source,client)
    if kind=='softgarden':
        from .softgarden import collect_records
        return collect_records(source,client)
    if kind=='watched-vacancy':
        from .watched_vacancies import collect_records
        return collect_records(source,client)
    if kind=='homerun':
        from .homerun import collect_records
        return collect_records(source,client)
    if kind=='teamtailor':
        from .teamtailor import collect_records
        return collect_records(source,client)
    if kind=='sf-rmk':
        from .sf_rmk import collect_records
        return collect_records(source,client)
    if kind=='employer-index':
        from .employer_pages import index_records
        return index_records(source,client)
    if kind=='employer-sitemap':
        from .employer_pages import sitemap_records
        return sitemap_records(source,client)
    elif kind=='greenhouse':
        api_host=source.get('api_host','boards-api.greenhouse.io')
        if api_host not in ('boards-api.greenhouse.io','boards-api.eu.greenhouse.io'):raise ValueError('Unknown Greenhouse region')
        data=client.json(f'https://{api_host}/v1/boards/{board}/jobs?content=true')
        jobs=data['jobs']
        if not isinstance(jobs,list) or data.get('meta',{}).get('total',len(jobs))!=len(jobs): raise ValueError('Incomplete Greenhouse board')
        for j in jobs:
            # Prospect/talent-community entries are not vacancies.
            if j.get('internal_job_id','present') is None: continue
            out.append(_record(source,j['id'],j['title'],j.get('location',{}).get('name',''),j.get('content',''),j['absolute_url'],language=j.get('language'),published_at=j.get('first_published'),employment='',city=None,country=None,work_mode=None))
    elif kind=='lever':
        domain='api.eu.lever.co' if source.get('region')=='eu' else 'api.lever.co'
        offset=0
        while True:
            jobs=client.json(f'https://{domain}/v0/postings/{board}?mode=json&limit=100&skip={offset}')
            if not isinstance(jobs,list): raise ValueError('Malformed Lever page')
            for j in jobs:
                cats=j.get('categories',{})
                content=j.get('descriptionPlain','')+' '+j.get('additionalPlain','')+' '+' '.join(x.get('text','')+' '+x.get('content','') for x in j.get('lists',[]))
                out.append(_record(source,j['id'],j['text'],cats.get('location',''),content,j['hostedUrl'],j.get('applyUrl'),language=None,published_at=None,employment=cats.get('commitment',''),city=None,country=None,work_mode={'onsite':'on-site','hybrid':'hybrid','remote':'remote'}.get(j.get('workplaceType'))))
            offset+=len(jobs)
            if len(jobs)<100: break
            if offset>25000: raise ValueError('Lever pagination safety limit')
    elif kind=='ashby':
        data=client.json(f'https://api.ashbyhq.com/posting-api/job-board/{board}')
        for j in data['jobs']:
            if not j.get('isListed',True): continue
            address=j.get('address',{}).get('postalAddress',{}) or j.get('address',{})
            out.append(_record(source,j.get('id') or j['jobUrl'].rstrip('/').split('/')[-1],j['title'],j.get('location',''),j.get('descriptionPlain') or j.get('descriptionHtml',''),j['jobUrl'],j.get('applyUrl'),language=None,published_at=j.get('publishedAt'),employment=j.get('employmentType',''),city=address.get('addressLocality'),country=address.get('addressCountry'),work_mode={'OnSite':'on-site','Hybrid':'hybrid','Remote':'remote'}.get(j.get('workplaceType')) or ('remote' if j.get('isRemote') else None)))
    elif kind=='smartrecruiters':
        offset=0
        while True:
            data=client.json(f'https://api.smartrecruiters.com/v1/companies/{board}/postings?limit=100&offset={offset}')
            jobs=data['content']; total=data['totalFound']
            if not isinstance(jobs,list) or (not jobs and offset<total): raise ValueError('Incomplete SmartRecruiters page')
            for j in jobs:
                if j.get('visibility','PUBLIC')!='PUBLIC': continue
                loc=j.get('location',{})
                out.append(_record(source,j['id'],j['name'],loc.get('fullLocation') or loc.get('city',''),'',f'https://jobs.smartrecruiters.com/{board}/{j["id"]}',language=j.get('language',{}).get('code'),published_at=j.get('releasedDate'),employment=j.get('experienceLevel',{}).get('label','')+' '+j.get('typeOfEmployment',{}).get('label',''),city=loc.get('city'),country=loc.get('country'),work_mode='hybrid' if loc.get('hybrid') else 'remote' if loc.get('remote') else None))
            offset+=len(jobs)
            if offset>=total: break
            if offset>25000: raise ValueError('SmartRecruiters pagination safety limit')
    else: raise ValueError('Unsupported adapter: '+kind)
    ids=[j['external_id'] for j in out]
    if len(ids)!=len(set(ids)): raise ValueError('Repeated IDs: board may have changed during pagination')
    return out

def enrich(record,source,client,defer_expiry=False):
    if source['adapter'] in ('sitemap-jobposting', 'workday'):
        from .sitemap_jobposting import job_record
        return job_record(record, source, client)
    if source['adapter']=='sf-rmk':
        from .sf_rmk import job_record
        return job_record(record,source,client)
    if source['adapter'] in ('employer-sitemap','employer-index'):
        from .employer_pages import page_record
        return page_record(record,source,client,defer_expiry=defer_expiry)
    if source['adapter']!='smartrecruiters': return record
    j=client.json(f'https://api.smartrecruiters.com/v1/companies/{quote(source["board"],safe="")}/postings/{record["external_id"]}')
    if j.get('active') is False or j.get('visibility','PUBLIC')!='PUBLIC': raise ValueError('Inactive or private posting')
    record=dict(record)
    record['text']=' '.join(plain(s.get('text','')) for key,s in j.get('jobAd',{}).get('sections',{}).items() if key!='companyDescription')
    record['url']=j.get('postingUrl') or record['url']
    record['apply_url']=j.get('applyUrl') or record['url']
    return record
