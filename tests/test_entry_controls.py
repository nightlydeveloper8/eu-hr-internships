import gzip
from pathlib import Path
import unittest

from collector.universal import Document
from collector.verification import alternate_entry, verify_vacancy


URL = 'https://jobs.example.org/job/123'
TITLE = '<h1>HR Internship</h1>'
FORM = '<form id="application"><input name="name"><input type="email"><button>Apply</button></form>'


class EntryControls(unittest.TestCase):
    def verify(self, link, form=TITLE + FORM):
        calls = self.calls = []

        class Client:
            def request(self, url):
                calls.append(url)
                body = TITLE + link if url == URL else form
                return body.encode(), 200, url

        return verify_vacancy(dict(url=URL, title='HR Internship'),
                              dict(id='fixture', allowed_hosts=['jobs.example.org']), Client(),
                              '2026-12-13T20:00:00+00:00')

    def test_localized_and_icon_links(self):
        for text, attrs in [('Je postule', ''), ('Aplikuj teraz', ''), ('Ansök nu', ''),
                            ('<svg></svg>', 'aria-label="Apply now"')]:
            proof = self.verify(f'<a href="/job/123/apply" {attrs}>{text}</a>')
            self.assertEqual(proof['method'], 'linked-same-vacancy-applicant-form')
            self.assertEqual(self.calls, [URL, URL + '/apply'])

    def test_no_speculative_requests(self):
        for path in ['/job/124/apply', '/apply', '//other.example.org/job/123/apply',
                     '/job/123/apply?job=124', '/job/123/apply#login']:
            with self.assertRaises(ValueError):
                self.verify(f'<a href="{path}" aria-label="Apply now"></a>')
            self.assertEqual(self.calls, [URL])
        for attrs in ['hidden', 'disabled', 'aria-disabled="true"', 'aria-hidden="true"']:
            with self.assertRaises(ValueError):
                self.verify(f'<a href="/job/123/apply" {attrs}>Je postule</a>')
            self.assertEqual(self.calls, [URL])

    def test_form_and_title_required(self):
        for body in [FORM, TITLE, TITLE + FORM.replace('<button>', '<button disabled>'),
                     TITLE + FORM.replace('application', 'newsletter-application')]:
            with self.assertRaises(ValueError):
                self.verify('<a href="/job/123/apply">Je postule</a>', body)

    def test_captured_button_and_contact_are_not_proof(self):
        root = Path(__file__).parent / 'fixtures'
        for folder, key, hint in [('sprint18-batch2/center-parcs', 'ddd419', 'button-without-verified-link'),
                                  ('sprint18-batch2/center-parcs', '8c9565', 'button-without-verified-link'),
                                  ('sprint18/hb-rts', '438058', 'no-recognized-control')]:
            body = gzip.decompress(next((root / folder).glob(key + '*.html.gz')).read_bytes())
            observation = {}
            self.assertIsNone(alternate_entry(Document(body, URL), observation))
            self.assertEqual(observation['entry_hint'], hint)
