"""Audited employer sitemaps and structured public job pages (no browser execution).

All in-scope job URLs are inventoried first. Descriptive slugs are a discovery hint,
never the final role/geography decision. Opaque URLs remain an explicit coverage gap.
"""
from datetime import datetime, timezone
from html.parser import HTMLParser
from io import BytesIO
import gzip
import json
import re
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET
from .classify import canonical_url, plain, country_codes
from .eligibility import education_fields

UNDISCLOSED_AGENCY_CLIENT = re.compile(
    r"\b(?:azienda cliente|cliente)(?:\s*[:–-]\s*|\s+)(?:non indicat[oa]|non dichiarat[oa]|riservat[oa])\b",
    re.IGNORECASE,
)

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.language=None;self.scripts=[];self.fragments=[];self.links=[];self.teamtailor_application_frames=[];self._json=False;self._body=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='html':self.language=a.get('lang')
        if tag=='script' and a.get('type','').lower()=='application/ld+json':self._json=True;self._body=[]
        if tag=='article' and a.get('data-cmp-contentfragment-model','').endswith('danone-job-model'):
            self.fragments.append({k:v for k,v in a.items() if k in ('title','country','city','locale','posted','jobid','key','description','descriptionheader','positiontype','workfromhome')})
        if tag=='a' and a.get('href'):self.links.append(a['href'])
        if tag=='turbo-frame' and a.get('id')=='application_form' and a.get('src'):
            self.teamtailor_application_frames.append(a['src'])
    def handle_data(self,data):
        if self._json:self._body.append(data)
    def handle_endtag(self,tag):
        if tag=='script' and self._json:
            raw=''.join(self._body).strip()
            raw=re.sub(r'^\s*//\s*<!\[CDATA\[\s*','',raw)
            raw=re.sub(r'\s*//\s*\]\]>\s*$','',raw)
            try:self.scripts.append(json.loads(raw))
            except (ValueError,TypeError):pass
            self._json=False

def approved(url,source):
    value=canonical_url(url)
    if urlsplit(value).hostname not in source['allowed_hosts']:raise ValueError('Unapproved employer-page host')
    return value

def slug_title(url):
    """Readable title words of a job URL slug (Radancy, Phenom): ids and separators removed."""
    path=unquote(urlsplit(url).path)
    return re.sub(r'\s+',' ',re.sub(r'\b(?:R|JR|REQ)?\d{4,}\b|[-_/]+',' ',path)).strip()

def slug_prefilter(url):
    """Large multi-country sitemaps: read only job pages whose URL title already names an
    HR internship. The page's JobPosting is still classified in full afterwards."""
    from .classify import classify_role
    return bool(classify_role(slug_title(url)))

AGENCY_INTERNSHIP_SLUG = re.compile(r'\b(?:stage|stagist\w*|tirocin\w*|intern|internship)\b')
AGENCY_HR_SLUG = re.compile(
    r'\b(?:hr|risorse umane|recruit\w*|selezion\w*|personale|payroll|paghe|talent\w*|formazione|people|staff interno)\b'
)

def italian_agency_slug_candidate(url):
    parts = urlsplit(url).path.rstrip('/').split('/')
    slug = parts[-1]
    if len(parts)>2 and re.fullmatch(r'(?:[a-z]?\d{4,}|\d+-\d+|[0-9a-f-]{36})',slug,re.I):
        slug = parts[-2]
    title = slug_title('/'+slug).casefold()
    return bool(AGENCY_INTERNSHIP_SLUG.search(title) and AGENCY_HR_SLUG.search(title))

SPANISH_AGENCY_STAGE = re.compile(r'\b(?:practic\w*|becari\w*|beca|intern|internship)\b')
SPANISH_AGENCY_HR = re.compile(
    r'\b(?:rrhh|rr hh|recursos humanos|recruit\w*|seleccio\w*|talent\w*|nomina\w*|people|personal|formacion)\b'
)

def spanish_agency_slug_candidate(url):
    from .classify import fold
    parts=unquote(urlsplit(url).path).rstrip('/').split('/')
    slug=parts[-1]
    if len(parts)>2 and re.fullmatch(r'(?:\d{4,}|\d+-\d+|[0-9a-f]{32}|[0-9a-f-]{36})',slug,re.I):
        slug=parts[-2]
    title=fold(slug_title('/'+slug))
    return bool(SPANISH_AGENCY_STAGE.search(title) and SPANISH_AGENCY_HR.search(title))


