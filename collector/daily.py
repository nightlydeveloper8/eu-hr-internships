"""Provision every employer, collect in bounded parallel shards, merge once.

    python -m collector.daily provision
    python -m collector.daily collect --shard 0 --shards 8 --run-id manual-2026-11-06
    python -m collector.daily merge --inputs .staging/results --shards 8 --run-id manual-2026-11-06
"""
import argparse,copy,hashlib,json,logging,os,re,time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import datetime,timedelta,timezone
from pathlib import Path
from urllib.parse import urlsplit
from .pipeline import ROOT,read,write,now,process_source,finalize,deduplicate,validate_catalog,observation_time
from .classify import COUNTRIES,canonical_url
from .runtime import BudgetClient,PageCache,WorkdayRequestQueue
LOG=logging.getLogger(__name__)
MAX_SHARD_AGE=timedelta(hours=24)
MAX_SLOW_STATE_AGE=timedelta(hours=48)
CLOCK_SKEW=timedelta(minutes=5)

def collection_run_id(shards,run_id=None):
    value=run_id if run_id is not None else os.environ.get('COLLECTOR_RUN_ID')
    if value is None:
        if shards>1:raise ValueError('Multi-shard collection requires --run-id or COLLECTOR_RUN_ID')
        return None
    if not isinstance(value,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._:/-]{0,199}',value):
        raise ValueError('Invalid collector run ID')
    return value

def collection_time(value):
    try:
        result=datetime.fromisoformat(value.replace('Z','+00:00'))
        if result.tzinfo is None:raise ValueError('Timezone required')
        return result.astimezone(timezone.utc)
    except (AttributeError,TypeError,ValueError) as exc:
        raise ValueError('Invalid timezone-aware collection timestamp') from exc

def validate_shard_times(payload,clock,max_age=MAX_SHARD_AGE):
    started=collection_time(payload.get('started_at'));finished=collection_time(payload.get('finished_at'))
    if started>finished or started<clock-max_age or finished>clock+CLOCK_SKEW:
        raise ValueError('Expired, future or reversed shard timestamps; previous catalog retained')
    for part in payload.get('parts',[]):
        checked=collection_time(part.get('report',{}).get('checked_at'))
        if not started-CLOCK_SKEW<=checked<=finished+CLOCK_SKEW:
            raise ValueError('Source timestamp outside shard collection interval; previous catalog retained')
    return finished

def provision(companies,sources):
    """Idempotently attach an actual crawler to every unserved employer."""
    companies=copy.deepcopy(companies);sources=copy.deepcopy(sources)
    by_id={s['id']:s for s in sources}
    enabled_company_ids = {source.get('company_id') for source in sources if source.get('enabled')}
    for company in companies:
        # Explicit review hold: a disabled reviewed source must never cause an
        # enabled auto-universal fallback on the next daily provisioning run.
        # Activation requires removing the hold AND enabling the reviewed source
        # in a separately authorized change.
        if company.get('collection_activation_hold'):
            if company['id'] in enabled_company_ids or any(
                by_id[s].get('enabled') for s in company.get('source_ids', []) if s in by_id
            ):
                raise ValueError('Held employer has an enabled source: '+company['id'])
            continue
        active=[by_id[s] for s in company.get('source_ids',[]) if s in by_id and by_id[s].get('enabled')]
        if active:continue
        # A source-only agency rollback must not create a generic crawler.
        if any(by_id[s].get('collection_lot')=='IT-agenzie'
               and by_id[s].get('collection_activation_hold')
               for s in company.get('source_ids',[]) if s in by_id):
            continue
        starts=list(dict.fromkeys(canonical_url(u) for u in [company.get('career_url'),company.get('website_url')] if u))
        if not starts:raise ValueError('Employer has no public starting URL: '+company['id'])
        sid='auto-'+company['id']
        if sid in by_id:raise ValueError('Automatic source ID collision: '+sid)
        source=dict(id=sid,company_id=company['id'],employer=company['name'],adapter='universal-employer',enabled=True,start_urls=starts,career_url=company.get('career_url') or starts[0],allowed_hosts=sorted({urlsplit(u).hostname for u in starts}),target_countries=company.get('target_countries',[]),max_pages=70,max_requests=110,collection_seconds=120,max_navigation_depth=3,max_render_pages=4,permission_basis='Declared official website/career page and observed public recruiting links; robots checked at runtime; no authentication or challenge bypass',status='automatic-collection-pending')
        sources.append(source);by_id[sid]=source;company.setdefault('source_ids',[]).append(sid)
    return companies,sources

