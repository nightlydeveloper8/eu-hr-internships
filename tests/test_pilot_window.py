import unittest
from datetime import datetime, timedelta, timezone

from scripts.pilot_window import EVENING, MORNING, decide, record, slot_index

START = '2026-12-16T00:00:00Z'
T0 = datetime(2026, 12, 16, tzinfo=timezone.utc)


def env(**extra):
    base = {'PP_INVENTORY_STAGING': 'enabled', 'PP_INVENTORY_PILOT_START': START,
            'EVENT_NAME': 'schedule', 'EVENT_SCHEDULE': MORNING}
    base.update(extra)
    return base


class Window(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(decide(env(), T0 - timedelta(seconds=1))['pilot_status'], 'not-started')
        self.assertTrue(decide(env(), T0)['run'])
        self.assertTrue(decide(env(), T0 + timedelta(days=7, seconds=-1))['run'])
        last = decide(env(), T0 + timedelta(days=7))
        self.assertEqual((last['pilot_status'], last['run']), ('expired', False))
        self.assertEqual(last['end'], '2026-12-23T00:00:00Z')

    def test_invalid_or_missing_configuration(self):
        for bad in ({'PP_INVENTORY_PILOT_START': ''}, {'PP_INVENTORY_PILOT_START': '2026-12-16'},
                    {'PP_INVENTORY_PILOT_START': '2026-12-16T00:00:00+01:00'},
                    {'PP_INVENTORY_PILOT_START': '2026-13-40T00:00:00Z'},
                    {'EVENT_SCHEDULE': '0 0 * * *'}, {'EVENT_NAME': 'push'}):
            self.assertFalse(decide(env(**bad), T0 + timedelta(hours=5))['run'], bad)
        self.assertEqual(decide({}, T0)['pilot_status'], 'disabled')

    def test_early_stop_through_existing_variable(self):
        result = decide(env(PP_INVENTORY_STAGING='stopped'), T0 + timedelta(days=1))
        self.assertEqual((result['pilot_status'], result['run']), ('stopped', False))

    def test_manual_runs_never_extend_the_window(self):
        manual = env(EVENT_NAME='workflow_dispatch', EVENT_SCHEDULE='')
        self.assertTrue(decide(manual, T0 + timedelta(days=2))['run'])
        self.assertFalse(decide(manual, T0 + timedelta(days=8))['run'])
        self.assertFalse(decide(manual, T0 - timedelta(days=1))['run'])

    def test_slot_counts_match_plan(self):
        end = T0 + timedelta(days=7, seconds=-1)
        self.assertEqual((slot_index(T0, end, 'pass'), slot_index(T0, end, 'nl')), (14, 7))
        self.assertIsNone(slot_index(T0, T0 + timedelta(hours=4), 'pass'))
        midday = datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)
        self.assertEqual(slot_index(T0, T0 + timedelta(days=1), 'pass'), 2)
        self.assertEqual(slot_index(midday, midday + timedelta(days=7, seconds=-1), 'pass'), 14)
        self.assertEqual(slot_index(midday, midday + timedelta(days=7, seconds=-1), 'nl'), 7)


class Ledger(unittest.TestCase):
    def setUp(self):
        self.decision = decide(env(), T0 + timedelta(hours=5))

    def test_retry_replaces_the_same_slot(self):
        at = T0 + timedelta(hours=5)
        _, ledger = record({}, [], self.decision, 'pass', True, 'failed', '9', at)
        report, ledger = record({}, ledger, self.decision, 'pass', True, 'succeeded', '9',
                                at + timedelta(hours=12))
        self.assertEqual(len(ledger), 1)
        self.assertEqual(report['pilot']['slot_index'], 1)
        self.assertEqual(report['pilot']['executed_slots'], 1)
        self.assertEqual(report['pilot']['planned_slots'], 14)

    def test_manual_runs_are_logged_but_not_counted(self):
        report, ledger = record({}, [], self.decision, 'nl', False, 'succeeded', '10',
                                T0 + timedelta(hours=6))
        self.assertEqual((report['pilot']['slot_index'], report['pilot']['executed_slots']), (None, 0))
        self.assertEqual(len(ledger), 1)

    def test_evening_schedule_is_accepted(self):
        self.assertTrue(decide(env(EVENT_SCHEDULE=EVENING), T0 + timedelta(hours=17))['run'])


if __name__ == '__main__':
    unittest.main()
