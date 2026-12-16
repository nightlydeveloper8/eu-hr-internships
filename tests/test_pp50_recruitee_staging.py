"""Offline PP-16 -> collector -> v2 Recruitee checks; no network."""
import gzip
import json
import unittest
from html import escape
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from collector.pipeline import process_source
from collector.runtime import _ROBOTS, _LAST, _DELAYS, _RATE_LIMITED_HOSTS
from scripts.candidate_verification import ByteBudgetClient, admit, run

FIXTURE = Path(__file__).parent / 'fixtures/eu27-recruitee'
HOST = 'monsterscore.recruitee.com'
ROOT = 'https://' + HOST
FEED = ROOT + '/api/feeds/offers.xml'
VACANCY = ROOT + '/o/stageplek-human-resources-management'
FORM = VACANCY + '/c/new'
PAGE = gzip.decompress((FIXTURE / 'vacancy.html.gz').read_bytes())
APPLICATION = gzip.decompress((FIXTURE / 'application.html.gz').read_bytes())
SOURCE = dict(id='test-pp50', employer='Monsterscore', adapter='recruitee', enabled=False,
              allowed_hosts=[HOST], feed_url=FEED, feed_format='recruitee-public-xml',
              application_check='recruitee-linked', access_review='allowed',
              permission_basis='Reviewed robots and terms', review_notes='Public GET reviewed',
              reviewed_on='2026-12-15', ownership_scope='reviewed-hosts',
              ownership_evidence_url=ROOT+'/', ownership_reviewed_on='2026-12-15',
              ownership_review_notes='Employer links to this recruiting host',
              require_enrolled_students=True, target_countries=['NL'])
BUDGET = dict(max_requests=10, max_bytes=1_000_000, max_seconds=60)

def listing(**source_changes):
    return dict(pilot_authorized=True, source=dict(SOURCE, **source_changes), **BUDGET)

def xml(title='Stageplek Human Resources Management'):
    return (f'<offers><offer><id>570048</id><title>{escape(title)}</title>'
            '<city>Amsterdam</city><country_code>NL</country_code><employment_type_code>internship</employment_type_code>'
            '<description>HR recruitment. Volg je een HBO- of WO-opleiding</description>'
            f'<careers_url>{VACANCY}</careers_url><apply_url>{FORM}</apply_url>'
            '</offer></offers>').encode()

class Response:
    status = 200
    headers = {}
    def __init__(self, url, body): self.url, self.body = url, body
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def read(self, n=-1): return self.body if n < 0 else self.body[:n]

class FixtureOpener:
    def __init__(self, handler, bodies, calls, redirect):
        self.handler, self.bodies, self.calls, self.redirect = handler, bodies, calls, redirect
    def open(self, request, timeout):
        url = request.full_url
        self.calls.append(url)
        if self.redirect and url == self.redirect[0]:
            self.handler.redirect_request(request, None, 302, 'Found', {}, self.redirect[1])
            raise AssertionError('redirect was not blocked')
        if url not in self.bodies:
            raise AssertionError('Unexpected URL: ' + url)
        return Response(url, self.bodies[url])

class Staging(unittest.TestCase):
    def setUp(self):
        _ROBOTS.clear(); _LAST.clear(); _DELAYS.clear(); _RATE_LIMITED_HOSTS.clear()
        self.bodies = {ROOT+'/robots.txt': b'User-agent: *\nAllow: /\n', FEED: xml(),
                       VACANCY: PAGE, FORM: APPLICATION}
        self.calls = []
        self.redirect = None
        self.client = ByteBudgetClient(60, 10, 1_000_000, delay=0)

    def go(self, entry=None, held=frozenset(), held_sources=frozenset()):
        def opener(handler, *args, **kwargs):
            return FixtureOpener(handler, self.bodies, self.calls, self.redirect)
        with patch('collector.adapters.build_opener', opener):
            return run([entry or listing()], [], [], process_source, lambda e: self.client,
                       held_company_ids=held, held_source_ids=held_sources)[0]

    def test_hr_university_feed_yields_policy_v2_same_id(self):
        row = self.go()
        self.assertEqual(row['hr_internship_candidates'], 1, row)
        self.assertEqual(row['filter_reasons'].get('explicitly-enrolled-student-internship-required', 0), 0)
        self.assertEqual(row['application_proofs'], 1, row)
        self.assertEqual(self.calls, [ROOT+'/robots.txt', FEED, VACANCY, FORM])
        self.assertEqual(row['requests'], 4)
        self.assertEqual(row['bytes'], sum(len(self.bodies[u]) for u in self.calls))
        self.assertFalse(row['inventory_readable'])  # XML cannot establish completeness

    def test_feed_without_hr_internship(self):
        self.bodies[FEED] = b'<offers/>'
        row = self.go()
        self.assertEqual(row['hr_internship_candidates'], 0)
        self.assertEqual(self.calls, [ROOT+'/robots.txt', FEED])

    def test_expired_vacancy_is_not_application_proof(self):
        self.bodies[VACANCY] = PAGE.replace(b'"@type": "JobPosting"', b'"@type": "JobPosting", "validThrough":"2020-01-01"')
        row = self.go()
        self.assertEqual(row['application_proofs'], 0)
        self.assertEqual(row['open_verified'], 0)

    def test_absent_form_never_proves_application(self):
        self.bodies[FORM] = PAGE
        self.assertEqual(self.go()['application_proofs'], 0)

    def test_form_other_identifier_never_proves_application(self):
        self.bodies[FORM] = APPLICATION.replace(b'570048', b'570049')
        self.assertEqual(self.go()['application_proofs'], 0)

    def test_redirect_outside_allowlist_never_followed(self):
        self.redirect = (FEED, 'https://other.example/robots.txt')
        row = self.go()
        self.assertNotEqual(row['status'], 'ok')
        self.assertNotIn('https://other.example/robots.txt', self.calls)
        self.assertEqual(row['application_proofs'], 0)

    def test_robots_disallows_feed(self):
        self.bodies[ROOT+'/robots.txt'] = b'User-agent: *\nDisallow: /api/\n'
        self.assertEqual(self.go()['blocked_reason'], 'robots')
        self.assertEqual(self.calls, [ROOT+'/robots.txt'])

    def test_terms_unreviewed_stops_before_request(self):
        self.assertEqual(self.go(listing(access_review='unreviewed'))['blocked_reason'], 'access-review-not-allowed')
        self.assertEqual(self.calls, [])

    def test_byte_budget_stops(self):
        self.client = ByteBudgetClient(60, 10, 30, delay=0)
        row = self.go()
        self.assertEqual(row['blocked_reason'], 'budget-exhausted')
        self.assertEqual(row['application_proofs'], 0)

    def test_hold_source_and_company_stop_before_request(self):
        self.assertEqual(self.go(listing(collection_activation_hold=True))['blocked_reason'], 'collection-activation-hold')
        self.assertEqual(self.go(listing(company_id='held-company'), {'held-company'})['blocked_reason'], 'collection-activation-hold')
        self.assertEqual(self.go(held_sources={'test-pp50'})['blocked_reason'], 'collection-activation-hold')
        self.assertEqual(self.calls, [])

    def test_custom_domain_requires_ownership_evidence(self):
        candidate = listing(allowed_hosts=['careers.custom.example'],
                            feed_url='https://careers.custom.example/api/feeds/offers.xml',
                            ownership_evidence_url='', ownership_reviewed_on='')
        self.assertEqual(self.go(candidate)['blocked_reason'], 'ownership-review-incomplete')
        self.assertEqual(self.calls, [])

if __name__ == '__main__': unittest.main()
