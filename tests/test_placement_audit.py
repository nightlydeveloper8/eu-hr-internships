import json
import tempfile
import unittest
from pathlib import Path

from scripts.placement_audit import audit


class PlacementAuditTest(unittest.TestCase):
    def test_separate_historical_overlap_watched_and_unseen_urls(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def write(name, data):
                path = root / (name + '.json')
                path.write_text(json.dumps(data), encoding='utf8')
                return path

            write('catalog', dict(updated_at='2026-12-27', jobs=[
                dict(source_id='a', status='closed', url='https://example.org/old'),
                dict(source_id='b', status='open', url='https://example.org/new')]))
            write('sources', [dict(id='a', status='disabled-after-14-empty-cycles')])
            write('coverage', dict(sources=[dict(id='b', status='failed')]))
            write('employer-collection', dict(employers=[]))
            write('watched-vacancies', [dict(url='https://example.org/watch')])
            leads = write('leads', dict(opportunities=[
                dict(country='NL', official_url='https://example.org/' + path)
                for path in ['old/', 'watch', 'job?id=1', 'job?id=2', 'job?id=1']]))
            result = audit(root, [leads, leads])
            self.assertEqual([result[k] for k in ('nl_urls', 'catalog_overlap',
                             'watched_only', 'unmatched', 'gaps')], [4, 1, 1, 2, 1])
            self.assertEqual(result['historical'], {'a': 1})
            self.assertEqual(result['failed']['b']['records'], 1)
