import json
from pathlib import Path
import unittest
from urllib.parse import urlsplit

from collector.adapters import ScopedRedirect
from collector.pipeline import process_source, reconcile
from collector.sitemap_jobposting import Scan, locations, parse_sitemap, robots_allows
from collector.workday import candidate_title, excluded_hosts
from test_sitemap_jobposting import FixtureClient, sitemap, source

FIXTURE = Path(__file__).parent / 'fixtures' / 'workday-2026-12'
STAMP = '2026-12-01T10:00:00+00:00'
HOST = 'https://example.wd3.myworkdayjobs.com'
BOARD = 'Careers'
CAREERS = HOST + '/' + BOARD
ROBOTS = HOST + '/robots.txt'
SITE_MAP = CAREERS + '/siteMap.xml'
JOBS = CAREERS + '/jobs-1.xml'
VACANCY = CAREERS + '/job/Paris/Stage-Ressources-Humaines_R-12345-1'
APPLY = VACANCY + '/apply'
TITLE = 'Stage Ressources Humaines'
POST = {
    '@context': 'https://schema.org', '@type': 'JobPosting', 'title': TITLE,
    'description': 'Stage au sein de notre équipe ressources humaines avec convention de stage.',
    'identifier': {'value': 'R-12345'}, 'hiringOrganization': {'name': 'Example'},
    'datePosted': '2026-11-25', 'validThrough': '2026-12-20',
    'jobLocation': {'address': {'addressCountry': 'FR', 'addressLocality': 'Paris'}},
}
FORM = ('<h1>' + TITLE + '</h1><form id="job-application"><input name="email" type="email">'
        '<input name="fullName"><input name="resume" type="file">'
        '<button type="submit">Continue</button></form>').encode()


def config(root=CAREERS, site=BOARD, **overrides):
    return source(adapter='workday', career_url=root, workday_site=site,
                  allowed_hosts=[urlsplit(root).hostname], **overrides)


def fixture(links='', post=POST, robots_extra='', index=None):
    translation = VACANCY.replace('/Careers/', '/fr-FR/CAREERS/')
    robots = f'Sitemap: {SITE_MAP}\nUser-agent: *\nCrawl-delay: 4\n' + robots_extra
    markup = f'<h1>{TITLE}</h1>{links}<script type="application/ld+json">{json.dumps(post)}</script>'
    return FixtureClient({
        ROBOTS: robots.encode(),
        SITE_MAP: sitemap('sitemapindex', 'sitemap', [JOBS] if index is None else index),
        JOBS: sitemap('urlset', 'url', [VACANCY, translation, VACANCY.replace('Stage-Ressources-Humaines', 'Finance-Intern'),
                                       VACANCY.replace('Stage-Ressources-Humaines', 'HR-Working-Student'),
                                       VACANCY.replace('/Careers/', '/Another/')]),
        VACANCY: markup.encode(),
        APPLY: FORM,
    })


