"""Conservative, read-only evidence of a vacancy and its application entry."""
import re
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError
from urllib.parse import parse_qs, urljoin, urlsplit
from .classify import canonical_url, fold, plain, classify_role
from .applications import checked_document, verify_application, ApplicationClosed, ApplicantForms

POLICY_VERSION = 2


def verified_job(job, stamp):
    try:
        clock=datetime.fromisoformat(stamp.replace('Z','+00:00'))
        verified=datetime.fromisoformat(job['last_verified_at'].replace('Z','+00:00'))
        proof=job.get('verification',{})
        return job.get('status')=='open' and job.get('link_status')=='verified' and proof.get('state')=='verified' and proof.get('policy_version')==POLICY_VERSION and 0<=(clock-verified).total_seconds()<=48*3600
    except (ValueError,TypeError,AttributeError,KeyError):return False


def blocked_error(exc):
    return (isinstance(exc, HTTPError) and exc.code in (401, 403, 429, 451)) or bool(
        re.search(r'robots|access (?:challenge|restricted|denied)|captcha|security verification', str(exc), re.I))


def expired(value, stamp):
    if not value: return False
    value = re.sub(r'^(\d{4})/(\d{2})/(\d{2})', r'\1-\2-\3', str(value).strip())  # some sites publish 2026/12/01
    date = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if date.tzinfo is None: date = date.replace(tzinfo=timezone.utc)
    clock = datetime.fromisoformat(stamp.replace('Z', '+00:00'))
    # Date-only deadlines are inclusive through that UTC day.
    if len(str(value)) == 10: return date.date() < clock.date()
    return date < clock


def same_title(doc, title):
    expected = fold(plain(title))
    titles = doc.h1 + [plain(p.get('title')) for p in doc.jobposts()]
    return expected in [fold(t) for t in titles]


def same_requisition(vacancy, application):
    """An observed application child retains the complete vacancy path.

    General /apply pages and unrelated IDs cannot pass this check.
    """
    a,b=urlsplit(vacancy),urlsplit(application)
    path=a.path.rstrip('/')
    return a.hostname==b.hostname and len(path.split('/'))>=3 and bool(
        re.fullmatch(re.escape(path)+r'/(?:apply|application|solliciteer)',b.path.rstrip('/')))


def shares_identifier(record, application):
    candidates=[record.get('posting_identifier'),record.get('external_id')]
    final_segment=urlsplit(record['url']).path.rstrip('/').split('/')[-1]
    if re.fullmatch(r'\d+|[0-9a-fA-F-]{32,36}',final_segment):candidates.append(final_segment)
    parts=[p for p in re.split(r'[/=?&]',urlsplit(application).path+'?'+urlsplit(application).query) if p]
    # Workday embeds its requisition ID after an underscore in the observed
    # application path. Match an already known ID exactly, never a substring
    # or an ID invented from the CTA; normal host/title/form gates still apply.
    target=urlsplit(application)
    # Employer-hosted SmartRecruiters detail pages publish the posting ID in
    # ?id=, while the observed ATS link prefixes its slug with the same ID.
    # Read identity from the vacancy, never from the CTA alone. Duplicate or
    # conflicting IDs fail closed; title/host/redirect/form gates still apply.
    if target.hostname=='jobs.smartrecruiters.com':
        match=re.fullmatch(r'/[^/]+/(\d{15})(?:-[^/]+)?/?',target.path)
        vacancy=urlsplit(record['url'])
        query=parse_qs(vacancy.query,keep_blank_values=True)
        if re.fullmatch(r'/(?:[a-z]{2}-[A-Z]{2}/)?job-posting-detail/?',vacancy.path) and 'id' in query:
            values=query['id']
            if len(values)!=1 or not re.fullmatch(r'\d{15}',values[0]):return False
            known=[str(value) for value in candidates if value is not None and re.fullmatch(r'\d{15}',str(value))]
            if record.get('posting_identifier') and str(record['posting_identifier'])!=values[0]:return False
            if any(value!=values[0] for value in known):return False
            candidates.append(values[0])
        return bool(match and any(isinstance(value,(str,int)) and str(value)==match.group(1) for value in candidates))
    if (target.hostname or '').endswith('.myworkdayjobs.com'):
        match=re.fullmatch(r'/[^/]+/job/[^/]+/[^/]+_(JR\d+)/apply/?',target.path)
        if match and any(isinstance(value,(str,int)) and str(value)==match.group(1) for value in candidates):
            return True
    return any(isinstance(value,(str,int)) and str(value) in parts for value in candidates)


