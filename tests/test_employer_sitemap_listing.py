"""Current employer sitemap evidence and French student eligibility."""
import json
import unittest
from unittest.mock import Mock

from collector.pipeline import process_source
from collector.verification import verify_vacancy


class EmployerSitemapListingTests(unittest.TestCase):
    stamp = '2026-12-06T18:00:00+00:00'
    url = 'https://jobs.example/jobs/stage-recrutement/123'
    host = 'jobs.example'
    source = dict(id='employer', employer='Employer', adapter='employer-sitemap',
                  allowed_hosts=[host], sitemaps=[f'https://{host}/sitemap.xml'],
                  job_url_pattern=r'^https://jobs\.example/jobs/')

    def document(self, *, posted='2026-12-05', deadline=None, identifier='REQ-123',
                 text='Convention de stage obligatoire.', visible=''):
        posting = {
            '@type': 'JobPosting', 'title': 'Stage recrutement', 'description': text,
            'identifier': {'value': identifier}, 'datePosted': posted, 'validThrough': deadline,
            'jobLocation': {'address': {'addressCountry': 'FR'}},
        }
        return (f'<h1>Stage recrutement</h1><p>{visible}</p><script type="application/ld+json">'
                f'{json.dumps(posting)}</script>').encode()

    def replay(self, initial=None, verification=None, final_url=None):
        initial = self.document() if initial is None else initial
        verification = initial if verification is None else verification
        final_url = final_url or self.url
        sitemap = f'<urlset><url><loc>{self.url}</loc></url></urlset>'.encode()
        client = Mock()
        client.request.side_effect = [(sitemap, 200, self.source['sitemaps'][0]),
                                      (initial, 200, self.url), (verification, 200, final_url)]
        return process_source(self.source, client, self.stamp)

    def test_recent_publication_and_live_deadline_are_listing_proof_only(self):
        for doc in (self.document(posted='2026-06-09'),
                    self.document(posted='2025-12-01', deadline='2026-12-06')):
            with self.subTest(doc=doc):
                job, = self.replay(doc)['jobs']
                self.assertEqual(job['status'], 'open')
                self.assertEqual(job['verification']['reason'], 'official-sitemap-live-jobposting')
                self.assertNotIn('application_verification', job)

    def test_old_future_missing_or_malformed_dates_do_not_promote(self):
        for posted in ('2026-06-08', '2026-12-07', None, 'unknown'):
            with self.subTest(posted=posted):
                job, = self.replay(self.document(posted=posted))['jobs']
                self.assertEqual(job['status'], 'unverified')

    def test_live_identifier_and_reviewed_same_url_required(self):
        cases = (
            (self.document(identifier='REQ-456'), self.url),
            (self.document(identifier=None), self.url),
            (b'<h1>Stage recrutement</h1>', self.url),
            (self.document(), 'https://unreviewed.example/jobs/stage-recrutement/123'),
            (self.document(), 'https://jobs.example/jobs/stage-recrutement/456'),
        )
        for doc, url in cases:
            with self.subTest(doc=doc, url=url):
                job, = self.replay(verification=doc, final_url=url)['jobs']
                self.assertEqual(job['status'], 'unverified')

    def test_second_read_of_a_redirected_inventory_url_does_not_promote(self):
        redirected = 'https://jobs.example/jobs/stage-recrutement/456'
        client = Mock()
        client.request.return_value = (self.document(), 200, redirected)
        record = dict(url=redirected, external_id=self.url, posting_identifier='REQ-123',
                      title='Stage recrutement')
        observation = {}
        with self.assertRaisesRegex(ValueError, 'No available vacancy-specific'):
            verify_vacancy(record, self.source, client, self.stamp, observation=observation)
        self.assertNotIn('current_listing', observation)

    def test_fresh_deadline_replaces_enrichment_deadline(self):
        job, = self.replay(self.document(deadline='2026-12-07'), self.document())['jobs']
        self.assertEqual(job['status'], 'open')
        self.assertIsNone(job['valid_through'])

    def test_expiry_and_visible_closure_take_precedence(self):
        for doc in (self.document(deadline='2026-12-05'),
                    self.document(visible="Cette offre n’est plus disponible.")):
            with self.subTest(doc=doc):
                job, = self.replay(doc)['jobs']
                self.assertEqual(job['status'], 'closed')

    def test_french_alternance_is_reported_to_preserve_the_existing_id(self):
        for text in ('Possibilité de vous accueillir en stage alterné.',
                     'Ce stage en alternance se déroule dans notre équipe RH.'):
            with self.subTest(text=text):
                result = self.replay(self.document(text=text))
                self.assertEqual(result['jobs'], [])
                self.assertEqual(result['report']['ineligible_student_urls'], [self.url])
