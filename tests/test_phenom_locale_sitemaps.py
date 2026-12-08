import unittest

from collector.employer_pages import sitemap_records

HOST = 'https://orange.jobs'
SOURCE = dict(id='held-phenom-orange', employer='Orange', adapter='employer-sitemap', allowed_hosts=['orange.jobs'],
              sitemaps=[f'{HOST}/gb/en/sitemap.xml', f'{HOST}/fr/fr/sitemap.xml'],
              job_url_pattern=r'^https://orange\.jobs/(?:gb/en|fr/fr)/job/[^/]+/[^/?#]+$',
              job_id_pattern=r'/job/(?P<id>[^/]+)/', url_slug_prefilter=True)


def urlset(*urls):
    body = ''.join(f'<url><loc>{u}</loc></url>' for u in urls)
    return f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>'.encode()


class Client:
    def __init__(self, maps):
        self.maps = maps

    def request(self, url):
        return self.maps[url], 200, url


class PhenomLocaleSitemapTests(unittest.TestCase):
    def test_same_posting_in_two_locales_is_listed_once_first_sitemap_wins(self):
        maps = {f'{HOST}/gb/en/sitemap.xml': urlset(f'{HOST}/gb/en/job/CTS-1/Stage-Assistant-RH'),
                f'{HOST}/fr/fr/sitemap.xml': urlset(f'{HOST}/fr/fr/job/CTS-1/Stage-Assistant-RH',
                                                    f'{HOST}/fr/fr/job/CTS-2/Stage-Charge-de-recrutement-RH')}
        urls = sorted(r['url'] for r in sitemap_records(SOURCE, Client(maps)))
        self.assertEqual(urls, [f'{HOST}/fr/fr/job/CTS-2/Stage-Charge-de-recrutement-RH',
                                f'{HOST}/gb/en/job/CTS-1/Stage-Assistant-RH'])

    def test_without_job_id_pattern_every_url_stays_a_record(self):
        source = {k: v for k, v in SOURCE.items() if k != 'job_id_pattern'}
        maps = {f'{HOST}/gb/en/sitemap.xml': urlset(f'{HOST}/gb/en/job/CTS-1/Stage-Assistant-RH'),
                f'{HOST}/fr/fr/sitemap.xml': urlset(f'{HOST}/fr/fr/job/CTS-1/Stage-Assistant-RH')}
        self.assertEqual(len(sitemap_records(source, Client(maps))), 2)


if __name__ == '__main__':
    unittest.main()
