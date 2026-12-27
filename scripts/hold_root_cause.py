"""PP-49: offline, first-parent Git evidence; never contacts an employer.

Run from the repository root: python3 scripts/hold_root_cause.py --output-dir DIR
The CSV is evidence for review, not permission to collect or remove a hold.
"""
import argparse
import csv
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = 'd536cacec33ea1321777db332160b53858923211'
PR146 = 'fb6a6b0a1e83851129c5ad1cc61d975365781ea4'
# Explicit staging cases, separately from catalog IDs; no claim of independence.
STAGED_CASES = {'personio-imap-institut-de', 'lever-kickmaker-fr', 'personio-nunatak-de', 'recruitee-omybag-nl'}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True, stderr=subprocess.DEVNULL)


def snapshot(commit, path):
    try:
        return json.loads(git('show', f'{commit}:{path}'))
    except subprocess.CalledProcessError:
        return None


def transitions(path, field, truth=bool, base=BASE, include_initial_false=False):
    """Record every first-parent transition, including off/on cycles."""
    lines = git('log', '--first-parent', '--reverse', '--format=%H%x09%cs%x09%s', base, '--', path).splitlines()
    previous, changes = {}, defaultdict(list)
    for line in lines:
        sha, date, message = line.split('\t', 2)
        rows = snapshot(sha, path)
        if not isinstance(rows, list):
            continue
        current = {row['id']: row for row in rows}
        for ident in previous.keys() | current.keys():
            old = truth(previous.get(ident, {}).get(field))
            new = truth(current.get(ident, {}).get(field))
            if old != new or (include_initial_false and ident not in previous and ident in current and not new):
                changes[ident].append({'sha': sha, 'date': date, 'value': new, 'message': message})
        previous = current
    return changes


def category(event):
    """Classify the *recorded origin*, not the source's full legal status."""
    if not event:
        return 'H', 'Origine non ricostruita'
    sha, msg = event['sha'], event['message'].lower()
    if sha == PR146:
        return 'G', 'Sospensione massiva: 14 cataloghi senza stage aperti attribuiti; hold anti-provisioning'
    if 'withdraw amazon' in msg or 'terms restriction' in msg or 'exclude bat' in msg:
        return 'A', 'Esclusione documentata nel commit; verificare il caso specifico'
    if 'rate limit' in msg or '429' in msg:
        return 'B', 'Sospensione tecnica per rate limit descritta nel commit'
    if 'census' in msg or 'inventory cee' in msg or 'member inventory' in msg:
        return 'C', 'Censimento o revisione preliminare; autorizzazione non stabilita'
    if 'held' in msg or 'hold' in msg or 'prepare' in msg or 'merge #224' in msg:
        return 'D', 'Fonte preparata in hold; rollout separato'
    return 'H', 'Motivo specifico non ricostruito dal commit di transizione'


def history_text(events):
    return ' | '.join(f"{e['date']} {e['sha'][:12]} {'hold' if e['value'] else 'rimozione'}: {e['message']}" for e in events)


def historical_jobs(base=BASE):
    """Unique catalog IDs per source; observed presence is not an open vacancy."""
    shas = git('log', '--first-parent', '--format=%H', base, '--', 'data/catalog.json').splitlines()
    found = defaultdict(dict)
    for sha in shas:
        catalog = snapshot(sha, 'data/catalog.json')
        if not isinstance(catalog, dict):
            continue
        for job in catalog.get('jobs', []):
            source, ident = job.get('source_id'), job.get('id')
            if source and ident:
                found[source].setdefault(ident, (job.get('first_discovered_at') or '', sha))
    return found


