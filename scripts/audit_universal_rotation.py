"""Reconstruct the dated December 2026 audit from locally available Git history."""
import argparse,json,subprocess,collections,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
run=lambda *args:subprocess.check_output(args,stderr=subprocess.DEVNULL,cwd=ROOT)
sources=json.loads((ROOT/'data/sources.json').read_text()); active={x['id']:x for x in sources if x.get('enabled') and x.get('adapter')=='universal-employer'}
commits=run('git','log','--since=2026-10-05','--format=%H','--','data/coverage.json').decode().splitlines(); hist={i:{} for i in active}; opened={i:{} for i in active}
for sha in commits:
 for name in ['coverage','catalog']:
  try: d=json.loads(run('git','show',f'{sha}:data/{name}.json'))
  except (subprocess.CalledProcessError,ValueError):continue
  if name=='coverage':
   for r in d.get('sources',[]):
    if r['id'] in active and r.get('adapter')=='universal-employer' and r.get('checked_at','') >= '2026-11-04': hist[r['id']][r.get('checked_at')]=r
  else:
   for j in d.get('jobs',[]):
    if j['source_id'] in active and j.get('internship_type')=='internship' and j.get('status')=='open':
     opened[j['source_id']][j['id']]=max(opened[j['source_id']].get(j['id'],''),j.get('last_verified_at') or j.get('last_seen_at') or '')
rows=[]
for i in sorted(active):
 a=list(hist[i].values()); errs=collections.Counter();
 for x in a:
  messages=[x.get('error','')]+[p.get('error','') for p in x.get('page_errors',[]) if isinstance(p,dict)]
  kinds=set()
  for m in messages:
   m=m.lower()
   for k,p in [('robots',r'robots'),('403',r'\b403\b'),('404',r'\b404\b'),('429',r'\b429\b'),('timeout',r'timeout|timed out')]:
    if re.search(p,m):kinds.add(k)
  errs.update(kinds)
 n=len(a); samples=[x for x in a if isinstance(x.get('duration_seconds'),(int,float)) and isinstance(x.get('requests'),(int,float))]; m=len(samples)
 rows.append(dict(id=i,observations=n,last_check=max((x.get('checked_at','') for x in a),default=None),hr_records=sum(x.get('collected',0) for x in a),open_ids=len(opened[i]),last_open=max(opened[i].values(),default=None),mean_seconds=round(sum(x['duration_seconds'] for x in samples)/m,2) if m else None,mean_gets=round(sum(x['requests'] for x in samples)/m,2) if m else None,cost_samples=m,errors=dict(errs),failed=sum(x.get('status')=='failed' for x in a),partial=sum(x.get('status')=='partial' for x in a)))
print(json.dumps({'baseline':run('git','rev-parse','HEAD').decode().strip(),'commits':len(commits),'sources':len(rows),'rows':rows},ensure_ascii=False,indent=2))
