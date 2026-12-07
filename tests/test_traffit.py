import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from collector.daily import provision
from collector.pipeline import process_source
from collector.runtime import BudgetClient, CollectionBudgetExceeded
from collector.traffit import collect_records

ROOT = Path(__file__).resolve().parents[1]
STAMP = '2026-12-06T18:00:00+00:00'


class RecordedClient(BudgetClient):
    def __init__(self, pages, robots=(404, b'Not found'), max_requests=8):
        super().__init__(seconds=45, max_requests=max_requests, delay=2)
        self.pages = iter(pages)
        self.robots_response = robots
        self.urls = []
        self.response_challenge = False

    def request(self, url, **kwargs):
        self.check()
        self.requests += 1
        self.urls.append(url)
        if url.endswith('/robots.txt'):
            status, body = self.robots_response
            if status != 200:
                raise HTTPError(url, status, '', {}, io.BytesIO(body))
        else:
            status, body = 200, json.dumps(next(self.pages)).encode()
        self.bytes += len(body)
        return body, status, url


class TraffitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sources = json.loads((ROOT / 'data/sources.json').read_text())
        cls.held = [source for source in sources if source['adapter'] == 'traffit']
        cls.source = next(source for source in cls.held if source['company_id'] == 'helprise')
        cls.fixtures = json.loads((ROOT / 'tests/fixtures/traffit-public.json').read_text())
        cls.posting = cls.fixtures['helprise']['items'][0]

    def test_recorded_ordinary_roles_and_holds(self):
        companies = json.loads((ROOT / 'data/companies.json').read_text())
        sources = json.loads((ROOT / 'data/sources.json').read_text())
        self.assertEqual(provision(companies, sources), (companies, sources))
        for source in self.held:
            with self.subTest(source=source['id']):
                cid = source['company_id']
                company = next(company for company in companies if company['id'] == cid)
                self.assertTrue(company['collection_activation_hold'])
                self.assertFalse(source['enabled'])
                self.assertTrue(source['collection_activation_hold'])
                self.assertIn(source['id'], company['source_ids'])
                client = RecordedClient([self.fixtures[cid]])
                self.assertEqual(process_source(source, client, STAMP)['report']['status'], 'failed')
                self.assertEqual(client.requests, 0)
                part = process_source(source, client, STAMP, staging=True)
                self.assertEqual(part['report']['collected'], 1)
                self.assertEqual(part['report']['status'], 'ok')
                self.assertEqual(part['jobs'], [])
                self.assertEqual(client.requests, 2)

    def test_student_and_excluded_roles_on_recorded_schema(self):
        cases = [
            ('Praktyki studenckie w dziale HR', '', 'confirmed'),
            ('Staż dla studentów w dziale HR', '', 'confirmed'),
            ('HR Intern', '', 'not_stated'),
            ('Staż w dziale HR', 'Oferta dla bezrobotnych z urzędu pracy.', None),
            ('Werkstudent HR', '', None),
            ('Specjalista ds. rekrutacji', 'Współpraca ze stażystami.', None),
        ]
        for title, description, eligibility in cases:
            with self.subTest(title=title, description=description):
                item = dict(self.posting, title=title, description=description,
                            locations=[{'iso': 'pl', 'locality': 'Warszawa'}])
                replay = {'count': 1, 'items': [item]}
                part = process_source(self.source, RecordedClient([replay]), STAMP, staging=True)
                self.assertEqual(len(part['jobs']), int(eligibility is not None))
                if eligibility:
                    job, = part['jobs']
                    self.assertEqual(job['student_eligibility'], eligibility)
                    self.assertEqual(job['country'], 'PL')
                    self.assertEqual(job['verification']['reason'], 'official-traffit-active-listing-feed')
                    self.assertNotIn('application_verification', job)

    def test_robots_failure_and_wildcard_precede_feed(self):
        for response in [(403, b'Forbidden'), (404, b'<title>Verify you are human</title>'),
                         (200, b'User-agent: *\nDisallow: /public/an/list/*')]:
            with self.subTest(response=response):
                client = RecordedClient([], robots=response)
                with self.assertRaisesRegex(ValueError, 'robots.txt'):
                    collect_records(self.source, client)
                self.assertEqual(len(client.urls), 1)

    def test_pagination_is_complete_or_fails_without_absence_closure(self):
        other = dict(self.posting, advertPublishId=self.posting['advertPublishId'] + 1)
        first = {'count': 2, 'items': [self.posting]}
        second = {'count': 2, 'items': [other]}
        with patch('collector.traffit.PAGE_SIZE', 1):
            client = RecordedClient([first, second])
            records = collect_records(self.source, client)
            self.assertEqual(len({item['external_id'] for item in records}), 2)
            self.assertTrue(client.urls[-1].endswith('limit=1&offset=1'))
            self.assertFalse(records.stats['closure_complete'])
            with self.assertRaisesRegex(ValueError, 'changing'):
                collect_records(self.source, RecordedClient([first, {'count': 1, 'items': []}]))
            with self.assertRaisesRegex(ValueError, 'Duplicate'):
                collect_records(self.source, RecordedClient([first, first]))
            with self.assertRaises(CollectionBudgetExceeded):
                collect_records(self.source, RecordedClient([first], max_requests=2))

    def test_feed_cannot_add_off_tenant_application_or_country(self):
        cross_tenant = dict(self.posting, applicationForm='https://other.traffit.com/public/form/1')
        with self.assertRaisesRegex(ValueError, 'Unexpected Traffit URL'):
            collect_records(self.source, RecordedClient([{'count': 1, 'items': [cross_tenant]}]))
        unknown = dict(self.posting, title='HR Intern', locations=[{'locality': 'Warszawa'}])
        part = process_source(self.source, RecordedClient([{'count': 1, 'items': [unknown]}]),
                              STAMP, staging=True)
        self.assertEqual(part['report']['candidate_filter_reasons'], {'hr-candidate-without-country': 1})
        self.assertEqual(part['jobs'], [])
