"""Compare decisions on the existing PP-47 and Workday fixtures; no network."""
import json
from collections import Counter
from pathlib import Path
from urllib.robotparser import RobotFileParser
from urllib.parse import urlsplit, urljoin
from collector.adapters import AGENT
from collector.robots_access import ConservativeRobotFileParser, RFCPolicy
from collector.sitemap_jobposting import robots_policy, robots_allows
from scripts.ats_enterprise_yield import robots_policy as ent_policy, robots_allows as ent_allows
from scripts.robots_parser_comparison import CASES

ROOT = Path(__file__).resolve().parents[1]

def compare(label, cases):
    totals = Counter()
    rfc_expansions = []
    for name, text, path in cases:
        url = path if path.startswith('https://') else 'https://example.test' + path
        legacy = RobotFileParser(); legacy.parse(text.splitlines())
        safe = ConservativeRobotFileParser(); safe.parse(text.splitlines())
        sitemap, _, _ = robots_policy(text)
        enterprise, _, _ = ent_policy(text)
        old = [legacy.can_fetch(AGENT, url), robots_allows(list(sitemap), url), ent_allows(list(enterprise), urlsplit(url).path or '/')]
        new = [safe.can_fetch(AGENT, url), robots_allows(sitemap, url), ent_allows(enterprise, urlsplit(url).path or '/')]
        for gate, before, after in zip(('stdlib', 'sitemap', 'enterprise'), old, new):
            totals[gate + ':decisions'] += 1
            totals[gate + (':allow_to_deny' if before and not after else ':deny_to_allow' if not before and after else ':unchanged')] += 1
            if not before and RFCPolicy(text).can_fetch(AGENT, url):
                rfc_expansions.append({'fixture': name, 'gate': gate, 'url_path': urlsplit(url).path})
    return {'dataset': label, 'cases': len(cases), 'counts': dict(sorted(totals.items())),
            'rfc_only_would_allow_legacy_deny_for_review': rfc_expansions}

fixture = [(name, text, path) for name, text, path, _ in CASES]
rows = json.loads((ROOT / 'tests/fixtures/workday-2026-12/robots.json').read_text())
workday = []
for row in rows:
    if row.get('status') != 200 or not row.get('body') or not row.get('sitemap'):
        continue
    paths = {row['sitemap']}
    for line in row['body'].splitlines():
        key, sep, value = line.partition(':')
        value = value.strip()
        if sep and key.strip().lower() in ('allow', 'disallow') and value.startswith('/') and not any(c in value for c in '*$'):
            paths.add(urljoin('https://' + row['host'], value))
    workday.extend((row['host'], row['body'], url) for url in sorted(paths))
print(json.dumps([compare('pp47_synthetic', fixture), compare('workday_robots_snapshot_sitemaps_and_directive_paths', workday)], indent=2))
