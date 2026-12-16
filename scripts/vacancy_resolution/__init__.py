"""Offline resolution of external vacancy leads; no network and no production writes."""
from __future__ import annotations
import argparse, csv, json, os, re
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from collector.classify import fold
from collector.verification import verified_job
from scripts.discovery_registry import ROOT, ats_identity, canon, host_excluded
from scripts.source_discovery.identity import Registry, loose_name
from .dimensions import assess, deduplicate, QUEUES
from .personio import parse as parse_personio, reconcile as reconcile_personio

FIELDS = ('company','title','city','region','country','discovery_platform','discovery_url','official_vacancy_url','official_careers_url','original_job_id','ats','inventory_url','publication_date','deadline','student_evidence','hr_evidence','application_evidence','classification','access_review_status','source_evidence','checked_at')
CATEGORIES = ('existing-open','existing-unverified','historical-closed','new-active-source','new-inactive-source','new-supported-ats','new-unsupported-ats','official-source-needed','access-review','excluded','possible-duplicate','insufficient-evidence')

def title_key(value):
    value = fold(str(value or '')).lower()
    for pat, replacement in [(r'\b(ressources humaines|human resources|human resource|personalwesen|personeelszaken|risorse umane)\b',' hr '), (r'\b(stagiair|stagiaire|praktikant|praktikantin|internship|intern|praktikum|stage|tirocinio)\b',' intern ')]:
        value = re.sub(pat, replacement, value)
    return ' '.join(re.findall(r'[a-z0-9]+', value))

def host(url):
    try: return (urlsplit(canon(url) or '').hostname or '').lower()
    except ValueError: return ''

def read_input(path):
    path = Path(path)
    if path.suffix.lower() == '.csv':
        with path.open(encoding='utf-8-sig', newline='') as f: rows = list(csv.DictReader(f))
    else:
        data = json.loads(path.read_text(encoding='utf-8-sig'))
        rows = data if isinstance(data, list) else data.get('candidates', data.get('vacancies', []))
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows): raise ValueError('Expected a list of objects')
    return [{k: str(r.get(k) or '').strip() for k in FIELDS} for r in rows]

def official_urls(row):
    return [u for k in ('official_vacancy_url','official_careers_url','inventory_url') if (u := canon(row.get(k)))]

def vac_key(url):
    """Only ATS-specific paths containing an extracted ID are vacancy keys."""
    info = ats_identity(url) if url else None
    if info and info['adapter'] == 'personio-xml' and not parse_personio(url): return None
    return (info['ns'], str(info['vid']).lower()) if info and info.get('vid') else None

def as_date(value):
    try: return date.fromisoformat(value[:10])
    except (ValueError,TypeError): return None