class WorkdayTest(unittest.TestCase):
    def test_title_triage_on_real_posting_slugs(self):
        examples = json.loads((FIXTURE / 'title-slugs.json').read_text())
        self.assertEqual(len(examples['accept']), 20)
        for label, rows in examples.items():
            for row in rows:
                with self.subTest(label=label, url=row['url']):
                    self.assertEqual(bool(candidate_title(row['url'], row['board'])), label == 'accept')

    def test_localized_title_variants_and_non_placements(self):
        accepted = ('HR-gyakornok', 'Stażysta-w-dziale-HR', 'Praktykantka-w-dziale-HR',
                    'Staysta-w-dziale-HR', 'Stážista-v-náboru', 'Stagiar-Resurse-Umane',
                    'Stagiară-HR', 'People-Operations-Intern', 'Talent-Acquisition-Intern')
        rejected = ('HR-Working-Student', 'Werkstudent-Human-Resources', 'Graduate-HR-Internship',
                    'Alternance-Ressources-Humaines', 'Praktykant-w-dziale-IT',
                    'Stážista-účetnictví', 'Stagiar-Financiar', 'People-Operations-Manager')
        for label, titles in ((True, accepted), (False, rejected)):
            for title in titles:
                with self.subTest(title=title):
                    self.assertEqual(bool(candidate_title(f'{CAREERS}/job/{title}_R-1', BOARD)), label)

    def test_published_localized_slugs_keep_the_original_title_words(self):
        published = (
            'https://www.jenprace.cz/brigada/we6wt/stazista-stazistka-personalniho-oddeleni-a14',
            'https://www.pracuj.pl/praca/praktykant-praktykantka-w-dziale-hr-krakow-pawia-7%2Coferta%2C1004720073',
        )
        for url in published:
            slug = urlsplit(url).path.rsplit('/',1)[1].split('%2C',1)[0]
            with self.subTest(slug=slug):
                self.assertTrue(candidate_title(f'{CAREERS}/job/{slug}_R-1', BOARD))

    def test_recorded_robots_for_six_real_tenants(self):
        records = json.loads((FIXTURE / 'robots.json').read_text())
        self.assertEqual(len(records), 6)
        for entry in records:
            with self.subTest(entry=entry['host']):
                root = 'https://' + entry['host']
                robots_url = root + '/robots.txt'
                body = entry['body'].encode()
                self.assertEqual(len(body), entry['bytes'])
                cfg = config(root + '/' + entry['site'], entry['site'])
                client = FixtureClient({robots_url: body})
                if entry['host'] in excluded_hosts():
                    with self.assertRaisesRegex(ValueError, 'excluded by recorded'):
                        Scan(cfg, client)
                    self.assertEqual(client.requests, [])
                    continue
                scan = Scan(cfg, client)
                same_host = entry['host'] == urlsplit(entry['sitemap']).hostname
                self.assertEqual(scan.preflight(), [entry['sitemap']] if same_host else [])
                tenant = entry['host'].split('.')[0]
                self.assertTrue(robots_allows(scan.rules, f'{root}/wday/cxs/{tenant}/{entry["site"]}/jobs'))
                self.assertEqual(scan.sitemap_permitted(entry['sitemap']), same_host)
                self.assertEqual(client.requests, [robots_url])
                held_client = FixtureClient({})
                result = process_source(dict(cfg, access_review='uncertain'), held_client, STAMP, staging=True)
                self.assertEqual(result['report']['status'], 'failed')
                self.assertEqual(result['jobs'], [])
                self.assertEqual(held_client.requests, [])

    def test_historical_maersk_sitemap_sample(self):
        tree = parse_sitemap((FIXTURE / 'maersk-sitemap-sample.xml').read_bytes())
        urls = list(locations(tree, 'url'))
        self.assertTrue(urls)
        self.assertFalse(any(candidate_title(url, 'Maersk_Careers') for url in urls))

    def test_paged_sitemap_classifies_date_place_and_same_id_visible_form(self):
        client = fixture(f'<a href="{APPLY}">Postuler</a>')
        part = process_source(config(), client, STAMP, staging=True)
        self.assertEqual(client.requests, [ROBOTS, SITE_MAP, JOBS, VACANCY, APPLY])
        self.assertEqual(client.host_delays[urlsplit(HOST).hostname], 4)
        self.assertEqual(part['report']['sitemap_candidates'], 1)
        job, = part['jobs']
        self.assertEqual((job['country'], job['city'], job['external_id']), ('FR', 'Paris', 'R-12345-1'))
        self.assertEqual((job['status'], job['apply_url']), ('open', APPLY))
        self.assertEqual(job['verification']['policy_version'], 2)
        self.assertEqual(job['application_verification']['method'], 'workday-same-posting-visible-form')
        self.assertEqual(part['closure_eligible'], [])
        old = dict(job, id='historical-id', external_id='R-12345', source_posting_id='R-12345',
                   url=VACANCY.replace('/Careers/', '/en-US/CAREERS/'))
        after, = reconcile([old], part['jobs'], set(), STAMP)
        self.assertEqual(after['id'], old['id'])

    def test_rejects_unscoped_or_mismatched_application_and_posting(self):
        for target in (APPLY.replace('R-12345-1', 'R-12345-2'), APPLY.replace('/Careers/', '/Other/'),
                       APPLY.replace('example.wd3', 'other.wd3'), APPLY + '?jobId=R-12345-2'):
            with self.subTest(target=target):
                client = fixture(f'<a href="{target}">Apply</a>')
                job, = process_source(config(), client, STAMP, staging=True)['jobs']
                self.assertEqual(job['status'], 'unverified')
                self.assertNotIn('application_verification', job)
                self.assertEqual(client.requests[-1], VACANCY)
        client = fixture(f'<a href="{APPLY}">Apply</a>', dict(POST, identifier={'value': 'R-54321'}))
        part = process_source(config(), client, STAMP, staging=True)
        self.assertEqual(part['jobs'], [])
        self.assertEqual(client.requests[-1], VACANCY)

    def test_static_shell_disabled_form_redirect_or_robots_never_verifies_application(self):
        for response, robots in ((b'<div id="root"></div>', ''),
                                 (FORM.replace(b'<button', b'<button disabled'), ''),
                                 (ScopedRedirect(302, HOST + '/login'), ''),
                                 (FORM.replace(TITLE.encode(), b'Other vacancy'), ''),
                                 (FORM, 'Disallow: /*/apply$\n')):
            with self.subTest(response=response, robots=robots):
                client = fixture(f'<a href="{APPLY}">Apply</a>', robots_extra=robots)
                client.pages[APPLY] = response
                job, = process_source(config(), client, STAMP, staging=True)['jobs']
                self.assertEqual(job['status'], 'open')
                self.assertNotIn('application_verification', job)
                self.assertNotIn(HOST + '/login', client.requests)
                self.assertEqual(APPLY in client.requests, not robots)

    def test_never_reads_sitemap_child_outside_board(self):
        client = fixture(index=[JOBS, HOST + '/Other/jobs.xml', HOST + '/wday/cxs/Careers/jobs'])
        part = process_source(config(), client, STAMP, staging=True)
        self.assertEqual(part['report']['status'], 'partial')
        self.assertEqual(len(part['report']['sitemap_errors']), 2)
        self.assertEqual(client.requests, [ROBOTS, SITE_MAP, JOBS, VACANCY])
