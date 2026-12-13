import unittest
from collector.enterprise_identity import board_hint


class EnterpriseHints(unittest.TestCase):
    def test_scoped_board_only(self):
        self.assertEqual(board_hint('https://foo.wd5.myworkdayjobs.com/en-US/Global/job/X?ref=123'),
                         'workday:foo.wd5.myworkdayjobs.com/global')
        self.assertEqual(board_hint('https://jobs.successfactors.eu/career?company=Example&ref=123'),
                         'successfactors:jobs.successfactors.eu/career/example')
        for url in ['https://foo.wd3.myworkdayjobs.com/External',
                    'https://foo.wd5.myworkdayjobs.com.evil.test/External',
                    'https://user@example.icims.com/jobs/', 'https://jobs.ashbyhq.com/foo',
                    'https://foo.taleo.net/login', None]:
            self.assertIsNone(board_hint(url))

    def test_partial_expiry_never_matches_another_url(self):
        from scripts.inventory_signals import partial_expirations
        job = dict(id='a', source_id='s', url='https://example.org/a', status='unverified',
                   verification=dict(reason='Verification timestamp is future, invalid or older than 48 hours'))
        report = dict(id='s', status='partial', page_errors=[dict(url=job['url'], error='HTTP Error 410: Gone')])
        rows = partial_expirations([job, dict(job, id='b', url='https://example.org/b'),
                                    dict(job, status='open')], [report])
        self.assertEqual([r['http'] for r in rows], [410, None])

    def test_collection_identity_is_bound_to_run_and_commit(self):
        from pathlib import Path
        from collector.daily import collection_run_id
        workflow = (Path(__file__).resolve().parents[1] / '.github/workflows/collect.yml').read_text()
        line, = [line.strip() for line in workflow.splitlines() if 'COLLECTOR_RUN_ID:' in line]
        self.assertEqual(line, 'COLLECTOR_RUN_ID: ${{ github.run_id }}/${{ github.sha }}')
        value = '123/' + 'a' * 40
        self.assertEqual(collection_run_id(16, value), value)
