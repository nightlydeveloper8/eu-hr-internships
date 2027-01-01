import io
import json
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from collector.adapters import collect
from collector.classify import COUNTRIES
from collector.pipeline import process_source, reconcile, validate_catalog
from collector.runtime import BudgetClient
from collector.watched_vacancies import collect_records, day, load_watchlist

ROOT = Path(__file__).resolve().parents[1]
STAMP = '2026-12-22T14:00:00+00:00'
NOW = datetime(2026, 12, 22, 14, tzinfo=timezone.utc)
SOURCE = dict(id='doc-watched-vacancies', employer='Official vacancy pages', adapter='watched-vacancy',
              enabled=True, allowed_hosts=[], access_review='allowed', target_countries=['NL'])
TEXT = ('Wij zoeken een HBO-student voor een meewerkstage van vijf maanden op de afdeling HR. '
        'Je volgt een opleiding HRM en werkt mee aan werving en selectie.')


def row(url='https://jobs.acme.example/stage-hr/', **extra):
    return dict(url=url, employer='Acme', title='Stage HR', country='NL', city='Zwolle',
                added_on='2026-12-22', access_note='reviewed', **extra)


def page(title='Stage HR', posted='2026-12-01', extra='', **fields):
    post = {'@type': 'JobPosting', 'title': title, 'description': TEXT, 'datePosted': posted,
            'employmentType': 'INTERN', **fields}
    return (f'<html><body>{extra}<h1>{title}</h1><script type="application/ld+json">'
            f'{json.dumps(post)}</script></body></html>').encode()


class RecordedClient(BudgetClient):
    def __init__(self, *pages, final=None, challenge=False):
        super().__init__(seconds=45, max_requests=80, delay=2)
        self.pages, self.final, self.response_challenge, self.urls = list(pages), final, challenge, []

    def request(self, url, **kwargs):
        assert kwargs.get('robots', True)
        self.urls.append(url)
        answer = self.pages.pop(0)
        if isinstance(answer, int):
            raise HTTPError(url, answer, '', {}, io.BytesIO(b''))
        if isinstance(answer, Exception):
            raise answer
        return answer, 200, self.final or url


def read(*pages, rows=None, **options):
    client = RecordedClient(*pages, **options)
    return collect_records(SOURCE, client, rows=rows or [row()], now=NOW)


