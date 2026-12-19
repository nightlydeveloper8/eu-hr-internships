import unittest
from unittest.mock import Mock, patch
from collector.robots_access import ConservativeRobotFileParser
from collector.universal import Crawler


class SitemapCompatibility(unittest.TestCase):
    def test_html_with_robots_and_host_filter(self):
        robots = ConservativeRobotFileParser()
        robots.parse(['User-agent: *', 'Disallow: /private',
                      'Sitemap: https://example.org/jobs.xml',
                      'Sitemap: https://external.example.org/jobs.xml'])
        client = Mock(spec=['robots', 'request', 'check'])
        origin = 'https://example.org'
        client.robots = {origin: robots}
        client.request.return_value = b'<html><body>Welcome</body></html>', {}, origin + '/'
        source = dict(id='test-pp85', employer='Example', allowed_hosts=['example.org'],
                      ownership_scope='reviewed-hosts')
        with patch('collector.universal.PageCache') as cache:
            cache.return_value.state.return_value = {}
            crawler = Crawler(source, client)
            self.assertEqual(crawler.visit(origin + '/')['links'],
                             [dict(url=origin + '/jobs.xml', job=False)])
            self.assertEqual(crawler.visit(origin + '/')['links'], [])
        self.assertFalse(robots.can_fetch('bot', origin + '/private'))
        self.assertEqual(client.request.call_count, 2)

    def test_no_sitemaps(self):
        robots = ConservativeRobotFileParser()
        robots.parse(['User-agent: *', 'Allow: /'])
        self.assertFalse(robots.site_maps())
