"""Join existing public-feed signals to archived ATS indexes offline. No network."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re

from collector.public_board_hints import board
from scripts.ats_tenant_discovery import registry_keys

ROOT = Path(__file__).resolve().parents[1]
PROVIDERS = {'recruitee', 'greenhouse', 'lever', 'personio-xml', 'teamtailor', 'varbi', 'reachmee'}


def overlap(inventories, hints, registered):
    history = defaultdict(set)
    for inventory in inventories:
        for row in inventory['tenants']:
            key = row['ats'], row['tenant']
            if key[0] not in PROVIDERS or not re.fullmatch(r'[a-zA-Z0-9._/-]{1,180}', key[1]):
                continue
            history[key].update(c for c in row['crawls'] if re.fullmatch(r'CC-MAIN-\d{4}-\d{2}', c))
    current = {(r['ats'], r['tenant']): r for r in hints if r['ats'] in PROVIDERS}
    queue = []
    for key in current.keys() | history.keys():
        if key in registered:
            continue
        row = current.get(key, {})
        queue.append(dict(ats=key[0], tenant=key[1], hr_titles=row.get('hr_titles', 0),
                          ads=row.get('ads', 0), snapshots=len(history.get(key, ())), enabled=False))
    queue.sort(key=lambda r: (-r['hr_titles'], -r['ads'], -r['snapshots'], r['ats'], r['tenant']))
    return dict(archive_keys=len(history), feed_keys=len(current), shared=len(current.keys() & history.keys()),
                review_only=queue)


def known():
    keys = registry_keys(ROOT)
    for row in json.loads((ROOT / 'data/sources.json').read_text()):
        for url in row.get('feed_urls', []) + ['https://' + h for h in row.get('allowed_hosts', [])]:
            key = board(url)
            if key:
                keys.add(key)
    return keys


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archives', nargs='*', type=Path)
    parser.add_argument('--coverage', type=Path, default=ROOT/'data/coverage.json')
    args = parser.parse_args()
    reports = json.loads(args.coverage.read_text())['sources']
    hints = next((r.get('jobtech_board_hints', []) for r in reports if r['id'] == 'public-se-jobtech'), [])
    print(json.dumps(overlap((json.loads(p.read_text()) for p in args.archives), hints, known()), indent=2))
