import unittest
from scripts.renewal_opportunities import review
from scripts.pass_inventory import shortlist
from test_pass_inventory import ITEM, rss


class ReviewTests(unittest.TestCase):
    def test_only_reviewable_unknown_boards(self):
        archive = {'scan': ['https://example.recruitee.com/o/test', 'https://jobs.ashbyhq.com/foo',
                            'https://jobs.lever.co/other/abc', 'https://jobs.lever.co/other/xyz']}
        source = dict(adapter='recruitee', allowed_hosts=['example.recruitee.com'])
        self.assertEqual(review([source], [], [], archive)['historical_review'],
                         [dict(board='lever:other', evidence=['scan'], enabled=False)])

    def test_pass_review_only(self):
        for title in ['Appui à la PFRH', 'Gestionnaire du personnel militaire', 'Égalité professionnelle']:
            rows = shortlist(rss(ITEM.replace('Assistant ressources humaines', title)))[1]
            self.assertTrue(rows[0]['sector_review'])
        for title in ['Assistant informatique de proximité SRH1', 'Candidature spontanée']:
            self.assertFalse(shortlist(rss(ITEM.replace('Assistant ressources humaines', title)))[1])
