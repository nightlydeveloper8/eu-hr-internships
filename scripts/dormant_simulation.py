"""Deterministic offline planning for PP-49's 1,551 dormant sources.

No network, no scheduler integration and no changes to registry or holds.
"""
import argparse
import csv
import hashlib
import json
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from collector.weekly_discovery import EXCLUDED
from collector.workday import excluded_hosts

ROOT = Path(__file__).resolve().parents[1]
BASE_DATE = date(2026, 12, 16)


def load(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))


def blocked_host(host, blocked):
    return bool(host and any(host == x or host.endswith('.' + x) for x in blocked))


def segment(matrix, sources, coverage, companies, catalog, excluded):
    source_map={x['id']:x for x in sources}; cov={x['id']:x for x in coverage}; comp={x['id']:x for x in companies}
    jobs={}
    for job in catalog:
        jobs.setdefault(job.get('source_id'),[]).append(job)
    rows=[]
    for r in matrix:
        if r.get('status')!='disabled-after-14-empty-cycles' or r.get('company_hold')!='True' or not r.get('hold_commit','').startswith('fb6a6b0a'):
            continue
        s=source_map[r['source_id']]; c=comp.get(r['company_id'],{}); v=cov.get(r['source_id'],{})
        hosts=set(s.get('allowed_hosts',[]))
        for url in [s.get('career_url',''),*s.get('start_urls',[])]:
            h=urlsplit(url).hostname
            if h: hosts.add(h.lower())
        access_text=' '.join(str(x) for x in (v.get('error',''), v.get('page_errors',[]), c.get('website_check',{}),s.get('review_notes',''))).lower()
        reasons=[]
        if any(blocked_host(h,excluded) for h in hosts): reasons.append('excluded-host')
        if any(t in access_text for t in ('robots.txt disallow','robots disallow','robots.txt unavailable','robots.txt returned html','captcha','http error 403','http error 429','http 403','http 429','access review required')): reasons.append('access-or-technical-stop')
        # A partial report with errors is not a blanket legal exclusion. It is
        # nevertheless a review gate for the conservative conditional scenario.
        country=';'.join(s.get('target_countries',[]))
        exact=jobs.get(s['id'],[])
        last_hr=max((j.get('last_seen_at') or '' for j in exact),default='')
        rows.append({'source_id':s['id'],'company_id':r['company_id'],'adapter':s.get('adapter',''),
                     'countries':country,'last_observation':v.get('checked_at',''),
                     'last_success':v.get('checked_at','') if v.get('status') in ('ok','partial') and v.get('pages_read',0)>0 else '',
                     'last_hr_seen_catalog':last_hr,'historical_catalog_ids':int(r['historical_catalog_ids'] or 0),
                     'positive_staging':bool(r.get('staged_case_evidence')),
                     'inventory':('complete' if v.get('inventory_complete') is True else 'partial' if v.get('inventory_complete') is False else 'unknown'),
                     'coverage_status':v.get('status','unknown'),'error':str(v.get('error',''))[:300],
                     'external_or_access_flags':';'.join(reasons),'access_review':'unverified',
                     'operational_eligible':False, 'conditional_candidate':not bool(reasons),
                     'requests':v.get('requests'),'bytes':v.get('bytes_read'),'seconds':v.get('duration_seconds'),
                     'cost_checked_at':v.get('checked_at',''), 'seasonality':'unknown',
                     'evidence_insufficient':True})
    return sorted(rows,key=lambda x:x['source_id'])


def period(row, policy):
    if policy != 'adaptive': return int(policy)
    if row['historical_catalog_ids']>0: return 7
    if row['positive_staging']: return 14
    if row['seasonality']=='documented': return 30
    return 90