def structured_identifiers(doc, title):
    identifiers=set()
    for post in doc.jobposts():
        if fold(plain(post.get('title')))!=fold(title):continue
        value=post.get('identifier')
        if isinstance(value,dict):value=value.get('value')
        if isinstance(value,(str,int)) and str(value).strip():identifiers.add(str(value).strip())
    return identifiers


def applicant_form(body,strict=False):
    for form in ApplicantForms(body,strict=strict).forms:
        # Modern ATS forms bind controls by id/autocomplete instead of name.
        # Boolean HTML attributes have value None and carry no field semantics.
        names=' '.join(str(i.get(key) or '') for i in form['fields'] if not (strict and i.get('type')=='hidden')
                       for key in ('name','id','type','autocomplete','aria-label')).lower()
        attributes=' '.join(value for value in form['attrs'].values() if isinstance(value,str)).lower()
        if strict and re.search(r'newsletter|job.?alert|cookie|consent|search|talent.?community|subscribe',attributes):continue
        application=bool(re.search(r'apply|applica|recruit|candidate',attributes) or re.search(r'resume|\bcv\b',names))
        if application and form['submit'] and 'email' in names and re.search(r'name|resume|\bcv\b',names):return True
    return False



def disabled_submit_applicant_form(body):
    """Recognise an applicant form with an initially disabled submit, not its cause.

    This is NOT evidence of a live, enabled form or of eventual candidability.
    It prevents pointless browser fallback on a fully visible static form.
    Hidden, newsletter, alert and generic contact forms remain excluded.
    """
    for form in ApplicantForms(body,strict=True).forms:
        if form['submit'] or not form.get('disabled_submits'):
            continue
        attributes=' '.join(v for v in form['attrs'].values() if isinstance(v,str)).lower()
        if re.search(r'newsletter|job.?alert|cookie|consent|search|talent.?community|subscribe',attributes):
            continue
        fields=form['fields']
        names=' '.join(str(i.get(k) or '') for i in fields
                       if i.get('type')!='hidden'
                       for k in ('name','id','type','autocomplete','aria-label')).lower()
        is_applicant=bool(re.search(r'apply|applica|recruit|candidate',attributes)
                          or re.search(r'resume|\bcv\b',names))
        # A mere contact form with name and email is not a CV application.
        if is_applicant and 'email' in names and 'name' in names and re.search(r'resume|\bcv\b',names):
            return True
    return False


PERSONIO_STATIC_FORM = 'personio-feed-same-id-static-form'


