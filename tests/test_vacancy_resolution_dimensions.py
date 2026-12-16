import unittest
from datetime import date
from scripts.vacancy_resolution import deduplicate
from tests.test_vacancy_resolution import ResolutionTest

class DimensionsTest(ResolutionTest):
 def test_closed_independent_of_active_source(self):
  x=self.r.resolve(self.row(company='Acme BV',title='Talent',inventory_url='https://jobs.lever.co/acme',classification='closed',access_review_status='not_reviewed_for_automation'))
  self.assertEqual(x['category'],'historical-closed'); self.assertEqual(x['dimensions']['source_state'],'active')
  self.assertIn('closed',x['dimensions']['queues']); self.assertIn('inventory-qualification',x['dimensions']['queues'])
  self.assertNotIn('vacancy-current-verification',x['dimensions']['queues']); self.assertEqual(x['dimensions']['access_review'],'review-required')
  self.assertEqual(x['dimensions']['staging_admission'],'not-admitted')
 def test_deadline_and_form_claim(self):
  x=self.r.resolve(self.row(company='Foo',title='HR',deadline='2026-12-15',classification='verified_public_form',application_evidence='form'))
  self.assertEqual(x['dimensions']['temporal_state'],'deadline-passed'); self.assertNotIn('vacancy-current-verification',x['dimensions']['queues'])
  self.assertEqual(x['dimensions']['application_evidence'],'public-form-claimed'); self.assertFalse(x['verified_by_resolution'])
  x=self.r.resolve(self.row(company='Foo',title='HR',deadline='2026-12-16'))
  self.assertEqual(x['dimensions']['temporal_state'],'unknown')
 def test_custom_ats_is_not_detected_or_unsupported(self):
  x=self.r.resolve(self.row(company='Foo',title='HR',ats='Recruitee',official_vacancy_url='https://jobs.foo.example/o/hr',source_evidence='claim'))
  d=x['dimensions']; self.assertEqual(d['ats_declared'],'Recruitee'); self.assertEqual(d['ats_detected'],[])
  self.assertEqual(d['adapter_compatibility'],'undetermined-declared-provider'); self.assertNotEqual(x['category'],'new-unsupported-ats')
 def test_blocked_access_does_not_authorize(self):
  x=self.r.resolve(self.row(company='Acme BV',title='HR Analyst',inventory_url='https://jobs.lever.co/acme',access_review_status='smartrecruiters_automation_not_approved'))
  self.assertEqual(x['dimensions']['access_review'],'blocked-or-excluded'); self.assertFalse(x['access_granted']); self.assertEqual(x['dimensions']['staging_admission'],'not-admitted')
 def test_dedup_keeps_members_and_conflicts(self):
  row=self.row(company='Foo',title='HR',official_vacancy_url='https://jobs.foo.example/roles/hr',classification='unverified')
  a=self.r.resolve(row); b=self.r.resolve(row | {'source_evidence':'new evidence'})
  c=self.r.resolve(row | {'classification':'closed'})
  groups=deduplicate([a,b,c]); self.assertEqual([len(g['members']) for g in groups],[2,1]); self.assertTrue(all(g['conflict_with_input'] for g in groups))
  self.assertNotIn('vacancy-current-verification',groups[1]['queues']); self.assertNotIn('vacancy-current-verification',groups[0]['queues']); self.assertIn('insufficient-evidence',groups[0]['queues'])
 def test_generic_url_never_deduplicates(self):
  a=self.r.resolve(self.row(company='Foo',title='HR',official_vacancy_url='https://jobs.foo.example/jobs'))
  self.assertEqual(len(deduplicate([a,a])),2)