def make_rows(companies, sources, ce, se, enabled_events, jobs):
    company_by_id = {c['id']: c for c in companies}
    rows = []
    covered_companies = set()
    for s in sources:
        c = company_by_id.get(s.get('company_id'), {})
        if not (c.get('collection_activation_hold') or s.get('collection_activation_hold')):
            continue
        if c: covered_companies.add(c['id'])
        co_events, so_events = ce.get(c.get('id'), []), se.get(s['id'], [])
        event = (so_events[-1] if s.get('collection_activation_hold') and so_events else
                 co_events[-1] if c.get('collection_activation_hold') and co_events else None)
        cat, reason = category(event)
        # One commit contains two unrelated decisions; do not ascribe Amazon's
        # robots failure to Tilburg's third-party attribution problem.
        if event and event['sha'].startswith('5c982ea9'):
            if c.get('id') == 'amazon':
                cat, reason = 'C', 'robots 403: accesso non verificabile, sospensione RFC 9309'
            elif c.get('id') == 'tilburg-university':
                cat, reason = 'H', 'Annunci di terzi attribuiti erroneamente; categoria A-G non applicabile'
        disability = [e for e in enabled_events.get(s['id'], []) if not e['value']]
        last_disabled = disability[-1] if disability else None
        records = jobs.get(s['id'], {})
        record_shas = sorted({v[1] for v in records.values()})
        rows.append(dict(source_id=s['id'], company_id=c.get('id',''), employer=s.get('employer',''),
            adapter=s.get('adapter',''), countries=';'.join(s.get('target_countries',[])),
            enabled=s.get('enabled',False), status=s.get('status',''), company_hold=bool(c.get('collection_activation_hold')),
            source_hold=bool(s.get('collection_activation_hold')), category=cat, reason=reason,
            hold_since=event['date'] if event else '', hold_commit=event['sha'] if event else '',
            hold_process=event['message'] if event else '', company_hold_history=history_text(co_events),
            source_hold_history=history_text(so_events), disabled_since=last_disabled['date'] if last_disabled else '',
            disabled_commit=last_disabled['sha'] if last_disabled else '',
            historical_catalog_ids=len(records), catalog_evidence_commits=';'.join(record_shas),
            staged_case_evidence='docs/ats-polonia-2026-12-13.md' if s['id'] in STAGED_CASES else '',
            company_access_evidence=json.dumps(c.get('website_check',{}),ensure_ascii=False,sort_keys=True),
            source_review_notes=s.get('review_notes',''),
            future_review='Revisione esplicita di hold, accesso e rollout; nessuna autorizzazione implicita'))
    for c in companies:
        if c.get('collection_activation_hold') and c['id'] not in covered_companies:
            ev = ce.get(c['id'], []); event = ev[-1] if ev else None; cat, reason = category(event)
            row = {key: '' for key in rows[0]} if rows else {}
            row.update(company_id=c['id'], employer=c.get('name',''), company_hold=True,
                source_hold=False, category=cat, reason=reason, hold_since=event['date'] if event else '',
                hold_commit=event['sha'] if event else '', hold_process=event['message'] if event else '',
                company_hold_history=history_text(ev),
                company_access_evidence=json.dumps(c.get('website_check',{}),ensure_ascii=False,sort_keys=True),
                future_review='Ricostruire fonte e accesso; revisione esplicita necessaria')
            rows.append(row)
    return sorted(rows, key=lambda x:(x['company_id'],x['source_id']))


def write_csv(path, rows, fields):
    with path.open('w', encoding='utf-8', newline='') as f:
        w=csv.DictWriter(f, fieldnames=fields, extrasaction='ignore', lineterminator='\n'); w.writeheader(); w.writerows(rows)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True)
    args=parser.parse_args(); args.output_dir.mkdir(parents=True,exist_ok=True)
    companies=snapshot(BASE,'data/companies.json'); sources=snapshot(BASE,'data/sources.json')
    ce=transitions('data/companies.json','collection_activation_hold')
    se=transitions('data/sources.json','collection_activation_hold')
    en=transitions('data/sources.json','enabled', include_initial_false=True)
    jobs=historical_jobs()
    rows=make_rows(companies,sources,ce,se,en,jobs)
    write_csv(args.output_dir/'hold-matrix.csv', rows, list(rows[0]))
    # Only IDs explicitly attributed in a historical catalog; ties are stable.
    ranked=sorted((r for r in rows if r['source_id'] and r['category'] in ('D','E','F','G') and (r['historical_catalog_ids'] or r['staged_case_evidence'])), key=lambda r:(-r['historical_catalog_ids'], -bool(r['staged_case_evidence']), r['source_id']))[:30]
    write_csv(args.output_dir/'top-30-internal.csv', ranked, list(rows[0]))
    subset=[r for r in rows if r['status']=='disabled-after-14-empty-cycles' and r['company_hold']]
    print(json.dumps({'base':BASE,'rows':len(rows),'sources':sum(bool(r['source_id']) for r in rows),'companies':len({r['company_id'] for r in rows if r['company_id']}), 'categories':dict(Counter(r['category'] for r in rows)), 'pp44_1553':dict(Counter(r['hold_commit'][:8] for r in subset)), 'ranked_with_evidence':len(ranked)},ensure_ascii=False,indent=2))

if __name__ == '__main__': main()
