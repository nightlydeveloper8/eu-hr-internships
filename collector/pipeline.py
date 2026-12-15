import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import logging
import os
import re
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
from .adapters import Client, collect, enrich
from .intake import extract_intake
from .vacancy_withdrawal import REVIEWED_ROUTES, apply_withdrawal_checks, withdrawn_detail
from .classify import COUNTRIES, LANGUAGES, CATEGORIES, canonical_url, classify_role, country_codes, stable_id, workplace_languages, language_summary, advertisement_language, extract_metadata, also_open_to_recent_graduates, explicitly_admits_enrolled_students, italian_student_eligibility, student_eligibility_for_country, classify_spanish_agency_role

ROOT=Path(__file__).resolve().parents[1]
LOG=logging.getLogger(__name__)

def now(): return datetime.now(timezone.utc).isoformat()
def read(path,default): return json.loads(path.read_text()) if path.exists() else default
def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    os.replace(temp,path)

def allowed_url(url,source):
    cleaned=canonical_url(url)
    host=urlsplit(cleaned).hostname
    if host not in source['allowed_hosts']: raise ValueError('Unapproved job host: '+host)
    return cleaned

def reconcile(previous,current,successful,stamp):
    previous,current=align_observations(previous,current)
    merged={j['id']:dict(j) for j in previous}
    for job in current:
        old=merged.get(job['id'],{})
        job['first_discovered_at']=old.get('first_discovered_at',job.get('first_discovered_at',stamp))
        job['missing_count']=0
        job.pop('missing_since',None)
        job.pop('last_missing_run',None)
        merged[job['id']]=job
    seen={j['id'] for j in current}
    for key,job in merged.items():
        if key in seen or job['source_id'] not in successful or job.get('status')=='closed': continue
        if job.get('last_missing_run')==stamp[:10]: continue
        job['missing_count']=job.get('missing_count',0)+1
        job['missing_since']=job.get('missing_since',stamp)
        job['last_missing_run']=stamp[:10]
        elapsed=(datetime.fromisoformat(stamp)-datetime.fromisoformat(job['missing_since'])).total_seconds()
        job['status']='closed' if job['missing_count']>=3 and elapsed>=48*3600 else 'unverified'
        if job.get('verification'):
            job['verification']=dict(job['verification'],state='closed' if job['status']=='closed' else 'incomplete',checked_at=stamp,reason='Missing from complete employer inventory; '+str(job['missing_count'])+' daily observations')
    return list(merged.values())

def posting_identity(job):
    if job.get('source_posting_id'):return 'posting:'+job['source_id']+':'+str(job['source_posting_id'])
    return posting_url_identity(job)

def posting_url_identity(job):
    p=urlsplit(job['url']);host=p.hostname or '';identifier=None
    # Public platform URLs expose stable IDs shared by their language mirrors.
    if host=='jobs.smartrecruiters.com':
        match=re.match(r'^/([^/]+)/(\d+)(?:-|/|$)',p.path)
        if match:return 'posting:'+job['source_id']+':smartrecruiters:'+match.group(1).lower()+':'+match.group(2)
    elif host=='careers-nl.jdepeets.com':
        identifier=(parse_qs(p.query).get('id') or [''])[0]
        if re.fullmatch(r'\d+',identifier):return 'posting:'+job['source_id']+':smartrecruiters:jacobsdouweegberts:'+identifier
        identifier=None
    if host=='careers.loreal.com':
        match=re.search(r'/\d+/(\d+)$',p.path);identifier=match.group(1) if match else None
    elif job.get('source_type') == 'workday' and host.endswith('.myworkdayjobs.com'):
        from .workday import catalog_identity
        identifier = catalog_identity(job['url'])
        if identifier:
            return f'posting:{job["source_id"]}:workday:{identifier}'
    elif host.endswith('.intervieweb.it'):
        match=re.search(r'/jobs/[^/]*-(\d+)(?:/[a-z]{2})?/?$',p.path);identifier=match.group(1) if match else None
        if not identifier and p.path.endswith('/app.php'):
            query=parse_qs(p.query)
            if query.get('module')==['annunci']:
                match=re.search(r'-(\d+)$',(query.get('l') or [''])[0]);identifier=match.group(1) if match else None
    if identifier:return 'posting:'+job['source_id']+':'+host+':'+identifier
    return None

def apply_listing_reviews(jobs,reviews):
    excluded={canonical_url(r['url']) for r in reviews if r.get('decision')=='excluded'}
    pending={canonical_url(r['url']):r for r in reviews if r.get('decision')=='needs-verification'}
    gone={canonical_url(r['url']):r for r in reviews if r.get('decision')=='closed'}
    result=[]
    for job in jobs:
        url=canonical_url(job['url'])
        if url in excluded:continue
        # A reviewed closure (e.g. the official vacancy page answered 404/410 on
        # repeated checks) keeps history. A fresh verification on this run wins.
        if url in gone and job.get('status')!='open':
            review=gone[url]
            job=dict(job,status='closed',closure_reason=review['reason'],link_status='closed',
                     verification=dict(state='closed',checked_at=review['reviewed_on']+'T00:00:00+00:00',policy_version=2,reason=review['reason']))
        if url in pending:
            job=dict(job,status='unverified',link_status='review-required',review_note=pending[url]['reason'])
        result.append(job)
    return result

def application_identity_url(job):
    """Only reviewed vacancy-shaped application URLs can identify mirrors."""
    url=canonical_url(job.get('apply_url') or job['url']);p=urlsplit(url)
    if p.hostname in ('jobs.lever.co','jobs.eu.lever.co') and re.fullmatch(r'/[^/]+/[^/]+/apply',p.path):return url
    if re.fullmatch(r'/jobs/apply/(?:[^/]+-)?\d+',p.path):return url
    if '/External/' in p.path and (parse_qs(p.query).get('jobId') or [''])[0]:return url
    return None

