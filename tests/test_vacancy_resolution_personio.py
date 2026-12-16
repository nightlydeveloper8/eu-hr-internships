import unittest
from datetime import date
from scripts.source_discovery.identity import Registry
from scripts.vacancy_resolution import Resolver, FIELDS
from scripts.vacancy_resolution.personio import parse

class PersonioTests(unittest.TestCase):
 def setUp(self):
  self.sources=[dict(id='source-a',adapter='personio-xml',career_url='https://alpha.jobs.personio.de/',employer='Alpha GmbH',enabled=False)]
  self.companies=[dict(id='company-a',name='Alpha GmbH',source_ids=['source-a'],career_url='https://alpha.jobs.personio.de/',evidence_url='https://alpha.jobs.personio.de/job/123',collection_activation_hold=True)]
  self.jobs=[dict(id='job-a',source_id='source-a',external_id='123',url='https://alpha.jobs.personio.de/job/123',employer='Alpha GmbH',title='HR Intern',city='Berlin',country='DE',status='unverified')]
  self.resolver=Resolver(self.sources,self.companies,self.jobs,{'vacancies':{},'inventories':{}},Registry(self.sources,self.companies,self.jobs),date(2026,12,16))
 def row(self,url,**kw): return dict.fromkeys(FIELDS,'') | dict(company='Alpha',title='HR Intern',city='Berlin',country='DE',official_vacancy_url=url) | kw
 def test_cross_host_probable_and_hold(self):
  x=self.resolver.resolve(self.row('https://alpha.jobs.personio.com/job/123?language=de',original_job_id='123'))
  p=x['personio_reconciliation']; self.assertEqual(p['state'],'probable-cross-host'); self.assertEqual(p['possible_catalog_ids'],['job-a']); self.assertFalse(x['catalog_exact_ids'])
  self.assertEqual(p['company_evidence_matches'][0]['identity'],'possible-cross-host'); self.assertTrue(p['activation_hold'])
  self.assertEqual(x['dimensions']['registered_source_candidate_state'],'hold'); self.assertNotIn('vacancy-current-verification',x['dimensions']['queues']); self.assertFalse(x['access_granted'])
 def test_same_host_exact_but_does_not_grant_access(self):
  x=self.resolver.resolve(self.row('https://alpha.jobs.personio.de/job/123?language=de'))
  self.assertEqual(x['catalog_exact_ids'],['job-a']); self.assertEqual(x['personio_reconciliation']['state'],'same-host'); self.assertFalse(x['access_granted'])
 def test_different_tenant_and_same_id(self):
  x=self.resolver.resolve(self.row('https://beta.jobs.personio.com/job/123'))
  self.assertEqual(x['personio_reconciliation']['company_candidates'],[]); self.assertFalse(x['catalog_exact_ids']); self.assertFalse(x['personio_reconciliation']['possible_catalog_ids'])
 def test_untrusted_or_invalid_urls_fail_closed(self):
  urls=['http://alpha.jobs.personio.com/job/123','https://alpha.jobs.personio.com.evil.example/job/123','https://alpha.jobs.personio.com/job/123/extra','https://alpha.jobs.personio.com/job/','https://alpha.jobs.personio.com/job/123?language=de&language=en','https://alpha.jobs.personio.com/job/123?job=5','https://alpha.jobs.personio.com:443/job/123','https://alpha.jobs.personio.com/job/123#x','https://alpha.jobs.personio.com/job/abc','https://user@alpha.jobs.personio.com/job/123']
  for url in urls:
   with self.subTest(url=url):
    self.assertIsNone(parse(url)); self.assertFalse(self.resolver.resolve(self.row(url,original_job_id='123',official_careers_url='https://alpha.jobs.personio.de/'))['catalog_exact_ids'])
 def test_ambiguous_source_and_conflicting_ids(self):
  x=self.resolver.resolve(self.row('https://alpha.jobs.personio.de/job/123',original_job_id='456'))
  self.assertFalse(x['catalog_exact_ids']); self.assertEqual(x['personio_reconciliation']['state'],'conflicting-original-id')
  company=dict(self.companies[0],id='company-b'); self.resolver.companies.append(company)
  x=self.resolver.resolve(self.row('https://alpha.jobs.personio.com/job/123'))
  self.assertEqual(x['personio_reconciliation']['state'],'ambiguous-tenant-or-company'); self.assertFalse(x['catalog_exact_ids'])
  x=self.resolver.resolve(self.row('https://alpha.jobs.personio.de/job/123')); self.assertFalse(x['catalog_exact_ids']); self.assertIn('job-a',x['catalog_possible_ids'])
 def test_registered_tenant_with_different_employer_is_ambiguous(self):
  x=self.resolver.resolve(self.row('https://alpha.jobs.personio.de/job/123',company='Another Employer'))
  self.assertEqual(x['personio_reconciliation']['state'],'tenant-owner-name-conflict'); self.assertFalse(x['catalog_exact_ids']); self.assertIn('job-a',x['catalog_possible_ids'])
 def test_evidence_without_catalog(self):
  self.resolver.jobs=[]
  x=self.resolver.resolve(self.row('https://alpha.jobs.personio.com/job/123'))
  self.assertEqual(x['category'],'possible-duplicate'); self.assertTrue(x['personio_reconciliation']['company_evidence_matches']); self.assertFalse(x['catalog_exact_ids'])
if __name__=='__main__': unittest.main()
