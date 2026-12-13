"""Offline review only. Never fetch, authorize or activate an identified board."""
from collections import defaultdict
import json
from pathlib import Path

from collector.ats_channel_discovery import identify_channel, pilot, _registered_keys


def queue(companies, sources, scans, market):
    countries = market['countries']
    known = set().union(*map(_registered_keys, sources))
    candidates = defaultdict(set)
    by_id = {c['id']: c for c in companies}
    # Reuse the exact-page, redirect and provider gates for historical observations.
    proposals = pilot(companies, sources, scans, countries, 25)['proposals']
    for proposal in proposals:
        if proposal['status'] == 'requires-access-and-identity-review':
            candidates[proposal['channel_key'], proposal['company_id']].add('historical-link')
    for company in companies:
        for field in ('career_url', 'website_url'):
            item = identify_channel(company.get(field))
            if item and item['gate'] == 'review-required' and item['channel_key'] not in known:
                candidates[item['channel_key'], company['id']].add(field)
    rows = []
    for (key, cid), evidence in candidates.items():
        company = by_id[cid]
        scope = sorted(set(company.get('target_countries', [])) & countries.keys())
        if not scope:
            continue
        history = market['adapters'].get(key.split(':')[0], {})
        rows.append(dict(channel=key, company=cid, evidence=sorted(evidence),
                         research_scope=scope, hold=bool(company.get('collection_activation_hold')),
                         smallest_market_count=min(countries[c]['current'] for c in scope),
                         adapter_ever_direct=history.get('everDirect', 0),
                         adapter_distinct=history.get('distinct', 0), enabled=False))
    return sorted(rows, key=lambda r: (r['smallest_market_count'], -r['adapter_ever_direct'],
                                       r['channel'], r['company']))


if __name__ == '__main__':
    import sys
    def read(path):
        return json.loads(Path(path).read_text())
    scans = [row for path in sorted(Path('docs').glob('career-channel-scan*.json'))
             for row in read(path)]
    print(json.dumps(queue(read('data/companies.json'), read('data/sources.json'),
                           scans, read(sys.argv[1])), indent=2))