class WatchedVacancyTests(unittest.TestCase):
    def process(self, *pages, rows=None):
        rows = rows or [row()]
        with patch('collector.watched_vacancies.load_watchlist', return_value=rows):
            return process_source(SOURCE, RecordedClient(*pages), STAMP)

    def test_live_page_is_a_current_listing_without_application_claim(self):
        part = self.process(page())
        job, = part['jobs']
        self.assertEqual((job['status'], job['employer'], job['city'], job['countries']),
                         ('open', 'Acme', 'Zwolle', ['NL']))
        self.assertEqual(job['verification']['reason'], 'official-page-live-jobposting')
        self.assertNotIn('application_verification', job)
        self.assertEqual(part['closure_eligible'], [SOURCE['id']])

    def test_removed_or_expired_pages_are_ended_not_failures(self):
        for answer in (404, 410, page(validThrough='2026-12-21')):
            result = read(answer)
            self.assertEqual((list(result), result.stats['status'], len(result.stats['ended_vacancies'])),
                             ([], 'ok', 1))

    def test_unclear_pages_are_never_published(self):
        good = row('https://other.example/hr')
        cases = [page('Accountant'), b'<html><h1>Stage HR</h1></html>', page(posted='2026-03-01'),
                 page(posted=None), page(posted='2027-01-05'), page(validThrough='soon'), 403, 429, 500,
                 ValueError('robots.txt disallows'), page(description='')]
        for answer in cases:
            result = read(answer, page(), rows=[row(), good])
            self.assertEqual([r['url'] for r in result], [good['url']])
            self.assertEqual((result.stats['status'], result.stats['closure_complete']), ('partial', False))

    def test_moved_page_or_challenge_header_stops(self):
        for options in (dict(final='https://jobs.acme.example/'), dict(challenge=True)):
            with self.assertRaises(ValueError):
                read(page(), **options)

    def test_passive_script_does_not_hide_a_complete_posting(self):
        self.assertEqual(len(read(page(extra='<script src="/cdn-cgi/challenge-platform/x.js"></script>'))), 1)

    def test_unread_page_never_closes_but_three_absent_days_do(self):
        rows = [row(), row('https://other.example/hr')]
        jobs = self.process(page(), page(), rows=rows)['jobs']
        blocked = self.process(403, page(), rows=rows)
        self.assertEqual(blocked['closure_eligible'], [])
        for stamp in ('2026-12-23T14:00:00+00:00', '2026-12-24T14:00:00+00:00', '2026-12-25T14:00:00+00:00'):
            part = self.process(404, page(), rows=rows)
            jobs = reconcile(jobs, part['jobs'], set(part['closure_eligible']), stamp)
        self.assertEqual(sorted(j['status'] for j in jobs), ['closed', 'open'])

    def test_notice_uses_our_title_and_no_sentence_of_the_posting(self):
        text = ('Du bist eingeschriebene Studentin im Bereich Personal. Englisch und Deutsch sind '
                'erforderlich. Fluent English is required. Start: Februar 2027. Dauer: 6 Monate.')
        rows = [row(notice_title='HR internship (6 months)')]
        job, = self.process(page('Stage HR - vertraulicher Titel', description=text), rows=rows)['jobs']
        self.assertEqual((job['title'], job['status'], job['notice_only']), ('HR internship (6 months)', 'open', True))
        published = json.dumps(job, ensure_ascii=False)
        for words in ('vertraulicher', 'eingeschriebene', 'Fluent English', 'erforderlich', 'Februar'):
            self.assertNotIn(words, published)
        validate_catalog({'schema_version': 1, 'countries': COUNTRIES, 'jobs': [job]})

    def test_compact_dates(self):
        self.assertEqual([day('20261201'), day('2026-12-01T08:00:00Z'), day(None)],
                         ['2026-12-01', '2026-12-01', None])

    def test_inline_application_opt_in_one_get(self):
        url = 'https://jobs.acme.example/vacancy/57247/'
        form = ('<form method="post" action="/vacancy/57247/apply">'
                '<input type="hidden" name="job_id" value="57247">'
                '<input name="name"><input type="email" name="email">'
                '<input type="file" name="cv"><button type="submit">Apply</button></form>')

        def run(html, enabled=True, **changes):
            source = dict(SOURCE, inline_application_check=enabled)
            client = RecordedClient(page(extra=html, identifier={'value':'57247'}, validThrough='2027-01-31'))
            with patch('collector.watched_vacancies.load_watchlist', return_value=[row(url, **changes)]):
                job, = process_source(source, client, STAMP)['jobs']
            self.assertEqual(client.urls, [url])
            self.assertEqual(job['status'], 'open')
            self.assertEqual(job['valid_through'], '2027-01-31')
            return job.get('application_verification')

        self.assertIsNone(run(form, False))
        self.assertIsNone(run(form, notice_title='HR internship'))
        for bad in (form*2, form.replace('</form>', ''), '<dialog>'+form+'</dialog>',
                    form.replace('<button type="submit">Apply</button>', '<a class="o_website_form_send">Apply</a>'), form.replace('57247','57248'), form.replace('value="57247"', 'value="00"'),
                    form.replace('<button', '<button disabled'), form.replace('name="cv"', 'name="newsletter"'),
                    form.replace('post','get'), form.replace('/vacancy/', 'https://other.example/vacancy/'),
                    '<div hidden>'+form+'</div>', '<base href="/">>'+form, form+'captcha',
                    form.replace('<button','<button formaction="/other"')):
            with self.subTest(html=bad):
                self.assertIsNone(run(bad))
        result = run(form)
        self.assertEqual(result['url'], url.rstrip('/'))
        self.assertEqual(result['checked_at'], STAMP)
        self.assertEqual(result['method'], 'same-vacancy-applicant-form')

    def test_inline_three_ats_require_independent_evidence(self):
        for url, action, jid, name, cv in [
            ('https://acme.teamtailor.com/jobs/12345-stage-hr', '/jobs/12345-stage-hr/applications',
             'job_application[job_id]', 'job_application[first_name]', 'job_application[resume]'),
            ('https://acme.softgarden.io/job/12345/Stage-HR/?jobDbPVId=98765&l=de',
             '/job/12345/Stage-HR/apply', 'jobId', 'firstName', 'cv'),
            ('https://acme.jobs.personio.com/job/12345', '/job/12345/apply', 'position_id', 'first_name', 'documents.cv'),
            ('https://acme.jobs.personio.de/job/12345?language=nl', '/job/12345/application', 'job_id', 'name', 'cv')
        ]:
            email = 'job_application[email]' if 'teamtailor' in url else 'email'
            form = (f'<form action="{action}" method="post"><input name="{name}">'
                    f'<input type="hidden" name="{jid}" value="12345"><input type="email" name="{email}">'
                    f'<input type="file" name="{cv}"><button type="submit">Apply</button></form>')

            def run(html, identifier='12345', target=url, canonical=url.split('?')[0]):
                client = RecordedClient(page(extra=html, identifier={'value':identifier}, url=canonical))
                with patch('collector.watched_vacancies.load_watchlist', return_value=[row(target)]):
                    job, = process_source(dict(SOURCE, inline_application_check=True), client, STAMP)['jobs']
                self.assertEqual(client.urls, [target])
                self.assertEqual(job['status'], 'open')
                return job.get('application_verification')

            with self.subTest(url=url):
                self.assertEqual(run(form)['method'], 'same-vacancy-applicant-form')
                self.assertIsNone(run(form, identifier='98765'))
                self.assertIsNone(run(form, canonical=url.replace('acme.', 'other.')))
                self.assertIsNone(run(form, target=url + ('&' if '?' in url else '?') + 'job_id=12345'))
                for bad in [form.replace('value="12345"', 'value="98765"'),
                            form.replace(action, action.replace('12345','123456')),
                            form.replace(action, 'https://other.example' + action),
                            form.replace('<button', '<button disabled'),
                            form.replace('</form>', '<input name="position_id" value="123"></form>'),
                            f'<a href="{action}">Apply</a>', f'<turbo-frame src="{action}/new"></turbo-frame>']:
                    self.assertIsNone(run(bad))

    def test_pseudo_deadlines_do_not_extend_old_listings(self):
        for end in ('9999-12-31','2126-12-28'):
            self.assertIsNone(self.process(page(validThrough=end))['jobs'][0]['valid_through'])
            with self.assertRaises(ValueError):
                read(page(validThrough=end,posted='2024-01-01'))

    def test_observed_link_requires_exact_approval_and_live_form(self):
        for url, child in [('https://demo.teamtailor.com/jobs/12345-hr','/applications/new'),
                           ('https://demo.jobs.personio.de/job/12345','/apply'),
                           ('https://demo.softgarden.io/job/12345/HR','/apply')]:
            target=url+child
            form=(f'<h1>Stage HR</h1><form method="post" action="{target}">'
                  '<input type="hidden" name="job_id" value="12345"><input name="name">'
                  '<input name="email" type="email"><input type="file" name="cv">'
                  '<button type="submit">Apply</button></form>').encode()

            def run(answer, href=target, approved=target, exhausted=False):
                client=RecordedClient(page(extra=f'<a href="{href}">Apply</a>',identifier='12345'),answer)
                if exhausted:
                    client.max_requests=0
                src=dict(SOURCE,reviewed_application_pages={url:approved} if approved else {})
                with patch('collector.watched_vacancies.load_watchlist',return_value=[row(url)]):
                    job,=process_source(src,client,STAMP)['jobs']
                self.assertEqual(job['status'],'open')
                return job.get('application_verification'),client.urls

            proof,visits=run(form)
            self.assertEqual(visits,[url,target])
            self.assertEqual(proof['url'],target)
            self.assertEqual(proof['method'],'linked-same-vacancy-applicant-form')
            for args in [dict(approved=None),dict(href=url+'/other'),dict(exhausted=True),
                         dict(href='https://other.example/apply',approved='https://other.example/apply')]:
                self.assertEqual(run(form,**args),(None,[url]))
            for bad in (form+b'Applications are closed',403,404,429,ValueError('robots.txt disallows'),form.replace(b'12345',b'12346'),
                        form.replace(b'Stage HR',b'Other role'),form.replace(b'<button',b'<button disabled'),
                        b'<h1>Stage HR</h1>'):
                self.assertEqual(run(bad),(None,[url,target]))

    def test_linked_budget_and_order(self):
        urls=[f'https://{tenant}.jobs.personio.de/job/{12345+i}'
              for i,tenant in enumerate(['a','a','b','c','d'])]
        rows=[row(url) for url in urls]
        src=dict(SOURCE,reviewed_application_pages={u:u+'/apply' for u in urls})
        pages=[page(extra=f'<a href="{u}/apply">Apply</a>',identifier=str(12345+i))
               for i,u in enumerate(urls)]
        client=RecordedClient(*pages,404,403,429)
        inventory=collect_records(src,client,rows=rows,now=NOW)
        self.assertEqual(client.urls,urls+[urls[i]+'/apply' for i in (0,2,3)])
        self.assertEqual(len(inventory),5)
        self.assertTrue(all('_observed_target' not in r for r in inventory))
        client=RecordedClient(*pages)
        with patch('collector.watched_vacancies.load_watchlist',return_value=rows):
            process_source(src,client,STAMP,verify=False)
        self.assertEqual(client.urls,urls)

    def test_registry_is_held_and_covers_the_list(self):
        rows = load_watchlist()
        source = next(s for s in json.loads((ROOT / 'data/sources.json').read_text(encoding='utf-8'))
                      if s['id'] == SOURCE['id'])
        # One robots.txt and one page per vacancy, with room for robots redirects.
        self.assertGreaterEqual(source['max_requests'], 2 * len(rows) + 10)
        if source.get('collection_activation_hold'):
            self.assertFalse(source['enabled'])
            with self.assertRaisesRegex(ValueError, 'activation hold'):
                collect(source, None)


