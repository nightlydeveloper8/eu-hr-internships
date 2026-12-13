from unittest.mock import patch
import unittest

from collector.employer_pages import sitemap_records
from collector.pipeline import process_source
from collector.universal import Crawler
from scripts.inventory_signals import signals
from test_all_employers import FakeClient, source
from test_personio_static_application import FEED, URL, APPLY, STAMP, pages, POSITION


class InventorySignals(unittest.TestCase):
    def test_partial_drift_and_stale_reports(self):
        src = dict(id='test', adapter='employer-sitemap', enabled=True)
        old = dict(sources=[dict(id='test', checked_at='2026-10-10', sitemap_matches=300)])
        row = dict(src, checked_at='2026-12-13T10:00:00+00:00', sitemap_matches=90)
        current = dict(generated_at=row['checked_at'], sources=[row])
        jobs = [dict(source_id='test', status=s) for s in ['closed', 'open']]
        self.assertEqual(signals([src], jobs, old, current)['changes'][0]['nonclosed'], 1)
        self.assertEqual(signals([src], jobs, current, current)['changes'], [])
        row['sitemap_matches'] = 120
        self.assertEqual(signals([src], jobs, old, current)['changes'], [])
        row.update(checked_at='2026-10-01T10:00:00+00:00', sitemap_matches=1)
        self.assertEqual(signals([src], jobs, old, current)['changes'], [])

    def test_no_automatic_pattern_expansion(self):
        url = 'https://example.org/map.xml'
        src = dict(source(), sitemaps=[url], job_url_pattern=r'/job_\d+$')
        loc = 'https://example.org/job_ef1965f1-216c-49c2-8417-6bce0f301608'
        client = FakeClient({url: f'<urlset><url><loc>{loc}</loc></url></urlset>'})
        with self.assertRaisesRegex(ValueError, 'entries=1, unmatched_uuid=1'):
            sitemap_records(src, client)
        self.assertEqual(client.calls, [url])

    @patch('collector.universal.PageCache')
    def test_page_link_is_not_permission(self, cache):
        cache.return_value.state.return_value = {}
        cache.return_value.hits = 0
        src = dict(source(), ownership_scope='reviewed-hosts', enabled=True)
        client = FakeClient({'https://example.org': '<a href="https://jobs.lever.co/Example/abc?private=1">Jobs</a>'})
        stats = Crawler(src, client).run().stats
        self.assertEqual(client.calls, ['https://example.org'])
        self.assertEqual(stats['observed_ats_boards'], ['lever:example'])
        self.assertEqual(stats['allowed_hosts'], ['example.org'])
        report = dict(generated_at=STAMP, sources=[dict(stats, **src, checked_at=STAMP)])
        self.assertEqual(signals([src], [], report, report)['distinct_boards'], 1)
        registered = dict(id='other', adapter='lever', board='Example', enabled=False)
        self.assertEqual(signals([src, registered], [], report, report)['distinct_boards'], 0)

    @patch('collector.universal.PageCache')
    def test_universal_requires_exact_review_and_student_proof(self, cache):
        cache.return_value.state.return_value = {}
        cache.return_value.hits = 0
        src = dict(source(), start_urls=[URL], allowed_hosts=['example.jobs.personio.de'],
                   reviewed_personio_feed=FEED, target_countries=['DE'])
        for feed, position, expected in [(FEED, POSITION, True), (FEED, POSITION.replace('Currently pursuing', 'Completed'), False),
                                         ('https://other.jobs.personio.de/xml', POSITION, False)]:
            client = pages(position)
            client.check = lambda: None
            result = process_source(dict(src, reviewed_personio_feed=feed), client, STAMP)
            self.assertEqual(any(j.get('application_verification') for j in result['jobs']), expected, result)
            if expected:
                self.assertEqual(client.calls, [FEED, URL, APPLY])
                self.assertEqual(result['jobs'][0]['source_id'], src['id'])

    def test_removing_review_or_changing_tenant_withdraws_proof(self):
        from collector.pipeline import reviewed_universal_form
        src = dict(source(), enabled=True, allowed_hosts=['example.jobs.personio.de'],
                   reviewed_personio_feed=FEED)
        job = dict(url=URL, external_id='2540621', source_posting_id='2540621',
                   application_verification=dict(url=APPLY))
        self.assertTrue(reviewed_universal_form(src, job))
        for change in [dict(enabled=False), dict(allowed_hosts=[]),
                       dict(reviewed_personio_feed=None), dict(reviewed_personio_feed=FEED+'2')]:
            self.assertFalse(reviewed_universal_form(dict(src, **change), job))
        self.assertFalse(reviewed_universal_form(src, dict(job, application_verification=dict(url=APPLY+'2'))))
