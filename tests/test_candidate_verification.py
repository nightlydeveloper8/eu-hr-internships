import io
import json
import unittest
from urllib.error import HTTPError

from collector.pipeline import process_source
from scripts.candidate_verification import ByteBudgetClient, admit, markdown, run
from test_softgarden import HOST, feed, job

SOURCE = dict(id='staging-softgarden-acme', employer='Acme GmbH', adapter='softgarden', enabled=False,
              allowed_hosts=[HOST], access_review='allowed', permission_basis='robots and terms reviewed',
              review_notes='No automation clause in terms', reviewed_on='2026-12-14', target_countries=['DE'])
BUDGET = dict(max_requests=4, max_seconds=45, max_bytes=200_000)


def entry(**extra):
    return dict(pilot_authorized=True, source=dict(SOURCE, **extra.pop('source', {})), **BUDGET, **extra)


class Fake(ByteBudgetClient):
    def __init__(self, payload, robots=(200, b'User-agent: *\nAllow: /\n'), final=None, max_bytes=200_000):
        super().__init__(45, 4, max_bytes)
        self.payload, self.robots_response, self.final, self.urls = payload, robots, final, []
        self.response_challenge = False

    def request(self, url, **kwargs):
        self.check()
        self.requests += 1
        self.urls.append(url)
        if url.endswith('/robots.txt'):
            status, body = self.robots_response
            self.http_statuses[status] += 1
            if status != 200:
                raise HTTPError(url, status, '', {}, io.BytesIO(body))
            self.bytes += len(body)
            return body, status, url
        body = json.dumps(self.payload).encode()
        self.bytes += len(body)
        self.http_statuses[200] += 1
        return body, 200, self.final or url


def go(client, entries=None, catalog=()):
    return run(entries or [entry()], [], list(catalog), process_source, lambda e: client)


class Admission(unittest.TestCase):
    def test_only_reviewed_disabled_staging_sources(self):
        registry = {'live': dict(SOURCE, id='live', enabled=True)}
        cases = [({}, 'not-authorized'), (dict(entry(), pilot_authorized=False), 'not-authorized'),
                 (dict(pilot_authorized=True, source_id='nope', **BUDGET), 'unknown-source'),
                 (dict(pilot_authorized=True, source_id='live', **BUDGET), 'source-not-disabled'),
                 (entry(source=dict(adapter='universal-employer')), 'adapter-not-staging-capable'),
                 (entry(source=dict(access_review='uncertain')), 'access-review-not-allowed'),
                 (entry(source=dict(review_notes='')), 'terms-review-incomplete'),
                 (entry(source=dict(allowed_hosts=['https://evil.example/x'])), 'invalid-allowed-hosts'),
                 (dict(entry(), max_requests=50), 'invalid-max_requests'),
                 (dict(entry(), max_bytes=0), 'invalid-max_bytes'),
                 (entry(source=dict(id='live')), 'inline-id-collides-with-registry')]
        for case, reason in cases:
            self.assertEqual(admit(case, registry), (None, reason), case)
        self.assertEqual(admit(entry(), registry)[0]['id'], SOURCE['id'])

    def test_rejected_entries_make_no_requests(self):
        client = Fake(feed())
        row, = go(client, [dict(entry(), pilot_authorized=False)])
        self.assertEqual((row['blocked_reason'], client.requests), ('not-authorized', 0))

    def test_duplicate_entries_run_once(self):
        client = Fake(feed(job(11, 'Praktikum Personalmanagement (m/w/d)')))
        rows = go(client, [entry(), entry()])
        self.assertEqual(rows[1]['blocked_reason'], 'duplicate-entry')
        self.assertEqual(client.requests, 2)


class Live(unittest.TestCase):
    def test_hr_internship_counts_and_catalog_overlap(self):
        client = Fake(feed(job(11, 'Praktikum Personalmanagement (m/w/d)'), job(12, 'Servicetechniker (m/w/d)', description='Vollzeit.'),
                           job(13, 'Pflichtpraktikum Recruiting (m/w/d)')))
        first, = go(client)
        self.assertEqual((first['inventory_vacancies'], first['hr_internship_candidates']), (3, 2))
        known = [dict(id='x', url=f'https://{HOST}/jobs/11/Slug/')]
        row, = go(Fake(client.payload), catalog=known)
        self.assertEqual((row['already_in_catalog'], row['potentially_exclusive']), (1, 1))
        self.assertIsNone(row['blocked_reason'])
        self.assertEqual(row['requests'], 2)
        self.assertNotIn('text', json.dumps(row['exclusive_sample']))
        self.assertIn('staging-softgarden-acme', markdown([row]))

    def test_robots_disallow_stops_before_feed(self):
        client = Fake(feed(), robots=(200, b'User-agent: *\nDisallow: /jobs.feed.json\n'))
        row, = go(client)
        self.assertEqual(row['blocked_reason'], 'robots')
        self.assertEqual(client.urls, [f'https://{HOST}/robots.txt'])

    def test_unreadable_robots_is_a_stop(self):
        client = Fake(feed(), robots=(403, b''))
        row, = go(client)
        self.assertEqual(row['blocked_reason'], 'http-403')
        self.assertEqual(client.requests, 1)

    def test_redirect_to_other_host_is_rejected(self):
        client = Fake(feed(job(11, 'Praktikum Personal')), final='https://evil.example/jobs.feed.json')
        row, = go(client)
        self.assertEqual((row['blocked_reason'], row['hr_internship_candidates']), ('unexpected-response-or-redirect', 0))

    def test_incomplete_and_duplicate_feeds_fail(self):
        short = feed(job(11, 'Praktikum Personal'))
        short['numberOfItems'] = 5
        self.assertEqual(go(Fake(short))[0]['blocked_reason'], 'incomplete-response')
        dup = feed(job(11, 'Praktikum Personal'), job(11, 'Praktikum Personal'))
        self.assertEqual(go(Fake(dup))[0]['blocked_reason'], 'duplicate-ids')

    def test_byte_budget_stops_the_source(self):
        client = Fake(feed(job(11, 'Praktikum Personal')), max_bytes=10)
        row, = go(client)
        self.assertEqual(row['blocked_reason'], 'budget-exhausted')
        self.assertEqual(row['hr_internship_candidates'], 0)


if __name__ == '__main__':
    unittest.main()
