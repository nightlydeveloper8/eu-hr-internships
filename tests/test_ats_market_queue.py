import unittest
from scripts.ats_market_queue import queue


class MarketQueue(unittest.TestCase):
    def test_existing_blocked_and_held(self):
        url = 'https://example.jobs.personio.de/'
        company = dict(id='test', name='Test', career_url=url, website_url=url,
                       target_countries=['DE'], collection_activation_hold=True)
        market = dict(countries={'DE': dict(current=0)}, adapters={})
        rows = queue([company], [], [], market)
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0]['hold'])
        self.assertFalse(rows[0]['enabled'])
        self.assertEqual(rows[0]['evidence'], ['career_url', 'website_url'])
        source = dict(adapter='personio-xml', id='existing', career_url=url, enabled=False)
        self.assertEqual(queue([company], [source], [], market), [])
        blocked = dict(company, website_url=None, career_url='https://jobs.ashbyhq.com/test')
        self.assertEqual(queue([blocked], [], [], market), [])
