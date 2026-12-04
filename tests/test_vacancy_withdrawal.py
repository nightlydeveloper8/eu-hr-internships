import unittest
from unittest.mock import Mock
from urllib.error import HTTPError

from collector.pipeline import process_source
from collector.vacancy_withdrawal import apply_withdrawal_checks


SOURCE_ID = 'held-grupo-ras-es-jobposting'
HOST = 'empleo.gruporas.es'
SITEMAP = f'https://{HOST}/sitemap.xml'
VACANCY = f'https://{HOST}/jobs/123456-becari-a-de-rrhh'
OTHER = f'https://{HOST}/jobs/123457-desarrollador'
ALIAS = f'https://{HOST}/jobs/123456-desarrollador'
SOURCE = dict(id=SOURCE_ID, employer='Grupo RAS España', adapter='employer-sitemap',
              allowed_hosts=[HOST], sitemaps=[SITEMAP], job_url_pattern=r'/jobs/\d+-',
              agency_slug_country='ES', url_slug_prefilter=True, known_job_urls=[VACANCY])


def snapshot(stamp, urls, status=410, response_url=VACANCY):
    calls = []

    def request(url):
        calls.append(url)
        if url == SITEMAP:
            sitemap = '<urlset>' + ''.join(f'<url><loc>{u}</loc></url>' for u in urls) + '</urlset>'
            return sitemap.encode(), 200, url
        raise HTTPError(response_url, status, 'fixture', None, None)

    cache = Mock()
    cache.hits = 0
    cache.state.return_value = {}
    return process_source(SOURCE, Mock(request=request), stamp, cache=cache), calls


class VacancyWithdrawalTests(unittest.TestCase):
    def setUp(self):
        self.job = dict(source_id=SOURCE_ID, id='preserved', url=VACANCY, status='unverified',
                        last_seen_at='2026-12-01T08:00:00+00:00',
                        last_verified_at='2026-12-01T08:00:00+00:00', missing_count=0)
        self.previous = {}

    def observe(self, stamp, urls=(OTHER,), status=410, response_url=VACANCY):
        part, calls = snapshot(stamp, urls, status, response_url)
        apply_withdrawal_checks([self.job], [part['report']], self.previous)
        self.previous[SOURCE_ID] = part['report']
        return part, calls

    def test_exact_410_and_sitemap_absence_with_three_distinct_days_over_48_hours(self):
        for day in ('01T10:00', '01T13:00', '02T10:00', '02T10:00', '03T09:59'):
            part, calls = self.observe(f'2026-12-{day}:00+00:00')
            self.assertEqual(self.job['status'], 'unverified')
            self.assertEqual(part['closure_eligible'], [])
            self.assertEqual(calls, [SITEMAP, VACANCY])
        self.assertEqual(part['report']['vacancy_withdrawal_streaks'][VACANCY]['count'], 3)
        self.observe('2026-12-03T10:00:00+00:00')
        self.assertEqual(self.job['status'], 'closed')
        self.assertEqual(self.job['id'], 'preserved')
        self.assertEqual(self.job['missing_count'], 0)
        self.assertEqual(self.job['last_verified_at'], '2026-12-01T08:00:00+00:00')

    def test_listed_url_other_status_and_redirect_target_cannot_confirm_withdrawal(self):
        scenarios = [((OTHER, VACANCY), 410, VACANCY), ((OTHER, ALIAS), 410, VACANCY),
                     ((OTHER,), 404, VACANCY),
                     ((OTHER,), 429, VACANCY), ((OTHER,), 410, OTHER)]
        for urls, status, response_url in scenarios:
            with self.subTest(urls=urls, status=status, response_url=response_url):
                self.setUp()
                self.observe('2026-12-01T10:00:00+00:00')
                part, _ = self.observe('2026-12-02T10:00:00+00:00', urls, status, response_url)
                self.assertEqual(part['report']['vacancy_withdrawal_checks'], {VACANCY: False})
                self.assertEqual(part['report']['vacancy_withdrawal_streaks'], {})
                self.observe('2026-12-03T10:00:00+00:00')
                self.assertEqual(self.job['status'], 'unverified')

    def test_failed_inventory_adds_no_evidence_and_new_observation_takes_precedence(self):
        self.observe('2026-12-01T10:00:00+00:00')
        failed, calls = snapshot('2026-12-02T09:00:00+00:00', ())
        self.assertEqual(calls, [SITEMAP])
        self.assertEqual(failed['report']['status'], 'failed')
        self.assertNotIn('vacancy_withdrawal_checks', failed['report'])
        self.observe('2026-12-02T10:00:00+00:00')
        self.job['last_seen_at'] = '2026-12-03T09:00:00+00:00'
        part, _ = self.observe('2026-12-03T10:00:00+00:00')
        self.assertEqual(part['report']['vacancy_withdrawal_streaks'][VACANCY]['count'], 1)
        self.assertEqual(self.job['status'], 'unverified')
