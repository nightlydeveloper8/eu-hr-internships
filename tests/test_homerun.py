import html
import io
import json
import unittest
from urllib.error import HTTPError

from collector.homerun import collect_records
from collector.pipeline import process_source
from collector.runtime import BudgetClient

STAMP = '2026-12-08T14:00:00+00:00'
HOST = 'acme.homerun.co'
SOURCE = dict(id='held-homerun-acme', employer='Acme', adapter='homerun', enabled=True,
              allowed_hosts=[HOST], access_review='allowed', collection_seconds=60,
              collection_delay=2, max_requests=6, target_countries=['NL'],
              department_employers={'Planbureau': 'Planbureau Acme'})
DETAIL = ('<html><head><script>var x=1;</script></head><body><main><h1>Stagiair HR</h1>'
          '<p>Voor een HBO-student zoeken wij een stagiair HR voor een meewerkstage van 5 maanden '
          'op de afdeling P&amp;O.</p></main><footer>Hiring met Homerun</footer></body></html>')


def vacancy(identifier, title, slug, *, host=HOST, department=1):
    return {'id': identifier, 'title': title, 'location_id': 7, 'department_id': department,
            'url': f'https://{host}/{slug}/nl'}


def page(*items):
    content = {'vacancies': list(items),
               'departments': [{'id': 1, 'name': 'Staf'}, {'id': 2, 'name': 'Planbureau'}],
               'locations': [{'id': 7, 'name': 'Leeuwarden', 'locality': 'Leeuwarden', 'country': 'NL'}],
               'job_types': []}
    bind = html.escape(json.dumps({'content': content}), quote=False).replace("'", '&#39;')
    return f"<html><body><job-list v-bind='{bind}'></job-list></body></html>"


class RecordedClient(BudgetClient):
    def __init__(self, listing, robots=(200, b'User-agent: *\n'), max_requests=6):
        super().__init__(seconds=45, max_requests=max_requests, delay=2)
        self.listing, self.robots_response, self.urls = listing, robots, []
        self.response_challenge = False

    def request(self, url, **kwargs):
        self.check()
        self.requests += 1
        self.urls.append(url)
        if url.endswith('/robots.txt'):
            status, body = self.robots_response
            if status != 200:
                raise HTTPError(url, status, '', {}, io.BytesIO(body))
            return body, status, url
        if url == f'https://{HOST}/':
            return self.listing.encode(), 200, url
        return DETAIL.encode(), 200, url


class HomerunTests(unittest.TestCase):
    def test_hr_internship_is_a_verified_listing_and_only_triaged_pages_are_read(self):
        client = RecordedClient(page(vacancy(1, 'Stagiair HR', 'stagiair-hr'),
                                     vacancy(2, 'Medewerker logistiek (chauffeur)', 'chauffeur')))
        part = process_source(SOURCE, client, STAMP)
        self.assertEqual(client.urls, [f'https://{HOST}/robots.txt', f'https://{HOST}/',
                                       f'https://{HOST}/stagiair-hr/nl'])
        jobs = part['jobs']
        self.assertEqual([j['title'] for j in jobs], ['Stagiair HR'])
        self.assertEqual(jobs[0]['status'], 'open')
        self.assertEqual(jobs[0]['countries'], ['NL'])
        self.assertEqual(jobs[0]['employer'], 'Acme')
        self.assertEqual(jobs[0]['verification']['reason'], 'official-homerun-active-listing-page')

    def test_department_employer_mapping(self):
        records = collect_records(SOURCE, RecordedClient(page(vacancy(3, 'Stagiair HR', 'hr', department=2))))
        self.assertEqual(records[0]['employer'], 'Planbureau Acme')
        self.assertIn('meewerkstage', records[0]['text'])
        self.assertNotIn('var x', records[0]['text'])

    def test_off_host_links_duplicates_or_missing_list_fail_the_source(self):
        for listing in (page(vacancy(4, 'Stage HR', 'hr', host='evil.example')),
                        page(vacancy(5, 'Chauffeur', 'a'), vacancy(5, 'Chauffeur', 'b')),
                        '<html><body>Geen vacatures</body></html>'):
            with self.assertRaises(ValueError):
                collect_records(SOURCE, RecordedClient(listing))

    def test_unreadable_robots_or_exhausted_budget_stop(self):
        with self.assertRaises(ValueError):
            collect_records(SOURCE, RecordedClient(page(), robots=(429, b'Slow down')))
        with self.assertRaises(ValueError):
            collect_records(SOURCE, RecordedClient(page(vacancy(6, 'Stage HR', 'hr')), max_requests=2))


if __name__ == '__main__':
    unittest.main()
