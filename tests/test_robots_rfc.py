"""Robots access classifications and redirect boundaries without network access."""
import io
from email.message import Message
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from urllib.error import HTTPError

from collector.adapters import Client, CheckedRedirect
from collector.runtime import BudgetClient
from urllib.request import Request
from scripts.cee_member_discovery import Session, Blocked
from tests.test_cee_member_discovery import Response


class RobotsRFC(TestCase):
    def test_collector_statuses_and_challenge(self):
        for status in (401, 403, 404, 410, 429, 500, 503):
            with self.subTest(status=status):
                client = Client()
                error = HTTPError('https://example.test/robots.txt', status, '', Message(), io.BytesIO(b''))
                with patch.object(client, 'request', side_effect=error):
                    if status in (401, 403, 429, 500, 503):
                        with self.assertRaises(ValueError): client.permitted('https://example.test/jobs')
                    else:
                        self.assertTrue(client.permitted('https://example.test/jobs'))
        client = Client()
        with patch.object(client, 'request', return_value=(b'<title>Just a moment</title>', 200, '')):
            with self.assertRaises(ValueError): client.permitted('https://example.test/jobs')

    def test_discovery_redirects_and_statuses(self):
        for location in ('/elsewhere', 'https://other.example/robots'):
            with self.subTest(location=location), TemporaryDirectory() as tmp:
                session = Session(Path(tmp))
                scope = session.scope('PL', 'elenco', 10)
                with patch.object(session.opener, 'open', side_effect=[Response('', 302, Location=location), Response('User-agent: *\nDisallow: /private', content_type='text/plain')]), patch('scripts.cee_member_discovery.time.sleep'):
                    session.check_robots('https://example.test/jobs', scope)
                    with self.assertRaises(Blocked): session.check_robots('https://example.test/private', scope)
                    self.assertEqual(len(session.log), 2)
        for status in (401, 403, 404, 429, 500, 503):
            with self.subTest(status=status), TemporaryDirectory() as tmp:
                session = Session(Path(tmp))
                with patch.object(session.opener, 'open', return_value=Response('', status)):
                    if status in (401, 403, 429, 500, 503):
                        with self.assertRaises(Blocked): session.check_robots('https://example.test/jobs', session.scope('PL', 'elenco', 10))
                    else:
                        session.check_robots('https://example.test/jobs', session.scope('PL', 'elenco', 10))
                        self.assertEqual(session.log[0]['status'], status)
        with TemporaryDirectory() as tmp:
            session = Session(Path(tmp))
            with patch.object(session.opener, 'open', return_value=Response('<title>Just a moment</title>', 403)):
                with self.assertRaises(Blocked): session.check_robots('https://example.test/jobs', session.scope('PL', 'elenco', 10))

    def test_sixth_redirect_is_not_fetched(self):
        with TemporaryDirectory() as tmp:
            session = Session(Path(tmp))
            responses = [Response('', 302, Location=f'/r{n}') for n in range(1, 7)]
            with patch.object(session.opener, 'open', side_effect=responses), patch('scripts.cee_member_discovery.time.sleep'):
                with self.assertRaises(Blocked):
                    session.check_robots('https://example.test/jobs', session.scope('PL', 'elenco', 20))
            self.assertEqual(len(session.log), 6)  # initial request and five redirects

    def test_timeout_and_challenge_header_stop(self):
        for response in (Response('', 200, **{'CF-Mitigated': 'challenge'}), TimeoutError('timed out')):
            with self.subTest(response=response), TemporaryDirectory() as tmp:
                session = Session(Path(tmp))
                with patch.object(session.opener, 'open', side_effect=[response]):
                    with self.assertRaises(Blocked):
                        session.check_robots('https://example.test/jobs', session.scope('PL', 'elenco', 20))

    def test_collector_redirect_handler_allows_same_and_cross_host(self):
        client = Client(delay=0)
        handler = CheckedRedirect(client, robots=False, robots_request=True)
        self.assertEqual(handler.max_redirections, 5)
        for destination in ('https://example.test/other', 'https://other.example/robots'):
            request = Request('https://example.test/robots.txt')
            with patch.object(client, 'pause'):
                redirected = handler.redirect_request(request, None, 302, 'Found', Message(), destination)
            self.assertEqual(redirected.full_url, destination)

    def test_budget_client_does_not_retry_robots_503(self):
        client = BudgetClient()
        client.retry_hosts = frozenset({'example.test'})
        error = HTTPError('https://example.test/robots.txt', 503, '', Message(), io.BytesIO())
        with patch.object(client, '_request_once', side_effect=error) as send:
            with self.assertRaises(HTTPError):
                client.request('https://example.test/robots.txt', robots=False)
        self.assertEqual(send.call_count, 1)

    def test_collector_rejects_challenge_even_on_403(self):
        client = Client()
        error = HTTPError('https://example.test/robots.txt', 403, '', Message(),
                          io.BytesIO(b'<title>Just a moment</title>'))
        with patch.object(client, 'request', side_effect=error):
            with self.assertRaises(ValueError):
                client.permitted('https://example.test/jobs')

    def test_collector_rejects_challenge_before_redirect(self):
        handler = CheckedRedirect(Client(delay=0), robots=False, robots_request=True)
        with self.assertRaises(ValueError):
            handler.redirect_request(Request('https://example.test/robots.txt'),
                                     io.BytesIO(b'<title>Just a moment</title>'),
                                     302, 'Found', Message(), 'https://other.example/robots')

    def test_discovery_rejects_challenge_before_redirect(self):
        with TemporaryDirectory() as tmp:
            session = Session(Path(tmp))
            with patch.object(session.opener, 'open', return_value=Response(
                    '<title>Just a moment</title>', 302, Location='https://other.example/robots')) as op:
                with self.assertRaises(Blocked):
                    session.check_robots('https://example.test/jobs', session.scope('PL', 'elenco', 10))
            self.assertEqual(op.call_count, 1)

    def test_amazon_robots_403_stops_before_careers(self):
        client = Client()
        error = HTTPError('https://www.amazon.jobs/robots.txt', 403, '', Message(), io.BytesIO(b''))
        with patch.object(client, 'request', side_effect=error) as request:
            with self.assertRaises(ValueError):
                client.permitted('https://www.amazon.jobs/en/jobs')
        self.assertEqual(request.call_count, 1)
