import datetime as dt
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('monitor_operational', Path(__file__).resolve().parents[1] / 'scripts/monitor-operational.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class MonitorTests(unittest.TestCase):
    def test_bosch_and_recovery(self):
        now = m.parse('2026-12-07T09:00:00Z')
        source = [{'id': 'sitemap-jobs-bosch-de', 'enabled': True}]
        jobs = {'jobs': [{'id': str(i), 'source_id': source[0]['id'], 'status': 'unverified'} for i in range(27)]}
        def snapshot(status, stamp, error='HTTP Error 404: Not Found'):
            return {'sources': [{'id': source[0]['id'], 'status': status, 'checked_at': stamp, 'error': error}]}
        old = snapshot('failed', '2026-12-03T22:18:44Z')
        current = snapshot('failed', '2026-12-07T08:22:11Z')
        ok = snapshot('ok', '2026-12-03T08:57:57Z', '')
        lines = m.source_alerts(source, jobs, [current, old, ok], now)
        self.assertEqual(len(lines), 1)
        for value in ('bosch', '404', '2026-12-03', '27 record'):
            self.assertIn(value, lines[0])
        self.assertEqual(m.source_alerts(source, jobs, [ok], now), [])
        with patch.object(m, 'gh') as gh:
            m.sync_issue('a/b', m.TITLES['sources'], [], [{'title': m.TITLES['sources'], 'number': 10}])
            self.assertIn('state=closed', gh.call_args.args)

    def test_eures_budget_consecutive_days_and_recheck(self):
        report = {'eures_mode': 'search', 'budget_stopped_at': 'stage', 'query_cursor': 'stage', 'query_coverage': {'reached_7d': 32, 'configured': 157}}
        reports = [(m.parse('2026-12-07T09:17:00Z'), report), (m.parse('2026-12-06T21:17:00Z'), report)]
        lines = m.eures_alerts(reports)
        self.assertIn('32/157', ' '.join(lines))
        self.assertEqual(m.eures_alerts(reports[:1]), [])
        reports.append((m.parse('2026-12-07T01:17:00Z'), {'eures_mode': 'recheck', 'recheck_coverage': {'overdue_open': 1, 'rechecked_48h': 342, 'known': 354}}))
        self.assertIn('342/354', ' '.join(m.eures_alerts(reports)))

    def test_missing_slots_with_grace(self):
        now = m.parse('2026-12-07T07:00:00Z')
        runs = {wf: [] for wf in m.SLOTS}
        missing = m.missing_slots(runs, now)
        self.assertNotIn(('collect.yml', m.parse('2026-12-07T06:17:00Z')), missing)
        self.assertIn(('eures.yml', m.parse('2026-12-06T21:17:00Z')), missing)
        runs['eures.yml'] = [{'event': 'schedule', 'createdAt': '2026-12-06T22:30:00Z'}]
        self.assertNotIn(('eures.yml', m.parse('2026-12-06T21:17:00Z')), m.missing_slots(runs, now))

    def test_collect_recovery_only_once_per_outage(self):
        now = m.parse('2026-12-07T10:00:00Z')
        last = m.parse('2026-12-06T06:17:00Z')
        marker = '<!-- dispatch collect 2026-12-07T06:17:00+00:00 -->'
        self.assertTrue(m.recovery_due(last, [], now))
        self.assertFalse(m.recovery_due(last, [marker], now))
        self.assertFalse(m.recovery_due(None, [], now))
        self.assertFalse(m.recovery_due(m.parse('2026-12-06T08:00:00Z'), [], now))

    def test_no_duplicate_issue(self):
        issues = [{'title': m.TITLES['sources'], 'number': 7}]
        with patch.object(m, 'gh') as gh:
            m.sync_issue('a/b', m.TITLES['sources'], ['alert'], issues)
            m.sync_issue('a/b', m.TITLES['sources'], ['alert again'], issues)
            self.assertTrue(all('PATCH' in call.args for call in gh.call_args_list))
            self.assertTrue(all('repos/a/b/issues/7' in call.args for call in gh.call_args_list))


if __name__ == '__main__':
    unittest.main()


class EnabledStatusTests(unittest.TestCase):
    def test_any_enabled_status_is_monitored(self):
        import datetime as dt, importlib.util, pathlib
        spec = importlib.util.spec_from_file_location('mon', pathlib.Path(__file__).resolve().parents[1] / 'scripts' / 'monitor-operational.py')
        mon = importlib.util.module_from_spec(spec); spec.loader.exec_module(mon)
        now = dt.datetime(2026, 12, 7, 8, tzinfo=dt.timezone.utc)
        sources = [{'id': 'x', 'enabled': True, 'status': 'automatic-collection-pending'}]
        catalog = {'jobs': [{'id': '1', 'source_id': 'x', 'status': 'open'}]}
        row = {'id': 'x', 'status': 'failed', 'error': 'HTTP Error 404', 'checked_at': '2026-12-03T06:00:00+00:00'}
        lines = mon.source_alerts(sources, catalog, [{'sources': [row]}], now)
        self.assertEqual(len(lines), 1)