def personio_static_application(record, source, client, vacancy, stamp):
    """Verify Personio using current XML and an observed same-ID HTML form."""
    host = urlsplit(vacancy.url).hostname or ''
    posting_id = str(record.get('posting_identifier') or '')
    vacancy_path = '/job/' + posting_id
    if (source['adapter'] != 'personio-xml' or not host.endswith('.jobs.personio.de')
            or not posting_id.isascii() or not posting_id.isdigit()
            or urlsplit(vacancy.url).path.rstrip('/') != vacancy_path
            or record.get('source_id') != source['id']
            or record.get('external_id') != posting_id
            or record.get('inventory_evidence') != 'current-employer-feed'
            or record.get('personio_feed_url') != f'https://{host}/xml'
            or source.get('feed_url') != record['personio_feed_url']):
        raise ValueError('Current same-tenant Personio XML posting required')
    def same_posting_identity(page):
        for href in page.canonical_links:
            canonical = urlsplit(urljoin(page.url, href))
            if (canonical.scheme != 'https' or canonical.netloc != host
                    or canonical.path.rstrip('/') not in (vacancy_path, vacancy_path + '/apply')):
                return False
        identifiers = structured_identifiers(page, record['title'])
        return all(value == posting_id or re.fullmatch(posting_id + r'-[0-9]+', value)
                   for value in identifiers)

    if not same_posting_identity(vacancy):
        raise ValueError('Personio vacancy identifier differs')

    def same_entry(url):
        parsed = urlsplit(url)
        return parsed.netloc == host and parsed.path == vacancy_path + '/apply'

    entries = dict.fromkeys(canonical_url(urljoin(vacancy.url, href))
                           for href, _, _ in vacancy.links
                           if urlsplit(urljoin(vacancy.url, href)).scheme == 'https'
                           and same_entry(urljoin(vacancy.url, href)))
    if not entries:
        raise ValueError('Observed Personio application link does not retain the posting ID')
    target = next(iter(entries))
    body, page = checked_document(target, source, client)
    if canonical_url(page.url) != target or not same_title(page, record['title']):
        raise ValueError('Personio application redirected or identifies another vacancy')
    for post in page.jobposts():
        if expired(post.get('validThrough'), stamp):
            raise ApplicationClosed('Application deadline has passed')
    if not same_posting_identity(page):
        raise ValueError('Personio application posting identifier differs')
    for form in ApplicantForms(body, strict=True).forms:
        fields = {(f.get('name'), f.get('type', 'text')) for f in form['fields']
                  if f.get('type') != 'hidden'}
        required = {('first_name', 'text'), ('last_name', 'text'),
                    ('email', 'email'), ('documents.cv', 'file')}
        if required <= fields and (form['submit'] or form['disabled_submits']):
            return dict(url=target, method=PERSONIO_STATIC_FORM)
    raise ValueError('Visible Personio candidate fields and submit control required')



def teamtailor_published_listing(body,url,published,stamp):
    """An advertised Teamtailor job can publish a same-job form frame without a deadline."""
    if not published or not re.fullmatch(r'/jobs/\d+-[^/]+',urlsplit(url).path.rstrip('/')):
        return False
    try:
        posted=datetime.fromisoformat(published.replace('Z','+00:00'))
        if posted.tzinfo is None or posted>datetime.fromisoformat(stamp.replace('Z','+00:00')):
            return False
    except (TypeError,ValueError,AttributeError):
        return False
    from .employer_pages import PageParser
    parser=PageParser()
    parser.feed(body.decode('utf-8','replace'))
    expected=canonical_url(url)+'/'+'applications/new'
    return expected in parser.teamtailor_application_frames

def _employer_sitemap_listing(record, source, doc, matching_posts, identifiers, dates, stamp):
    """Require fresh structured evidence at the collected sitemap vacancy URL."""
    if (source.get('adapter') != 'employer-sitemap' or record.get('agency_sitemap_current') is False
            or urlsplit(doc.url).hostname not in source['allowed_hosts']
            or len(doc.jobposts()) != 1 or len(matching_posts) != 1
            or not record.get('posting_identifier')
            or identifiers != {str(record['posting_identifier']).strip()}):
        return None
    # Sitemap inventory uses the original URL as its external ID. A redirect
    # during enrichment must not substitute a different vacancy for that URL.
    inventory_url = record.get('external_id')
    if not isinstance(inventory_url, str) or not inventory_url.startswith('https://'):
        return None
    inventory_url = canonical_url(inventory_url)
    if inventory_url != canonical_url(doc.url):
        return None
    # A page can return 200 at the inventory URL and still declare another job.
    identity_urls = doc.canonical_links.copy()
    if 'url' in matching_posts[0]:
        identity_urls.append(matching_posts[0]['url'])
    for identity_url in identity_urls:
        if not isinstance(identity_url, str) or not identity_url.strip():
            return None
        try:
            if canonical_url(urljoin(doc.url, identity_url.strip())) != inventory_url:
                return None
        except ValueError:
            return None
    posted, deadline = dates[0]
    if matching_posts[0].get('validThrough') and not deadline:
        # A discarded, contradictory deadline is not a missing deadline.
        return None
    clock = datetime.fromisoformat(stamp)
    publication = None
    if isinstance(posted, str):
        try:
            publication = datetime.fromisoformat(posted.strip())
        except ValueError:
            pass
    if publication is not None and publication.tzinfo is None:
        publication = publication.replace(tzinfo=timezone.utc)
    if publication is not None and publication > clock:
        return None
    if deadline or (publication is not None and clock.date() - publication.date() <= timedelta(days=180)):
        # The caller has already checked live closure signals and expiry.
        return dict(method='official-sitemap-live-jobposting', valid_through=deadline)
    return None


