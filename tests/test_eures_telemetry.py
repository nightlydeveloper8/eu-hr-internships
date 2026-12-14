import json
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from collector.eures_telemetry import Telemetry, value_state
from collector.public_sources import eures_records
from collector.pipeline import process_source, finalize
from test_public_sources import FakeEuresClient, eures_source


class EuresTelemetryTests(unittest.TestCase):
    def test_states_and_deduplication_do_not_export_values(self):
        t = Telemetry({'example.org'})
        item = {'id': 'sensitive-id', 'locationMap': {'DE': []},
                'employer': {'name': 'A person', 'website': 'https://example.org/?token=secret',
                             'legalID': 'SECRET-TAX'}, 'originalUrl': 'bad',
                'applicationUrl': 'https://jobs.lever.co/company/job'}
        t.observe('search', item)
        t.observe('search', item)
        t.observe('detail', {'id': 'sensitive-id', 'preferredLanguage': 'de',
            'jvProfiles': {'de': {'locations': [{'countryCode': 'DE'}], 'employer': {'website': None}}}})
        result = t.result()
        data = json.dumps(result)
        for forbidden in ('SECRET-TAX', 'sensitive-id', 'example.org', 'lever.co', 'A person', 'token'):
            self.assertNotIn(forbidden, data)
        search = next(x for x in result['groups'] if x['stage'] == 'search')
        detail = next(x for x in result['groups'] if x['stage'] == 'detail')
        self.assertEqual(search['distinct_ids'], 1)
        self.assertEqual(search['fields']['original_url']['invalid'], 1)
        self.assertEqual(search['registered_domains'], 1)
        self.assertEqual(search['ats_domains'], 1)
        self.assertEqual(detail['fields']['website']['null'], 1)
        for value, expected in [(None, 'null'), ('', 'empty'), ([], 'empty'), (42, 'invalid')]:
            self.assertEqual(value_state({'website': value}, ('website',), True)[0], expected)
        self.assertEqual(value_state({}, ('website',), True)[0], 'absent')

    def test_failure_does_not_change_records_requests_or_classification(self):
        src = eures_source(eures_mode='combined')
        a, b = FakeEuresClient(), FakeEuresClient()
        normal = eures_records(src, a)
        with patch('collector.eures_telemetry.Telemetry.observe', side_effect=RuntimeError('test')):
            failed = eures_records(src, b)
        self.assertEqual(list(normal), list(failed))
        self.assertEqual((a.posts, a.gets), (b.posts, b.gets))
        self.assertEqual(failed.stats['_internal_eures_telemetry'], {'status': 'unavailable'})
        self.assertEqual(normal.stats['published_records'], failed.stats['published_records'])

    def test_pipeline_catalog_candidates_and_report_unchanged(self):
        a, b = FakeEuresClient(), FakeEuresClient()
        src = eures_source()
        normal = process_source(src, a, '2026-11-17T08:00:00+00:00')
        with patch('collector.eures_telemetry.Telemetry.observe', side_effect=RuntimeError('test')):
            failed = process_source(src, b, '2026-11-17T08:00:00+00:00')
        self.assertEqual(normal['jobs'], failed['jobs'])
        self.assertEqual(normal['report'], failed['report'])
        self.assertEqual((a.posts, a.gets), (b.posts, b.gets))
        self.assertIn('internal_eures_telemetry', normal)
        self.assertNotIn('internal_eures_telemetry', normal['report'])
        root = Path(__file__).resolve().parents[1]
        prior = json.loads((root / 'data/catalog.json').read_text())
        registry = json.loads((root / 'data/sources.json').read_text())
        with TemporaryDirectory() as folder:
            left, _ = finalize(registry, [src], deepcopy(prior), {}, [normal],
                               '2026-11-17T08:00:00+00:00', Path(folder))
            right, _ = finalize(registry, [src], deepcopy(prior), {}, [failed],
                                '2026-11-17T08:00:00+00:00', Path(folder))
        self.assertEqual(left, right)
