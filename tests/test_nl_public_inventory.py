import json
import unittest

from scripts.nl_public_inventory import ROOT, MAP, inspect, shortlist, run

URL = ROOT + '/vacatures/stage-personeel-organisatie-RO-2026-1234'
TITLE = 'Stage Personeel & Organisatie'
STAMP = '2026-12-12T08:00:00+00:00'


def sitemap(*urls):
    entries = ''.join(f'<url><loc>{url}</loc></url>' for url in urls)
    return f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{entries}</urlset>'.encode()


def page(**changes):
    post = {'@type': 'JobPosting', 'title': TITLE, 'datePosted': '2026-12-01',
            'validThrough': '2026-12-25', 'employmentType': 'INTERN',
            'identifier': {'value': '1234'}, 'hiringOrganization': {'name': 'Example'},
            'jobLocation': {'address': {'addressCountry': 'NL', 'addressLocality': 'Utrecht'}}}
    post.update(changes)
    return (f'<html><head><link rel="canonical" href="{URL}">'
            f'<script type="application/ld+json">{json.dumps(post)}</script></head>'
            f'<body><main><h1>{TITLE}</h1><p>Je bent een hbo-student. '
            + 'Personeelsadministratie en ondersteuning. ' * 12 + '</p></main></body></html>').encode()


class PublicInventory(unittest.TestCase):
    def test_scoped_urls(self):
        _, hits = shortlist(sitemap(URL, URL, URL.replace('stage-', 'stage-communicatie-'),
                                    URL.replace(ROOT, 'https://other.invalid'), URL + '?next=other'))
        self.assertEqual(hits, [URL])
        for bad in [b'<html/>', sitemap(), b'<!DOCTYPE xml>' + sitemap(URL)]:
            with self.assertRaises(ValueError):
                shortlist(bad)

    def test_live_evidence_separate_from_direct(self):
        row = inspect(URL, page(), STAMP)
        self.assertEqual(row['listing']['method'], 'official-sitemap-live-jobposting')
        self.assertFalse(row['direct'])
        for changes in [dict(validThrough='2026-12-12'), dict(datePosted='2027-01-01'),
                        dict(title='HR manager'), dict(employmentType='FULL_TIME'),
                        dict(identifier={}), dict(jobLocation={}), dict(validThrough='unknown')]:
            self.assertIsNone(inspect(URL, page(**changes), STAMP))
        self.assertIsNone(inspect(URL, page().replace(URL.encode(), (URL + '-other').encode()), STAMP))

    def test_robots_refusal(self):
        class Client:
            def permitted(self, url):
                return url == MAP

            def request(self, url, timeout):
                self.response_challenge = False
                return sitemap(URL), 200, url

        with self.assertRaisesRegex(ValueError, 'robots'):
            run(Client(), [])