ENTRY_LABEL = re.compile(
    r"(?:apply(?: now)?|solliciteer(?: nu)?|solliciteren|(?:jetzt )?bewerben|"
    r"postuler(?: maintenant)?|je postule|candidati(?: ora)?|candidarsi|"
    r"candidatar-me|inscribirme|aplikuj(?: teraz)?|ansok(?: nu)?)"
)


def alternate_entry(doc, observation):
    """Use only an observed child of this exact vacancy on the same host."""
    links = getattr(doc, 'entry_links', ())
    hint = 'no-recognized-control'
    for href, label in links:
        if not ENTRY_LABEL.fullmatch(fold(label.strip())):
            continue
        hint = 'link-outside-exact-child'
        try:
            url = urlsplit(urljoin(doc.url, href))
            if (url.query or url.fragment or url.netloc != urlsplit(doc.url).netloc
                    or url.scheme != 'https' or urlsplit(doc.url).query):
                continue
            target = canonical_url(url.geturl())
        except ValueError:
            continue
        if same_requisition(doc.url, target):
            return target
    if observation is not None:
        if any(ENTRY_LABEL.fullmatch(fold(label.strip())) for label in getattr(doc, 'buttons', ())):
            hint = 'button-without-verified-link'
        observation['entry_hint'] = hint
    return None


