"""Offline-only archive of board keys and candidate paths. No network or publication."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sqlite3

from collector.ats_channel_discovery import safe_url
from collector.employer_pages import slug_prefilter
from collector.sf_rmk import candidate
from scripts.ats_tenant_discovery import identity, registry_keys

ROOT = Path(__file__).resolve().parents[1]
ROUTES = {'teamtailor': r'/jobs/\d+-[^/]+', 'recruitee': r'/o/[^/]+',
          'workable': r'/[\w-]+/j/[\w-]+', 'personio-xml': r'/job/\d+',
          'greenhouse': r'/[\w-]+/jobs/\d+', 'lever': r'/[\w-]+/[\w-]+'}


def registered_keys(sources, hosts):
    keys = registry_keys(ROOT) | {('sf-rmk', h) for h in hosts}
    for source in sources:
        for host in source.get('allowed_hosts', ()):
            key = identity('https://' + host)
            if key:
                keys.add(key)
    return keys


def initialize(db):
    db.execute('CREATE TABLE IF NOT EXISTS evidence (provider TEXT, tenant TEXT, snapshot TEXT, path TEXT, PRIMARY KEY(provider,tenant,snapshot,path))')


def ingest(db, snapshot, urls, hosts):
    if not re.fullmatch(r'(?:CC-MAIN-\d{4}-\d{2}|\d{4}-\d{2}-\d{2})', snapshot):
        raise ValueError('Expected a crawl ID or date')
    for raw in urls:
        u = safe_url(raw)
        if not u or len(raw) > 2048 or re.search(r'%(?:2f|5c|00|40)', u.path, re.I):
            continue
        if '..' in u.path or '@' in u.path:
            continue
        url = u._replace(query='', fragment='').geturl().rstrip('/')
        key = identity(url)
        path = ''
        if u.hostname in hosts:
            if not candidate(url):
                continue
            key = ('sf-rmk', u.hostname)
            path = url
        elif key and key[0] in ROUTES:
            if re.fullmatch(ROUTES[key[0]], u.path.rstrip('/')) and slug_prefilter(url):
                path = url
        else:
            continue
        db.execute('INSERT OR IGNORE INTO evidence VALUES (?,?,?,?)', (*key, snapshot, path))


def restore(db, rows):
    for row in rows:
        provider, tenant = row['ats'], row['tenant']
        if provider not in ROUTES or not re.fullmatch(r'(?:eu/)?[a-z0-9][a-z0-9.-]{0,150}', tenant):
            continue
        for crawl in row['crawls']:
            if re.fullmatch(r'CC-MAIN-\d{4}-\d{2}', crawl):
                db.execute('INSERT OR IGNORE INTO evidence VALUES (?,?,?,?)', (provider, tenant, crawl, ''))


def queue(db, known, catalog):
    result = []
    for provider, tenant, count in db.execute('SELECT provider, tenant, COUNT(DISTINCT snapshot) FROM evidence GROUP BY provider, tenant'):
        paths = [r[0] for r in db.execute("SELECT DISTINCT path FROM evidence WHERE provider=? AND tenant=? AND path<>'' ORDER BY path", (provider, tenant))]
        new = [url for url in paths if url not in catalog]
        result.append(dict(ats=provider, tenant=tenant, snapshots=count, registered=(provider, tenant) in known,
                           unmatched=new, matches=len(paths)-len(new), enabled=False))
    return sorted(result, key=lambda x: (-len(x['unmatched']), -x['matches'], -x['snapshots'], x['ats'], x['tenant']))


def export_keys(db):
    # Only actual Common Crawl labels can round-trip into a crawl inventory.
    rows = {}
    for provider, tenant, stamp in db.execute(
            "SELECT DISTINCT provider,tenant,snapshot FROM evidence WHERE snapshot LIKE 'CC-MAIN-%' ORDER BY 1,2,3"):
        if provider in ROUTES:
            rows.setdefault((provider, tenant), []).append(stamp)
    return dict(tenants=[dict(ats=p, tenant=t, crawls=dates) for (p,t),dates in rows.items()])


def rank(sources, before):
    pool = {s['id'] for s in sources if s.get('enabled') and s['adapter'] not in ('eures-search', 'jobtech-search')}
    counts = Counter(x['source_id'] for x in before if x['status']=='open')
    return sorted(pool, key=lambda k: (-counts[k], k))


def benchmark(sources, before, after, limit=20):
    ranked = rank(sources, before)
    pool = set(ranked)
    old = {x['id'] for x in before}
    gains = Counter(x['source_id'] for x in after if x['status']=='open' and x['id'] not in old and x['source_id'] in pool)
    return dict(pool=len(pool), selected=min(limit,len(pool)), captured=sum(gains[k] for k in ranked[:limit]),
                possible=sum(gains.values()), sources=ranked[:limit])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inventory', type=Path, action='append', default=[])
    parser.add_argument('--urls', type=Path, action='append', default=[], help='JSON array of public URLs')
    parser.add_argument('--snapshot')
    parser.add_argument('--export-keys', action='store_true', help='Output portable Common Crawl keys only')
    parser.add_argument('--rank', action='store_true', help='Output active employer sources in priority order')
    args = parser.parse_args()
    if args.urls and not args.snapshot:
        parser.error('Supply --snapshot for URL files')
    staging = ROOT / '.staging'
    staging.mkdir(exist_ok=True)
    sources = json.loads((ROOT/'data/sources.json').read_text())
    hosts = {h for s in sources if s.get('enabled') and s['adapter']=='sf-rmk' for h in s['allowed_hosts']}
    known = registered_keys(sources, hosts)
    catalog = {j['url'].rstrip('/') for j in json.loads((ROOT/'data/catalog.json').read_text())['jobs']}
    with sqlite3.connect(staging/'vacancy-index.sqlite') as db:
        initialize(db)
        for file in args.inventory:
            restore(db, json.loads(file.read_text())['tenants'])
        for file in args.urls:
            ingest(db, args.snapshot, json.loads(file.read_text()), hosts)
        result = queue(db, known, catalog)
        if args.export_keys:
            result = export_keys(db)
        elif args.rank:
            result = rank(sources, json.loads((ROOT/'data/catalog.json').read_text())['jobs'])
        print(json.dumps(result, indent=2))