def simulate(rows, policy, budget, days=365):
    """Fair earliest-due-first; initial phases hash-stable, no outcome feedback.

    Evaluates capacity only. Repeated historical cost is an assumption; observations
    at future simulated dates and vacancy discovery are deliberately not inferred.
    """
    if budget < 1 or days < 1: raise ValueError('positive budget and horizon required')
    if policy=='current':
        return {'policy':policy,'budget':budget,'sources':len(rows),'visits':0,'coverage':0,'unknown_cost_visits':0,'gets':0,'bytes':0,'seconds':0,'peak_gets':0,'peak_bytes':0,'peak_seconds':0,'peak_sources':0,'mean_interval_days':None,'unobserved_opportunities':None}
    records=[]
    for row in rows:
        p=period(row,policy); phase=int(hashlib.sha256(row['source_id'].encode()).hexdigest()[:16],16)%p
        records.append({'row':row,'period':p,'due':phase,'last':None})
    visits=0; seen=set(); intervals=[]; unknown=0; totals=[0,0,0]; peaks=[0,0,0,0]
    for day in range(days):
        eligible=sorted((r for r in records if r['due']<=day),key=lambda r:(r['due'],r['row']['source_id']))[:budget]
        sums=[0,0,0]
        for rec in eligible:
            row=rec['row']; visits+=1; seen.add(row['source_id'])
            if rec['last'] is not None: intervals.append(day-rec['last'])
            rec['last']=day; rec['due']=day+rec['period']
            vals=[row['requests'],row['bytes'],row['seconds']]
            if any(not isinstance(v,(int,float)) or isinstance(v,bool) or v<0 for v in vals): unknown+=1
            for i,v in enumerate(vals):
                if isinstance(v,(int,float)) and not isinstance(v,bool) and v>=0: sums[i]+=v
        for i,v in enumerate(sums): totals[i]+=v; peaks[i]=max(peaks[i],v)
        peaks[3]=max(peaks[3],len(eligible))
    return {'policy':policy,'budget':budget,'sources':len(rows),'visits':visits,'coverage':len(seen),
            'unknown_cost_visits':unknown,'gets':round(totals[0],2),'bytes':round(totals[1],2),'seconds':round(totals[2],2),
            'peak_gets':round(peaks[0],2),'peak_bytes':round(peaks[1],2),'peak_seconds':round(peaks[2],2),'peak_sources':peaks[3],
            'mean_interval_days':round(sum(intervals)/len(intervals),2) if intervals else None,'unobserved_opportunities':None}


def write_csv(path, rows):
    if not rows: return
    with path.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n'); writer.writeheader(); writer.writerows(rows)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output-dir',type=Path,required=True);p.add_argument('--days',type=int,default=365); a=p.parse_args()
    with (ROOT/'docs/pp-49/hold-matrix.csv').open(encoding='utf-8',newline='') as f: matrix=list(csv.DictReader(f))
    blocked=EXCLUDED | excluded_hosts() | {x['host'] for x in load('data/workday-access-exclusions.json') if x.get('host')}
    rows=segment(matrix,load('data/sources.json'),load('data/coverage.json')['sources'],load('data/companies.json'),load('data/catalog.json')['jobs'],blocked)
    operational=[r for r in rows if r['operational_eligible']]
    conditional=[r for r in rows if r['conditional_candidate']]
    outcomes=[]
    for scope,sample in [('operational',operational),('conditional-review',conditional)]:
        for policy in ['current','7','14','30','60','90','adaptive']:
            for budget in (10,25,50):
                out=simulate(sample,policy,budget,a.days);out={'scenario':scope,'days':a.days,**out};outcomes.append(out)
    queue=sorted((r for r in conditional if r['historical_catalog_ids'] or r['positive_staging']),key=lambda r:(-(r['historical_catalog_ids']+(1 if r['positive_staging'] else 0))/max(1,r['requests'] if isinstance(r['requests'],(int,float)) else 99999),r['source_id']))[:20]
    a.output_dir.mkdir(parents=True,exist_ok=True)
    write_csv(a.output_dir/'segmentazione.csv',rows);write_csv(a.output_dir/'politiche.csv',outcomes);write_csv(a.output_dir/'coda-revisione.csv',queue)
    summary={'sources':len(rows),'operational':len(operational),'conditional_review':len(conditional),
             'flagged':len(rows)-len(conditional),'queue':len(queue),'coverage_status':dict(Counter(x['coverage_status'] for x in rows)),
             'inventory':dict(Counter(x['inventory'] for x in rows)),'adapters':dict(Counter(x['adapter'] for x in rows)),
             'countries':dict(Counter(x['countries'] or 'unknown' for x in rows)),
             'with_historical_ids':sum(bool(x['historical_catalog_ids']) for x in rows),
             'with_staging':sum(x['positive_staging'] for x in rows),'with_cost':sum(all(isinstance(x[k],(int,float)) and not isinstance(x[k],bool) for k in ('requests','bytes','seconds')) for x in rows)}
    (a.output_dir/'riepilogo.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False))

if __name__=='__main__':main()
