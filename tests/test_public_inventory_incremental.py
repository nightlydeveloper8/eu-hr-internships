import unittest
from datetime import date, datetime, timedelta, timezone

from scripts.inventory_comparison import closure_status, compare, evidence_status
from scripts.inventory_week_report import summarize
from scripts.nl_public_inventory import MAP, run
from test_nl_public_inventory import URL, page, sitemap


class FakeClient:
    response_challenge = False
    def __init__(self, version):
        self.version = version
        self.requests = self.bytes = 0
    def permitted(self, url):
        return True
    def request(self, url, timeout):
        body = (sitemap(URL).replace(b'</loc>', b'</loc><lastmod>' + self.version.encode() + b'</lastmod>')
                if url == MAP else page())
        self.requests += 1
        self.bytes += len(body)
        return body, 200, url


class Incremental(unittest.TestCase):
    def test_cycles_cache_and_expiry(self):
        state = {}
        now = datetime(2026, 12, 12, 8, tzinfo=timezone.utc)
        a = FakeClient('2026-12-01')
        run(a, [], state, lambda: now)
        b = FakeClient('2026-12-01')
        unchanged = run(b, [], state, lambda: now + timedelta(hours=1))
        self.assertEqual(unchanged['comparison']['rows'][0]['change'], 'unchanged')
        self.assertEqual((a.requests, b.requests, unchanged['due']), (2, 1, 0))
        self.assertGreater(a.bytes, b.bytes)
        c = FakeClient('2026-12-02')
        changed = run(c, [], state, lambda: now + timedelta(hours=2))
        self.assertEqual(changed['due'], 1)
        self.assertEqual(changed['comparison']['rows'][0]['change'], 'changed')
        d = FakeClient('2026-12-02')
        self.assertEqual(run(d, [], state, lambda: now + timedelta(hours=39))['due'], 1)

    def test_identity_and_independent_evidence(self):
        jobs = [dict(id='known', identifier_issuer='agency', posting_identifier='123',
                     url='https://a.invalid/1', title='HR', employer='Ministry', city='Paris')]
        row = dict(id='other', digest='a', url='https://b.invalid/1',
                   identifier_issuer='agency', posting_identifier='123')
        self.assertEqual(compare([row], {}, jobs)['rows'][0]['identity'], 'certain')
        row.pop('posting_identifier')
        self.assertEqual(compare([row], {}, jobs)['rows'][0]['identity'], 'unresolved')
        now = datetime.now(timezone.utc)
        stale = evidence_status(university='confirmed', hr='confirmed', checked_at=now-timedelta(hours=49),
                                now=now, opening='open', application='verified')
        self.assertEqual((stale['freshness'], stale['opening'], stale['application']),
                         ('stale', 'unknown', 'unknown'))
        self.assertEqual(closure_status(missing=True), 'unknown')
        self.assertEqual(closure_status(same_vacancy=True, explicit_closed=True), 'confirmed_closed')

    def test_nl_missing_from_complete_snapshot_is_not_closure(self):
        now = datetime(2026, 12, 12, 8, tzinfo=timezone.utc)
        state = {}
        run(FakeClient('2026-12-01'), [], state, lambda: now)
        previous_id = next(iter(state['_inventory_snapshot']))
        class Other(FakeClient):
            def request(self, url, timeout):
                if url == MAP:
                    body = sitemap(URL.replace('1234', '5678'))
                    self.requests += 1
                    self.bytes += len(body)
                    return body, 200, url
                return page(), 200, url
        report = run(Other('x'), [], state, lambda: now + timedelta(hours=1))
        self.assertEqual(report['comparison']['missing_ids'], [previous_id])
        self.assertEqual(closure_status(missing=True), 'unknown')

    def test_week_missing_is_not_zero(self):
        result = summarize([{'day': '2026-12-12', 'source': 'nl', 'requests': 4}], date(2026, 12, 12))
        self.assertFalse(result['complete'])
        self.assertEqual(result['days']['2026-12-13'], {})

    def test_week_reconciles_aliases_and_closure_separately(self):
        start = date(2026, 12, 12)
        reports = [
            {'day': '2026-12-12', 'source': 'pass', 'observations': [
                {'ref': 'S-123', 'url': 'https://example.org/one',
                 'identifier_issuer': 'public', 'posting_identifier': '123'}]},
            {'day': '2026-12-13', 'source': 'nl', 'observations': [
                {'id': 'other', 'url': 'https://example.org/alternate',
                 'identifier_issuer': 'public', 'posting_identifier': '123'}]},
            {'day': '2026-12-14', 'source': 'pass', 'observations': [
                {'ref': 'S-123', 'url': 'https://example.org/one',
                 'result': 'matched-detail',
                 'closure_evidence': {'same_vacancy': True, 'explicit_closed': True}}],
             'comparison': {'missing_ids': ['S-456']}},
        ]
        for report in reports:
            report.update(slot='04:43', status='succeeded')
        result = summarize(reports, start)
        self.assertEqual(result['totals'], dict(new_ids=2, exact_duplicates=1,
                         attempts=1, inconclusive=1, renewals=0, absences=1, confirmed_closures=1))
        self.assertEqual(result['evidence'][0]['university'], 'unknown')
        self.assertEqual(result['evidence'][0]['application'], 'unknown')
        reports[-1]['observations'][0]['closure_evidence']['same_vacancy'] = False
        self.assertEqual(summarize(reports, start)['totals']['confirmed_closures'], 0)

    def test_seven_days_with_failed_missing_duplicate_and_proven_renewal(self):
        start = date(2026, 12, 12)
        reports = []
        for n in range(7):
            day = (start + timedelta(days=n)).isoformat()
            for source, slot in [('pass', '04:43'), ('pass', '16:43'), ('nl', '04:43')]:
                reports.append(dict(day=day, source=source, slot=slot, status='succeeded'))
        reports[0]['observations'] = [dict(id='x', checked_at='2026-12-12T05:00:00+00:00',
            listing=dict(method='official-sitemap-live-jobposting', valid_through='2026-12-25')),
            dict(id='y', result='review')]
        reports[3]['observations'] = [dict(id='x', checked_at='2026-12-13T05:00:00+00:00',
            listing=dict(method='official-sitemap-live-jobposting', valid_through='2026-12-25'))]
        reports[6]['comparison'] = dict(missing_ids=['x'])
        reports[9]['observations'] = [dict(id='x', closure_evidence=dict(same_vacancy=True, explicit_closed=True))]
        result = summarize(reports, start)
        self.assertTrue(result['complete'])
        self.assertEqual(result['totals']['inconclusive'], 1)
        self.assertEqual(result['totals']['renewals'], 1)
        self.assertEqual(result['totals']['absences'], 1)
        self.assertEqual(result['totals']['confirmed_closures'], 1)
        reports[1]['status'] = 'failed'
        reports.pop(2)
        reports.append(dict(reports[3]))
        result = summarize(reports, start)
        self.assertFalse(result['complete'])
        statuses = [status for day in result['slots'].values() for status in day.values()]
        self.assertIn('failed', statuses)
        self.assertIn('missing', statuses)
        self.assertIn('duplicate', statuses)