if __name__ == '__main__':
    unittest.main()

class InlineSeven(unittest.TestCase):
    def test_seven_and_no_neighbors(self):
        from collector.watched_inline import PILOT, enabled
        self.assertEqual(len(PILOT),7)
        for url in PILOT:
            self.assertTrue(enabled(SOURCE,url))
            self.assertFalse(enabled(SOURCE,url+'-other'))
            self.assertFalse(enabled(dict(SOURCE,inline_application_check=False),url))
            self.assertFalse(enabled(dict(SOURCE,id='other'),url))

    def test_scope_and_identity(self):
        from collector.watched_inline import PILOT
        for url in PILOT:
            ident='46286926144' if 'vinci.com' in url else '15283'
            form=('<form method="post" action="'+url.split('?')[0]+'">'
                  '<input type="hidden" name="job_id" value="'+ident+'">'
                  '<input name="name"><input type="email" name="email">'
                  '<input type="file" name="cv"><button type="submit">Apply</button></form>')
            for target,body,expected in [(url,form,True),(url,form.replace(ident+'"\u003e<input name="name"', '9999"><input name="name"'),False),
                                         (url+'-other',form,False),(url,form+'captcha',False)]:
                with self.subTest(url=url,expected=expected):
                    client=RecordedClient(page(extra=body,url=target,identifier={'value':ident}))
                    with patch('collector.watched_vacancies.load_watchlist',return_value=[row(url)]):
                        job,=process_source(SOURCE,client,STAMP)['jobs']
                    self.assertEqual(client.urls,[url])
                    self.assertEqual(bool(job.get('application_verification')),expected)
