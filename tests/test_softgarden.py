import io
import json
import unittest
from urllib.error import HTTPError

from collector.pipeline import process_source
from collector.runtime import BudgetClient
from collector.softgarden import collect_records

STAMP = '2026-12-07T18:00:00+00:00'
HOST = 'acme.career.softgarden.de'
SOURCE = dict(id='held-softgarden-acme', employer='Acme GmbH', adapter='softgarden', enabled=True,
              allowed_hosts=[HOST], access_review='allowed', collection_seconds=60,
              collection_delay=2, max_requests=4, target_countries=['DE'])


def job(identifier, title, *, host=HOST, path='jobs', query='', country='Deutschland', city='Berlin',
        description='Pflichtpraktikum im Rahmen deines Studiums im Bereich Personal.'):
    url = f'https://{host}/{path}/{identifier}/Slug/' + (f'?{query}' if query else '')
    return {'@type': 'DataFeedItem', 'item': {
        '@type': 'JobPosting', 'title': title, 'url': url, 'datePosted': '2026-12-01T10:00:00+01:00',
        'identifier': {'@type': 'PropertyValue', 'value': identifier}, 'description': description,
        'employmentType': 'INTERN',
        'jobLocation': {'@type': 'Place', 'address': {'addressCountry': country, 'addressLocality': city}}}}


def feed(*items):
    return {'@type': 'DataFeed', 'numberOfItems': len(items), 'dataFeedElement': list(items)}


class RecordedClient(BudgetClient):
    def __init__(self, payload, robots=(200, b'User-agent: *\nAllow: /\n')):
        super().__init__(seconds=45, max_requests=4, delay=2)
        self.payload, self.robots_response, self.urls = payload, robots, []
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
        return json.dumps(self.payload).encode(), 200, url


class SoftgardenTests(unittest.TestCase):
    def test_hr_internship_is_a_verified_listing_and_other_roles_are_dropped(self):
        client = RecordedClient(feed(job(11, 'Praktikum Personalmanagement (m/w/d)'),
                                     job(12, 'Servicetechniker (m/w/d)', description='Vollzeit.')))
        part = process_source(SOURCE, client, STAMP)
        self.assertEqual(client.urls, [f'https://{HOST}/robots.txt', f'https://{HOST}/jobs.feed.json'])
        jobs = part['jobs']
        self.assertEqual([j['title'] for j in jobs], ['Praktikum Personalmanagement (m/w/d)'])
        self.assertEqual(jobs[0]['status'], 'open')
        self.assertEqual(jobs[0]['countries'], ['DE'])
        self.assertEqual(jobs[0]['verification']['reason'], 'official-softgarden-active-listing-feed')

    def test_off_host_or_mismatched_ids_fail_the_source(self):
        for bad in (job(13, 'Praktikum HR', host='evil.example'), job(14, 'Praktikum HR', path='jobs/99')):
            bad['item']['identifier']['value'] = 13 if 'evil' in bad['item']['url'] else 14
            with self.assertRaises(ValueError):
                collect_records(SOURCE, RecordedClient(feed(bad)))

    def test_tenant_softgarden_io_job_links_are_allowed_only_when_reviewed(self):
        item = job(15, 'Praktikum HR', host='acme.softgarden.io', path='job', query='jobDbPVId=123')
        with self.assertRaises(ValueError):
            collect_records(SOURCE, RecordedClient(feed(item)))
        reviewed = dict(SOURCE, allowed_hosts=[HOST, 'acme.softgarden.io'])
        records = collect_records(reviewed, RecordedClient(feed(item)))
        self.assertEqual(len(records), 1)

    def test_unreadable_robots_or_incomplete_feed_stop_before_parsing(self):
        with self.assertRaises(ValueError):
            collect_records(SOURCE, RecordedClient(feed(), robots=(403, b'Forbidden')))
        broken = feed(job(16, 'Praktikum HR'))
        broken['numberOfItems'] = 5
        with self.assertRaises(ValueError):
            collect_records(SOURCE, RecordedClient(broken))


if __name__ == '__main__':
    unittest.main()
