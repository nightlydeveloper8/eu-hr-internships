"""Offline triage of stale records and historical ATS clues. No publication."""
from collections import Counter, defaultdict
from pathlib import Path
import json

from collector.ats_channel_discovery import identify_channel, _registered_keys
from scripts.lead_conversion_audit import reason_category


def urls(value):
    if isinstance(value, dict):
        for item in value.values():
            yield from urls(item)
    elif isinstance(value, list):
        for item in value:
            yield from urls(item)
    elif isinstance(value, str) and value.startswith('https://'):
        yield value


def review(sources, jobs, reports, archives):
    known = set()
    for source in sources:
        known.update(_registered_keys(source))
        for url in source.get('feed_urls', []):
            known.update(_registered_keys(dict(source, feed_url=url)))
        for host in source.get('allowed_hosts', []):
            item = identify_channel('https://' + host)
            if item and source['adapter'] == item['adapter']:
                known.add(item['channel_key'])
    boards = defaultdict(set)
    for name, archive in archives.items():
        for url in urls(archive):
            item = identify_channel(url)
            if item and item['gate'] == 'review-required' and item['channel_key'] not in known:
                boards[item['channel_key']].add(name)
    status = {row['id']: row.get('status', 'unknown') for row in reports}
    counts = Counter((job['source_id'], job['country']) for job in jobs
                     if job['status'] == 'unverified' and reason_category(job) == 'expired-verification')
    return dict(expired=sum(counts.values()),
                sources=[dict(source=sid, country=country, count=n, last_status=status.get(sid, 'unknown'))
                         for (sid, country), n in counts.most_common()],
                historical_review=[dict(board=k, evidence=sorted(v), enabled=False)
                                   for k, v in sorted(boards.items())])


if __name__ == '__main__':
    def read(path):
        return json.loads(Path(path).read_text())
    archives = {p.name: read(p) for p in Path('docs').glob('*channel*.json')}
    archives['companies.json'] = read('data/companies.json')
    print(json.dumps(review(read('data/sources.json'), read('data/catalog.json')['jobs'],
                            read('data/coverage.json')['sources'], archives), indent=2))
