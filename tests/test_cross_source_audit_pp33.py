import unittest
from scripts.cross_source_audit_pp33 import pair, audit


class CrossSourceAuditTests(unittest.TestCase):
    def setUp(self):
        self.public = {'id':'public', 'source_id':'eures', 'source_type':'eures-search',
                       'employer':'Example GmbH', 'countries':['DE'], 'city':'Berlin',
                       'title':'Praktikum Personalmanagement', 'status':'open',
                       'url':'https://example.org/eures/123', 'published_at':'2026-03-01'}
        self.direct = {'id':'direct', 'source_id':'direct', 'source_type':'employer-sitemap',
                       'employer':'Example GmbH', 'countries':['DE'], 'city':'Berlin',
                       'title':'Praktikum Personalmanagement', 'status':'open',
                       'url':'https://jobs.example.org/jobs/123', 'source_posting_id':'123',
                       'published_at':'2026-03-01'}

    def test_title_and_employer_are_never_confirmation(self):
        self.assertEqual(pair(self.public,self.direct)['classification'],'possible')
        self.assertEqual(audit([self.public,self.direct])['catalog_records'],2)

    def test_explicit_external_job_url_is_only_a_candidate(self):
        p = dict(self.public, external_application_url=self.direct['url'])
        self.assertEqual(pair(p,self.direct)['classification'],'exact-url-candidate')
        self.assertEqual(audit([p,self.direct])['catalog_records'],2)

    def test_negative_location_and_requisition(self):
        for direct in (dict(self.direct,city='München'),
                       dict(self.direct,source_posting_id='456',url='https://jobs.example.org/jobs/456')):
            with self.subTest(direct=direct):
                self.assertEqual(pair(self.public,direct)['classification'],'possible')

    def test_agency_branches_do_not_become_confirmed(self):
        public = dict(self.public, employer='Randstad', city='Berlin')
        direct = dict(self.direct, employer='Randstad', city='Hamburg')
        self.assertEqual(pair(public,direct)['classification'],'possible')

    def test_similar_distinct_roles_are_not_merged(self):
        self.assertEqual(pair(dict(self.public,title='Praktikum Recruiting'),
                              dict(self.direct,title='Praktikum Recruiting Operations'))['classification'],'possible')
        self.assertIsNone(pair(dict(self.public,title='Praktikum Recruiting'),
                               dict(self.direct,title='Praktikum Payroll')))

    def test_multilingual_title_and_years_do_not_prove_identity(self):
        self.assertIsNone(pair(dict(self.public,title='Human Resources Internship'),
                               dict(self.direct,title='Praktikum Personalmanagement')))
        dated=pair(dict(self.public,title='Praktikum HR 2026'),dict(self.direct,title='Praktikum HR 2027'))
        self.assertTrue(dated is None or dated['classification']=='possible')
        self.assertEqual(pair(self.public,dict(self.direct,published_at='2027-03-01'))['classification'],'possible')

    def test_multilocation_and_ambiguous_names_remain_distinct(self):
        self.assertIsNone(pair(dict(self.public,employer='Unknown'),dict(self.direct,employer='Unknown')))
        other=dict(self.direct,id='direct2',source_id='direct2',city='Hamburg')
        result=audit([self.public,self.direct,other])
        self.assertEqual(result['catalog_records'],3)
        self.assertTrue(all(x['classification']=='possible' for x in result['pairs']))


if __name__ == '__main__':
    unittest.main()
