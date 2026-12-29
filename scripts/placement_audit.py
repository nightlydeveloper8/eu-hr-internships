"""Offline PP145–152. Inputs: data directory, then optional PPI discovery JSON files."""
import json
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit


def key(url):
    link = urlsplit(url or '')
    if link.scheme in ('https', 'http') and link.hostname:
        return (link.netloc.lower(), link.path.rstrip('/'), link.query)


def audit(root, files):
    def read(name):
        return json.loads((root / (name + '.json')).read_text(encoding='utf8'))

    catalog = read('catalog')
    jobs = catalog['jobs']
    reports = {r['id']: r for r in read('coverage')['sources']}
    disabled = {s['id'] for s in read('sources')
                if s.get('status') == 'disabled-after-14-empty-cycles'}
    partial = [e for e in read('employer-collection')['employers'] if e['state'] == 'partial']
    gaps = [j for j in jobs if j['status'] == 'open'
            and not (j.get('application_verification') or {}).get('url')]
    def count(rows):
        return Counter(j['source_id'] for j in rows)

    failed = {sid: dict(records=n, requests=reports[sid].get('requests'),
                        error=reports[sid].get('error'))
              for sid, n in count(j for j in jobs if j['status'] in ('open', 'unverified')).most_common()
              if reports.get(sid, {}).get('status') == 'failed'}
    nl = {key(o['official_url']) for f in files
          for o in json.loads(Path(f).read_text(encoding='utf8'))['opportunities']
          if o.get('country') == 'NL' and key(o.get('official_url'))}
    watched = {key(w['url']) for w in read('watched-vacancies')}
    known = {key(j['url']) for j in jobs}
    missing = nl - known - watched
    return dict(snapshot=catalog['updated_at'], failed=failed,
                partial=len(partial), partial_nl=sum('NL' in e['candidate_countries'] for e in partial),
                pending=sum(bool(e.get('pending_urls')) for e in partial),
                partial_with_matches=sum(bool(e.get('matching_hr_positions')) for e in partial),
                partial_reasons=Counter((e.get('errors') or [{}])[0].get('error', 'unspecified')
                                        for e in partial).most_common(5),
                gaps=len(gaps), top_sources=count(gaps).most_common(10),
                gap_adapters=Counter(reports.get(j['source_id'], {}).get('adapter', 'unknown')
                                     for j in gaps),
                dormant=len(disabled), historical=count(j for j in jobs if j['source_id'] in disabled),
                nl_urls=len(nl), catalog_overlap=len(nl & known),
                watched_only=len((nl & watched) - known), unmatched=len(missing),
                unmatched_hosts=Counter(k[0] for k in missing).most_common(10))


if __name__ == '__main__':
    print(json.dumps(audit(Path(sys.argv[1]), sys.argv[2:]), indent=2, sort_keys=True))
