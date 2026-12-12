import unittest

from scripts import promotion_preview as preview
from test_nl_public_inventory import MAP, STAMP, URL, inspect, page, sitemap


class PromotionPreview(unittest.TestCase):
    def setUp(self):
        body = page(description='Je bent een hbo-student. Personeelsadministratie en ondersteuning. '*12)
        self.pages = {MAP: sitemap(URL), URL: body}
        self.row = dict(inspect(URL, body, STAMP), possible_duplicate=False)

    def test_listing_only_and_idempotent(self):
        jobs = preview.screen([self.row]*2, self.pages, [], STAMP)
        self.assertEqual(len(jobs), 1)
        self.assertEqual(preview.screen([self.row], self.pages, jobs, STAMP), [])
        result = preview.simulate({'jobs': [], 'updated_at': STAMP}, jobs, STAMP)
        self.assertEqual(result['NL']['net'], 1)
        self.assertEqual(result['total']['direct'], 0)
        self.assertEqual(result['lostIds'], 0)

    def test_reject_inconsistent_or_old_proof(self):
        for changes in [dict(id='other'), dict(policy=1), dict(employer='Other'),
                        dict(direct=True), dict(possible_duplicate=True), dict(listing={})]:
            self.assertEqual(preview.screen([dict(self.row, **changes)], self.pages, [], STAMP), [])
        for clock in ['2026-12-11T00:00:00+00:00', '2026-12-14T08:00:01+00:00']:
            self.assertEqual(preview.screen([self.row], self.pages, [], clock), [])
        for pages in [{MAP: sitemap(URL)}, {MAP: sitemap(URL+'-other'), URL: page()}]:
            self.assertEqual(preview.screen([self.row], pages, [], STAMP), [])
        with self.assertRaises(ValueError):
            preview.Replay(self.pages).request('https://outside.invalid')