DUTCH_AGENCY_STAGE = re.compile(r'\b(?:stage|stagiai?r\w*|meewerkstage|afstudeerstage|intern|internship)\b')
DUTCH_AGENCY_HR = re.compile(r'\b(?:hr|human resources|recruit\w*|personeel\w*|intercedent\w*|talent acquisition)\b')


def dutch_agency_slug_candidate(url):
    slug = urlsplit(url).path.rstrip('/').rsplit('/', 1)[-1]
    title = slug_title('/' + slug).casefold()
    return bool(DUTCH_AGENCY_STAGE.search(title) and DUTCH_AGENCY_HR.search(title))


BELGIAN_AGENCY_STAGE = re.compile(r'\b(?:stage|stagiai?r\w*|intern(?:ship)?)\b')
BELGIAN_AGENCY_HR = re.compile(r'\b(?:hr|rh|human resources|ressources humaines|recruit\w*|recrut\w*|personeel\w*|talent acquisition)\b')


def belgian_agency_slug_candidate(url):
    title = slug_title('/' + urlsplit(url).path.rstrip('/').rsplit('/', 1)[-1]).casefold()
    return bool(BELGIAN_AGENCY_STAGE.search(title) and BELGIAN_AGENCY_HR.search(title))


GERMAN_STAGE = re.compile(r'\b(?:pflichtpraktikum|praktikum|praktikant\w*|intern|internship)\b')
GERMAN_HR = re.compile(
    r'\b(?:hr|human resources|personal\w*|recruit\w*|talent acquisition|people|payroll|entgeltabrechnung)\b'
)
GERMAN_NON_STAGE = re.compile(r'\b(?:werkstudent\w*|trainee\w*|ausbildung)\b')


def german_hr_stage_slug_candidate(url):
    slug = urlsplit(url).path.rstrip('/').rsplit('/', 1)[-1]
    title = slug_title('/' + slug).casefold()
    return bool(GERMAN_STAGE.search(title) and GERMAN_HR.search(title)
                and not GERMAN_NON_STAGE.search(title))


POLISH_STAGE = re.compile(r'\b(?:staz(?:yst\w*|u)?|praktyk\w*|intern|internship)\b')
POLISH_HR = re.compile(
    r'\b(?:hr|human resources|zasob\w* ludzk\w*|rekrut\w*|recruit\w*|kadry|kadr\w*|'
    r'plac\w*|talent acquisition|people|payroll)\b'
)


def polish_agency_slug_candidate(url):
    from .classify import fold
    slug = urlsplit(url).path.rstrip('/').rsplit('/', 1)[-1]
    title = fold(slug_title('/' + slug)).replace('ł', 'l')
    return bool(POLISH_STAGE.search(title) and POLISH_HR.search(title))


def decompress_sitemap(body):
    if not body.startswith(b'\x1f\x8b'):
        return body
    with gzip.GzipFile(fileobj=BytesIO(body)) as zipped:
        result = zipped.read(20_000_001)
    if len(result) > 20_000_000:
        raise ValueError('Sitemap decompression limit')
    return result