class Resolver:
    def __init__(self, sources, companies, jobs, discovery, registry, as_of):
        self.sources = {s['id']: s for s in sources}
        self.companies = list(companies)
        self.jobs, self.discovery, self.reg, self.as_of = jobs, discovery, registry, as_of
        self.urls, self.ids = {}, {}
        for job in jobs:
            for u in [job.get('url'), job.get('apply_url')] + [a for a in job.get('identity_aliases', []) if str(a).startswith('https://')]:
                if canon(u): self.urls.setdefault(canon(u), []).append(job)
                if vac_key(u): self.ids.setdefault(vac_key(u), []).append(job)
        self.supported = set(registry.supported)

    def resolve(self, row):
        urls = official_urls(row)
        raw_vacancy = row.get('official_vacancy_url') or ''
        personio = reconcile_personio(row, self.companies, self.sources, self.jobs)
        try: personio_host = '.jobs.personio.' in (urlsplit(raw_vacancy).hostname or '').lower()
        except ValueError: personio_host = True
        invalid_personio = personio_host and parse_personio(raw_vacancy) is None
        vacancy = None if invalid_personio else canon(raw_vacancy)
        channels = {i['ns'] for u in urls if (i := ats_identity(u)) and i['adapter'] != 'own-site'}
        hosts = {host(u) for u in urls} - {''}
        match = self.reg.resolve([row['company']] if row['company'] else [], hosts, channels)
        exclusion = self.reg.exclusion(hosts, channels, [row['company']] if row['company'] else [], [row['country']] if row['country'] else [])
        source_ids = match['source_ids'] if match['level'] == 'confirmed' and not match['conflict'] else []
        source_block = self.reg.source_exclusion(source_ids)
        known_inv = []
        for key, inv in self.discovery.get('inventories', {}).items():
            if canon(inv.get('url')) in urls: known_inv.append(key)
        exact = {}
        if vacancy and personio['state'] != 'conflicting-original-id':
            for job in self.urls.get(vacancy, []): exact[job['id']] = job
            key = vac_key(vacancy)
            if key:
                for job in self.ids.get(key, []): exact[job['id']] = job
        uncertain_exact = []
        # Original IDs are scoped to a confirmed source, never global.
        original = row.get('original_job_id','').strip().lower()
        if original and source_ids and not invalid_personio and personio['state'] != 'conflicting-original-id':
            for job in self.jobs:
                if job.get('source_id') in source_ids and original in {str(job.get(k) or '').lower() for k in ('external_id','source_posting_id')}:
                    exact[job['id']] = job
        if personio['state'] in ('ambiguous-tenant-or-company', 'tenant-owner-name-conflict'):
            uncertain_exact = list(exact)
            exact.clear()
        likely = []
        if row['company'] and row['title']:
            for job in self.jobs:
                if loose_name(row['company']) != loose_name(job.get('employer')) and job.get('source_id') not in match['source_ids']: continue
                if title_key(row['title']) != title_key(job.get('title')): continue
                if row['country'] and job.get('country') and row['country'].casefold() != str(job['country']).casefold(): continue
                if row['city'] and job.get('city') and fold(row['city']).lower() != fold(str(job['city'])).lower(): continue
                likely.append(job['id'])
        # Broader review-only hints; shared location and two title tokens do not prove identity.
        hints = []
        if row['company'] and row['title'] and row['city']:
            wanted = set(title_key(row['title']).split())
            for job in self.jobs:
                same_company = loose_name(row['company']) == loose_name(job.get('employer')) or job.get('source_id') in match['source_ids']
                city = fold(row['city']).lower(); other_city = fold(str(job.get('city') or '')).lower()
                if not same_company or not other_city or len(city) < 3 or not (city in other_city or other_city in city): continue
                if row['country'] and job.get('country') and row['country'].casefold() != str(job['country']).casefold(): continue
                if len(wanted & set(title_key(job.get('title')).split())) >= 2: hints.append(job['id'])
        hints.extend(personio['possible_catalog_ids'])
        hints.extend(uncertain_exact)
        # Discovery observations are hints only: their IDs are not trusted as catalog identity.
        company_hits = []
        if row['company']:
            for key, item in self.discovery.get('companies', {}).items():
                if any(loose_name(row['company']) == loose_name(n) for n in [item.get('name')] + list(item.get('aliases') or []) if n): company_hits.append(key)
        registry_hits = []
        for key, item in self.discovery.get('vacancies', {}).items():
            if vacancy and (vacancy in {canon(u) for u in item.get('urls', [])} or 'url:' + vacancy in item.get('keys', [])): registry_hits.append(key)
        status = row.get('access_review_status','').lower()
        source_status = (source_block or {}).get('kind')
        if exclusion and exclusion['kind'] == 'exclusion' or source_status == 'exclusion' or status in ('excluded','disallowed','unauthorized','not-authorized'):
            category = 'excluded'
        elif exclusion or source_block or status in ('review','review-required','access-review-required','unreadable','blocked'):
            category = 'access-review'
        elif len(exact) > 1:
            category = 'possible-duplicate'
        elif exact:
            job = next(iter(exact.values()))
            if job.get('status') == 'closed': category = 'historical-closed'
            elif job.get('status') == 'open' and verified_job(job, self.as_of.isoformat() + 'T23:59:59+00:00'): category = 'existing-open'
            else: category = 'existing-unverified'
        elif likely or hints or registry_hits or match.get('conflict') or personio['company_evidence_matches'] or personio['state'] in ('ambiguous-tenant-or-company', 'tenant-owner-name-conflict', 'conflicting-original-id') or invalid_personio:
            category = 'possible-duplicate'
        elif not row['company'] or not row['title']:
            category = 'insufficient-evidence'
        elif source_ids:
            category = 'new-active-source' if any(self.sources[s].get('enabled') for s in source_ids if s in self.sources) else 'new-inactive-source'
        elif not urls:
            category = 'official-source-needed'
        elif not row['source_evidence']:
            category = 'access-review'
        else:
            detected = [ats_identity(u) for u in urls]
            adapters = {i['adapter'] for i in detected if i and i['adapter'] != 'own-site'}
            if 'access-review' in adapters: category = 'access-review'
            elif adapters: category = 'new-supported-ats' if adapters & self.supported else 'new-unsupported-ats'
            elif row['ats']: category = 'access-review'
            else: category = 'access-review'
        # Fixed, visible heuristic; unknown is zero rather than positive evidence.
        pub = as_date(row['publication_date']) or as_date(row['checked_at'])
        age = (self.as_of - pub).days if pub else None
        components = {'hr_evidence': 15 if row['hr_evidence'] else 0, 'student_evidence': 15 if row['student_evidence'] else 0,
            'freshness': 10 if age is not None and 0 <= age <= 30 else 0,
            'uniqueness': 10 if not exact and not likely and not hints and not registry_hits and not match.get('conflict') else 0,
            'inventory': 10 if row['inventory_url'] or known_inv else 0,
            'adapter': 10 if any((ats_identity(u) or {}).get('adapter') in self.supported for u in urls) else 0,
            'geography': 10 if row['country'].upper() == 'NL' else 0,
            'verification_cost': 10 if source_ids else 5 if urls else 0}
        result = {'input': row, 'category': category, 'priority': sum(components.values()), 'score_components': components,
            'identity': match, 'catalog_exact_ids': sorted(exact), 'catalog_possible_ids': sorted((set(likely) | set(hints)) - set(exact)),
            'discovery_vacancy_ids': sorted(registry_hits), 'discovery_company_ids': sorted(company_hits), 'known_inventory_ids': sorted(known_inv),
            'blocking_evidence': exclusion or source_block, 'personio_reconciliation': personio, 'verified_by_resolution': False, 'access_granted': False}
        result['dimensions'] = assess(row, result, self.as_of, self.supported)
        personio['company_registry_state'] = 'possible-known' if personio['company_candidates'] else 'unresolved-not-proof-of-new-company'
        personio['vacancy_registry_state'] = ('catalog-exact' if result['catalog_exact_ids'] else 'catalog-possible' if personio['possible_catalog_ids'] or uncertain_exact else 'known-company-evidence' if personio['company_evidence_matches'] else 'unresolved')
        if source_ids:
            matched_sources = [self.sources[s] for s in source_ids if s in self.sources]
            states = {bool(source.get('enabled')) for source in matched_sources}
            result['dimensions']['source_state'] = 'mixed-active-inactive' if len(states) > 1 else 'active' if True in states else 'inactive'
            result['dimensions']['source_records'] = [dict(id=source['id'], enabled=source.get('enabled'), status=source.get('status'), access_review=source.get('access_review')) for source in matched_sources]
        if personio['source_candidates']:
            result['dimensions']['registered_source_candidates'] = personio['source_candidates']
            result['dimensions']['registered_source_candidate_state'] = 'hold' if personio['activation_hold'] else 'ambiguous' if personio['registered_source_enabled'] is None else 'active' if personio['registered_source_enabled'] else 'inactive'
            if personio['activation_hold']:
                result['dimensions']['queues'] = sorted((set(result['dimensions']['queues']) - {'vacancy-current-verification'}) | {'access-review', 'inactive-reassessment'})
        result['source_category'] = category
        if result['dimensions']['temporal_state'] in ('closed-reported', 'deadline-passed', 'catalog-closed') and category != 'excluded':
            result['category'] = 'historical-closed'
        return result

