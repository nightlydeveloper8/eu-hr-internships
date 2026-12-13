import unittest
from collector.public_board_hints import aggregate, board
from scripts.board_overlap import overlap


class BoardOverlapTests(unittest.TestCase):
    def test_minimal_identity(self):
        row = dict(external_id='1', title='HR Internship',
                   external_application_url='https://web103.reachmee.com/ext/I003/584/main?validator=secret')
        self.assertEqual(aggregate([row, row]), [dict(ats='reachmee', tenant='web103.reachmee.com/I003/584',
                                                     ads=1, hr_titles=1)])
        for url in ['https://foo.varbi.com.evil.test/jobs', 'https://app.teamtailor.com/jobs',
                    'https://user@foo.varbi.com/', 'https://jobs.smartrecruiters.com/foo',
                    'https://jobs.ashbyhq.com/foo', 'https://example.wd3.myworkdayjobs.com/External']:
            self.assertIsNone(board(url))

    def test_history_cannot_become_live_or_enabled(self):
        item = dict(ats='varbi', tenant='a.varbi.com', crawls=['CC-MAIN-2026-43'])
        hints = [dict(ats='varbi', tenant='b.varbi.com', ads=1, hr_titles=0)]
        result = overlap([dict(tenants=[item, item])], hints, set())
        self.assertEqual([r['ads'] for r in result['review_only']], [1, 0])
        self.assertEqual(result['review_only'][1]['snapshots'], 1)
        self.assertFalse(any(r['enabled'] for r in result['review_only']))
        self.assertFalse(overlap([], hints, {('varbi', 'b.varbi.com')})['review_only'])

    def test_jobtech_integration_has_no_extra_fetch(self):
        from test_public_sources import PAGE, source
        from collector.public_sources import jobtech_records
        from unittest.mock import Mock
        hit = dict(PAGE['hits'][0], headline='HR Internship',
                   application_details=dict(url='https://jobs.example.se/apply?token=hidden'))
        client = Mock()
        client.json.return_value = dict(hits=[hit], total=dict(value=1))
        records = jobtech_records(source(), client)
        self.assertEqual(client.json.call_count, 1)
        self.assertEqual(records.stats['jobtech_unresolved_hr_ids'], [str(hit['id'])])
        self.assertNotIn('hidden', str(records.stats))
