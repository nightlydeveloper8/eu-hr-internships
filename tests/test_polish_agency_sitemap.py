"""Polish slug selection and guarded agency rollout."""
import unittest
from unittest.mock import Mock

from collector.adapters import collect
from collector.daily import provision
from collector.employer_pages import polish_agency_slug_candidate
from collector.pipeline import ROOT, read


class PolishAgencySitemapTests(unittest.TestCase):
    def test_polish_title_and_location_slug(self):
        self.assertTrue(polish_agency_slug_candidate(
            'https://www.randstad.pl/znajdz-prace/sta%C5%BCysta-ds-rekrutacji_poznan_105818/'))
        self.assertTrue(polish_agency_slug_candidate(
            'https://www.randstad.pl/znajdz-prace/praktyki-studenckie-dzial-kadr_warszawa_105819/'))
        self.assertFalse(polish_agency_slug_candidate(
            'https://www.randstad.pl/znajdz-prace/specjalista-kadr?search=stazysta'))

    def test_rollout_and_hold_guard_and_provisioning_is_idempotent(self):
        companies = read(ROOT / 'data/companies.json', [])
        sources = read(ROOT / 'data/sources.json', [])
        source = next(source for source in sources if source['id'] == 'held-randstad-pl-jobposting')
        self.assertTrue(source['enabled'])
        client = Mock()
        with self.assertRaisesRegex(ValueError, 'collection activation hold'):
            collect(dict(source, enabled=True, collection_activation_hold=True), client)
        self.assertEqual(client.mock_calls, [])
        self.assertEqual(provision(companies, sources), (companies, sources))

    def test_uuid_inventory_preserves_numeric_posting_identity(self):
        from collector.pipeline import align_observations
        from collector.employer_pages import sitemap_records
        source = next(s for s in read(ROOT / 'data/sources.json', [])
                      if s['id'] == 'held-randstad-pl-jobposting')
        root = 'https://www.randstad.pl/znajdz-prace/'
        slug = 'praktykantka-w-dziale-rekrutacji_katowice_'
        old = root + slug + '94458'
        url = root + slug + 'ef1965f1-216c-49c2-8417-6bce0f301608'
        client = Mock()
        entries = [url+'/', url, url+'?lang=en', url[:-1], old,
                   url.replace('www.randstad.pl', 'other.invalid')]
        xml = '<urlset>' + ''.join('<url><loc>'+u+'</loc></url>' for u in entries) + '</urlset>'
        client.request.return_value = (xml.encode(), 200, source['sitemaps'][0])
        records = sitemap_records(dict(source, known_job_urls=[old]), client)
        self.assertEqual([r['url'] for r in records], [url])
        record = dict(id='historical', source_id=source['id'], source_posting_id='94458',
                      url=old, status='open', first_discovered_at='2026-11-25T00:00:00+00:00')
        observed = dict(record, url=url, id='new')
        _, current = align_observations([record], [observed])
        self.assertEqual(current[0]['id'], 'historical')
        _, other = align_observations([record], [dict(observed, source_posting_id='99999')])
        self.assertEqual(other[0]['id'], 'new')
