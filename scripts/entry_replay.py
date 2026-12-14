"""Replay only matching, hash-checked captures. No requests and no catalog writes."""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path

from collector.universal import Document
from collector.verification import alternate_entry
from scripts.lead_conversion_audit import reason_category


def captures(value):
    if isinstance(value, list):
        for item in value:
            yield from captures(item)
    elif isinstance(value, dict):
        if {'url', 'file', 'sha256'} <= value.keys():
            yield value
        for item in value.values():
            yield from captures(item)


def replay(jobs, fixtures):
    urls = {j['url'] for j in jobs if j['status'] == 'unverified'
            and reason_category(j) == 'missing-application-entry'}
    results = {}
    for manifest in sorted(fixtures.rglob('*.json')):
        for item in captures(json.loads(manifest.read_text(encoding='utf-8'))):
            url = item['url']
            if url not in urls or url in results or item.get('final_url', url).rstrip('/') != url.rstrip('/'):
                continue
            path = (manifest.parent / item['file']).resolve()
            if not path.is_relative_to(fixtures.resolve()) or not path.is_file():
                continue
            body = gzip.decompress(path.read_bytes())
            if hashlib.sha256(body).hexdigest() != item['sha256']:
                raise ValueError('Unexpected capture digest')
            observation = {}
            target = alternate_entry(Document(body, url), observation)
            results[url] = 'needs-form-check' if target else observation['entry_hint']
    return dict(urls=len(urls), replayed=len(results), hints=dict(Counter(results.values())))


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    catalog = json.loads((root / 'data/catalog.json').read_text())
    print(json.dumps(replay(catalog['jobs'], root / 'tests/fixtures'), indent=2))
