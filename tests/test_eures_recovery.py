import unittest
from collector.daily import eures_rechecks
from collector.public_sources import (country_rotation, EURES_PAIR_QUERIES,
                                      EURES_SECOND_TITLES, eures_records)
from test_eures_country_rotation import ITEM, source


class Recovery(unittest.TestCase):
    def test_only_reviewed_country_variants(self):
        self.assertTrue(set(EURES_SECOND_TITLES.values()) <= set(EURES_PAIR_QUERIES))
        history = []
        for expected in ['stage rh', 'stage recrutement', 'internship hr', 'stage rh']:
            self.assertEqual(next(country_rotation(['BE'], EURES_PAIR_QUERIES, history))[1], expected)
            history.append(dict(checked_at='2026-12-13', country_searches={'BE':dict(query=expected)}))

    def test_known_repost_does_not_reward_search_order(self):
        class Pages:
            def post_json(self, url, criteria):
                if not criteria['keywords']:
                    return dict(jvs=[])
                key = 'new' if criteria['keywords'][0]['keyword'] == 'stage rh' else ITEM['id']
                return dict(jvs=[dict(ITEM, id=key)])
        for queries in [['stage rh','stage hrm'], ['stage hrm','stage rh']]:
            result = eures_records(dict(source(), queries=queries), Pages())
            self.assertEqual(result.stats['duplicate_candidate_credits_removed'], 1)
            latest = result.stats['query_yield_history'][-1]
            self.assertEqual(sum(m for p,m in latest['queries'].values()), 0)
            self.assertEqual(len(result), 1)

    def test_expiring_proof_first_only_within_overdue(self):
        jobs = [dict(source_id='eu', url=u, status=status,
                     verification=dict(checked_at=f'2026-12-11T{hour}:00:00Z'))
                for u,status,hour in [('a','open',10), ('b','open',11), ('c','unverified',8)]]
        order = eures_rechecks(jobs,'eu',{'a':'2026-12-11T19:00:00Z',
                                         'b':'2026-12-11T16:00:00Z',
                                         'c':'2026-12-11T14:00:00Z'}, '2026-12-13T09:00:00Z')
        self.assertEqual(order, ['a','b','c'])

    def test_expired_copy_does_not_displace_still_current_proof(self):
        jobs = [dict(source_id='eu', url=u, status='open',
                     verification=dict(checked_at=f'2026-12-11T{hour}:00:00Z'))
                for u,hour in [('expired','08'),('current','13')]]
        lookups = {job['url']:job['verification']['checked_at'] for job in jobs}
        self.assertEqual(eures_rechecks(jobs,'eu',lookups,'2026-12-13T09:00:00Z',
                                       overdue_open_only=True), ['current','expired'])