def observation_time(job):
    values=[job.get('last_seen_at'),job.get('verification',{}).get('checked_at'),job.get('last_verified_at')]
    parsed=[]
    for value in values:
        try:
            date=datetime.fromisoformat(value.replace('Z','+00:00'))
            if date.tzinfo:parsed.append(date.timestamp())
        except (ValueError,TypeError,AttributeError):pass
    return max(parsed,default=0)

def identity_keys(job,include_aliases=True):
    keys={'catalog:'+job['id'],canonical_url(job['url'])}
    for identity in (posting_identity(job),posting_url_identity(job),application_identity_url(job)):
        if identity:keys.add(identity)
    if include_aliases:keys.update(job.get('identity_aliases',[]))
    return keys

def preserve_identity_aliases(merged,members):
    # Keep the historical bridge when the winning observation uses another URL.
    aliases={key for job in members for key in identity_keys(job)}-identity_keys(merged,False)
    if aliases:merged['identity_aliases']=sorted(aliases)
    else:merged.pop('identity_aliases',None)

def duplicate_groups(jobs):
    by_key={};groups=[]
    for job in sorted(jobs,key=lambda j:j.get('first_discovered_at','')):
        keys=identity_keys(job)
        # Exact vacancy URLs / official IDs / vacancy-specific application paths
        # identify mirrors. A general applicant portal never does.
        matches={by_key[k] for k in keys if k in by_key}
        if matches:
            index=min(matches);existing=groups[index]
            for other in sorted(matches-{index}):
                existing['members'].extend(groups[other]['members']);existing['keys'].update(groups[other]['keys']);groups[other]=None
            existing['members'].append(job);existing['keys'].update(keys)
        else:
            index=len(groups);existing=dict(members=[job],keys=keys);groups.append(existing)
        for key in existing['keys']:by_key[key]=index
    return [group['members'] for group in groups if group is not None]

def consolidate_group(members, preferred=None):
    """Merge every member of an already established identity component."""
    first=members[0]
    newest=preferred or max(members,key=lambda j:(observation_time(j),j.get('status')=='closed'))
    merged=dict(newest,id=first['id'],first_discovered_at=first.get('first_discovered_at'))
    verified=[m.get('last_verified_at') for m in members if m.get('last_verified_at')]
    if not merged.get('last_verified_at') and verified:merged['last_verified_at']=max(verified,key=lambda stamp:observation_time({'last_verified_at':stamp}))
    countries=sorted({c for m in members for c in m.get('countries',[])})
    if countries:merged.update(countries=countries,country=countries[0])
    if len(members)>1:merged['duplicate_source_ids']=sorted({sid for m in members for sid in [m['source_id']]+m.get('duplicate_source_ids',[])})
    preserve_identity_aliases(merged,members)
    return merged

def deduplicate(jobs):
    return [consolidate_group(members) for members in duplicate_groups(jobs)]

def align_observations(previous,current):
    """Resolve vacancy aliases before absence accounting, retaining history's ID.

    Consolidate each side separately: a synthetic historical missing check can
    be newer than this run's actual observation. Current failures and closures
    are observations too, and must supersede historical verification.
    """
    current=[dict(job) for job in current]
    historical={id(job) for job in previous}
    aligned_previous=[];aligned_current=[]
    for members in duplicate_groups(previous+current):
        old=[job for job in members if id(job) in historical]
        fresh=[job for job in members if id(job) not in historical]
        canonical=(old or members)[0]
        for rows,aligned in ((old,aligned_previous),(fresh,aligned_current)):
            if rows:
                # rows can be disconnected without the other side's bridge.
                # Membership was already established by the complete component.
                preferred=None
                if rows is fresh:
                    from .verification import PERSONIO_STATIC_FORM
                    public_urls={canonical_url(j['url']) for j in rows
                                 if j.get('verification',{}).get('policy')=='public-api-active-listing'}
                    reviewed_direct_methods={PERSONIO_STATIC_FORM, 'official-recruitee-same-posting-visible-form'}
                    direct_matches=[j for j in rows if j.get('status')=='open'
                                    and j.get('application_verification',{}).get('method') in reviewed_direct_methods
                                    and public_urls.intersection(j.get('identity_aliases',()))]
                    if len(direct_matches)==1:
                        preferred=direct_matches[0]
                job=consolidate_group(rows,preferred)
                job.update(id=canonical['id'],first_discovered_at=canonical.get('first_discovered_at'))
                preserve_identity_aliases(job,members)
                aligned.append(job)
    return aligned_previous,aligned_current

def validate_catalog(data):
    assert data['schema_version']==1
    assert set(data['countries'])==set(COUNTRIES)
    ids=set()
    for j in data['jobs']:
        assert j['id'] not in ids; ids.add(j['id'])
        assert j['country'] in COUNTRIES and all(c in COUNTRIES for c in j['countries'])
        assert j['categories'] and all(c in CATEGORIES for c in j['categories'])
        assert j['status'] in ('open','unverified','closed')
        assert j['internship_confidence']=='confirmed'
        canonical_url(j['url']); canonical_url(j['apply_url'])
        assert 'text' not in j and 'description' not in j
        if 'verification' in j:
            assert j['verification']['state'] in ('verified','incomplete','blocked','closed')
            assert j['verification']['policy_version']==2
            if j['status']=='open':assert j['verification']['state']=='verified' and j.get('last_verified_at')
        for lang in j['workplace_languages']:
            assert lang['code'] in LANGUAGES and lang['confidence']=='confirmed' and lang['evidence']
            assert lang['requirement'] in ('required','required-or-working','working','alternative','preferred')
    return True

def record_countries(record):
    if 'countries' in record:
        return sorted({code for c in record['countries'] for code in country_codes('',c)})
    return country_codes(record['location'],record.get('country'))

