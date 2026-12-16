"""Offline comparison of collector robots implementations and RFC fixtures."""
import json
import platform
from urllib.robotparser import RobotFileParser
from collector.adapters import AGENT
from collector.sitemap_jobposting import robots_policy, robots_allows

# Expected values cover RFC 9309 §§ 2.2.1–2.2.3. This is diagnostic:
# a mismatch is reported, not silently converted to a production permission.
CASES = [
    ('longest', 'User-agent: *\nDisallow: /\nAllow: /jobs\n', '/jobs', True),
    ('wildcard', 'User-agent: *\nDisallow: /private*\n', '/private123', False),
    ('merged_groups', 'User-agent: PeoplePlacementBot\nDisallow: /one\nUser-agent: PeoplePlacementBot\nDisallow: /two\n', '/two', False),
    ('end_anchor', 'User-agent: *\nDisallow: /private$\n', '/private/next', True),
    ('encoded_unreserved', 'User-agent: *\nDisallow: /private\n', '/%70rivate', False),
    ('query', 'User-agent: *\nDisallow: /jobs?private=1\n', '/jobs?private=1', False),
]

def main():
    result = []
    for name, text, path, expected in CASES:
        parser = RobotFileParser()
        parser.parse(text.splitlines())
        rules, _, _ = robots_policy(text)
        url = 'https://example.test' + path
        result.append({'case': name, 'expected_rfc': expected,
                       'stdlib': parser.can_fetch(AGENT, url),
                       'sitemap': robots_allows(rules, url)})
    print(json.dumps({'python': platform.python_version(), 'cases': result}, indent=2))

if __name__ == '__main__':
    main()
