"""Summarise persisted coverage errors without network or vacancy promotion."""
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = {
    'robots-disallow': r'robots(?:\.txt)? (?:explicitly )?disallows|robots[^\n]*\bdisallow(?:ed)?\b',
    'robots-401': r'robots(?:\.txt)? (?:unavailable|http|returned)[^\d]*401\b',
    'robots-403': r'robots(?:\.txt)? (?:unavailable|http|returned)[^\d]*403\b',
    'robots-429': r'robots(?:\.txt)? (?:unavailable|http|returned)[^\d]*429\b',
    'robots-5xx': r'robots(?:\.txt)? (?:unavailable|http|returned)[^\d]*5\d\d\b',
    'timeout-dns': r'timed? ?out|timeout|name or service not known|temporary failure in name resolution|nodename nor servname|\bdns\b',
    'redirect': r'redirect (?:outside|target|loop|limit|not|failed|error|blocked|unapproved)|too many redirects|unsafe redirect',
    'robots-unparseable': r'robots(?:\.txt)?[^\n]*(?:unparseable|uninterpretable|invalid html|malformed)',
    'challenge-captcha': r'captcha|access challenge|cloudflare challenge|verify you are human',
    'terms-prohibited': r'(?:terms|licen[cs]e)[^\n]*(?:prohibit|forbid|not permit|viet)',
    'terms-unreviewed': r'(?:terms|legal)[^\n]*(?:unreviewed|not reviewed|not yet reviewed)',
    'host-unapproved': r'host[^\n]*(?:not approved|unapproved|not allowed|not authorized|unauthorized)|outside approved (?:source )?scope',
    'javascript-required': r'(?:requires?|requires? enabled) javascript|javascript (?:is )?(?:required|needed)',
    'login-required': r'login (?:is )?required|requires? (?:a )?(?:login|authentication)|authentication required',
    'application-blocked': r'application[^\n]*(?:blocked|disallow|forbidden|403|captcha|login required)',
    'configuration-incomplete': r'(?:missing|incomplete) (?:configuration|config)|(?:configuration|config) (?:missing|incomplete)',
    'adapter-error': r'(?:adapter|parser) (?:error|failed|exception)',
}

def classify(text):
    return [k for k, p in CATEGORIES.items() if re.search(p, text, re.I)]

def host(url):
    try:
        return (urlsplit(url).hostname or '').lower()
    except ValueError:
        return ''

def rows(coverage, sources, companies, jobs):
    by_source = {x['id']: x for x in sources}
    companies_by_source = defaultdict(set)
    for company in companies:
        for sid in company.get('source_ids', []):
            companies_by_source[sid].add(company['id'])
    job_ids = defaultdict(set)
    for job in jobs:
        if job.get('source_id') and job.get('id'):
            job_ids[job['source_id']].add(job['id'])
    out = []
    for report in coverage:
        sid = report.get('id', '')
        source = by_source.get(sid, {})
        errors = [(report.get(k, ''), '') for k in ('error', 'primary_error')]
        for page in report.get('page_errors', []):
            if isinstance(page, dict): errors.append((page.get('error', ''), page.get('url', '')))
        seen = set()
        for error, url in errors:
            if not isinstance(error, str): continue
            for category in classify(error):
                # Host must come from the failing URL itself, not source metadata.
                match = re.search(r'https?://[^\s<>\'\"]+', error)
                failed_host = host(match.group()) if match else ''
                key = (category, failed_host)
                if key in seen: continue
                seen.add(key)
                out.append(dict(category=category, source_id=sid, company_ids='|'.join(sorted(companies_by_source[sid])),
                    host=failed_host, host_evidence='failing_url' if failed_host else 'unknown',
                    countries='|'.join(sorted(source.get('target_countries') or [])), adapter=report.get('adapter') or source.get('adapter', ''),
                    checked_at=report.get('checked_at', ''), stage='page' if url else 'source_or_unknown',
                    historical_catalog_ids=len(job_ids[sid]), error=re.sub(r'https?://[^\s<>\'\"]+', '[url removed]', error)[:400],
                    page_errors_truncated=bool(report.get('page_errors_truncated')), evidence='coverage-snapshot'))
    return out

def main():
    import argparse
    p = argparse.ArgumentParser(); p.add_argument('--csv', required=True); a = p.parse_args()
    read = lambda path: json.loads((ROOT / path).read_text())
    coverage = read('data/coverage.json'); records = rows(coverage['sources'], read('data/sources.json'), read('data/companies.json'), read('data/catalog.json')['jobs'])
    fields = ['category','source_id','company_ids','host','host_evidence','countries','adapter','checked_at','stage','historical_catalog_ids','error','page_errors_truncated','evidence']
    with open(a.csv, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(records)
    for category in CATEGORIES:
        items = [x for x in records if x['category'] == category]
        print(category, 'sources', len({x['source_id'] for x in items}), 'hosts-known', len({x['host'] for x in items if x['host']}), 'companies-known', len({c for x in items for c in x['company_ids'].split('|') if c}), 'host-unknown-rows', sum(not x['host'] for x in items))
    print('snapshot', coverage.get('generated_at'), 'rows', len(records))
if __name__ == '__main__': main()
