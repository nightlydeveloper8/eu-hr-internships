import unittest
from unittest.mock import patch

from scripts.expired_recovery import cohort, transitions, probe, shortlist

STAMP = '2026-12-13T10:00:00+00:00'
SOURCE = dict(id='test', adapter='sf-rmk', enabled=True, status='reviewed-active',
              allowed_hosts=['jobs.example.org'], sitemaps=['https://jobs.example.org/sitemap.xml'])
JOB = dict(id='x', source_id='test', source_posting_id='123', country='DE',
           url='https://jobs.example.org/job/Berlin-Pflichtpraktikum-HR/123/',
           status='unverified', last_verified_at='2026-12-09T10:00:00+00:00',
           verification=dict(reason='Verification timestamp is future, invalid or older than 48 hours'))


class Recovery(unittest.TestCase):
    def test_cohort(self):
        report = dict(id='test', status='partial', page_errors=[dict(url=JOB['url'], error='404')])
        self.assertEqual(list(cohort([JOB], [report])), [(JOB, 'detail-error')])
        self.assertEqual(list(cohort([JOB], [dict(report, status='failed')])), [(JOB, 'source-failed')])

    def test_transitions_require_new_proof(self):
        before = dict(updated_at='2026-12-12T10:00:00+00:00', jobs=[JOB])
        new = dict(JOB, status='open', link_status='verified', verification=dict(state='verified', policy_version=2))
        for stamp, outcome in [(before['updated_at'], 'unresolved'), (STAMP, 'reverified')]:
            after = dict(updated_at=STAMP, jobs=[dict(new, last_verified_at=stamp)])
            self.assertEqual(transitions(before, [], after), {'no-report/' + outcome: 1})

    def test_limits(self):
        for change in [dict(source_posting_id='456'), dict(valid_through='2026-11-01'),
                       dict(url=JOB['url'].replace('jobs.', 'other.')), dict(status='closed'),
                       dict(last_verified_at=STAMP), dict(last_verified_at='2026-11-01T10:00:00+00:00')]:
            self.assertFalse(shortlist(SOURCE, [dict(JOB, **change)], STAMP))
        self.assertIsNone(probe(dict(SOURCE, enabled=False), [JOB], None, STAMP))

    @patch('scripts.expired_recovery.sf_rmk.job_record')
    @patch('scripts.expired_recovery.sf_rmk.collect_records')
    def test_skip_inventory_and_refuse_changed_identity(self, inventory, detail):
        inventory.return_value = [dict(external_id='123')]
        self.assertIsNone(probe(SOURCE, [JOB], None, STAMP))
        detail.assert_not_called()
        inventory.return_value = [dict(external_id='789')]
        detail.return_value = dict(external_id='999')
        self.assertEqual(probe(SOURCE, [JOB, JOB], None, STAMP), dict(id='x', review_only=False))
        detail.assert_called_once()
