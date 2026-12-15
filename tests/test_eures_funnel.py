import json
import hashlib
import unittest
from copy import deepcopy
from unittest.mock import patch

from collector.eures_telemetry import Telemetry
from collector.public_sources import eures_record, eures_records
from test_public_sources import FakeEuresClient, eures_source


class FunnelTests(unittest.TestCase):
    def record(self, ident='id1', title='HR Internship'):
        raw = dict(id=ident, title=title, description='For enrolled university students',
                   locationMap={'DE': []}, employer={'name': 'Company A', 'website': 'https://www.example.org'})
        return raw, eures_record(eures_source(), raw)

    def test_funnel_after_parse_and_dedup(self):
        t = Telemetry({'example.org'})
        a, record = self.record()
        t.observe('search', a)
        t.classify('search', a, record, set())
        t.classify('search', a, record, set())
        b, record2 = self.record('id2')
        b['employer']['name'] = 'Company B'
        t.classify('search', b, record2, set())
        row, = t.result()['funnel']
        self.assertEqual(row['ids']['hr_internship'], 2)
        self.assertEqual(row['domains']['hr_internship'], 1)
        self.assertEqual(row['known_domains'], 1)
        self.assertEqual(row['multiple_employer_domains'], 1)
        self.assertEqual(row['qualified_new_domains'], 0)
        self.assertNotIn('example.org', json.dumps(t.result()))

    def test_tenants_and_missing_website_are_not_merged(self):
        t = Telemetry(set())
        for i, domain in enumerate(['one.teamtailor.com', 'two.teamtailor.com', None]):
            raw, rec = self.record('id' + str(i))
            if domain: raw['employer']['website'] = 'https://' + domain
            else: raw['employer'].pop('website')
            t.classify('search', raw, rec, set())
        row, = t.result()['funnel']
        self.assertEqual(row['ids']['hr_internship'], 3)
        self.assertEqual(row['ats_domains'], 2)
        self.assertEqual(row['qualified_new_domains'], 2)

    def test_telemetry_error_never_changes_requests_or_records(self):
        a, b = FakeEuresClient(), FakeEuresClient()
        normal = eures_records(eures_source(), a)
        with patch('collector.eures_telemetry.Telemetry.classify', side_effect=ValueError('failure')):
            failed = eures_records(eures_source(), b)
        self.assertEqual(list(normal), list(failed))
        self.assertEqual((a.posts, a.gets), (b.posts, b.gets))
        self.assertEqual(failed.stats['_internal_eures_telemetry'], {'status': 'unavailable'})

    def test_careers_host_is_not_assumed_same_company_and_overlap_separate(self):
        t = Telemetry({'example.org'})
        a, rec = self.record()
        a['employer']['website'] = 'https://careers.example.org'
        t.observe('search', a)
        t.classify('search', a, rec, set())
        t.classify('detail', a, deepcopy(rec), set())
        rows = t.result()['funnel']
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(x['qualified_new_domains'] == 1 for x in rows))
        self.assertTrue(all(x['ids']['hr_internship'] == 1 for x in rows))
        self.assertNotEqual(sum(x['ids']['hr_internship'] for x in rows), 1)

    def test_unclassifiable_and_missing_fields_do_not_invent_candidates(self):
        t = Telemetry(set())
        raw, rec = self.record('id3', title='Software developer')
        t.observe('search', raw)
        t.classify('search', raw, rec, set())
        self.assertEqual(t.result()['funnel'][0]['ids'].get('hr_internship', 0), 0)
        t.classify('search', {}, None, set())

    def test_exact_catalog_id_match_does_not_claim_cross_source_identity(self):
        known = hashlib.sha256(b'id1').digest()
        t = Telemetry(set(), {known})
        for ident in ('id1', 'id2'):
            raw, rec = self.record(ident)
            t.classify('search', raw, rec, set())
        row, = t.result()['funnel']
        self.assertEqual(row['ids']['no_exact_eures_id_in_catalog'], 1)
        self.assertEqual(row['ids']['not_in_known_eures_urls'], 2)

    def test_explicit_exclusion_does_not_count_as_qualified_new_domain(self):
        t = Telemetry(set())
        raw, _ = self.record('id4', title='Stage risorse umane')
        raw['locationMap'] = {'IT': []}
        raw['description'] = 'Tirocinio extracurriculare'
        rec = eures_record(eures_source(), raw)
        t.classify('search', raw, rec, None)
        row, = t.result()['funnel']
        self.assertEqual(row['ids']['eligibility_excluded'], 1)
        self.assertEqual(row['qualified_new_domains'], 0)
        self.assertNotIn('not_in_known_eures_urls', row['ids'])
