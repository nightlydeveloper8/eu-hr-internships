"""Replay a redacted Zurich response captured on 2026-12-07; no network."""
import html
import unittest
from pathlib import Path

from collector.pipeline import ROOT, process_source, read
from test_sitemap_jobposting import FixtureClient, sitemap


class ZurichReplayTest(unittest.TestCase):
    def test_reviewed_rmk_date_and_identity_remain_scoped(self):
        host = 'https://www.careers.zurich.com'
        url = host + '/job/Den-Haag-HR-Stagiair-%28Recruitment-&-HR-Operations%29/1379181457/'
        source = next(item for item in read(ROOT / 'data/sources.json', [])
                      if item['id'] == 'held-sitemap-jobposting-www-careers-zurich-com')
        activations = read(ROOT / 'data/discovery-activations.json', {})
        change = activations['2026-W53'][source['id']]
        self.assertEqual(change['host'], 'www.careers.zurich.com')
        self.assertEqual(source['allowed_hosts'], [change['host']])
        self.assertEqual(source['access_review'], 'allowed')
        self.assertTrue(source['reviewed_rmk_dates'])
        expected = change['after'] if source['enabled'] else change['before']
        self.assertEqual(source, expected)
        self.assertIs(source['collection_activation_hold'], not source['enabled'])
        body = (Path(__file__).parent / 'fixtures/replay-live-failures/zurich-microdata.html').read_bytes()
        def collect(page, stamp):
            client = FixtureClient({host + '/robots.txt': b'User-agent: *\n',
                                    host + '/sitemap.xml': sitemap('urlset', 'url', [html.escape(url)]),
                                    url: page})
            return process_source(source, client, stamp, staging=True)
        part = collect(body, '2026-12-07T17:20:00+00:00')
        job, = part['jobs']
        self.assertEqual((job['countries'], job['published_at']), (['NL'], '2026-12-03'))
        self.assertEqual(job['status'], 'open')
        self.assertNotIn('application_verification', job)
        future = collect(body, '2026-11-24T12:00:00+00:00')
        self.assertEqual(future['jobs'][0]['status'], 'unverified')
        bad = collect(body.replace(b'Thu Dec 03 00:00:00 UTC 2026', b'invalid-date'),
                      '2026-12-07T17:20:00+00:00')
        self.assertEqual(bad['jobs'], [])
        self.assertTrue(bad['report']['page_errors'])