def sitemap_records(source,client):
    observed = 0
    uuid_suffixes = 0
    pending=list(source['sitemaps']);seen=set();job_urls=set();pattern=re.compile(source['job_url_pattern'])
    prefilter=source.get('url_slug_prefilter')==True;listed=0
    # Locale sitemaps of one career site may list the same posting under several
    # URLs; with a reviewed job_id_pattern the first URL in sitemap order wins.
    id_pattern=re.compile(source['job_id_pattern']) if source.get('job_id_pattern') else None;first_url={}
    country=source.get('agency_slug_country')
    matches_slug = {'ES': spanish_agency_slug_candidate, 'NL': dutch_agency_slug_candidate,
                    'DE': german_hr_stage_slug_candidate, 'PL': polish_agency_slug_candidate,
                    'BE': belgian_agency_slug_candidate}.get(country)
    if source.get('jks_intern_slug_triage'):
        def matches_slug(url):
            title = slug_title(url).casefold()
            return bool(re.fullmatch(r'jobs praktikant til jks [a-zæøå]+', title)) or slug_prefilter(url)
    elif matches_slug is None:
        matches_slug = italian_agency_slug_candidate if source.get('italian_agency_slug_triage') else slug_prefilter
    agency_triage=(source.get('italian_agency_slug_triage') or source.get('agency_slug_country'))
    lastmods={}
    while pending:
        url=approved(pending.pop(0),source)
        if url in seen:continue
        if len(seen)>=source.get('max_sitemaps',20):raise ValueError('Sitemap safety limit; snapshot incomplete')
        seen.add(url);body,_,final=client.request(url);approved(final,source)
        body=decompress_sitemap(body)
        if b'<!DOCTYPE' in body.upper():raise ValueError('DOCTYPE not permitted in sitemap')
        root=ET.fromstring(body)
        tag=root.tag.rsplit('}',1)[-1]
        if tag not in ('urlset','sitemapindex'):raise ValueError('Not a sitemap')
        for node in root:
            fields={child.tag.rsplit('}',1)[-1]:child.text for child in node}
            if not fields.get('loc'):continue
            target=fields['loc'].strip()
            if tag=='sitemapindex':pending.append(approved(target,source))
            else:
                observed += 1
                if not pattern.search(target):
                    if re.search(r'[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}/?$', target, re.I):
                        uuid_suffixes += 1
                    continue
                listed+=1
                if prefilter and not agency_triage and not matches_slug(target):continue
                url=approved(target,source)
                if id_pattern:
                    match=id_pattern.search(urlsplit(url).path)
                    if not match:raise ValueError('Job URL without the reviewed posting identifier')
                    url=first_url.setdefault(match.group(1).casefold(),url)
                if not prefilter or matches_slug(target):job_urls.add(url)
                if agency_triage:lastmods[url]=fields.get('lastmod')
        if len(job_urls)>source.get('max_job_urls',20000):raise ValueError('Job URL safety limit; snapshot incomplete')
    if not listed:
        raise ValueError(f'No matching job URLs; source layout needs review (entries={observed}, unmatched_uuid={uuid_suffixes})')
    # Missing old links on a sitemap alone must never close a posting.
    if agency_triage and not source.get('slow_collection_lane'):
        # Periodically recheck previously collected postings even if the sitemap
        # stops advertising them. A missing URL alone is not closure evidence.
        job_urls.update(approved(url,source) for url in source.get('known_job_urls',[]) if pattern.search(url))
    records=[dict(source_id=source['id'],external_id=u,employer=source['employer'],title=re.sub(r'[-_]+',' ',unquote(urlsplit(u).path)),location='',text='',url=u,apply_url=u,language=None,published_at=None,employment='',city=None,country=None,work_mode=None,needs_page=True) for u in sorted(job_urls)]
    if agency_triage:
        from .vacancy_withdrawal import REVIEWED_ROUTES, withdrawal_identity
        source_id = source['id']
        sitemap_ids = ({withdrawal_identity(source_id, url) for url in lastmods}
                       if source_id in REVIEWED_ROUTES else set())
        for record in records:
            record['sitemap_lastmod']=lastmods.get(record['url'])
            record['agency_sitemap_current']=record['url'] in lastmods
            identity = withdrawal_identity(source_id, record['url'])
            if identity is not None:
                record['agency_sitemap_identity_present'] = identity in sitemap_ids
    from .universal import Inventory
    return Inventory(records, dict(sitemap_entries=observed, sitemap_matches=listed,
                                   unmatched_uuid=uuid_suffixes))

def walk_json(value):
    if isinstance(value,list):
        for item in value:yield from walk_json(item)
    elif isinstance(value,dict):
        types=value.get('@type',[]);types=[types] if isinstance(types,str) else types
        if 'JobPosting' in types:yield value
        for k in ('@graph','mainEntity','itemListElement','item'):
            if k in value:yield from walk_json(value[k])


