"""Ireland Workday source: activated by the maintainer (2026-12-02); provisioning must stay idempotent."""
import json
import unittest
from pathlib import Path

from collector.company_registry import validate_registry
from collector.daily import provision
from collector.sitemap_jobposting import Scan

ROOT = Path(__file__).resolve().parents[1]
IDS = ('eli-lilly',)


class IrelandHeldSourcesTest(unittest.TestCase):
    def test_sources_and_employers_remain_held_under_provisioning(self):
        companies = json.loads((ROOT / 'data/companies.json').read_text())
        sources = json.loads((ROOT / 'data/sources.json').read_text())
        geography = json.loads((ROOT / 'data/geography.json').read_text())
        self.assertTrue(validate_registry(companies, geography, sources))
        before_companies = json.dumps(companies, sort_keys=True)
        before_sources = json.dumps(sources, sort_keys=True)
        by_company = {company['id']: company for company in companies}
        by_source = {source['id']: source for source in sources}
        for company_id in IDS:
            company = by_company[company_id]
            source = by_source['held-ie-' + company_id + '-workday']
            self.assertNotIn('collection_activation_hold', company)
            self.assertIn('IE', company['target_countries'])
            self.assertIn(source['id'], company['source_ids'])
            self.assertEqual(source['company_id'], company_id)
            self.assertTrue(source['enabled'])
            self.assertNotIn('collection_activation_hold', source)
            self.assertEqual(source['access_review'], 'allowed')
            self.assertEqual(Scan(source, object()).host, 'lilly.wd115.myworkdayjobs.com')
        for company_id in ('fidelity-investments-ie', 'regeneron-ie', 'logitech-ie'):
            self.assertNotIn(company_id, by_company)
            self.assertNotIn('held-ie-' + company_id + '-workday', by_source)
        after_companies, after_sources = provision(companies, sources)
        self.assertEqual(before_companies, json.dumps(after_companies, sort_keys=True))
        self.assertEqual(before_sources, json.dumps(after_sources, sort_keys=True))


if __name__ == '__main__':
    unittest.main()
