"""Offline RFC and conservative compatibility tests for every robots gate."""
import unittest
from unittest.mock import patch
from urllib.robotparser import RobotFileParser
from collector.adapters import AGENT, Client
from collector.robots_access import RFCPolicy, ConservativeRobotFileParser
from collector.sitemap_jobposting import robots_policy, robots_allows
from scripts.ats_enterprise_yield import robots_policy as enterprise_policy, robots_allows as enterprise_allows
from scripts.ats_census import Fetcher


def policy(text, path):
    return RFCPolicy(text).can_fetch(AGENT, 'https://example.test' + path)


class RFCDecisions(unittest.TestCase):
    def test_rfc_and_conservative_cases(self):
        cases = [
            ('User-agent: *\nDisallow: /private*', '/private123', False),
            ('User-agent: *\nDisallow: /', '/robots.txt', True),
            ('User-agent: PeoplePlacementBot\nDisallow: /one\nUser-agent: PeoplePlacementBot\nDisallow: /two', '/two', False),
            ('User-agent: *\nDisallow: /\nAllow: /jobs', '/jobs/1', True),
            ('User-agent: *\nAllow: /jobs\nDisallow: /jobs/private', '/jobs/private', False),
            ('User-agent: *\nDisallow: /\nUser-agent: PeoplePlacementBot\nAllow: /', '/jobs', True),
            ('User-agent: *\nAllow: /\nUser-agent: PeoplePlacementBot\nDisallow: /private', '/private', False),
            ('User-agent: peopleplacementbot\nDisallow: /private', '/private', False),
            ('User-agent: unrelatedbot\nDisallow: /', '/jobs', True),
            ('User-agent: *\nDisallow: /private$', '/private/x', True),
            ('User-agent: *\nDisallow: /private$', '/private', False),
            ('User-agent: *\nDisallow: /private\nSitemap: /map\nUser-agent: *\nDisallow: /secret', '/secret', False),
            ('User-agent: *\nDisallow: /private\nUnrecognised: ignored\nDisallow: /secret', '/secret', False),
            ('User-agent: *\nDisallow: /private', '/%70rivate', False),
            ('User-agent: *\nDisallow: /caf%C3%A9', '/café', False),
            ('User-agent: *\nDisallow: /foo%2Fbar', '/foo/bar', True),
            ('User-agent: *\nDisallow: /foo%2fbar', '/foo%2Fbar', False),
            ('User-agent: *\nDisallow: /%2A', '/*', False),
            ('User-agent: *\nDisallow: *.gif$', '/image.gif', False),
            ('User-agent: *\nDisallow: /invalid%XX', '/jobs', False),
            ('User-agent: *\nDisallow: /bad path', '/jobs', False),
            ('User-agent: *\nDisallow: /bad\ufffd', '/jobs', False),
            ('User-agent: *\nDisallow: /secret', '/bad%XX', False),
            ('User-agent: *\nDisallow: /jobs?private=1', '/jobs?private=1', False),
            ('User-agent: *\nDisallow: /same\nAllow: /same', '/same', False),
            ('User-agent: *\nDisallow:', '/jobs', True),
            ('User-agent: *\nDisallow: malformed', '/jobs', False),
            ('User-agent: *\nDisallow /private', '/jobs', False),
            ('garbage\nUser-agent: *\nDisallow: /private\nnot a directive', '/private', False),
            ('User-agent: *\nDisallow: /\nUser-agent: PeoplePlacementBot', '/jobs', True),
        ]
        for text, path, expected in cases:
            with self.subTest(text=text, path=path):
                self.assertEqual(policy(text, path), expected)

    def test_all_gates_block_known_omissions(self):
        fixtures = [('User-agent: *\nDisallow: /private*', '/private123'),
                    ('User-agent: PeoplePlacementBot\nDisallow: /one\nUser-agent: PeoplePlacementBot\nDisallow: /two', '/two')]
        for text, path in fixtures:
            with self.subTest(path=path):
                legacy = RobotFileParser(); legacy.parse(text.splitlines())
                self.assertTrue(legacy.can_fetch(AGENT, 'https://example.test' + path))
                safe = ConservativeRobotFileParser(); safe.parse(text.splitlines())
                self.assertFalse(safe.can_fetch(AGENT, 'https://example.test' + path))
                rules, _, _ = robots_policy(text)
                self.assertFalse(robots_allows(rules, 'https://example.test' + path))
                rules, _, _ = enterprise_policy(text)
                self.assertFalse(enterprise_allows(rules, path))
                client = Client()
                with patch.object(client, 'request', return_value=(text.encode(), 200, '')):
                    self.assertFalse(client.permitted('https://example.test' + path))
                fetcher = Fetcher()
                with patch.object(fetcher, '_get', return_value=(200, '', text)):
                    self.assertFalse(fetcher.allowed('https://example.test' + path)[0])

    def test_repeated_group_delay_never_shortens_wait(self):
        text = ('User-agent: PeoplePlacementBot\nDisallow: /one\nCrawl-delay: 2\n'
                'User-agent: PeoplePlacementBot\nDisallow: /two\nCrawl-delay: 15')
        safe = ConservativeRobotFileParser(); safe.parse(text.splitlines())
        self.assertEqual(safe.crawl_delay(AGENT), 15)
        self.assertEqual(robots_policy(text)[2], 15)
        self.assertEqual(enterprise_policy(text)[2], 15)

    def test_never_overrides_legacy_deny(self):
        text = 'User-agent: *\nDisallow: /\nAllow: /jobs'
        self.assertTrue(policy(text, '/jobs'))
        safe = ConservativeRobotFileParser(); safe.parse(text.splitlines())
        self.assertFalse(safe.can_fetch(AGENT, 'https://example.test/jobs'))

if __name__ == '__main__':
    unittest.main()