def jobposting_dates(posting,source):
    """Use the reviewed publisher date format and discard contradictory dates."""
    def normalize_offset(value):
        # Reviewed Randstad details use basic ISO offsets such as +0000.
        # Python 3.9 needs the colon in an otherwise identical timestamp.
        if isinstance(value, str) and re.fullmatch(
                r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?[+-]\d{4}', value):
            return value[:-2] + ':' + value[-2:]
        return value

    posted=normalize_offset(posting.get('datePosted'))
    deadline=normalize_offset(posting.get('validThrough'))
    input_format=source.get('jobposting_date_format')
    if input_format and posted:
        try:posted=datetime.strptime(posted.strip(),input_format).date().isoformat()
        except (TypeError,ValueError,AttributeError):posted=None
    if (source.get('italian_agency_slug_triage') or source.get('agency_slug_country')) and posted and deadline:
        try:
            start=datetime.fromisoformat(posted.strip().replace('Z','+00:00')).date()
            end=datetime.fromisoformat(deadline.strip().replace('Z','+00:00')).date()
            if end<start:deadline=None
        except (TypeError,ValueError,AttributeError):
            pass
    return posted, deadline

def page_record(record,source,client,clock=None,defer_expiry=False):
    body,_,final=client.request(approved(record['url'],source));approved(final,source)
    parser=PageParser();parser.feed(body.decode('utf-8','replace'))
    data=next((j for script in parser.scripts for j in walk_json(script)),None)
    result=dict(record);stamp=clock or datetime.now(timezone.utc)
    if source.get('page_format')=='aware':
        from .reviewed_html import aware_record
        result=aware_record(body,record,source)
    elif source.get('page_format')=='danone':
        slug=urlsplit(record['url']).path.rsplit('/',1)[-1].removesuffix('.html')
        fragment=next((f for f in parser.fragments if f.get('key')==slug),None)
        if not fragment:raise ValueError('Matching Danone job fragment not found; page may be closed')
        title=plain(fragment['title'])
        result.update(title=title,location=plain(fragment.get('city',''))+', '+plain(fragment.get('country','')),city=fragment.get('city'),country=fragment.get('country'),text=plain(fragment.get('descriptionheader','')+' '+fragment.get('description','')),language=fragment.get('locale'),published_at=datetime.fromtimestamp(int(fragment['posted'])/1000,timezone.utc).isoformat() if fragment.get('posted','').isdigit() else None,employment=fragment.get('positiontype',''),work_mode={'Hybrid':'hybrid','On-site':'on-site','Remote':'remote'}.get(fragment.get('workfromhome')))
    elif source.get('page_format')=='reviewed-visible':
        from .universal import Document
        doc=Document(body,final)
        from .reviewed_html import reviewed_titles
        titles=doc.h1 or reviewed_titles(body,source)
        if len(titles)!=1 or len(doc.text)<200:
            raise ValueError('Reviewed visible vacancy title/description missing')
        places=[place for place in source.get('reviewed_workplaces',[])
                if re.search(place['pattern'],doc.text)]
        if len(places)!=1:raise ValueError('Visible vacancy workplace requires review')
        place=places[0]
        result.update(title=titles[0],text=doc.text,city=place['city'],
            country=place['country'],countries=[place['country']],
            location=place['city']+', '+place['country'],language=source.get('reviewed_advertisement_language'))
    elif source.get('page_format')=='odoo-visible':
        from .universal import Document
        from .applications import odoo_application
        doc=Document(body,final)
        if len(doc.h1)!=1 or len(doc.text)<200:raise ValueError('Reviewed Odoo vacancy title/description missing')
        form=odoo_application(doc,source,client,doc.h1[0])
        match=re.search(r'\bLocatie\s+(.+?)\s+Afdeling\b',form.text)
        place=source.get('reviewed_workplace_labels',{}).get(match.group(1) if match else '')
        if not place:raise ValueError('Unreviewed Odoo job workplace label')
        # The form's workplace label resolves to its reviewed campus address,
        # which must still be published on the original vacancy page.
        if place['address_evidence'] not in plain(' '.join(doc.body)):
            raise ValueError('Reviewed campus address no longer published')
        result.update(title=doc.h1[0],text=doc.text,city=place['city'],country=place['country'],countries=[place['country']],location=place['city']+', '+place['country'],language='nl')
    elif data:
        identifier=data.get('identifier')
        if isinstance(identifier,dict):identifier=identifier.get('value')
        if isinstance(identifier,(str,int)):result['posting_identifier']=str(identifier)
        published_at,expires=jobposting_dates(data,source)
        result['valid_through']=expires
        if expires:
            from .verification import expired
            from .applications import ApplicationClosed
            if not defer_expiry and expired(expires,stamp.isoformat()):raise ApplicationClosed('Posting has expired')
        loc=data.get('jobLocation',[]);loc=loc if isinstance(loc,list) else [loc]
        addresses=[l.get('address',{}) for l in loc if isinstance(l,dict)]
        countries=[];cities=[]
        for a in addresses:
            if not isinstance(a,dict):continue
            c=a.get('addressCountry');c=c.get('name') if isinstance(c,dict) else c
            if c:countries.append(c)
            locality=a.get('addressLocality') or source.get('reviewed_locality_fields',{}).get(a.get('streetAddress'))
            if locality:cities.append(locality)
        employer=data.get('hiringOrganization',{}).get('name')
        if source.get('staffing_agency') and UNDISCLOSED_AGENCY_CLIENT.search(plain(data.get('description'))):
            result['agency_client']='non indicato'
        if employer and not any(token in employer.lower() for token in source.get('employer_tokens',[source['employer'].lower()])):raise ValueError('Unexpected hiring organisation')
        if countries:result['countries']=sorted({code for country in countries for code in country_codes('',country)})
        else:
            # Reviewed site sections that publish one country but leave addressCountry empty.
            reviewed=[code for pattern,code in source.get('url_country_patterns',{}).items() if re.search(pattern,record['url'])]
            if len(set(reviewed))==1:result['countries']=reviewed[:1];countries=reviewed[:1]
        employment=data.get('employmentType')
        if isinstance(employment,list):
            # JobPosting employmentType can be a list with null members; do not turn
            # missing entries into the literal word "None" or discard the vacancy.
            employment=' '.join(value.strip() for value in employment
                                if isinstance(value,str) and value.strip())
        elif not isinstance(employment,str):employment=''
        result.update(title=plain(data.get('title')),text=plain(data.get('description')),location='; '.join(cities+countries),city='; '.join(cities) or None,country=countries[0] if len(set(countries))==1 else None,published_at=published_at,employment=employment,work_mode='remote' if data.get('jobLocationType')=='TELECOMMUTE' else None)
        if levels:=education_fields(data):result['education_levels']=levels
    else:raise ValueError('No supported JobPosting structured data; no page-text guessing')
    if data and data.get('inLanguage'):
        result['language']=data['inLanguage']
    result['page_language']=parser.language
    if source.get('id') == 'paesi-piccoli-jks-dk':
        from .classify import reviewed_jks_language_text
        from .public_sources import scrub
        language_text = reviewed_jks_language_text(body.decode('utf-8', 'replace'))
        # Contact paragraphs cannot become public language excerpts.
        language_text = '. '.join(part for part in re.split(r'(?<=[.!?])\s+', language_text)
                                  if not re.search(r'(?i)\b(?:kontakt|spørgsmål|sporgsmal)\b|@', part))
        if language_text: result['language_text'] = scrub(language_text)
    if not result['title'] or not result['text']:raise ValueError('Missing structured title/description')
    # Job page is the official application entry point. Never invent an apply URL.
    result['url']=approved(final,source);result['apply_url']=result['url'];result['needs_page']=False
    return result

class JobLinksParser(HTMLParser):
    def __init__(self,scope_id=None):
        super().__init__(convert_charrefs=True);self.links=[];self.anchors=[]
        self.scope_id=scope_id;self.stack=[];self.scope_count=0
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        selected=bool(self.scope_id and attrs.get('id')==self.scope_id)
        if selected:self.scope_count+=1
        if tag not in ('area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'):
            self.stack.append((tag,selected))
        if tag=='a' and (not self.scope_id or any(selected for _,selected in self.stack)):
            self.anchors.append([attrs.get('href',''),''])
    def handle_data(self,data):
        for anchor in self.anchors:anchor[1]+=' '+data
    def handle_endtag(self,tag):
        if tag=='a' and self.anchors:self.links.append(self.anchors.pop())
        for index in range(len(self.stack)-1,-1,-1):
            if self.stack[index][0]==tag:
                del self.stack[index:];break

def index_records(source,client):
    """Inventory actual links in reviewed official lists; never infer job paths."""
    if source.get('cegid_inventory_search'):
        from .cegid import index_records as cegid_records
        return cegid_records(source,client)
    if source.get('unigarant_inventory_search'):
        from .unigarant import index_records as unigarant_records
        return unigarant_records(source,client)
    from urllib.parse import urljoin
    records={};pattern=re.compile(source['job_url_pattern'])
    pending=list(source['index_urls']);seen=set();declared_total=None;empty_pages=set()
    for url in pending:
        url=approved(url,source)
        if url in seen:continue
        if len(seen)>=source.get('max_index_pages',20):raise ValueError('Index pagination safety limit; incomplete inventory')
        seen.add(url)
        if source.get('index_rendered'):
            from .rendering import render_pages
            options={}
            if source.get('index_error_pattern'):options['index_error_pattern']=source['index_error_pattern']
            snapshots,render_complete=render_pages(url,client,
                lambda target: urlsplit(target).hostname in source['allowed_hosts'],
                limit=source.get('max_render_pages',5),**options)
            if not snapshots or not render_complete:
                raise ValueError('Rendered index inventory incomplete')
            # Retain links from every observed load-more snapshot.
            final=snapshots[-1][0];body=b'\n'.join(b for _,b in snapshots)
        else:
            body,_,final=client.request(approved(url,source))
        approved(final,source)
        if not source.get('index_rendered') and source.get('index_error_pattern') and re.search(source['index_error_pattern'],plain(body.decode('utf-8','replace')),re.I):
            raise ValueError('Official vacancy inventory reports a loading error; not an empty list')
        empty=source.get('reviewed_empty_index')
        if empty:
            from .universal import Document
            doc=Document(body,final)
            if empty['heading'] in doc.h1 and re.search(empty['pattern'],doc.text):empty_pages.add(url)
        parser=JobLinksParser(source.get('index_link_scope_id'));parser.feed(body.decode('utf-8','replace'))
        if source.get('index_link_scope_id') and parser.scope_count!=1:
            raise ValueError('Reviewed job index container missing or duplicated')
        if source.get('index_titles_complete') and not source.get('index_job_count_pattern'):
            raise ValueError('Complete index titles require a reviewed published inventory count')
        if source.get('index_job_count_pattern'):
            match=re.search(source['index_job_count_pattern'],plain(body.decode('utf-8','replace')))
            if not match:raise ValueError('Reviewed published job count missing')
            count=int(match.group(1))
            if declared_total is not None and declared_total!=count:raise ValueError('Published count changed during pagination')
            declared_total=count
        structured_titles={}
        if source.get('include_index_jobposting'):
            structured=PageParser();structured.feed(body.decode('utf-8','replace'))
            for script in structured.scripts:
                for posting in walk_json(script):
                    title=plain(posting.get('title'))
                    structured_titles[approved(final,source)]=title
                    parser.links.append([final,title])
        if source.get('include_index_visible') and pattern.search(final):
            # A reviewed seed may be a visible vacancy as well as a link list.
            # It is still enriched and verified normally; this grants no opening.
            from .universal import Document
            from .classify import classify_role
            doc=Document(body,final)
            if source.get('page_format')!='reviewed-visible':raise ValueError('Visible index seed requires a reviewed page format')
            if len(doc.h1)==1 and classify_role(doc.h1[0]):parser.links.append([final,doc.h1[0]])
        for href,label in parser.links:
            target=urljoin(final,href.strip())
            if source.get('index_page_pattern') and re.search(source['index_page_pattern'],target):
                target=approved(target,source)
                if target not in seen and target not in pending:pending.append(target)
            if not pattern.search(target):continue
            target=approved(target,source)
            key=re.search(source['job_id_pattern'],target).group(1) if source.get('job_id_pattern') else target
            title=structured_titles.get(target,plain(label))
            if source.get('index_titles_complete') and (not title or title.endswith(('...','…'))):
                raise ValueError('Reviewed full index title missing or truncated')
            if key in records and len(records[key]['title'])>=len(title):continue
            records[key]=dict(source_id=source['id'],external_id=key,employer=source['employer'],title=title,location='',text='',url=target,apply_url=target,language=None,published_at=None,employment='',city=None,country=None,work_mode=None,needs_page=not source.get('index_titles_complete',False))
        if len(records)>source.get('max_job_urls',5000):raise ValueError('Job index safety limit')
    if empty_pages:
        if records or empty_pages!=seen or declared_total not in (None,0):
            raise ValueError('Empty inventory evidence conflicts with job links, pages or count')
        declared_total=0
    elif not records:raise ValueError('No matching links; list layout needs review')
    if declared_total is not None and declared_total!=len(records):raise ValueError('Job links differ from the published inventory count')
    if source.get('report_index_scope'):
        from .universal import Inventory
        complete=source.get('inventory_scope_complete',False)
        return Inventory(records.values(),dict(status='ok' if complete else 'partial',complete=complete,
            closure_complete=False,pages_read=len(seen),job_urls_discovered=len(records),
            page_discovery_mode='reviewed-full-index-titles-then-matching-pages' if source.get('index_titles_complete') else 'read-all-inventoried-job-pages',
            declared_job_count=declared_total,discovery_scope=source.get('discovery_scope')))
    return list(records.values())