def _verify_vacancy(record, source, client, stamp, observation=None):
    """No successful HEAD, cached page or JSON-LD alone establishes an opening."""
    if observation is not None:
        observation['proof_stage'] = 'vacancy'
    closure=None
    try:body, doc = checked_document(record['url'], source, client)
    except ApplicationClosed as exc:
        closure=exc;body=exc.body;doc=exc.document
    if canonical_url(doc.url)!=canonical_url(record['url']):raise ValueError('Vacancy redirected to a different URL; identity requires review')
    if not same_title(doc, record['title']):
        from .reviewed_html import reviewed_titles
        if doc.h1 or [fold(t) for t in reviewed_titles(body,source)] != [fold(record['title'])]:
            raise ValueError('Current page does not identify the same vacancy')
    matching_posts=[post for post in doc.jobposts() if fold(plain(post.get('title')))==fold(record['title'])]
    from .employer_pages import jobposting_dates
    matching_dates=[jobposting_dates(post,source) for post in matching_posts]
    fresh_deadline=matching_dates[0][1] if matching_dates else None
    identifiers=structured_identifiers(doc,record['title'])
    if observation is not None:
        from . import agency_deadlines
        if agency_deadlines.enabled(source):
            try:
                observation['agency_deadline_diagnostics'] = agency_deadlines.observe(
                    record, doc, matching_posts, matching_dates, identifiers, stamp)
            except Exception:
                observation['agency_deadline_diagnostics'] = {'observation': 'diagnostic-error'}
    if len(identifiers)>1 or (source.get('application_check') != PERSONIO_STATIC_FORM and record.get('posting_identifier') and identifiers and str(record['posting_identifier']) not in identifiers):raise ValueError('Vacancy identifier differs from collected position')
    # Capture the identified vacancy independently of application success. A
    # current page with no start supersedes an older feed/cache start as well.
    if observation is not None:
        from .intake import extract_intake
        observation['intake'] = extract_intake(doc.text, stamp)
    if closure:raise closure
    for published,deadline in matching_dates:
        if expired(deadline, stamp):
            raise ApplicationClosed('Published application deadline has passed')
        if (source.get('italian_agency_slug_triage') or source.get('agency_slug_country')) and published:
            try:
                posting_day = datetime.fromisoformat(published.strip().replace('Z', '+00:00')).date()
                future = posting_day > datetime.fromisoformat(stamp.replace('Z', '+00:00')).date()
            except (AttributeError,ValueError):
                future=False
            if future:raise ValueError('Structured publication date is in the future')
    if source.get('italian_agency_slug_triage') and re.search(
            r'\b(?:annuncio|offerta|posizione) (?:di lavoro )?(?:non (?:e )?piu (?:disponibile|attiv[oa])|'
            r'(?:e )?scadut[oa]|(?:e stat[oa] )?chius[oa])\b',
            fold(doc.text)):
        raise ApplicationClosed('Official Italian posting says it is closed')
    if source.get('agency_slug_country')=='ES' and re.search(
            r'\b(?:esta )?(?:oferta|vacante|posicion) (?:ya no esta disponible|'
            r'(?:ha )?caducad[oa]|cerrad[oa])\b', fold(doc.text)):
        raise ApplicationClosed('Official Spanish posting says it is closed')
    if (observation is not None and (source.get('italian_agency_slug_triage') or source.get('agency_slug_country'))
            and record.get('agency_sitemap_current') and len(matching_posts)==1):
        if fresh_deadline and not expired(fresh_deadline,stamp):
            # Vacancy identity and application proof are checked independently.
            observation['current_listing']=dict(method='official-sitemap-live-jobposting',valid_through=fresh_deadline)
        elif (not matching_posts[0].get('validThrough')
                and source.get('published_listing_platform')=='teamtailor'
                and teamtailor_published_listing(body,doc.url,matching_dates[0][0],stamp)):
            # Discovering the frame only confirms that this posting is advertised.
            # We do not treat the frame URL as verified application evidence.
            observation['current_listing']=dict(method='teamtailor-sitemap-same-job-form-frame')
    if observation is not None and 'current_listing' not in observation:
        listing = _employer_sitemap_listing(record, source, doc, matching_posts, identifiers,
                                            matching_dates, stamp)
        if listing:
            observation['current_listing'] = listing
    if source.get('slow_collection_lane'):
        raise ValueError('Slow lane checks the public listing only')
    if observation is not None:
        observation['proof_stage'] = 'application'
    if source.get('application_check') == PERSONIO_STATIC_FORM:
        reviewed = personio_static_application(record, source, client, doc, stamp)
        return dict(reviewed, valid_through=fresh_deadline, vacancy_match='personio-posting-id',
                    inventory=record['inventory_evidence'])
    reviewed = verify_application(record, source, client, vacancy_document=(body, doc))
    if reviewed:
        return dict(reviewed,valid_through=fresh_deadline, vacancy_match='title', inventory=record.get('inventory_evidence', 'not-established'))
    # An actual form on this same, identified vacancy is direct application evidence.
    if applicant_form(body):
        return dict(url=canonical_url(doc.url), method='same-vacancy-applicant-form',valid_through=fresh_deadline, vacancy_match='title',
                    inventory=record.get('inventory_evidence', 'not-established'))
    # Follow only observed calls to action on approved employer/provider hosts.
    targets = []
    for href, label, _ in doc.links:
        if not re.search(r'\bapply\b|solliciteer|solliciteren|bewerben|postuler|candidati|candidarsi|candidatar', fold(label)): continue
        target = canonical_url(urljoin(doc.url, href))
        if urlsplit(target).hostname in source['allowed_hosts'] and target != canonical_url(doc.url): targets.append(target)
    alternate = None
    if not targets:
        alternate = alternate_entry(doc, observation)
        if alternate:
            targets.append(alternate)
    if not targets:
        # Preserve the existing dynamic-ATS fallback for non-Personio hosts.
        # Personio already exposes candidate fields, so rendering a disabled
        # submit again adds cost but cannot establish an enabled application.
        if (urlsplit(doc.url).hostname or '').endswith('.jobs.personio.de') and disabled_submit_applicant_form(body):
            raise ValueError('Applicant fields visible but submit disabled in initial HTML; availability unverified')
        from .dynamic_ats import MissingDynamicForm
        raise MissingDynamicForm('No available vacancy-specific application entry established',doc.url,body)
    # Do not treat a redirect to a careers/search page or another requisition as success.
    # A structured identifier on this freshly identified vacancy can bridge a
    # human-readable URL to the ATS ID in its observed application CTA. Never
    # replace a conflicting collected ID, or infer an ID from the CTA itself.
    identity_record = record
    if not record.get('posting_identifier') and len(identifiers)==1:
        identity_record = dict(record, posting_identifier=next(iter(identifiers)))
    # Several observed calls to action can coexist (a generic "how to apply"
    # page and the requisition's own application). Follow the first one that
    # carries this vacancy's identity; the identity rule itself is unchanged.
    matching=[target for target in dict.fromkeys(targets) if same_requisition(doc.url,target) or shares_identifier(identity_record,target)]
    from .application_identity import consistent_form, jid_link, named_form
    routed_by_jid = False
    if not matching and len(doc.jobposts()) == 1:
        matching = [url for url in dict.fromkeys(targets) if jid_link(doc.url, url, identifiers)]
        routed_by_jid = bool(matching)
    if not matching:raise ValueError('Application link lacks a matching vacancy identifier')
    target=matching[0]
    app_body, application = checked_document(target, source, client)
    if canonical_url(application.url)!=target:raise ValueError('Application redirected to a different URL; identity requires review')
    for post in application.jobposts():
        if fold(plain(post.get('title')))==fold(record['title']) and expired(post.get('validThrough'),stamp):raise ApplicationClosed('Application deadline has passed')
    application_ids=structured_identifiers(application,record['title'])
    expected_ids=identifiers or ({str(record['posting_identifier'])} if record.get('posting_identifier') else set())
    if expected_ids and application_ids and expected_ids!=application_ids:raise ValueError('Application requisition differs from vacancy')
    if routed_by_jid:
        if (len(application.jobposts()) != 1 or identifiers != application_ids
                or not application.h1 or any(fold(plain(h)) != fold(plain(record['title'])) for h in application.h1)
                or not consistent_form(app_body, identifiers) or not applicant_form(app_body, strict=True)):
            raise ValueError('Application page does not identify the same vacancy')
    elif (not same_title(application, record['title']) and not same_requisition(doc.url, application.url)
          and len(doc.jobposts()) == 1 and named_form(app_body, application, record['title'], identifiers)
          and applicant_form(app_body, strict=True)):
        return dict(url=target, method='linked-same-vacancy-applicant-form', valid_through=fresh_deadline,
                    vacancy_match='form-title-and-id', inventory=record.get('inventory_evidence', 'not-established'))
    if not same_title(application, record['title']) and (application.jobposts() or any(classify_role(h) for h in application.h1)):raise ValueError('Application identifies a different vacancy')
    if not same_title(application, record['title']) and not same_requisition(doc.url,application.url): raise ValueError('Application page does not identify the same vacancy')
    if alternate and not same_title(application, record['title']):
        raise ValueError('Application page does not identify the same vacancy')
    if not applicant_form(app_body, strict=bool(alternate)):
        if (urlsplit(application.url).hostname or '').endswith('.jobs.personio.de') and disabled_submit_applicant_form(app_body):
            raise ValueError('Applicant fields visible but submit disabled in initial HTML; availability unverified')
        from .dynamic_ats import MissingDynamicForm
        raise MissingDynamicForm('Applicant form not established; application may require JavaScript or an account',application.url,app_body)
    return dict(url=canonical_url(application.url), method='linked-same-vacancy-applicant-form',valid_through=fresh_deadline, vacancy_match='title' if same_title(application,record['title']) else 'vacancy-path-application-child',
                inventory=record.get('inventory_evidence', 'not-established'))


def verify_vacancy(record, source, client, stamp, observation=None):
    from .dynamic_ats import verify_with_fallback
    feed = source.get('reviewed_personio_feed')
    if (source.get('adapter') == 'universal-employer' and feed
            and record.get('inventory_evidence') == 'current-employer-feed'
            and record.get('personio_feed_url') == feed
            and urlsplit(feed).hostname in source['allowed_hosts']):
        from .classify import explicitly_admits_enrolled_students
        if not explicitly_admits_enrolled_students(record.get('text', '')):
            raise ValueError('Explicit student eligibility required for reviewed Personio form')
        source = dict(source, adapter='personio-xml', feed_url=feed,
                      application_check=PERSONIO_STATIC_FORM, allowed_hosts=[urlsplit(feed).hostname])
    return verify_with_fallback(_verify_vacancy,record,source,client,stamp,observation)
