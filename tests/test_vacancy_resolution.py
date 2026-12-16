import csv, json, tempfile, unittest
from datetime import date
from pathlib import Path
from scripts.vacancy_resolution import Resolver, FIELDS, read_input, run
from scripts.source_discovery.identity import Registry

class ResolutionTest(unittest.TestCase):
 def setUp(self):
  self.sources=[dict(id='s1', adapter='lever', board='acme', employer='Acme BV', enabled=True, career_url='https://jobs.lever.co/acme'),dict(id='s2',adapter='lever',board='other',employer='Other',enabled=False,career_url='https://jobs.lever.co/other')]
  self.companies=[dict(id='c1',name='Acme B.V.',aliases=['Acme Group'],source_ids=['s1'],website_url='https://acme.example'),dict(id='c2',name='Other',aliases=[],source_ids=['s2'],website_url='https://other.example')]
  self.jobs=[dict(id='j1',source_id='s1',external_id='123',url='https://jobs.lever.co/acme/123',employer='Acme BV',title='HR Intern',country='NL',city='Utrecht',status='open',link_status='verified',last_verified_at='2026-12-15T12:00:00+00:00',verification={'state':'verified','policy_version':2}),dict(id='j2',source_id='s1',external_id='456',url='https://jobs.lever.co/acme/456',employer='Acme BV',title='HR Intern',country='NL',city='Amsterdam',status='closed')]
  self.r=Resolver(self.sources,self.companies,self.jobs,{'vacancies':{},'inventories':{'i':{'url':'https://jobs.lever.co/acme'}}},Registry(self.sources,self.companies,self.jobs),date(2026,12,16))
 def row(self,**kw): return dict.fromkeys(FIELDS,'') | kw
 def test_exact_fresh_and_closed(self):
  self.assertEqual(self.r.resolve(self.row(official_vacancy_url=self.jobs[0]['url']))['category'],'existing-open')
  self.assertEqual(self.r.resolve(self.row(official_vacancy_url=self.jobs[1]['url']))['category'],'historical-closed')
  self.jobs[0]['last_verified_at']='2026-01-01T00:00:00+00:00'
  self.assertEqual(self.r.resolve(self.row(official_vacancy_url=self.jobs[0]['url']))['category'],'existing-unverified')
 def test_no_weak_merge_and_geography(self):
  x=self.r.resolve(self.row(company='Acme Group',title='HR Intern',city='Utrecht'))
  self.assertEqual(x['category'],'possible-duplicate'); self.assertEqual(x['catalog_exact_ids'],[])
  y=self.r.resolve(self.row(company='Acme BV',title='HR Intern',city='Eindhoven'))
  self.assertFalse(y['catalog_possible_ids'])
 def test_scoped_ids_and_exclusion(self):
  x=self.r.resolve(self.row(company='Acme',title='Different',original_job_id='123'))
  self.assertFalse(x['catalog_exact_ids'])
  x=self.r.resolve(self.row(company='Acme BV',title='Different',original_job_id='123',inventory_url='https://jobs.lever.co/acme'))
  self.assertEqual(x['catalog_exact_ids'],['j1']); self.assertFalse(x['access_granted'])
  x=self.r.resolve(self.row(official_vacancy_url=self.jobs[0]['url'],access_review_status='disallowed'))
  self.assertEqual(x['category'],'excluded')
 def test_false_positive_negative_set(self):
  rows=[self.row(company='Acme BV',title='HR Intern',city='Eindhoven'), self.row(company='Acme Group',title='HR Intern',city='Utrecht'), self.row(company='Acme',title='Different',original_job_id='123'), self.row(company='Other',title='HR Analyst',inventory_url='https://jobs.lever.co/acme')]
  self.assertEqual(sum(bool(self.r.resolve(row)['catalog_exact_ids']) for row in rows),0)
 def test_discovery_registry_vacancy_is_hint(self):
  self.r.discovery['vacancies']['v1']={'urls':['https://jobs.lever.co/other/888'], 'keys':['url:https://jobs.lever.co/other/888']}
  x=self.r.resolve(self.row(company='Other',title='HR Intern',official_vacancy_url='https://jobs.lever.co/other/888'))
  self.assertEqual(x['discovery_vacancy_ids'],['v1']); self.assertEqual(x['category'],'possible-duplicate'); self.assertFalse(x['catalog_exact_ids'])
 def test_missing_and_import(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'leads.csv'; p.write_text('company,title\nAcme,HR Intern\n')
   rows=read_input(p); self.assertEqual(rows[0]['deadline'],''); self.assertEqual(len(run(rows,self.r)),1)
 def test_inventory_and_no_authorization(self):
  x=self.r.resolve(self.row(company='Acme BV',title='New title',inventory_url='https://jobs.lever.co/acme'))
  self.assertEqual(x['category'],'new-active-source'); self.assertEqual(x['known_inventory_ids'],['i']); self.assertFalse(x['verified_by_resolution'])
 def test_conflicting_tenant_not_exact(self):
  x=self.r.resolve(self.row(company='Other',title='HR Analyst',inventory_url='https://jobs.lever.co/acme'))
  self.assertEqual(x['category'],'possible-duplicate'); self.assertFalse(x['catalog_exact_ids'])
if __name__=='__main__': unittest.main()