def migration_snapshot(source, records, snapshot):
    """Retry unpublished URL migrations. Slugs never establish job identity."""
    if source['id'] != 'held-randstad-pl-jobposting':
        return snapshot
    known = set(source.get('known_job_urls', []))
    def suffix(url):
        parsed = urlsplit(url)
        if parsed.scheme != 'https' or parsed.netloc != 'www.randstad.pl' or parsed.query or parsed.fragment:
            return '', ''
        stem, _, token = parsed.path.rstrip('/').split('/')[-1].rpartition('_')
        return stem, token
    old = {stem for stem, token in map(suffix, known) if stem and token.isdigit()}
    result = snapshot.copy()
    for row in records:
        url = row['url']
        if url in known or not row.get('agency_sitemap_current'):
            continue
        stem, token = suffix(url)
        if stem in old and re.fullmatch(r'[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}', token, re.I):
            result.pop(url, None)
    return result


def agency_sitemap_due(records,state,known,stamp,proofs=None,published_check=None):
    """Keep sitemap hints separate from fresh vacancy observations."""
    ordered=[]
    clock = observation_time({'last_seen_at': stamp})
    published = observation_time({'last_seen_at': published_check})
    proofs = proofs or {}
    for record in records:
        url=record['url']
        previous=state.get(url,{})
        last_seen=previous.get('checked_at')
        modified=previous.get('lastmod')!=record.get('sitemap_lastmod')
        interval=86400 if url in known else 7*86400
        checked = observation_time({'last_seen_at': last_seen})
        elapsed = clock - checked
        proof = observation_time({'last_verified_at': proofs.get(url)})
        age = clock - proof
        # A cached read may have failed or never reached the published catalog.
        # Allow schedule jitter, then one early retry per proof near expiry.
        renewable = url in known and proof > 0 and 20*3600 <= age <= 72*3600
        urgent = renewable and age >= 36*3600
        # Shards can save their checks even when publication fails.
        cooldown = 3600 if 0 < published < checked else 6*3600
        retry = (urgent and elapsed >= cooldown
                 and previous.get('renewal_retry_for') != proofs[url])
        if not last_seen or modified or elapsed >= interval or (renewable and elapsed >= 20*3600) or retry:
            priority = -1 if urgent else 0 if modified or not last_seen else 1
            ordered.append((priority, proof if urgent else checked, url, record))
    return [record for _,_,_,record in sorted(ordered,key=lambda entry:entry[:3])]

def agency_checkpoint(record, stamp, proofs, previous):
    url = record['url']
    item = dict(lastmod=record.get('sitemap_lastmod'), checked_at=stamp)
    proof = proofs.get(url)
    if proof:
        checked = observation_time({'last_seen_at': stamp})
        verified = observation_time({'last_verified_at': proof})
        prior = observation_time({'last_seen_at': previous.get('checked_at')})
        if checked - verified >= 36*3600 and 0 < checked - prior < 20*3600:
            item['renewal_retry_for'] = proof
    return item


