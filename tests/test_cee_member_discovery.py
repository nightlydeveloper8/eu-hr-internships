"""CEE inventory policy, parser and weekly intake regressions. No live GETs."""
import io
from email.message import Message
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from collector import weekly_discovery
from collector.daily import provision
from collector.pipeline import write
from scripts import cee_member_discovery as discovery


FIXTURES = Path(__file__).parent / 'fixtures' / 'cee_member_discovery'
SOURCE = {
    'country': 'CZ', 'association': 'Fixture Association', 'notes': 'Fixture',
    'url': 'https://association.example/members',
    'audit_url': 'https://association.example/about',
    'terms_review': {'decision': 'allow', 'urls': [], 'fingerprints': {}},
    'markup': dict(cards='#members article.card', names=['h3', 'img@alt'],
                   website='a.website@href', city='.city', country='@data-country'),
}
COMPANY = dict(id='example-services', name='Example Services', aliases=['Example Business'],
               website_url='https://example-services.com/', career_url='https://example-services.com/jobs',
               source_ids=[], target_countries=['CZ'], workplaces=[], collection_activation_hold=True)


class Response(io.BytesIO):
    def __init__(self, content, status=200, **headers):
        super().__init__(content.encode())
        self.code = status
        self.headers = Message()
        self.headers['Content-Type'] = headers.pop('content_type', 'text/html; charset=utf-8')
        for key, value in headers.items():
            self.headers[key] = value


