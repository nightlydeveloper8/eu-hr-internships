import io
import unittest
from urllib.error import HTTPError
from xml.sax.saxutils import escape

from collector.pipeline import process_source
from collector.runtime import BudgetClient
from collector.teamtailor import collect_records

STAMP = '2026-12-08T15:00:00+00:00'
HOST = 'careers.acme.example'
SOURCE = dict(id='held-teamtailor-acme', employer='Acme', adapter='teamtailor', enabled=True,
              allowed_hosts=[HOST], access_review='allowed', collection_seconds=60,
              collection_delay=2, max_requests=4, target_countries=['DE'])


def item(identifier, title, *, host=HOST, country='Germany', city='Göppingen',
         description='Pflichtpraktikum im Rahmen deines Studiums im Bereich Human Resources.'):
    return (f'<item><title>{escape(title)}</title><description>{escape("<p>" + description + "</p>")}</description>'
            f'<pubDate>Thu, 05 Nov 2026 19:59:40 +0100</pubDate>'
            f'<link>https://{host}/jobs/{identifier}-slug</link><remoteStatus>hybrid</remoteStatus>'
            f'<guid>g-{identifier}</guid><tt:locations><tt:location><tt:name>{city}</tt:name>'
            f'<tt:city>{city}</tt:city><tt:country>{country}</tt:country></tt:location></tt:locations>'
            f'<tt:department>People</tt:department></item>')


def feed(*items):
    return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:tt="https://teamtailor.com/locations">'
            '<channel><title>Acme</title><link>https://careers.acme.example/jobs</link>'
            + ''.join(items) + '</channel></rss>')


class RecordedClient(BudgetClient):
    def __init__(self, pages, robots=(200, b'User-agent: *\nDisallow: /app/\n'), max_requests=4):
        super().__init__(seconds=45, max_requests=max_requests, delay=2)
        self.pages, self.robots_response, self.urls = pages, robots, []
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
        return self.pages[url].encode(), 200, url


class TeamtailorTests(unittest.TestCase):
    def test_hr_internship_is_a_verified_listing_and_other_roles_are_dropped(self):
        client = RecordedClient({f'https://{HOST}/jobs.rss': feed(
            item(11, 'Praktikant (m/w/d) Human Resources'),
            item(12, 'Enterprise Account Manager - Spain', country='Spain', description='Sales role.'))})
        part = process_source(SOURCE, client, STAMP)
        self.assertEqual(client.urls, [f'https://{HOST}/robots.txt', f'https://{HOST}/jobs.rss'])
        jobs = part['jobs']
        self.assertEqual([j['title'] for j in jobs], ['Praktikant (m/w/d) Human Resources'])
        self.assertEqual(jobs[0]['status'], 'open')
        self.assertEqual(jobs[0]['countries'], ['DE'])
        self.assertEqual(jobs[0]['verification']['reason'], 'official-teamtailor-active-listing-feed')

    def test_full_pages_are_followed_with_offset(self):
        first = feed(*(item(100 + i, f'Engineer {i}', description='x') for i in range(100)))
        pages = {f'https://{HOST}/jobs.rss': first, f'https://{HOST}/jobs.rss?offset=100': feed(item(7, 'Stage RH'))}
        client = RecordedClient(pages)
        records = collect_records(SOURCE, client)
        self.assertEqual(len(records), 101)
        self.assertEqual(client.urls[-1], f'https://{HOST}/jobs.rss?offset=100')
        with self.assertRaises(ValueError):
            collect_records(SOURCE, RecordedClient(pages, max_requests=2))

    def test_off_host_links_or_duplicates_fail_the_source(self):
        for bad in (feed(item(13, 'Praktikum HR', host='evil.example')),
                    feed(item(14, 'Praktikum HR'), item(14, 'Praktikum HR'))):
            with self.assertRaises(ValueError):
                collect_records(SOURCE, RecordedClient({f'https://{HOST}/jobs.rss': bad}))

    def test_unreadable_robots_stops_before_the_feed(self):
        client = RecordedClient({}, robots=(429, b'Slow down'))
        with self.assertRaises(ValueError):
            collect_records(SOURCE, client)
        self.assertEqual(client.urls, [f'https://{HOST}/robots.txt'])


if __name__ == '__main__':
    unittest.main()
