import unittest

from collector.pass_fr import BASE, FEED, candidates, inspect_detail
from scripts.pass_inventory import plan, run

ITEM = f"""<item><title>Assistant ressources humaines</title><link>{BASE}/offre/test</link>
<description><p>Text&nbsp;example</p></description><source url="{FEED}"/>
<dc:identifier>S-2026-123</dc:identifier></item>"""


def rss(items=ITEM):
    return ('<rss xmlns:dc="http://purl.org/dc/elements/1.1/"><channel>' +
            items + '</channel></rss>').encode()


class PassTests(unittest.TestCase):
    def test_real_feed_shapes_without_contacts(self):
        count, rows = candidates(rss(ITEM + ITEM.replace('S-2026', 'A-2026').replace('/test', '/other')))
        self.assertEqual((count, len(rows)), (2, 1))
        self.assertNotIn('example', str(rows))
        self.assertFalse(candidates(rss(ITEM.replace('ressources humaines', 'marketing')))[1])

    def test_reject_bad_inventories(self):
        for data in [rss(''), rss(ITEM * 2), rss(ITEM.replace(BASE + '/offre', 'https://other.test/offre')),
                     rss(ITEM.replace(FEED, BASE + '/flux/offres')), b'<!DOCTYPE rss>' + rss()]:
            with self.assertRaises(ValueError):
                candidates(data)

    def test_change_and_expiry_are_independent(self):
        rows = candidates(rss())[1]
        state = {rows[0]['id']: dict(at=100, digest=rows[0]['digest'])}
        self.assertFalse(plan(rows, state, 101))
        self.assertEqual(plan(rows, state, 100 + 36 * 3600), rows)
        changed = candidates(rss(ITEM.replace('Text', 'Changed')))[1]
        self.assertEqual(plan(changed, state, 101), changed)
        self.assertEqual(state[rows[0]['id']]['at'], 100)

    def test_detail_checks_country_title_degree_contract_and_id(self):
        row = candidates(rss())[1][0]
        html = '<h1>Assistant ressources humaines</h1><p class="field--name-field-pays x">FRANCE</p>'
        for name, value in [('type-de-contrat', 'Stage'), ('numero-d-offre', row['ref']),
                            ('niveau-de-diplome-prepare', 'Niveau 6'),
                            ('domaine-d-activite', 'Ressources humaines')]:
            html += f'<li class="field--name-field-{name} x">Label {value}</li>'
        self.assertEqual(inspect_detail(row, html), 'matched-detail')
        for word in ['FRANCE', 'Assistant', 'Niveau 6', 'Stage', row['ref']]:
            self.assertEqual(inspect_detail(row, html.replace(word, 'other')), 'review')

    def test_budget_zero_and_robots(self):
        class Client:
            def permitted(self, url):
                return url == FEED

            def request(self, url, timeout):
                return rss(), 200, url

        self.assertEqual(run(Client(), {}, 0, [])['deferred'], 1)
        with self.assertRaisesRegex(ValueError, 'Robots'):
            run(Client(), {}, 1, [])
