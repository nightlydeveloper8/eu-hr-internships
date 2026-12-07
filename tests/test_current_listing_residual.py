"""Replay reduced vacancy responses recorded on 2026-12-07."""
from html import escape
import json
from pathlib import Path
import unittest
from unittest.mock import Mock
from urllib.error import HTTPError
from urllib.parse import urlsplit

from collector.applications import ApplicationClosed
from collector.pipeline import process_source
from collector.verification import verify_vacancy


CAPTURES = json.loads((Path(__file__).parent / 'fixtures' /
                       'current-listing-residual-20261207.json').read_text(encoding='utf-8'))
STAMP = CAPTURES['stamp']
ADECCO = [row for row in CAPTURES['rows'] if row['source_id'] == 'employer-adecco-group']
RECENT = next(row for row in ADECCO if row['url'].endswith('/100333716256'))
WRONG_VACANCY = next(row['url'] for row in ADECCO if row['url'].endswith('/99157005408'))


def document(row):
    canonical = ''.join(f'<link rel="canonical" href="{escape(url)}">' for url in row['canonical'])
    headings = ''.join(f'<h1>{escape(title)}</h1>' for title in row['headings'])
    structured = json.dumps(row['posts'], ensure_ascii=False)
    closure = row.get('phenom_closure', '')
    return (f'<html><head>{canonical}</head><body>{headings}'
            f'<script type="application/ld+json">{structured}</script>'
            f'<script>{closure}</script></body></html>').encode()


def source_for(row):
    return dict(id=row['source_id'], employer='Adecco', adapter=row['source_type'],
                allowed_hosts=[urlsplit(row['url']).hostname])


class RecordedCurrentListingTests(unittest.TestCase):
    def check(self, row, response=None, final_url=None, error=ValueError):
        response = row if response is None else response
        client = Mock()
        if response['status'] != 200:
            client.request.side_effect = HTTPError(row['url'], response['status'], '', None, None)
        else:
            client.request.return_value = (document(response), 200, final_url or row['url'])
        observation = {}
        with self.assertRaises(error):
            verify_vacancy(row, source_for(row), client, STAMP, observation)
        client.request.assert_called_once_with(row['url'])
        return observation

    def test_recorded_adecco_fresh_postings_support_listing_only(self):
        for row in ADECCO:
            if row['status'] != 200 or row['url'].endswith('/95575814160'):
                continue
            with self.subTest(url=row['url']):
                proof = self.check(row)
                self.assertEqual(proof['current_listing'],
                                 dict(method='official-sitemap-live-jobposting', valid_through=None))

    def test_recorded_adecco_old_and_missing_postings_do_not_promote(self):
        old = next(row for row in ADECCO if row['url'].endswith('/95575814160'))
        self.assertNotIn('current_listing', self.check(old))
        for row in ADECCO:
            if row['status'] == 404:
                with self.subTest(url=row['url']):
                    self.assertNotIn('current_listing', self.check(row, error=HTTPError))

    def test_recorded_posting_mutations_do_not_promote(self):
        post, = RECENT['posts']
        other = dict(post, title='Another vacancy', identifier={'value': 'REQ-OTHER'})
        for case, response, final in (
            ('changed identifier', dict(RECENT, posts=[dict(post, identifier={'value': 'OTHER'})]), None),
            ('extra different posting', dict(RECENT, posts=[post, other]), None),
            ('extra duplicate posting', dict(RECENT, posts=[post, post]), None),
            ('redirect', RECENT, WRONG_VACANCY),
            ('other HTML canonical', dict(RECENT, canonical=[WRONG_VACANCY]), None),
            ('other JobPosting URL', dict(RECENT, posts=[dict(post, url=WRONG_VACANCY)]), None),
            ('missing dates', dict(RECENT, posts=[dict(post, datePosted=None)]), None),
        ):
            with self.subTest(case=case):
                self.assertNotIn('current_listing', self.check(RECENT, response, final))

    def test_recorded_phenom_closure_takes_precedence_over_residual_markup(self):
        row = next(row for row in CAPTURES['rows'] if row.get('phenom_closure'))
        self.assertNotIn('current_listing', self.check(row, error=HTTPError))
        # Even if residual markup accompanies a successful response, the
        # captured Phenom state still identifies the vacancy as closed.
        self.assertNotIn('current_listing', self.check(row, dict(row, status=200), error=ApplicationClosed))

    def test_current_listing_does_not_override_french_stage_eligibility(self):
        client = Mock()
        sitemap = 'https://careers.adeccogroup.com/sample-sitemap.xml'
        index = f'<urlset><url><loc>{RECENT["url"]}</loc></url></urlset>'.encode()
        client.request.side_effect = [(index, 200, sitemap), (document(RECENT), 200, RECENT['url'])]
        source = dict(source_for(RECENT), sitemaps=[sitemap],
                      job_url_pattern=r'^https://careers\.adeccogroup\.com/en/job/')
        part = process_source(source, client, STAMP)
        self.assertEqual(part['jobs'], [])
        self.assertEqual(part['report']['ineligible_student_urls'], [RECENT['url']])

    def test_recorded_other_adapters_still_require_reviewed_inventory_identity(self):
        for row in CAPTURES['rows']:
            if row['source_type'] == 'employer-sitemap' or row['status'] != 200:
                continue
            with self.subTest(source=row['source_id']):
                self.assertNotIn('current_listing', self.check(row))