def provision_files():
    companies,sources=provision(read(ROOT/'data/companies.json',[]),read(ROOT/'data/sources.json',[]))
    write(ROOT/'data/companies.json',companies);write(ROOT/'data/sources.json',sources)
    return companies,sources

def shard_for(source_id,shards):return int(hashlib.sha256(source_id.encode()).hexdigest()[:12],16)%shards

def shared_collection_hosts(sources):
    """Keep the reviewed Gi Group feed and existing crawler on one runner."""
    return {
        host: (source['shared_host_shard_source'], source['collection_delay'])
        for source in sources if source.get('shared_host_shard_source')
        for host in source['allowed_hosts']
    }


def source_shard(source, shards, shared_hosts):
    for host in source.get('allowed_hosts', []):
        if host in shared_hosts:
            return shard_for(shared_hosts[host][0], shards)
    return shard_for(source['id'], shards)


def fingerprint(sources):return hashlib.sha256(json.dumps(sources,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def split_collection_sources(sources):
    enabled=[source for source in sources if source.get('enabled') and source.get('adapter') not in ('eures-search','workday')]
    slow_hosts={host for source in enabled if source.get('slow_collection_lane')
                for host in source['allowed_hosts']}
    regular, slow = [], []
    for source in enabled:
        lane = slow if slow_hosts.intersection(source.get('allowed_hosts',())) else regular
        lane.append(source)
    return regular, slow


def eures_sources(sources):
    return [source for source in sources if source.get('enabled') and source.get('adapter')=='eures-search']


def workday_sources(sources):
    return [source for source in sources if source.get('enabled') and source.get('adapter')=='workday']


def eures_rechecks(jobs, source_id, lookups, stamp, *, overdue_open_only=False):
    cutoff = collection_time(stamp) - timedelta(hours=36)
    candidates = []
    for job in jobs:
        if job['source_id'] != source_id or job['status'] not in ('open', 'unverified'):
            continue
        lookup = lookups.get(job['url'])
        observed = lookup or job.get('first_discovered_at') or job.get('last_seen_at')
        try:
            checked = collection_time(observed)
        except ValueError:
            checked = datetime.min.replace(tzinfo=timezone.utc)
        if overdue_open_only and (job['status'] != 'open' or checked >= cutoff):
            continue
        # Clear overdue work first, then verify new discoveries before the next publish.
        priority = 0 if checked < cutoff else 2 if lookup else 1
        # A completed lookup is not necessarily fresh publication evidence.
        # Within the overdue group protect open listings nearest to expiry.
        if priority == 0 and job['status'] == 'open':
            try:
                proof = collection_time((job.get('verification') or {}).get('checked_at'))
            except ValueError:
                proof = None
            if proof and proof < cutoff:
                priority = -2 if proof >= cutoff - timedelta(hours=12) else -1
                checked = proof
        candidates.append((priority, checked, job['url']))
    return list(dict.fromkeys(url for _, _, url in sorted(candidates)))


EURES_MAX_DURATION = timedelta(minutes=60)
EURES_SEARCH_SECONDS = 52 * 60
EURES_SEARCH_MAX_REQUESTS = 300
WORKDAY_MAX_DURATION = timedelta(minutes=125)
WORKDAY_RUN_SECONDS = 120 * 60
WORKDAY_SOURCE_SECONDS = 900
WORKDAY_REQUEST_LIMIT = 12


def carry_eures_evidence(part, previous, stamp):
    """Keep unimported observations from the preceding lane run."""
    report = part['report']
    older = previous['report']
    cutoff = collection_time(stamp) - MAX_SLOW_STATE_AGE
    fresh = {job['url']: job for job in part['jobs']}
    closed = set(report.get('verified_closed_urls', []))
    for job in previous['jobs']:
        if job['url'] not in closed and collection_time(job['last_seen_at']) > cutoff:
            fresh.setdefault(job['url'], job)
    old_closures = {
        url for url in older.get('verified_closed_urls', [])
        if url not in fresh and collection_time(
            older.get('lookup_checked_at', {}).get(url, older['checked_at'])) > cutoff
    }
    part['jobs'] = list(fresh.values())
    report['verified_closed_urls'] = sorted(closed | old_closures)


def eures_recheck_metrics(jobs, report, stamp):
    clock = collection_time(stamp)
    known = [job for job in jobs if job['source_id'] == report['id']
             and job['status'] in ('open', 'unverified')]
    lookups = report.get('lookup_checked_at', {})
    ages, overdue = [], 0
    for job in known:
        lookup = lookups.get(job['url'])
        age = (clock - collection_time(lookup)).total_seconds() if lookup else None
        if age is not None and age >= 0:
            ages.append(age)
        # An ID never looked up becomes overdue 36 hours after discovery.
        reference = age if age is not None else (
            clock - collection_time(job.get('first_discovered_at') or job['last_seen_at'])).total_seconds()
        overdue += job['status'] == 'open' and reference > 36 * 3600
    last_recheck = report.get('last_recheck_run', report)
    capacity = 2 * last_recheck.get('successful_rechecks', 0)
    if (clock - collection_time(last_recheck['checked_at'])) >= timedelta(hours=24):
        capacity = 0
    return dict(known=len(known), rechecked_24h=sum(age <= 86400 for age in ages),
                rechecked_48h=sum(age <= 172800 for age in ages),
                never_rechecked=len(known) - len(ages),
                oldest_hours=round(max(ages) / 3600, 2) if ages else None,
                overdue_open=overdue, estimated_daily_capacity=capacity,
                minimum_daily_capacity=len(known) * 0.6)


def rotation_ids():
    return set(read(ROOT/'data/universal-rotation.json', {}).get('source_ids', []))


def rotation_due(source, stamp, rotated, jobs, previous):
    """Keep every known non-closed vacancy and promoted source on daily checks."""
    sid = source['id']
    if sid not in rotated or source.get('adapter') != 'universal-employer':
        return True
    if previous.get(sid, {}).get('rotation_promoted'):
        return True
    if any((job.get('source_id') == sid or sid in job.get('duplicate_source_ids', []))
           and job.get('status') != 'closed' for job in jobs):
        return True
    return shard_for(sid, 7) == collection_time(stamp).date().toordinal() % 7


def collect_shard(shard=0,shards=8,workers=6,output=None,source_ids=None,seconds=None,run_id=None,slow_lane=False,eures_lane=False,eures_state=None,*,eures_mode='combined',workday_lane=False,workday_delay=10):
    if shards<1 or not 0<=shard<shards:raise ValueError('Invalid shard')
    run_id=collection_run_id(shards,run_id)
    companies,sources=provision_files()
    regular,slow=split_collection_sources(sources)
    if sum((slow_lane,eures_lane,workday_lane)) > 1:
        raise ValueError('Select one independent collection lane')
    if eures_mode != 'combined' and (not eures_lane or eures_mode not in ('recheck', 'search')):
        raise ValueError('Select the EURES lane for split EURES collection')
    if workday_lane and shards != 1:
        raise ValueError('Workday sources must share a single collection shard')
    enabled=workday_sources(sources) if workday_lane else eures_sources(sources) if eures_lane else slow if slow_lane else regular
    workday_queue = WorkdayRequestQueue(workday_delay, seconds=WORKDAY_RUN_SECONDS) if workday_lane else None
    if source_ids and set(source_ids)-{s['id'] for s in enabled}:raise ValueError('Unknown or disabled source IDs in collection lane: '+str(sorted(set(source_ids)-{s['id'] for s in enabled})))
    shared_hosts=shared_collection_hosts(enabled)
    selected=[s for s in enabled if source_shard(s,shards,shared_hosts)==shard and (not source_ids or s['id'] in source_ids)]
    from .employer_resolution import reviewed_source, validate_reviews
    selected_ids={s['id'] for s in selected}
    identity_reviews=[r for r in read(ROOT/'data/employer-identity-reviews.json',[])
                      if r.get('source_id') in selected_ids]
    validate_reviews(identity_reviews,selected)
    previous={r['id']:r for r in read(ROOT/'data/coverage.json',{}).get('sources',[])}
    counts={sid:r.get('collected',0) for sid,r in previous.items()}
    known={}
    known_titles={}
    open_urls={}
    listing_proofs={}
    stamp=now()
    jobs=read(ROOT/'data/catalog.json',{}).get('jobs',[])
    pending = {}
    if eures_lane:
        pending = {part['report']['id']: part for part in load_slow_parts(
            eures_state, enabled, {'sources': list(previous.values())}, collection_time(stamp),
            lane='EURES', max_duration=EURES_MAX_DURATION)}
    for job in jobs:
        if job.get('status')!='closed':
            if job.get('status')=='open' and job.get('verification',{}).get('state')=='verified':
                open_urls.setdefault(job['source_id'],set()).add(job['url'])
            if (job.get('status') == 'open' or job.get('link_status') == 'stale') and job.get('last_verified_at'):
                listing_proofs.setdefault(job['source_id'], {})[job['url']] = job['last_verified_at']
            known.setdefault(job['source_id'],[]).append(job['url'])
            known_titles.setdefault(job['source_id'],{})[job['url']]=job['title']
    # The replacement can prioritize a historical URL only if it appears in
    # its own inventory. Never expand host scope or carry verification proof.
    historical_known = {sid: tuple(urls) for sid, urls in known.items()}
    for source in enabled:
        if source.get('adapter') != 'sitemap-jobposting':
            continue
        for old in source.get('replaces_source_ids', []):
            if old == source['id']:
                continue
            for url in historical_known.get(old, ()):
                if urlsplit(url).scheme != 'https' or urlsplit(url).hostname not in source.get('allowed_hosts', []):
                    continue
                target = known.setdefault(source['id'], [])
                if url not in target:
                    target.append(url)
    rotated = rotation_ids()
    deferred = ([s for s in selected if not rotation_due(s, stamp, rotated, jobs, previous)]
                if not (slow_lane or eures_lane or workday_lane or source_ids) else [])
    regional={}
    for company in companies:
        research=[company[key] for key in ('friesland_research','groningen_research','drenthe_research','utrecht_research','flevoland_research') if company.get(key)]
        if research:
            priority=0 if any(r.get('size',{}).get('qualification')=='verified_50_plus' for r in research) else 1
            for sid in company.get('source_ids',[]):regional[sid]=min(regional.get(sid,2),priority)
    if workday_lane:
        # Stable rollout order; disabled sources are filtered before sorting.
        order = ('held-workday-iqvia', 'held-workday-pfizer', 'held-ie-eli-lilly-workday',
                 'held-workday-zebra', 'held-workday-hitachi', 'held-workday-stryker', 'held-workday-hp')
        rank = {source_id: index for index, source_id in enumerate(order)}
        selected.sort(key=lambda s: (rank.get(s['id'], len(rank)), s['id']))
    else:
        selected.sort(key=lambda s:(not s.get('slow_collection_lane'),regional.get(s['id'],2),s['id'] not in known,s['adapter']=='universal-employer',-counts.get(s['id'],0),s['id']))
    deferred_ids_for_shard = {s['id'] for s in deferred}
    due = [s for s in selected if s['id'] not in deferred_ids_for_shard]
    host_delays = {host: delay for host, (anchor, delay) in shared_hosts.items()
                   if shard_for(anchor, shards) == shard}
    if workday_queue is not None:
        workday_queue.host_delays.update(host_delays)
    else:
        BudgetClient.set_host_delays(host_delays)
    if slow_lane:
        for source in selected:
            if source.get('slow_collection_lane'):
                BudgetClient.set_host_delays({host:source.get('collection_delay',.5)
                                              for host in source['allowed_hosts']})
    parts=[]
    company_for={sid:c for c in companies for sid in c.get('source_ids',[])}
    def work(source):
        source=dict(reviewed_source(source,identity_reviews),known_job_urls=known.get(source['id'],[]),
                    known_job_titles=known_titles.get(source['id'],{}))
        if source['adapter'] == 'watched-vacancy':
            source['resume_watch'] = previous.get(source['id'], {}).get('resume_watch')
        if source['adapter'] == 'employer-sitemap' and not source.get('slow_collection_lane'):
            source['listing_proofs'] = listing_proofs.get(source['id'], {})
            source['published_check'] = previous.get(source['id'], {}).get('checked_at')
        if source.get('slow_collection_lane'):
            source['renewal_urls']=sorted(open_urls.get(source['id'],set()))
            source['expired_urls'] = [
                j['url'] for j in jobs if j['source_id'] == source['id']
                and j['status'] == 'unverified' and j.get('link_status') == 'stale'
                and 0 < observation_time({'last_verified_at': j.get('last_verified_at')})
                < observation_time({'last_seen_at': stamp}) - 48 * 3600
            ]
        if eures_lane:
            prior=previous.get(source['id'],{})
            pending_part = pending.get(source['id'], {})
            prior = pending_part.get('report', prior)
            lookups = prior.get('lookup_checked_at', {})
            queue = {job['url']: job for job in jobs if job['source_id'] == source['id']}
            queue.update({job['url']: job for job in pending_part.get('jobs', [])})
            closed_urls = set(prior.get('verified_closed_urls', []))
            priority = eures_rechecks(
                [job for url, job in queue.items() if url not in closed_urls],
                source['id'], lookups, stamp, overdue_open_only=eures_mode == 'search')
            source.update(priority_recheck_urls=priority,
                          historical_job_urls=list(queue),
                          lookup_checked_at=lookups, query_yield_history=prior.get('query_yield_history',[]),
                          query_cursor=prior.get('query_cursor'), eures_mode=eures_mode,
                          collection_stamp=stamp)
        started = time.monotonic()
        default_seconds = 180 if source['adapter'] in ('employer-sitemap','employer-index') else 120
        source_seconds = seconds or source.get('collection_seconds', default_seconds)
        request_limit = source.get('max_requests',180)
        if eures_lane and eures_mode == 'search':
            source_seconds = min(source_seconds, EURES_SEARCH_SECONDS)
            request_limit = min(request_limit, EURES_SEARCH_MAX_REQUESTS)
        if workday_queue is not None:
            source_seconds = seconds or source.get('collection_seconds',WORKDAY_SOURCE_SECONDS)
            request_limit = min(request_limit, WORKDAY_REQUEST_LIMIT)
        client = BudgetClient(seconds=source_seconds, max_requests=request_limit,
                              delay=source.get('collection_delay',.5), workday_queue=workday_queue)
        routes = None
        proofs = None
        if source['adapter'] in ('watched-vacancy','sf-rmk','employer-sitemap','sitemap-jobposting'):
            from .route_signals import RouteObserver
            routes = RouteObserver(source['id'], jobs)
            client.route_observer = routes
            if source['adapter'] in ('employer-sitemap','sitemap-jobposting'):
                from .sitemap_forms import SitemapProofs
                proofs = SitemapProofs(routes.targets, stamp)
                routes.sitemap_proofs = proofs
        client.reuse_last_get=bool(source.get('slow_collection_lane'))
        if source.get('retry_transient_reads'):
            client.retry_hosts=frozenset(source['allowed_hosts'])
        part=process_source(source,client,stamp,counts.get(source['id'],0),cache=PageCache(source['id']))
        if (part['report']['status']=='failed' and source['adapter'] not in ('universal-employer','sf-rmk','sitemap-jobposting','workday','traffit','softgarden','homerun','teamtailor','watched-vacancy')
                and not (source.get('italian_agency_slug_triage') or source.get('agency_slug_country'))
                and source.get('source_kind')!='public-employment-service' and client.remaining()>15):
            c=company_for.get(source['id'],{});starts=list(dict.fromkeys(u for u in [source.get('career_url'),c.get('website_url')] if u))
            if starts:
                fallback=dict(source,adapter='universal-employer',start_urls=starts,max_pages=60,max_navigation_depth=3,max_render_pages=4,allowed_hosts=sorted(set(source['allowed_hosts'])|{urlsplit(u).hostname for u in starts}))
                primary_error=part['report'].get('error');part=process_source(fallback,client,stamp,verify=True,cache=PageCache(source['id']))
                part['report'].update(primary_adapter=source['adapter'],primary_error=primary_error)
        report=part['report']
        if proofs and not report.get('primary_adapter') and report.get('status') in ('ok','partial'):
            report['sitemap_forms_confirmed'] = proofs.apply(source, part['jobs'])
        if routes and routes.targets:
            report['route_candidates'] = dict(targets=len(routes.targets), observations=routes.results)
        if source['id'] in rotated and (previous.get(source['id'], {}).get('rotation_promoted') or any(j.get('internship_type') == 'internship' for j in part['jobs'])):
            report['rotation_promoted'] = True
        report.update(duration_seconds=round(time.monotonic()-started,2),requests=client.requests,bytes_read=client.bytes,shard=shard)
        # Report the saved same-host attempts only when a rate limit occurred.
        # They are local early exits, not successful HTTP reads or new vacancies.
        if client.retry_hosts or client.retry_outcomes:report['retry_outcomes']=dict(client.retry_outcomes)
        if client.rate_limited_skips:report['rate_limited_skips']=client.rate_limited_skips
        if workday_queue is not None:report['http_429']=client.http_statuses[429]
        if eures_lane:
            if report['status'] == 'failed':
                report.update(lookup_checked_at=lookups, query_yield_history=source['query_yield_history'],
                              query_cursor=source['query_cursor'], eures_mode=eures_mode)
            if eures_mode == 'search' or report['status'] == 'failed':
                last_recheck = prior.get('last_recheck_run')
                if last_recheck is None and 'successful_rechecks' in prior and prior.get('eures_mode') != 'search':
                    last_recheck = dict(checked_at=prior['checked_at'], successful_rechecks=prior['successful_rechecks'])
                if last_recheck is not None:
                    report['last_recheck_run'] = last_recheck
            for job in part['jobs']:
                earlier = queue.get(job['url'], {}).get('first_discovered_at')
                if earlier:
                    job['first_discovered_at'] = earlier
            report['open_observations'] = sum(job['status'] == 'open' for job in part['jobs'])
            if source['id'] in pending:
                carry_eures_evidence(part, pending[source['id']], stamp)
            observed = dict(queue)
            observed.update({job['url']: job for job in part['jobs']})
            for url in report.get('verified_closed_urls', []):
                observed.pop(url, None)
            report['recheck_coverage'] = eures_recheck_metrics(observed.values(), report, now())
        return part
    output = output or ROOT/'.staging/results'/('shard-'+str(shard)+'.json')
    payload = dict(schema_version=1,run_id=run_id,shard=shard,shards=shards,registry_fingerprint=fingerprint(enabled),
                   started_at=stamp,expected_source_ids=sorted(s['id'] for s in selected),parts=parts)

    def failed_part(source, error, **details):
        return dict(report=dict(id=source['id'],employer=source['employer'],adapter=source['adapter'],
                                checked_at=stamp,status='failed',error=str(error)[:400],**details),
                    jobs=[],closure_eligible=[])

    def checkpoint():
        payload.update(finished_at=now(),complete=len(parts)==len(selected))
        write(output,payload)

    def collect_part(source, result):
        try:
            part = result()
        except Exception as exc:
            part = failed_part(source, exc)
        if previous.get(source['id'], {}).get('rotation_promoted'):
            part['report']['rotation_promoted'] = True
        parts.append(part)
        LOG.info('Shard %s: %s/%s employers; %s %s; %s HR matches',shard,len(parts),len(selected),
                 source['employer'],part['report']['status'],len(part['jobs']))
        # A killed runner leaves a diagnostic checkpoint without publishing a catalog.
        checkpoint()

    for source in deferred:
        parts.append(dict(report=dict(id=source['id'], employer=source['employer'], adapter=source['adapter'], checked_at=stamp, status='deferred'), jobs=[], closure_eligible=[]))
    if deferred:
        checkpoint()

    if workday_queue is not None:
        for source in due:
            if workday_queue.circuit_open:
                # Preserve the expected source assignments without collecting or closing vacancies.
                parts.append(failed_part(source, 'Workday circuit breaker open',
                                         access_state='not-attempted',requests=0,bytes_read=0,http_429=0))
                continue
            collect_part(source, lambda: work(source))
        summary = workday_queue.summary(host for source in selected for host in source['allowed_hosts'])
        payload['workday_summary'] = summary
        LOG.info('Workday lane summary: %s', json.dumps(summary, sort_keys=True))
        checkpoint()
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures={pool.submit(work,s):s for s in due}
            for future in as_completed(futures):
                collect_part(futures[future],future.result)
        if not due:
            checkpoint()
    return payload

def employer_report(companies,sources,parts,stamp,catalog_jobs=None):
    unique_matches=Counter(j['source_id'] for j in (catalog_jobs if catalog_jobs is not None else deduplicate([j for p in parts for j in p.get('jobs',[])])) if j.get('status')!='closed')
    reports={p['report']['id']:p['report'] for p in parts};enabled={s['id'] for s in sources if s.get('enabled')};rows=[]
    for c in companies:
        ids=sorted(enabled.intersection(c['source_ids']));runs=[reports[i] for i in ids if i in reports]
        if any(r['status']=='deferred' for r in runs):state='deferred'
        elif len(runs)!=len(ids) or not ids:state='not-attempted'
        elif all(r['status']=='ok' for r in runs):state='collected' if any(r.get('collected',0) for r in runs) else 'verified-empty'
        elif any(r.get('records_inspected',0) for r in runs):state='partial'
        elif any(r['status']=='partial' for r in runs):state='discovery-incomplete'
        else:state='blocked-or-failed'
        rows.append(dict(company_id=c['id'],name=c['name'],candidate_countries=c.get('target_countries',[]),state=state,source_ids=ids,attempted=len(runs)==len(ids) and bool(ids) and state!='deferred',checked_at=max((r['checked_at'] for r in runs if r['status']!='deferred'),default=None),public_job_records=sum(r.get('records_inspected',0) for r in runs),matching_hr_positions=sum(unique_matches[sid] for sid in ids),pages_read=sum(r.get('pages_read',0) for r in runs),pending_urls=sum(r.get('pending_urls',0) for r in runs),errors=[dict(source_id=r['id'],error=r.get('error') or str(r.get('page_errors',[])[:3])) for r in runs if r.get('error') or r.get('page_errors')],next_attempt='next scheduled rotation day' if state=='deferred' else 'next daily run'))
    summary=dict(Counter(r['state'] for r in rows));summary.update(companies=len(companies),configured=sum(bool(enabled.intersection(c['source_ids'])) for c in companies),attempted=sum(r['attempted'] for r in rows))
    countries=[dict(code=code,name=name,companies_identified=sum(code in r['candidate_countries'] for r in rows),states=dict(Counter(r['state'] for r in rows if code in r['candidate_countries']))) for code,name in COUNTRIES.items()]
    return dict(generated_at=stamp,exhaustive=False,summary=summary,country_counting='Candidate country membership; multi-country employers counted once per country. Actual job locations require published evidence.',countries=countries,employers=rows)

def load_slow_parts(path,sources,prior_report,clock,*,lane='slow-host',max_duration=timedelta(0)):
    """Consume an independent snapshot at most once, without gating publish."""
    if path is None or not path.is_file():
        return []
    expected={source['id'] for source in sources}
    previous={report['id']:report for report in prior_report.get('sources',[])}
    try:
        payload=read(path,{})
        if (payload['schema_version']!=1 or payload['shards']!=1 or payload['shard']!=0
                or not payload['complete'] or payload['registry_fingerprint']!=fingerprint(sources)):
            raise ValueError('Wrong schema, incomplete state or changed source registry')
        finished = validate_shard_times(payload,clock,MAX_SLOW_STATE_AGE+max_duration)
        if clock-finished >= MAX_SLOW_STATE_AGE:
            raise ValueError('Snapshot is at least 48 hours old')
        parts=payload['parts']
        ids=[part['report']['id'] for part in parts]
        if len(ids)!=len(expected) or set(ids)!=expected:
            raise ValueError('Independent source assignments do not match')
        accepted=[]
        for part in parts:
            report=part['report']
            last=previous.get(report['id'],{}).get('checked_at')
            if last and collection_time(report['checked_at'])<=collection_time(last):
                continue
            if any(job['source_id']!=report['id'] for job in part['jobs']):
                raise ValueError('Unexpected source in independent vacancy')
            validate_catalog(dict(schema_version=1,countries=COUNTRIES,jobs=part['jobs']))
            # Independent snapshots provide positive observations and explicit
            # closures. Regular absence accounting uses synchronous inventories.
            accepted.append(dict(part,closure_eligible=[]))
        return accepted
    except (OSError,ValueError,KeyError,TypeError,AttributeError,AssertionError) as exc:
        LOG.warning('Ignoring unavailable %s state: %s',lane,exc)
        return []


def merge(inputs,shards=8,output=ROOT/'data',run_id=None,slow_state=None,eures_state=None,*,workday_state=None):
    if shards<1:raise ValueError('Invalid shard count')
    run_id=collection_run_id(shards,run_id);clock=collection_time(now());finished_times=[]
    companies,sources=provision_files()
    enabled,slow=split_collection_sources(sources)
    expected={s['id'] for s in enabled};seen=set();parts=[]
    shared_hosts=shared_collection_hosts(enabled)
    rotated=rotation_ids()
    prior_jobs=read(output/'catalog.json', {'jobs': []}).get('jobs', [])
    prior_sources={r['id']:r for r in read(output/'coverage.json', {}).get('sources', [])}
    for i in range(shards):
        files=list(Path(inputs).rglob('shard-'+str(i)+'.json'))
        if len(files)!=1:raise ValueError('Expected exactly one result for shard '+str(i))
        p=read(files[0],{})
        if p.get('run_id')!=run_id:raise ValueError('Shard belongs to another collection run; previous catalog retained')
        finished_times.append(validate_shard_times(p,clock))
        if p.get('shard')!=i or p.get('shards')!=shards or not p.get('complete') or p.get('registry_fingerprint')!=fingerprint(enabled):raise ValueError('Incomplete/stale shard '+str(i)+'; previous catalog retained')
        assigned={s['id'] for s in enabled if source_shard(s,shards,shared_hosts)==i}
        ids=[part['report']['id'] for part in p['parts']]
        if set(ids)!=assigned or len(ids)!=len(set(ids)) or set(ids)&seen:raise ValueError('Missing, duplicate or unexpected employer results in shard '+str(i))
        for part in p['parts']:
            if part['report'].get('status') == 'deferred':
                source=next(s for s in enabled if s['id']==part['report']['id'])
                if part.get('jobs') or part.get('closure_eligible') or rotation_due(source, p['started_at'], rotated, prior_jobs, prior_sources):
                    raise ValueError('Invalid deferred source; previous catalog retained')
        seen.update(ids);parts.extend(p['parts'])
    if seen!=expected:raise ValueError('Every regular source must be attempted before publishing')
    stamp=max(finished_times).isoformat()
    prior_report=read(output/'coverage.json',{})
    parts.extend(load_slow_parts(slow_state,slow,prior_report,collection_time(stamp)))
    eures=eures_sources(sources)
    parts.extend(load_slow_parts(eures_state,eures,prior_report,collection_time(stamp),lane='EURES',max_duration=EURES_MAX_DURATION))
    workday=workday_sources(sources)
    parts.extend(load_slow_parts(workday_state,workday,prior_report,collection_time(stamp),lane='Workday',max_duration=WORKDAY_MAX_DURATION))
    deferred_ids={p['report']['id'] for p in parts if p['report'].get('status')=='deferred'}
    observed_parts=[p for p in parts if p['report'].get('status')!='deferred']
    result,coverage=finalize(sources,[s for s in enabled+slow+eures+workday if s['id'] not in deferred_ids],read(output/'catalog.json',{'jobs':[]}),prior_report,observed_parts,stamp,output)
    for report in coverage.get('sources', []):
        if report['id'] in rotated:
            report['rotation_deferred'] = report['id'] in deferred_ids
    from .watch_capacity import update
    update(output, coverage, prior_report)
    write(output/'coverage.json', coverage)
    eures_ids = {source['id'] for source in eures}
    if eures_ids:
        for report in coverage['sources']:
            if report['id'] in eures_ids:
                report['recheck_coverage'] = eures_recheck_metrics(result['jobs'], report, stamp)
        write(output/'coverage.json', coverage)
    employers=employer_report(companies,sources,parts,stamp,result['jobs'])
    write(output/'employer-collection.json',employers)
    LOG.info('All-employer collection: %s',employers['summary']);return result,coverage,employers

def main():
    p=argparse.ArgumentParser();p.add_argument('command',choices=['provision','collect','merge']);p.add_argument('--shard',type=int,default=0);p.add_argument('--shards',type=int,default=8);p.add_argument('--workers',type=int,default=6);p.add_argument('--output',type=Path);p.add_argument('--inputs',type=Path,default=ROOT/'.staging/results');p.add_argument('--sources',nargs='+');p.add_argument('--seconds',type=int);p.add_argument('--slow-lane',action='store_true',help='Collect only independently scheduled slow hosts');p.add_argument('--slow-state',type=Path,help='Optional independent snapshot to merge');p.add_argument('--run-id',help='Shared ID for this collection run; defaults to COLLECTOR_RUN_ID')
    p.add_argument('--eures-lane',action='store_true');p.add_argument('--eures-state',type=Path)
    p.add_argument('--eures-mode', choices=('recheck', 'search'), default='combined')
    p.add_argument('--workday-lane',action='store_true');p.add_argument('--workday-state',type=Path)
    p.add_argument('--workday-delay',type=float,default=10);a=p.parse_args()
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
    if a.command=='provision':
        c,s=provision_files();print(len(c),'employers;',sum(x.get('enabled',False) for x in s),'active collectors')
    elif a.command=='collect':collect_shard(a.shard,a.shards,a.workers,a.output,a.sources,a.seconds,a.run_id,slow_lane=a.slow_lane,eures_lane=a.eures_lane,eures_state=a.eures_state,eures_mode=a.eures_mode,workday_lane=a.workday_lane,workday_delay=a.workday_delay)
    else:merge(a.inputs,a.shards,a.output or ROOT/'data',a.run_id,slow_state=a.slow_state,eures_state=a.eures_state,workday_state=a.workday_state)
if __name__=='__main__':main()
