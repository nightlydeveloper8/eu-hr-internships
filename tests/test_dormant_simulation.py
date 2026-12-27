import unittest
from scripts.dormant_simulation import blocked_host, period, segment, simulate


def row(ident, **overrides):
    value={'source_id':ident,'historical_catalog_ids':0,'positive_staging':False,'seasonality':'unknown',
           'requests':2,'bytes':100,'seconds':3}
    value.update(overrides)
    return value


class DormantSimulationTests(unittest.TestCase):
    def test_domain_matching_has_label_boundary(self):
        self.assertTrue(blocked_host('a.example.org',{'example.org'}))
        self.assertFalse(blocked_host('notexample.org',{'example.org'}))

    def test_operational_access_never_inferred_and_blocker_excluded(self):
        matrix=[{'source_id':'s','company_id':'c','status':'disabled-after-14-empty-cycles',
                 'company_hold':'True','hold_commit':'fb6a6b0a','historical_catalog_ids':'1'}]
        sources=[{'id':'s','company_id':'c','allowed_hosts':['blocked.example'],'adapter':'test'}]
        coverage=[{'id':'s','status':'partial','pages_read':2,'inventory_complete':False,'error':'robots.txt unavailable: 403'}]
        result=segment(matrix,sources,coverage,[{'id':'c'}],[],{'blocked.example'})[0]
        self.assertFalse(result['operational_eligible']);self.assertFalse(result['conditional_candidate'])
        self.assertIn('excluded-host',result['external_or_access_flags'])
        self.assertEqual(result['inventory'],'partial')

    def test_budget_fairness_and_no_invented_outcomes(self):
        rows=[row(str(i)) for i in range(10)]
        result=simulate(rows,'7',2,days=70)
        self.assertLessEqual(result['peak_sources'],2)
        self.assertEqual(result['coverage'],10)
        self.assertEqual(result['gets'],result['visits']*2)
        self.assertIsNone(result['unobserved_opportunities'])
        self.assertEqual(result,simulate(list(reversed(rows)),'7',2,days=70))

    def test_adaptive_period_precedence(self):
        self.assertEqual(period(row('a',historical_catalog_ids=1,positive_staging=True),'adaptive'),7)
        self.assertEqual(period(row('b',positive_staging=True),'adaptive'),14)
        self.assertEqual(period(row('c',seasonality='documented'),'adaptive'),30)
        self.assertEqual(period(row('d'),'adaptive'),90)

    def test_unknown_cost_not_reported_as_known_zero(self):
        result=simulate([row('a',requests=None)],'7',1,days=14)
        self.assertGreater(result['unknown_cost_visits'],0)
        self.assertEqual(result['gets'],0)  # known subtotal, not total

    def test_current_policy_and_empty_cohort(self):
        self.assertEqual(simulate([row('a')],'current',25)['visits'],0)
        self.assertEqual(simulate([],'7',25)['coverage'],0)
        with self.assertRaises(ValueError): simulate([],'7',0)

if __name__=='__main__':unittest.main()
