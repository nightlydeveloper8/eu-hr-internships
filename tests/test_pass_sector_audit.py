import unittest
from scripts.pass_sector_audit import audit, sector_page, FEED, BASE, page_url

FILTERS = ('<option value="1103" selected="selected">Ressources humaines</option>'
           '<input name="field_type_de_contrat_value[stage]" checked="checked">'
           'Nombre de résultat(s) : 1 <a href="/offre/abc">')


class FacetTests(unittest.TestCase):
    def test_filter_and_unique_urls(self):
        self.assertEqual(sector_page(FILTERS + FILTERS), (1, {BASE + '/offre/abc'}))
        for bad in [FILTERS.replace('1103', '1200'), FILTERS.replace('checked', 'disabled'),
                    FILTERS + '<input name="field_type_de_contrat_value[apprentissage]" checked="checked">']:
            with self.assertRaises(ValueError):
                sector_page(bad)

    def test_sector_does_not_upgrade_non_hr(self):
        rss = f"""<rss xmlns:dc="http://purl.org/dc/elements/1.1/"><channel>
        <item><link>{BASE}/offre/abc</link><title>Assistant informatique</title>
        <source url="{FEED}"/><dc:identifier>S-2026-123</dc:identifier></item></channel></rss>"""
        pages = {FEED: rss.encode(), page_url(0): FILTERS.encode(), BASE + '/offre/abc': b'not enough'}
        report = audit(pages.__getitem__)
        self.assertEqual(report['shortlisted'], 0)
        self.assertEqual(report['sector_only'], 1)
        self.assertEqual(report['observations'][0]['status'], 'manual-review')
        pages[page_url(0)] = FILTERS.replace('abc', 'other').encode()
        with self.assertRaisesRegex(ValueError, 'inconsistent'):
            audit(pages.__getitem__)
        pages[page_url(0)] = pages[page_url(1)] = FILTERS.replace(': 1 ', ': 2 ').encode()
        with self.assertRaisesRegex(ValueError, 'Repeated page'):
            audit(pages.__getitem__)
