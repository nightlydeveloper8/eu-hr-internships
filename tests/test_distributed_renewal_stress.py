"""Tests for the offline model, not for production scheduling."""
import unittest
from unittest.mock import patch

from scripts import distributed_renewal_stress as model


class StressModelTest(unittest.TestCase):
    def setUp(self):
        self.sid = next(iter(model.FAILED_RUN))
        self.jobs = [{'id': str(i), 'source_id': self.sid,
                      'url': f'https://example.invalid/{i}',
                      'last_verified_at': '2026-12-11T23:30:00+00:00'} for i in range(20)]
        self.registry = [{'id': self.sid, 'max_requests': 13}]

    def test_deterministic_and_budget_accounting(self):
        with patch.object(model, 'snapshot', return_value=self.registry):
            for strategy in ('current', 'distributed', 'dynamic'):
                result = model.run(strategy, self.jobs)
                self.assertEqual(result, model.run(strategy, self.jobs))
                self.assertLessEqual(result['peak_requests'], 13)
                self.assertEqual(result['requests'], result['cycles_executed'] * 3 +
                                 result['possible'] + result['discovery_served'])
                self.assertEqual(result['discovery_served'] + result['discovery_backlog'],
                                 result['cycles_executed'] * 2)
                self.assertEqual(result['missed'], 1)

    def test_slow_scenario_is_independent(self):
        result = model.slow_host_scenario()
        self.assertEqual(result['executions'], 4)
        self.assertEqual(result['requests'], 4 * (3 + 15))
        self.assertGreater(result['deferred_discoveries'], 0)

    def test_stable_offset_bounds(self):
        for job in self.jobs:
            self.assertIn(model.offset(job['url']), range(9))
            self.assertEqual(model.offset(job['url']), model.offset(job['url']))


if __name__ == '__main__':
    unittest.main()
