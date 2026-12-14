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
        self.assertEqual((a.requests, b.requests, unchanged['due']), (2, 1, 0))
        self.assertGreater(a.bytes, b.bytes)
        c = FakeClient('2026-12-02')
        self.assertEqual(run(c, [], state, lambda: now + timedelta(hours=2))['due'], 1)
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
        result = summarize(reports, start)
        self.assertEqual(result['totals'], dict(new_ids=2, exact_duplicates=1,
                         renewals=1, absences=1, confirmed_closures=1))
        self.assertEqual(result['evidence'][0]['university'], 'unknown')
        self.assertEqual(result['evidence'][0]['application'], 'unknown')
        reports[-1]['observations'][0]['closure_evidence']['same_vacancy'] = False
        self.assertEqual(summarize(reports, start)['totals']['confirmed_closures'], 0)
