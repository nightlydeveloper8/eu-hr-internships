import unittest

from collector.verification import verify_vacancy

TITLE = '<h1>HR Internship</h1>'
UUID = 'd0e255a2-7caf-4a77-ada6-433f00000000'
FORM = '<form id="application"><input name="name"><input type="email"><button>Apply</button></form>'
PAGE = 'https://careers.example.org/job/hr-internship-jid-10535'


def posting(identifier):
    return ('<script type="application/ld+json">{"@type":"JobPosting","title":"HR Internship",'
            '"identifier":{"value":"' + identifier + '"}}</script>')


def named():
    return ('<h1>Postuler</h1>' + FORM.replace('id="application">',
            'id="application" aria-label="HR Internship"><input type="hidden" name="jobId" value="550323">'))


class Identity(unittest.TestCase):
    def verify(self, target, body, identifier=UUID, redirect=None):
        page = TITLE + posting(identifier) + '<a href="' + target + '">Apply</a>'
        calls = self.calls = []

        class Client:
            def request(self, url):
                calls.append(url)
                if url == PAGE:
                    return page.encode(), 200, url
                return body.encode(), 200, redirect or url

        return verify_vacancy(dict(url=PAGE, title='HR Internship', posting_identifier=identifier),
                              dict(id='fixture', allowed_hosts=['careers.example.org', 'other.example.org']),
                              Client(), '2026-12-14T00:00:00+00:00')

    def test_two_ids(self):
        for target in ['/apply/10535', '/apply?jid=10535', '/apply?jobId=10535']:
            proof = self.verify(target, TITLE + posting(UUID) + FORM)
            self.assertEqual(proof['method'], 'linked-same-vacancy-applicant-form')
            self.assertEqual(len(self.calls), 2)

    def test_never_read_unmatched(self):
        for target in ['/apply/105350', '/apply?jid=10535&jid=4200', '/apply?tracking=10535',
                       'https://other.example.org/apply/10535', '/other/10535']:
            with self.assertRaises(ValueError):
                self.verify(target, TITLE + posting(UUID) + FORM)
            self.assertEqual(self.calls, [PAGE])

    def test_route_is_not_proof(self):
        for body in [TITLE + FORM, TITLE + posting('different') + FORM, TITLE + posting(UUID),
                     posting(UUID) + FORM, TITLE + posting(UUID) * 2 + FORM,
                     TITLE + posting(UUID) + FORM.replace('<button>', '<input name="job" value="other"><button>'),
                     TITLE + posting(UUID) + FORM.replace('<button>', '<button disabled>')]:
            with self.assertRaises(ValueError):
                self.verify('/apply/10535', body)

    def test_exact_form_title_and_job(self):
        proof = self.verify('/apply?job=550323', named(), '550323')
        self.assertEqual(proof['vacancy_match'], 'form-title-and-id')

    def test_generic_heading_does_not_suffice(self):
        for body in [named().replace('550323', '550324'), named().replace('HR Internship', 'Finance'),
                     named().replace('Postuler', 'Different vacancy'), named() + FORM,
                     named().replace('<button>', '<button disabled>'), named().replace('type="hidden"', ''),
                     named().replace('application', 'newsletter-application'), FORM]:
            with self.assertRaises(ValueError):
                self.verify('/apply?job=550323', body, '550323')
        with self.assertRaises(ValueError):
            self.verify('/apply?job=550323', named(), '550323', PAGE)
