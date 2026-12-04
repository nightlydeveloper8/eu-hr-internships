import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from collector.daily import collect_shard, rotation_due, merge, fingerprint, employer_report
from collector.pipeline import reconcile


SOURCE = dict(id='rotation-test', employer='Example', enabled=True, adapter='universal-employer',
              allowed_hosts=['example.org'], start_urls=['https://example.org/'])
ROTATED = {SOURCE['id']}
START = datetime(2026, 12, 4, tzinfo=timezone.utc)


class RotationTests(unittest.TestCase):
    def test_weekly_slot_and_known_or_promoted_sources_stay_daily(self):
        dates = [(START + timedelta(days=n)).isoformat() for n in range(7)]
        self.assertEqual(sum(rotation_due(SOURCE, day, ROTATED, [], {}) for day in dates), 1)
        for day in dates:
            self.assertTrue(rotation_due(SOURCE, day, ROTATED, [{'source_id': SOURCE['id'], 'status': 'unverified'}], {}))
            self.assertTrue(rotation_due(SOURCE, day, ROTATED, [], {SOURCE['id']: {'rotation_promoted': True}}))
            self.assertTrue(rotation_due(SOURCE, day, ROTATED, [{'source_id': 'other', 'duplicate_source_ids': [SOURCE['id']], 'status': 'open'}], {}))

    def test_new_stage_promotes_and_promotion_survives_failure(self):
        dates = [(START + timedelta(days=n)).isoformat() for n in range(7)]
        day = next(day for day in dates if rotation_due(SOURCE, day, ROTATED, [], {}))
        report = {'id': SOURCE['id'], 'employer': 'Example', 'adapter': 'universal-employer', 'status': 'partial', 'checked_at': day}
        part = {'report': report, 'jobs': [{'internship_type': 'internship'}], 'closure_eligible': []}
        def run(prior, outcome):
            def fake_read(path, default):
                return {'sources': [prior]} if path.name == 'coverage.json' and prior else default
            with tempfile.TemporaryDirectory() as tmp, patch('collector.daily.provision_files', return_value=([], [SOURCE])), \
                 patch('collector.daily.rotation_ids', return_value=ROTATED), patch('collector.daily.read', side_effect=fake_read), \
                 patch('collector.daily.now', return_value=day), patch('collector.daily.PageCache'), \
                 patch('collector.daily.process_source', side_effect=outcome):
                return collect_shard(shards=1, output=Path(tmp)/'shard-0.json')['parts'][0]['report']
        promoted = run(None, lambda *args, **kwargs: part)
        self.assertTrue(promoted['rotation_promoted'])
        failed = run(promoted, RuntimeError('transient failure'))
        self.assertEqual(failed['status'], 'failed')
        self.assertTrue(failed['rotation_promoted'])

    def test_deferred_report_is_not_marked_as_attempted_or_fresh(self):
        part = dict(report=dict(id=SOURCE['id'], status='deferred', checked_at=START.isoformat()), jobs=[])
        companies = [dict(id='company', name='Company', source_ids=[SOURCE['id']])]
        row = employer_report(companies, [SOURCE], [part], START.isoformat(), [])['employers'][0]
        self.assertEqual(row['state'], 'deferred')
        self.assertFalse(row['attempted'])
        self.assertIsNone(row['checked_at'])

    def test_merge_accepts_only_legitimate_deferred_sources(self):
        day = next((START + timedelta(days=n)).isoformat() for n in range(7)
                   if not rotation_due(SOURCE, (START + timedelta(days=n)).isoformat(), ROTATED, [], {}))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = dict(run_id='run', shard=0, shards=1, complete=True,
                           registry_fingerprint=fingerprint([SOURCE]), started_at=day, finished_at=day,
                           parts=[dict(report=dict(id=SOURCE['id'], status='deferred', checked_at=day),
                                       jobs=[], closure_eligible=[])])
            (root/'shard-0.json').write_text(json.dumps(payload))
            with patch('collector.daily.provision_files', return_value=([], [SOURCE])), \
                 patch('collector.daily.rotation_ids', return_value=ROTATED), \
                 patch('collector.daily.now', return_value=day), \
                 patch('collector.daily.finalize', return_value=({'jobs': []}, {'sources': []})) as finalized:
                merge(root, shards=1, output=root, run_id='run')
                self.assertEqual(finalized.call_args.args[4], [])
            with patch('collector.daily.provision_files', return_value=([], [SOURCE])), \
                 patch('collector.daily.rotation_ids', return_value=set()), \
                 patch('collector.daily.now', return_value=day):
                with self.assertRaisesRegex(ValueError, 'Invalid deferred source'):
                    merge(root, shards=1, output=root, run_id='run')

    def test_skipped_days_do_not_count_as_missing_snapshots(self):
        prior = [{'id':'id', 'source_id':SOURCE['id'], 'status':'open', 'url':'https://example.org/job/1'}]
        one = reconcile(prior, [], {SOURCE['id']}, '2026-12-01T10:00:00+00:00')
        skipped = reconcile(one, [], set(), '2026-12-02T10:00:00+00:00')
        two = reconcile(skipped, [], {SOURCE['id']}, '2026-12-03T10:00:00+00:00')
        self.assertEqual(two[0]['missing_count'], 2)
        self.assertNotEqual(two[0]['status'], 'closed')
        three = reconcile(two, [], {SOURCE['id']}, '2026-12-04T10:00:00+00:00')
        self.assertEqual(three[0]['status'], 'closed')
        self.assertEqual(three[0]['id'], 'id')


if __name__ == '__main__':
    unittest.main()