def slow_listing_queue(records, due, state, renewals, stamp, limit, expired_urls=()):
    """Reserve at most one third of an already full batch for listing renewals."""
    if not limit or limit < 3 or len(due) < limit or not (renewals or expired_urls):
        return due
    now_ts = observation_time({'last_seen_at': stamp})
    eligible = []
    for record in records:
        url = record['url']
        if url not in renewals or not record.get('agency_sitemap_current'):
            continue
        checked = observation_time({'last_seen_at': state.get(url, {}).get('checked_at')})
        # Allow daily schedule jitter without waiting for the 48-hour cutoff.
        if now_ts - checked >= 20 * 3600:
            eligible.append((checked, url, record))
    first = [item[2] for item in sorted(eligible, key=lambda x:x[:2])[:limit//3]]
    # Move one already due, still indexed detail ahead of the time cutoff.
    # Preserve the renewal prefix and leave the discovery budget unchanged.
    stale = set(expired_urls) - renewals
    if stale:
        recovery = next((r for r in due if r['url'] in stale and r.get('agency_sitemap_current')), None)
        if recovery:
            first.append(recovery)
    selected = {record['url'] for record in first}
    return first + [record for record in due if record['url'] not in selected]


def process_source(source,client,stamp,prev_count=0,verify=True,cache=None,*,staging=False):
    internal_telemetry = None
    from . import agency_deadlines
    deadline_telemetry = (dict(schema_version=1, rows=[], omitted=0, errors=0)
                          if verify and agency_deadlines.enabled(source) else None)
    from .sitemap_jobposting import ADAPTERS as SITEMAP_JOBPOSTING_ADAPTERS
    sitemap_jobposting = source['adapter'] in SITEMAP_JOBPOSTING_ADAPTERS
    live_sitemap_detail = source['adapter']=='sf-rmk' or sitemap_jobposting
    # Reviewed public feeds whose active listing is itself the vacancy evidence.
    traffit = source['adapter'] in ('traffit','softgarden','homerun','teamtailor')
    current=[];successful=set();closure_eligible=set();partial_sources=set()
    LOG.info('Collecting %s (%s)',source['employer'],source['adapter'])
    report={'id':source['id'],'employer':source['employer'],'adapter':source['adapter'],'checked_at':stamp}
    try:
        ownership_source=source
        records=collect(source,client,staging=True) if staging else collect(source,client)
        inventory_stats=dict(getattr(records,'stats',{}))
        internal_telemetry=inventory_stats.pop('_internal_eures_telemetry',None)
        source=dict(source,allowed_hosts=sorted(set(source['allowed_hosts'])|set(inventory_stats.get('allowed_hosts',[]))))
        bulk_disappearance=prev_count>=20 and len(records)<prev_count*0.4 and inventory_stats.get('complete',True)
        if bulk_disappearance:
            partial_sources.add(source['id']);report['bulk_disappearance_quarantined']=True
            report['error']='Large inventory reduction; new valid matches accepted, absence-based closure disabled pending review'
        report['collected']=len(records)
        staged=[];page_errors=[];inspected=[];filter_reasons=Counter();rejected_titles=[];verified_closed_urls=set(inventory_stats.get('verified_closed_urls',[]))
        ineligible_italian_urls=set()
        ineligible_student_urls=set()
        agency_sitemap=cache and source['adapter']=='employer-sitemap' and (source.get('italian_agency_slug_triage') or source.get('agency_slug_country'))
        withdrawal_checks = None
        if agency_sitemap and source['id'] in REVIEWED_ROUTES:
            known_urls = set(source.get('known_job_urls', []))
            withdrawal_candidates = {
                record['url'] for record in records
                if record['url'] in known_urls and 'agency_sitemap_identity_present' in record
            }
            withdrawal_checks = {
                record['url']: False for record in records
                if record['url'] in withdrawal_candidates and record['agency_sitemap_identity_present']
            }
        if agency_sitemap:
            previous=cache.state().get('agency_sitemap',{})
            snapshot={r['url']:previous[r['url']] for r in records if r['url'] in previous}
            snapshot=migration_snapshot(source,records,snapshot)
            proofs = source.get('listing_proofs', {})
            due=agency_sitemap_due(records,snapshot,set(source.get('known_job_urls',[])),stamp,proofs,source.get('published_check'))
            if proofs:
                report['agency_renewals_due'] = sum(row['url'] in proofs for row in due)
            records=(slow_listing_queue(records,due,snapshot,set(source.get('renewal_urls',[])),
                                        stamp,source.get('agency_details_per_cycle'),source.get('expired_urls', ()))
                     if source.get('slow_collection_lane') else due)
        elif cache:
            known=set(source.get('known_job_urls',[]))
            records=sorted(records,key=lambda r:(0 if r['url'] in known else 1 if classify_role(r.get('title','')) else 3 if r.get('needs_page') and cache.exists(r['url']) else 2,cache.timestamp(r['url'])))
        detail_limit=source.get('agency_details_per_cycle')
        rotation_pending=max(0,len(records)-detail_limit) if detail_limit else 0
        if rotation_pending:
            records=records[:detail_limit]
            partial_sources.add(source['id'])
            report['rotation_pending']=rotation_pending
        detail_attempts=0
        for record in records:
            if source['adapter']=='universal-employer':
                from .ownership import owned_record
                if not owned_record(record,ownership_source):
                    filter_reasons['ownership-rejected']+=1
                    continue
            # Inventory hints and URL slugs are not job titles. Read structured
            # pages before filtering, including opaque IDs and untranslated URLs.
            text_observation=record.get('_text_observation',dict(kind='feed',checked_at=stamp))
            if record.get('needs_page'):
                try:
                    cached=cache.get(record['url'],max_age_hours=12 if record['url'] in source.get('known_job_urls',[]) else 48) if cache and not agency_sitemap and not live_sitemap_detail else None
                    if not cached:detail_attempts+=1
                    if withdrawal_checks is not None and record['url'] in withdrawal_candidates:
                        withdrawal_checks[record['url']] = False
                    record=cached or enrich(record,source,client,defer_expiry=True)
                    text_observation=record.get('_text_observation',dict(kind='live',checked_at=stamp))
                    record=dict(record,_text_observation=text_observation)
                    if agency_sitemap:
                        snapshot[record['url']] = agency_checkpoint(record, stamp, proofs, snapshot.get(record['url'], {}))
                    elif cache and not cached and not live_sitemap_detail:cache.put(record['url'],record)
                except Exception as exc:
                    from .applications import ApplicationClosed
                    if isinstance(exc,ApplicationClosed):verified_closed_urls.add(record['url']);continue
                    if (withdrawal_checks is not None and record['url'] in withdrawal_candidates
                            and withdrawn_detail(record, exc)):
                        withdrawal_checks[record['url']] = True
                    page_errors.append(dict(url=record['url'],error=str(exc)[:180]))
                    from .runtime import CollectionBudgetExceeded
                    if isinstance(exc,CollectionBudgetExceeded):break
                    if agency_sitemap and (detail_limit or record['url'] in proofs):
                        snapshot[record['url']] = agency_checkpoint(record, stamp, proofs, snapshot.get(record['url'], {}))
                    continue
            else:
                role=classify_role(record['title'],record['text'],record.get('employment',''))
                if role:
                    try:
                        record=enrich(record,source,client,defer_expiry=True)
                        if source['adapter'] in ('employer-sitemap','employer-index'):
                            text_observation=dict(kind='live',checked_at=stamp)
                    except Exception as exc:
                        from .applications import ApplicationClosed
                        if isinstance(exc,ApplicationClosed):verified_closed_urls.add(record['url']);continue
                        page_errors.append(dict(url=record['url'],error=str(exc)[:180]));continue
            inspected.append(record)
            role_classifier=classify_spanish_agency_role if source.get('agency_slug_country')=='ES' else classify_role
            if source.get('jks_intern_slug_triage'):
                from .classify import classify_jks_role
                role_classifier=classify_jks_role
            if live_sitemap_detail:
                from .sf_rmk import role_for_posting
                role_classifier=role_for_posting
            role=role_classifier(record['title'],record['text'],record.get('employment',''))
            countries=record_countries(record)
            if not role or not countries:
                filter_reasons['not-hr-student-role' if not role else 'hr-candidate-without-country']+=1
                if not role and len(rejected_titles)<40:
                    # Bounded audit sample: titles only, no description or contact data.
                    rejected_titles.append(str(record.get('title',''))[:120])
                continue
            eligibility=None
            if live_sitemap_detail or traffit:
                from .sf_rmk import student_scope
                countries,eligibility=student_scope(countries,record,role)
                if not countries:
                    filter_reasons['student-eligibility-excluded']+=1
                    ineligible_student_urls.add(allowed_url(record['url'],source))
                    continue
            elif countries==['IT']:
                eligibility=italian_student_eligibility(record['title'],record['text'])
                if eligibility=='excluded':
                    filter_reasons['italian-student-eligibility-excluded']+=1
                    if text_observation.get('kind')!='cache':
                        ineligible_italian_urls.add(allowed_url(record['url'],source))
                    continue
            elif 'NO' in countries:
                norwegian_eligibility=student_eligibility_for_country('NO',record['title'],record['text'],record.get('employment',''))
                if norwegian_eligibility=='excluded':
                    countries.remove('NO')
                    if not countries:
                        filter_reasons['student-eligibility-excluded']+=1
                        ineligible_student_urls.add(allowed_url(record['url'],source))
                        continue
                elif countries==['NO']:
                    eligibility=norwegian_eligibility
            elif len(countries)==1 and (source.get('agency_slug_country')==countries[0]
                    or (countries[0]=='FR' and source['adapter']=='employer-sitemap')):
                eligibility=student_eligibility_for_country(countries[0],record['title'],record['text'],record.get('employment',''))
                if eligibility=='excluded':
                    filter_reasons['student-eligibility-excluded']+=1
                    if text_observation.get('kind')!='cache':
                        ineligible_student_urls.add(allowed_url(record['url'],source))
                    continue
            if source.get('require_enrolled_students') and (
                    role['internship_type'] != 'internship'
                    or not explicitly_admits_enrolled_students(record['text'])):
                filter_reasons['explicitly-enrolled-student-internship-required']+=1
                continue
            url=allowed_url(record['url'],source); apply=allowed_url(record['apply_url'],source)
            verified=None; link_status='not-checked'; application=None; closed=False
            observation={}
            deadline=record.get('valid_through')
            verification={'state':'incomplete','checked_at':stamp,'policy_version':2,'reason':'Verification disabled'}
            from .public_sources import PUBLIC_API_ADAPTERS
            public_api=source['adapter'] in PUBLIC_API_ADAPTERS
            if public_api:
                # Public-API verification rule (docs/fonti-pubbliche.md): an
                # official search that lists only currently published
                # advertisements is itself evidence of an active vacancy.
                from .public_sources import public_api_verification
                verified,link_status,reason=public_api_verification(source,record,stamp)
                verification.update(state='verified' if verified else 'incomplete',reason=reason)
                if verified:verification['policy']='public-api-active-listing'
            elif verify and traffit:
                from .verification import expired
                if expired(record['valid_through'],stamp):
                    verification.update(reason='Feed deadline elapsed')
                elif record['published_at'] and record['published_at'] <= stamp:
                    verified=stamp; link_status='verified'
                    verification.update(state='verified',reason='official-'+source['adapter']+'-active-listing-feed')
                elif source['adapter']=='homerun' and record['published_at'] is None:
                    # Homerun career pages publish no dates: presence in the live official list is the evidence.
                    verified=stamp; link_status='verified'
                    verification.update(state='verified',reason='official-homerun-active-listing-page')
                else:
                    verification.update(reason='Feed publication date missing or in the future')
            elif verify and live_sitemap_detail:
                from .verification import expired, blocked_error
                published=record.get('published_at')
                listing = record.get('sitemap_jobposting_cta' if sitemap_jobposting else 'sf_rmk_listing')
                if expired(deadline,stamp):
                    closed=True
                    link_status='closed'
                    verification.update(state='closed',reason='Published application deadline has passed')
                elif published and published>stamp[:10]:
                    verification.update(reason='Structured publication date is in the future')
                elif listing and (deadline or published):
                    verified=stamp
                    link_status='verified'
                    reason = 'official-sitemap-live-jobposting' if sitemap_jobposting else 'sf-rmk-sitemap-live-jobposting'
                    verification.update(state='verified',reason=reason)
                    if source['adapter'] == 'workday':
                        from .workday import verify_application
                        from .runtime import CollectionBudgetExceeded
                        try:
                            application = verify_application(record, client.sitemap_jobposting_scan, stamp)
                        except (OSError, ValueError, CollectionBudgetExceeded) as exc:
                            verification['application_reason'] = str(exc)[:200]
                            page_errors.append(dict(url=record['workday_application_entry'], error=str(exc)[:180]))
                            if blocked_error(exc):
                                report['access_state'] = 'blocked'
                        if application:
                            apply = allowed_url(application['url'], source)
                            verification['reason'] = application['method']
                else:
                    reason = 'Current vacancy evidence incomplete' if sitemap_jobposting else 'SF-RMK current vacancy evidence incomplete'
                    verification.update(reason=reason, failure_stage='vacancy')
            elif verify:
                from .verification import verify_vacancy, blocked_error
                from .applications import ApplicationClosed
                try:
                    application=verify_vacancy(record,source,client,stamp,observation=observation)
                    apply=allowed_url(application['url'],source)
                    verified=stamp; link_status='verified'
                    verification.update(state='verified',reason=application['method'])
                except Exception as exc:
                    closed=isinstance(exc,ApplicationClosed)
                    if hint := observation.get('entry_hint'):
                        hints = report.setdefault('application_entry_hints', {})
                        hints[hint] = hints.get(hint, 0) + 1
                    if stage := observation.get('proof_stage'):
                        verification['failure_stage'] = stage
                    listing=observation.get('current_listing')
                    if listing and not closed:
                        verified=stamp;link_status='verified'
                        verification.update(state='verified',reason=listing['method'])
                        deadline=listing.get('valid_through',deadline)
                        verification['application_reason']=str(exc)[:200]
                    else:
                        state='closed' if closed else 'blocked' if blocked_error(exc) else 'incomplete'
                        verification.update(state=state,reason=str(exc)[:200])
                        link_status=state
                        if not closed:page_errors.append(dict(url=apply,error='Vacancy verification: '+str(exc)[:150]))
                        LOG.warning('Vacancy %s %s: %s',url,state,str(exc)[:150])
            if deadline_telemetry is not None:
                try:
                    agency_deadlines.append_event(deadline_telemetry, stable_id(source['id'], record['external_id']),
                                                  observation, verification, application)
                except Exception:
                    deadline_telemetry['errors'] += 1
            from .dynamic_ats import PILOTS
            if source.get('id') in PILOTS and observation.get('dynamic_ats'):
                report.setdefault('dynamic_ats',[]).append(dict(url=url,**observation['dynamic_ats']))
            language_text = record.get('language_text') or record['text']
            langs=workplace_languages(language_text)
            staged.append(dict(id=stable_id(source['id'],record['external_id']),external_id=record['external_id'],source_id=source['id'],source_name=source['employer'],source_type=source['adapter'],source_posting_id=record.get('posting_identifier'),employer=record['employer'],title=record['title'],country=countries[0],countries=countries,city=record.get('city') or record['location'],url=url,apply_url=apply,**role,advertisement_language=advertisement_language(language_text, record.get('language'), page_hint=record.get('page_language')),workplace_languages=langs,language_requirements=language_summary(language_text,langs,country=countries[0] if len(countries)==1 else None),language_confidence='confirmed' if langs else 'unspecified',**extract_metadata(record['text'],record.get('work_mode')),published_at=record.get('published_at'),valid_through=application.get('valid_through') if application else deadline,first_discovered_at=stamp,last_seen_at=stamp,last_verified_at=verified,link_status=link_status,verification=verification,status='open' if verified else 'unverified'))
            intake=observation['intake'] if 'intake' in observation else extract_intake(record['text'],text_observation['checked_at'])
            if intake:
                provenance=dict(kind='live',checked_at=stamp) if 'intake' in observation else text_observation
                intake=dict(intake,provenance=provenance['kind'],observed_via=provenance.get('origin',provenance['kind']))
            if intake:staged[-1]['intake']=intake
            if sitemap_jobposting and record.get('identity_aliases'):
                staged[-1]['identity_aliases'] = record['identity_aliases']
            if record.get('employer_subsidiary'):
                staged[-1]['employer_subsidiary'] = record['employer_subsidiary']
            if eligibility:staged[-1]['student_eligibility']=eligibility
            if source.get('staffing_agency') and record.get('agency_client')=='non indicato':
                staged[-1].update(employer=source['employer'],agency_client='non indicato')
            if role['internship_type']=='internship' and also_open_to_recent_graduates(record['text']):
                staged[-1]['also_open_to_recent_graduates']=True
            if application:
                staged[-1]['application_verification']=dict(application,checked_at=stamp)
                mirror=source.get('reviewed_public_mirrors',{}).get(record.get('posting_identifier'))
                if mirror:
                    staged[-1]['identity_aliases']=[canonical_url(mirror)]
            if public_api:
                staged[-1].update(inventory_evidence=record.get('inventory_evidence'),public_api_listed_at=stamp)
                if record.get('external_application_url'):staged[-1]['external_application_url']=record['external_application_url']
            if closed:staged[-1].update(status='closed',closure_reason='Official recruiting page explicitly disables applications')
        if agency_sitemap:cache.save_state({'agency_sitemap':snapshot})
        if withdrawal_checks is not None:
            report['vacancy_withdrawal_checks'] = withdrawal_checks
        current.extend(staged); successful.add(source['id'])
        if page_errors or inventory_stats.get('status','ok')!='ok':partial_sources.add(source['id'])
        if not bulk_disappearance and not page_errors and inventory_stats.get('closure_complete',inventory_stats.get('complete',True)) and source['adapter'] not in ('employer-sitemap','employer-index','sf-rmk'):closure_eligible.add(source['id'])
        report.update(status='partial' if source['id'] in partial_sources else 'ok',candidate_filter_reasons=dict(filter_reasons),rejected_title_sample=rejected_titles,matching=len(staged),verification_states=dict(Counter(j['verification']['state'] for j in staged)),observed_countries=sorted({c for r in inspected for c in record_countries(r)}),records_inspected=len(inspected),page_failures=len(page_errors),page_errors=page_errors[:30],page_errors_truncated=len(page_errors)>30)
        report.update(inventory_stats)
        if source.get('retry_transient_reads') or source.get('slow_collection_lane'):
            report['detail_attempts']=detail_attempts
        report['verified_closed_urls']=sorted(verified_closed_urls)
        if ineligible_italian_urls:report['ineligible_italian_urls']=sorted(ineligible_italian_urls)
        if ineligible_student_urls:report['ineligible_student_urls']=sorted(ineligible_student_urls)
        if bulk_disappearance:report['status']='partial'
        if page_errors:report.update(status='partial',page_failures=len(page_errors),page_errors=page_errors[:30])
        # Inventory discovery can succeed while a detail/application read fails.
        # Keep the evidence for that narrower scope without calling the source complete.
        if 'complete' in inventory_stats:report['inventory_complete']=inventory_stats['complete']
        if report['status']!='ok':report.update(complete=False,closure_complete=False)
        if any(j['verification']['state']=='blocked' for j in staged):report['access_state']='blocked'
        if cache:report['cache_hits']=max(cache.hits,inventory_stats.get('cache_hits',0))
        if source['adapter'] in ('employer-sitemap','employer-index'):
            report.update(snapshot_kind='public-job-page-inventory',discovery_scope=source.get('discovery_scope'),page_discovery_mode=inventory_stats.get('page_discovery_mode','read-all-inventoried-job-pages'))
        if source.get('cegid_inventory_search'):
            report.update(snapshot_kind='public-job-search-inventory',page_discovery_mode='published-titles-and-locations-with-HR-detail-enrichment')
        if source.get('unigarant_inventory_search'):
            report.update(snapshot_kind='public-job-search-inventory',page_discovery_mode='published-titles-and-short-descriptions-with-HR-detail-enrichment')
        LOG.info('%s: %s public records; %s HR internships',source['id'],len(records),len(staged))
    except Exception as exc:
        from .verification import blocked_error
        report.update(status='failed',access_state='blocked' if blocked_error(exc) else 'error',error=str(exc)[:400])
        LOG.error('%s failed; previous data retained: %s',source['id'],exc)
    part = dict(report=report,jobs=current,closure_eligible=sorted(closure_eligible))
    if internal_telemetry is not None:
        part['internal_eures_telemetry'] = internal_telemetry
    if deadline_telemetry is not None:
        part['internal_agency_deadlines'] = deadline_telemetry
    return part

def reviewed_universal_form(source, job):
    """Retain a universal Personio proof only while its exact feed is reviewed."""
    if not source or not source.get('enabled') or source.get('adapter') != 'universal-employer':
        return False
    host = urlsplit(job['url']).hostname or ''
    posting = str(job.get('source_posting_id') or '')
    vacancy = f'https://{host}/job/{posting}'
    return (host in source['allowed_hosts'] and host.endswith('.jobs.personio.de')
            and source.get('reviewed_personio_feed') == f'https://{host}/xml'
            and posting.isascii() and posting.isdigit() and job.get('external_id') == posting
            and job['url'] == vacancy
            and job['application_verification'].get('url') == vacancy + '/apply')


def finalize(registry,selected,prior,prior_report,parts,stamp,output):
    reports=[p['report'] for p in parts];current=[j for p in parts for j in p['jobs']]
    successful={r['id'] for r in reports if r['status'] in ('ok','partial') and (r.get('records_inspected',0) or r.get('explicit_empty') or r['status']=='ok')}
    partial_sources={r['id'] for r in reports if r['status']=='partial'}
    closure_eligible={sid for p in parts for sid in p['closure_eligible']}
    report_by_id={r['id']:r for r in prior_report.get('sources',[])}
    from .ownership import apply_ownership_reviews
    reviews=read(ROOT/'data/ownership-reviews.json',[])
    previous=apply_ownership_reviews(prior['jobs'],reviews)
    current=apply_ownership_reviews(current,reviews)
    reviewed=reconcile(previous,current,closure_eligible,stamp)
    jobs=deduplicate(apply_listing_reviews(reviewed,read(ROOT/'data/listing-reviews.json',[])))
    from .public_sources import PUBLIC_API_ADAPTERS, SECONDARY_PUBLIC_ADAPTERS, merge_public_duplicates
    jobs,public_duplicates=merge_public_duplicates(jobs,[s['id'] for s in registry if s.get('adapter') in PUBLIC_API_ADAPTERS],
        [s['id'] for s in registry if s.get('adapter') in SECONDARY_PUBLIC_ADAPTERS])
    explicitly_closed={canonical_url(url):p['report'].get('lookup_checked_at', {}).get(url, p['report']['checked_at']) for p in parts
                       for url in p['report'].get('verified_closed_urls',[])}
    ineligible_italian_urls={canonical_url(url) for p in parts for url in p['report'].get('ineligible_italian_urls',[])}
    ineligible_student_urls={canonical_url(url) for p in parts for url in p['report'].get('ineligible_student_urls',[])}
    from .classify import excluded_german_title, excluded_placement_title
    from .sf_rmk import remove_repeated_text
    rmk_sources={source['id'] for source in registry if source.get('adapter')=='sf-rmk'}
    for job in jobs:
        if job['source_id'] in rmk_sources:
            job['title']=remove_repeated_text(job['title'])
        if excluded_placement_title(job['title']) or ('DE' in job['countries'] and excluded_german_title(job['title'])):
            job['student_eligibility']='excluded'
        if job['countries']==['IT'] and canonical_url(job['url']) in ineligible_italian_urls:
            job['student_eligibility']='excluded'
        if len(job['countries'])==1 and canonical_url(job['url']) in ineligible_student_urls:
            job['student_eligibility']='excluded'
        if canonical_url(job['url']) in explicitly_closed:
            if job.get('source_type')=='eures-search':
                reason='EURES vacancy lookup returned HTTP 404'
                checked_at=explicitly_closed[canonical_url(job['url'])]
            else:
                reason='Official recruiting page explicitly disables applications'
                checked_at=stamp
            job.update(status='closed',closure_reason=reason,
                       verification=dict(state='closed',checked_at=checked_at,policy_version=2,reason=reason))
    from .company_registry import company_name_index,region_codes_for_job
    companies=company_name_index(read(ROOT/'data/companies.json',[]))
    for job in jobs:job['region_codes']=region_codes_for_job(job,companies)
    # Preserve historical verification when API is present but this run's vacancy/application read is temporarily blocked.
    old={j['id']:j for j in prior['jobs']}
    for j in jobs:
        if not j.get('last_verified_at') and j['id'] in old: j['last_verified_at']=old[j['id']].get('last_verified_at')
    apply_withdrawal_checks(jobs, reports, report_by_id)
    result={'schema_version':1,'updated_at':stamp if successful else prior.get('updated_at'),'last_attempt_at':stamp,'update_status':'ok' if len(successful)==len(selected) and selected and not partial_sources else 'partial' if successful else 'failed','countries':COUNTRIES,'languages':LANGUAGES,'categories':{k:v[0] for k,v in CATEGORIES.items()},'jobs':jobs}
    from .verification import expired, PERSONIO_STATIC_FORM
    form_reviews = {s['id']: s for s in registry if s.get('reviewed_personio_feed')}
    static_form_sources={s['id'] for s in registry if s.get('application_check')==PERSONIO_STATIC_FORM}
    for job in jobs:
        if (job.get('application_verification',{}).get('method')==PERSONIO_STATIC_FORM
                and job['source_id'] not in static_form_sources
                and not reviewed_universal_form(form_reviews.get(job['source_id']), job)):
            job.pop('application_verification')
            if job['status']=='open':
                job.update(status='unverified',link_status='review-required',
                           verification=dict(state='incomplete',checked_at=stamp,policy_version=2,
                                             reason='Personio static-form verification withdrawn'))
        try:
            if expired(job.get('valid_through'),stamp):
                reason='Published application deadline has passed'
                if job.get('source_type')=='eures-search':
                    if job['status']=='open':
                        job.update(status='unverified',link_status='expired-deadline',
                                   verification=dict(state='incomplete',checked_at=stamp,policy_version=2,reason=reason))
                else:
                    job.update(status='closed',closure_reason=reason,
                               verification=dict(state='closed',checked_at=stamp,policy_version=2,reason=reason))
        except (ValueError,TypeError):
            job.update(status='unverified',link_status='invalid-deadline',verification=dict(state='incomplete',checked_at=stamp,policy_version=2,reason='Invalid application deadline'))
        # Historical HEAD checks cannot satisfy the stronger evidence policy.
        if job['status']=='open' and job.get('verification',{}).get('policy_version')!=2:
            job.update(status='unverified',link_status='legacy-verification',verification=dict(state='incomplete',reason='Requires vacancy/application evidence under policy v2',policy_version=2,checked_at=None))
        try:age=(datetime.fromisoformat(stamp)-datetime.fromisoformat(job.get('last_verified_at') or job['last_seen_at'])).total_seconds()
        except (ValueError,TypeError,KeyError):age=float('inf')
        if job['status']=='open' and (age<0 or age>48*3600):
            job['status']='unverified';job['link_status']='stale';job['verification']=dict(job.get('verification',{}),state='incomplete',reason='Verification timestamp is future, invalid or older than 48 hours')
    # Do not retain legacy university/referral assignments as recoverable
    # employer vacancies; keep their IDs, history and closed status intact.
    from .ownership import quarantine_historical_external_jobs
    jobs=quarantine_historical_external_jobs(jobs,registry)
    result['jobs']=jobs
    validate_catalog(result)
    report_by_id.update({r['id']:r for r in reports})
    counts=Counter(c for j in jobs if j['status']!='closed' for c in j['countries'])
    all_reports=list(report_by_id.values())
    coverage={'generated_at':stamp,'exhaustive':False,'sources':all_reports,'countries':[{'code':c,'name':n,'listings':counts[c],'sources_with_observed_jobs':sum(c in r.get('observed_countries',[]) for r in all_reports if r['status']=='ok'),'discovery_candidates':sum(c in s.get('target_countries',[]) for s in registry if not s.get('enabled'))} for c,n in COUNTRIES.items()],'quality':{'total':len(jobs),'open':sum(j['status']=='open' for j in jobs),'unverified':sum(j['status']=='unverified' for j in jobs),'confirmed_english':sum(any(l['code']=='en' and l['requirement']!='preferred' for l in j['workplace_languages']) for j in jobs if j['status']!='closed'),'sources_succeeded':len(successful),'sources_attempted':len(selected),'sources_partial':len(partial_sources)}}
    coverage['quality']['public_service_duplicates_merged']=public_duplicates
    coverage['quality']['historical_unreviewed_external_records']=sum(bool(j.get('ownership_risk',{}).get('state')=='historical-unreviewed-external-host') for j in jobs)
    coverage['quality'].update(verified_internships=sum(j['status']=='open' and j['internship_type']=='internship' for j in jobs),verified_working_students=sum(j['status']=='open' and j['internship_type']=='working-student' for j in jobs),verified_traineeships=sum(j['status']=='open' and j['internship_type']=='traineeship' for j in jobs))
    # Validate both documents before either is exported; the build copies only a successful run.
    write(output/'coverage.json',coverage); write(output/'catalog.json',result)
    LOG.info('Catalog: %s records, %s/%s sources succeeded',len(jobs),len(successful),len(selected))
    return result,coverage

def run(source_ids=None,verify=True,output=ROOT/'data'):
    registry=read(ROOT/'data/sources.json',[])
    selected=[s for s in registry if s.get('enabled') and (not source_ids or s['id'] in source_ids)]
    from .employer_resolution import reviewed_source, validate_reviews
    selected_ids={s['id'] for s in selected}
    identity_reviews=[r for r in read(ROOT/'data/employer-identity-reviews.json',[])
                      if r.get('source_id') in selected_ids]
    validate_reviews(identity_reviews,selected)
    prior=read(output/'catalog.json',{'jobs':[],'updated_at':None})
    prior_report=read(output/'coverage.json',{'sources':[]})
    counts={r['id']:r.get('collected',0) for r in prior_report.get('sources',[])}
    stamp=now();client=Client()
    parts=[]
    for source in selected:
        source_client=client
        if source['adapter'] in ('traffit','softgarden','homerun','teamtailor'):
            from .runtime import BudgetClient
            source_client=BudgetClient(seconds=source['collection_seconds'],max_requests=source['max_requests'],
                                       delay=source['collection_delay'])
        parts.append(process_source(reviewed_source(source,identity_reviews),source_client,stamp,
                                    counts.get(source['id'],0),verify))
    return finalize(registry,selected,prior,prior_report,parts,stamp,output)

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--sources',nargs='*'); parser.add_argument('--no-verify',action='store_true'); parser.add_argument('--validate',action='store_true'); args=parser.parse_args()
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
    if args.validate: validate_catalog(read(ROOT/'data/catalog.json',{})); return
    _,report=run(args.sources,not args.no_verify)
    if report['quality']['sources_succeeded']==0: raise SystemExit(1)

if __name__=='__main__': main()