def load_resolver(root=ROOT, as_of=None):
    def load(p): return json.loads((root / p).read_text())
    return Resolver(load('data/sources.json'), load('data/companies.json'), load('data/catalog.json')['jobs'],
        load('discovery-registry/registry.json'), Registry.load(root=root, directory=root / 'discovery-registry'), as_of or date.today())

def run(rows, resolver):
    output = [resolver.resolve(r) for r in rows]
    return sorted(output, key=lambda x: (-x['priority'], x['input']['company'], x['input']['title']))

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input'); ap.add_argument('--json', required=True); ap.add_argument('--csv', required=True); ap.add_argument('--as-of', required=True); ap.add_argument('--pp30'); ap.add_argument('--pp16'); ap.add_argument('--queues-dir')
    a = ap.parse_args(); result = run(read_input(a.input), load_resolver(as_of=date.fromisoformat(a.as_of)))
    groups = deduplicate(result)
    Path(a.json).write_text(json.dumps({'format':'pp40-queue/2','as_of':a.as_of,'candidates':result,'groups':groups}, ensure_ascii=False, indent=2)+'\n')
    if a.queues_dir:
        out = Path(a.queues_dir); out.mkdir(parents=True, exist_ok=True, mode=0o700)
        for queue in QUEUES:
            selected = [g for g in groups if queue in g['queues']]
            jp = out / (queue + '.json')
            jp.write_text(json.dumps({'as_of':a.as_of,'queue':queue,'groups':selected}, ensure_ascii=False, indent=2)+'\n'); os.chmod(jp, 0o600)
            cp = out / (queue + '.csv')
            with cp.open('w', encoding='utf-8', newline='') as f:
                w = csv.DictWriter(f, fieldnames=['group_id','company','title','priority','member_count','temporal_state','access_review','conflict_with_input'], lineterminator='\n'); w.writeheader()
                for g in selected:
                    m = g['members'][0]; d = m['dimensions']; w.writerow(dict(group_id=g['group_id'], company=m['input']['company'], title=m['input']['title'], priority=m['priority'], member_count=len(g['members']), temporal_state=d['temporal_state'], access_review=d['access_review'], conflict_with_input=g['conflict_with_input']))
            os.chmod(cp, 0o600)
    with open(a.csv,'w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f, lineterminator='\n', fieldnames=['category','priority','company','title','country','catalog_exact_ids','catalog_possible_ids','score_components']); w.writeheader()
        for x in result: w.writerow(dict(category=x['category'], priority=x['priority'], company=x['input']['company'], title=x['input']['title'], country=x['input']['country'], catalog_exact_ids=';'.join(x['catalog_exact_ids']), catalog_possible_ids=';'.join(x['catalog_possible_ids']), score_components=json.dumps(x['score_components'],sort_keys=True)))
    if a.pp30:
        drafts = []
        for x in result:
            row = x['input']; urls = official_urls(row)
            if urls and x['category'] not in ('excluded', 'possible-duplicate'):
                p = urlsplit(urls[0]); drafts.append(dict(employer=row['company'], host=p.hostname, source_evidence=row['source_evidence'], candidate_paths=[p.path or '/'], legal_document_paths=[], review_status='unreviewed', approved_by=None, reviewed_on=None))
        Path(a.pp30).write_text(json.dumps(dict(reviewed_on=None, note='Draft only; no authorization', hosts=drafts), indent=2)+'\n')
    if a.pp16:
        entries = [dict(source_id=s, pilot_authorized=False) for x in result if x['category'] == 'new-inactive-source' for s in x['identity']['source_ids']]
        Path(a.pp16).write_text(json.dumps(dict(note='Draft only; admit rejects all entries', candidates=entries), indent=2)+'\n')
    for path in (a.json, a.csv, a.pp30, a.pp16):
        if path: os.chmod(path, 0o600)
    print(json.dumps({'rows':len(result),'categories':dict(Counter(x['category'] for x in result))},sort_keys=True))
if __name__ == '__main__': main()
