"""JKS triage stays source-scoped and held sources cannot auto-enable."""
import json
import unittest
from pathlib import Path
from collector.classify import classify_jks_role, classify_role
from collector.employer_pages import sitemap_records
from collector.daily import provision
from collector.workday import excluded_hosts

ROOT = Path(__file__).resolve().parents[1]
class DanishSourcesTests(unittest.TestCase):
    def test_branch_only_jks_slug_and_description(self):
        sources = json.loads((ROOT / 'data/sources.json').read_text())
        source = next(s for s in sources if s['id'] == 'paesi-piccoli-jks-dk')
        base = 'https://www.jks.dk/jobs/'
        urls = [base+'praktikant-til-jks-fredericia-160824', base+'marketing-praktikant-til-jks-odense-100001', base+'praktikant-til-hr-og-rekrutteringsopgaver-hos-jks-i-odense-160782']
        xml = ('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+u+'</loc></url>' for u in urls)+'</urlset>').encode()
        class Client:
            def request(self, url): return xml, 200, url
        result = {x['url'] for x in sitemap_records(source, Client())}
        self.assertEqual(result, {urls[0], urls[2]})
        self.assertIsNone(classify_role('Praktikant til JKS Fredericia', 'Praktisk erfaring med HR og rekruttering'))
        self.assertTrue(classify_jks_role('Praktikant til JKS Fredericia', 'Praktisk erfaring med HR og rekruttering'))
        self.assertIsNone(classify_jks_role('Praktikant til JKS Fredericia', 'Praktisk erfaring med salg'))

    def test_danish_holds_and_workday_exclusion(self):
        sources = json.loads((ROOT / 'data/sources.json').read_text())
        held = [s for s in sources if s['id'] in {'held-dk-johnson-controls-workday', 'held-dk-relesys-teamtailor'}]
        self.assertEqual(len(held), 2)
        self.assertTrue(all(not s['enabled'] and s['collection_activation_hold'] for s in held))
        self.assertEqual(provision([], held)[1], held)
        self.assertNotIn('held-dk-maersk-workday', {s['id'] for s in sources})
        self.assertIn('maersk.wd3.myworkdayjobs.com', excluded_hosts())