class CEEMemberDiscoveryTests(unittest.TestCase):
    def session(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        session = discovery.Session(Path(directory.name))
        throttle = patch.object(discovery.time, 'sleep')
        throttle.start()
        self.addCleanup(throttle.stop)
        return session

    def test_member_cards_capture_names_websites_and_explicit_locations(self):
        rows = discovery.parse_members(SOURCE, SOURCE['url'], (FIXTURES / 'members.html').read_text())
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0], dict(name='Example Services s.r.o.',
                                      website='https://www.example-services.com/cz/',
                                      profile='', city='Brno', country='CZ',
                                      name_basis='testo o attributo del markup'))
        self.assertEqual(rows[1]['name'], 'Example Other')
        self.assertEqual((rows[1]['website'], rows[1]['city'], rows[1]['country']), ('', '', ''))

    def test_alias_legal_suffix_and_official_domains_match_without_a_probe(self):
        match = discovery.Employers([COMPANY])
        for name, website in [('Example Business', ''), ('Example Services s.r.o.', ''),
                              ('New Local Brand', 'https://cz.example-services.com/')]:
            with self.subTest(name=name):
                self.assertEqual(match.match(name, website)['id'], COMPANY['id'])
        member = dict(name='Example Business', website='', city='', country='')
        with patch.object(discovery, 'resolved_careers') as probe:
            self.assertEqual(discovery.resolve_member(SOURCE, member, None, match)['gia_presente'],
                             COMPANY['id'])
        probe.assert_not_called()
        group = dict(COMPANY, name='Example Services Group')
        self.assertEqual(discovery.Employers([group]).match('Example Services', '')['id'], group['id'])
        conflicting = dict(COMPANY, id='other', name='Another Company', aliases=[],
                           website_url='https://another-company.example/')
        with self.assertRaisesRegex(discovery.Blocked, 'Identità ambigua'):
            discovery.Employers([COMPANY, conflicting]).match('Example Business', conflicting['website_url'])

    def test_generic_logos_do_not_merge_employers_and_job_consulting_is_not_careers(self):
        for host in ('one.example', 'two.example'):
            self.assertEqual(discovery.inferred_name('/logos/noroot.png', f'https://{host}/'),
                             (host, 'dominio del link nel markup'))
        self.assertEqual(discovery.careers_link('https://example.com/', """
            <a href="/job-architecture/">Job Architecture</a>
            <a href="/careers/">Career Opportunities</a>
        """), 'https://example.com/careers/')
        self.assertTrue(discovery.recorded_homepage('https://example.com/de-de/index.html'))
        self.assertFalse(discovery.recorded_homepage('https://careers.example.com/'))

    def test_policy_exclusions_stop_before_any_probe(self):
        urls = [
            'https://jobs.adecco.com/', 'https://www.hays.cz/', 'https://manpower.ro/',
            'https://morganmckinley.com/', 'https://randstad.cz/', 'https://careers.loreal.com/',
            'https://www.pg.com/', 'https://maersk.com/', 'https://fidelity.com/', 'https://logitech.com/',
            'https://careers.bat.com/', 'https://tenant.wd3.myworkdayjobs.com/site',
            'https://careers.smartrecruiters.com/company', 'https://jobs.ashbyhq.com/company',
            'https://www.pracuj.pl/', 'https://nofluffjobs.com/', 'https://justjoin.it/',
            'https://rocketjobs.pl/', 'https://www.olx.pl/praca/', 'https://www.jobs.cz/', 'https://prace.cz/', 'https://profesia.sk/',
            'https://www.ejobs.ro/', 'https://www.bestjobs.eu/', 'https://jobs.bg/', 'https://cv.lt/',
            'https://cv.lv/', 'https://cv.ee/', 'https://profession.hu/',
        ]
        for url in urls:
            with self.subTest(url=url), patch.object(discovery, 'resolved_careers') as probe:
                member = dict(name='Fixture', website=url, city='', country='')
                self.assertEqual(discovery.resolve_member(SOURCE, member, None,
                                 discovery.Employers([]))['stato'], 'escluso')
                probe.assert_not_called()

    def test_ats_identification_covers_provider_and_cluster(self):
        for host, name, cluster in [
            ('company.wd5.myworkdayjobs.com', 'workday', 'wd5'),
            ('company.wd3.myworkdaysite.com', 'workday', 'wd3'),
            ('career5.successfactors.eu', 'successfactors', ''),
            ('job-boards.greenhouse.io', 'greenhouse', ''),
            ('jobs.lever.co', 'lever', ''),
            ('company.teamtailor.com', 'teamtailor', ''),
            ('company.recruitee.com', 'recruitee', ''),
            ('company.jobs.personio.de', 'personio', ''),
            ('careers.smartrecruiters.com', 'smartrecruiters', ''),
            ('company.taleo.net', 'taleo', ''),
            ('company.teamio.eu', 'teamio', ''),
            ('system.erecruiter.pl', 'erecruiter', ''),
            ('company.traffit.com', 'traffit', ''),
        ]:
            with self.subTest(host=host):
                self.assertEqual(discovery.ats(f'https://{host}/company'), (name, cluster))
        self.assertEqual(discovery.ats('https://careers.example.com/',
                                       (FIXTURES / 'careers.html').read_text()), ('lever', ''))

    def test_cross_host_wd3_redirect_is_excluded_without_a_get_on_the_target(self):
        session = self.session()
        target = 'https://company.wd3.myworkdayjobs.com/site'
        with patch.object(session.opener, 'open', side_effect=[
            Response('User-agent: *\nDisallow:', content_type='text/plain'),
            Response('<a href="/careers">Careers</a>'),
            Response('', 302, Location=target),
        ]) as opener:
            member = dict(name='Employer', website='https://employer.example/', city='', country='')
            row = discovery.resolve_member(SOURCE, member, session, discovery.Employers([]))
        self.assertEqual((row['stato'], row['careers_url'],
                          row['cluster_workday']), ('escluso', target, 'wd3'))
        self.assertEqual(opener.call_count, 3)
        self.assertTrue(all('employer.example' in event['url'] for event in session.log))

    def test_polish_probe_counts_redirects_and_robots_in_five_gets(self):
        session = self.session()
        source = dict(SOURCE, country='PL')
        with patch.object(session.opener, 'open', side_effect=[
            Response('User-agent: *\nDisallow:', content_type='text/plain'),
            Response('', 302, Location='/pl/'),
            Response('<title>Home</title>'),
            Response('', 404),
            Response('', 404),
        ]) as opener:
            member = dict(name='Employer', website='https://employer.example/', city='', country='')
            row = discovery.resolve_member(source, member, session, discovery.Employers([]), member_limit=5)
        self.assertEqual(opener.call_count, 5)
        self.assertEqual(row['stato'], 'careers non trovata')
        self.assertIn('5 GET', row['motivo'])

    def test_polish_local_routes_include_praca_and_poland(self):
        session = self.session()
        source = dict(SOURCE, country='PL')
        with patch.object(session.opener, 'open', side_effect=[
            Response('User-agent: *\nDisallow:', content_type='text/plain'),
            Response('<title>Home</title>'), Response('', 404), Response('', 404),
            Response('<h1>Kariera</h1>'),
        ]):
            member = dict(name='Employer', website='https://employer.example/', city='', country='')
            row = discovery.resolve_member(source, member, session, discovery.Employers([]), member_limit=5)
        self.assertEqual(row['careers_url'], 'https://employer.example/praca')
        self.assertEqual(len(session.log), 5)

    def test_career_robots_denial_blocks_external_candidate(self):
        session = self.session()
        source = dict(SOURCE, country='PL')
        with patch.object(session.opener, 'open', side_effect=[
            Response('User-agent: *\nDisallow:', content_type='text/plain'),
            Response('<a href="https://careers.example.org/">Careers</a>'),
            Response('Forbidden', 403, content_type='text/plain'),
        ]):
            member = dict(name='Employer', website='https://employer.example/', city='', country='')
            row = discovery.resolve_member(source, member, session, discovery.Employers([]),
                                           member_limit=5, check_career_robots=True)
        self.assertEqual(row['stato'], 'bloccato')
        self.assertIn('403', row['motivo'])
        self.assertEqual(len(session.log), 3)

    def test_resume_only_quota_rows_and_hold_new_employers(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'data').mkdir()
            output = root / 'inventory'
            original = [
                discovery.result_row(dict(SOURCE, country='PL'), membro='New', dominio='new.example',
                                     stato='bloccato', motivo='Budget totale di GET esaurito'),
                discovery.result_row(dict(SOURCE, country='PL'), membro='Stop', dominio='stop.example',
                                     stato='bloccato', motivo='robots.txt non leggibile: HTTP 403'),
                discovery.result_row(SOURCE, membro='Elsewhere', stato='bloccato',
                                     motivo='Budget totale di GET esaurito'),
            ]
            write(output.with_suffix('.json'), dict(candidati=original, part_a={}, datori_in_hold=[]))
            session = discovery.Session(root / 'session', request_limit=600)
            candidate = dict(original[0], stato='candidato', motivo='fixture',
                             careers_url='https://new.example/careers', ats='altro')
            with patch.object(discovery, 'ROOT', root), patch.object(discovery, 'resolve_member', return_value=candidate) as probe:
                result = discovery.resume_poland(session, [], dict(SOURCE, country='PL'), output)
            self.assertEqual(probe.call_count, 1)
            self.assertEqual(result['candidati'][1:], original[1:])
            held = discovery.read(root / 'data' / 'companies.json', [])
            self.assertTrue(held[0]['collection_activation_hold'])
            self.assertEqual(held[0]['source_ids'], [])
            self.assertIn('new.example', result['part_a'])

    def test_denied_robots_or_terms_prevents_list_get(self):
        for robot, decision in [('User-agent: *\nDisallow: /members', 'allow'),
                                ('User-agent: *\nDisallow:', 'deny')]:
            with self.subTest(robot=robot, decision=decision):
                session = self.session()
                source = dict(SOURCE, terms_review={'decision': decision, 'evidence': ['Fixture evidence']})
                with patch.object(session.opener, 'open', side_effect=[
                    Response(robot, content_type='text/plain'),
                    Response('<html><title>About</title></html>'),
                ]):
                    review = discovery.audit_list(source, session)
                    with self.assertRaises(discovery.Blocked):
                        discovery.list_page(source, session, review)
                self.assertNotIn(source['url'], {event['url'] for event in session.log})

    def test_get_budgets_include_robots_redirects_and_previous_phases(self):
        session = self.session()
        session.limit = 3
        scope = session.scope('CZ', 'elenco', 2)
        with patch.object(session.opener, 'open', side_effect=[
            Response('', 302, Location='/en/robots.txt'),
            Response('User-agent: *\nDisallow:', content_type='text/plain'),
            Response('<title>Public</title>'),
        ]) as opener:
            with self.assertRaisesRegex(discovery.BudgetExhausted, '2 GET'):
                session.page(SOURCE['url'], scope)
            other = session.scope('CZ', 'datore', 3, 'member')
            session.raw('https://association.example/about', other)
            with self.assertRaisesRegex(discovery.BudgetExhausted, 'totale'):
                session.raw('https://association.example/another', other)
        self.assertEqual(len(session.log), opener.call_count)
        self.assertEqual(opener.call_count, 3)

    def test_changed_legal_document_stops_the_list(self):
        session = self.session()
        terms = 'https://association.example/terms'
        source = dict(SOURCE, terms_review={'decision': 'allow', 'urls': [terms],
                                           'fingerprints': {terms: 'previous-review'}})
        with patch.object(session.opener, 'open', side_effect=[
            Response('User-agent: *\nDisallow:', content_type='text/plain'),
            Response('<a href="/terms">Terms of Use</a>'),
            Response('<p>These terms have changed since the previous review.</p>'),
        ]):
            review = discovery.audit_list(source, session)
            with self.assertRaisesRegex(discovery.Blocked, 'cambiati dopo la revisione'):
                discovery.list_page(source, session, review)
        self.assertNotIn(source['url'], {event['url'] for event in session.log})

    def test_hold_and_idempotent_provision(self):
        held = discovery.hold_company(SOURCE, dict(name='New Employer', website='https://new.example/'),
                                     dict(careers_url='https://new.example/jobs'))
        self.assertTrue(held['collection_activation_hold'])
        self.assertEqual(held['source_ids'], [])
        self.assertEqual(provision([COMPANY, held], []), ([COMPANY, held], []))
        self.assertEqual(provision(*provision([COMPANY, held], [])), ([COMPANY, held], []))

    def test_weekly_intake_gets_host_hint_without_reviewed_source_template(self):
        with TemporaryDirectory() as temporary:
            staging = Path(temporary)
            write(staging / 'cee-member-candidates-2026-12-04.json', {'part_a': {'new.example': 'lever'}})
            write(staging / 'paesi-piccoli-discovery.json', {'part_a': {}, 'universities': []})
            with patch.object(weekly_discovery, 'STAGING', staging):
                hosts, _ = weekly_discovery.inventory([])
        self.assertEqual(hosts['new.example']['platform_hint'], 'lever')
        self.assertEqual(hosts['new.example']['templates'], {})


if __name__ == '__main__':
    unittest.main()
