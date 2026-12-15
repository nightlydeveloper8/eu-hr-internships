import io
import json
import time
from unittest.mock import patch
from pathlib import Path
import unittest
from email.message import Message
from urllib.error import HTTPError

from scripts.access_review import (
    AccessReviewClient, clause_evidence, run, run_host, text_from_document,
    validate_entry,
)


def approved(**updates):
    item = {
        'employer': 'Bürkert Fluid Control Systems',
        'host': 'www.buerkert.de',
        'source_evidence': 'https://www.buerkert.de/de/unternehmen-karriere/karriere/stellenangebote',
        'candidate_paths': ['/de/unternehmen-karriere/karriere/stellenangebote'],
        'legal_document_paths': ['/de/impressum'],
        'review_status': 'approved',
        'approved_by': 'nightlydeveloper8',
        'reviewed_on': '2026-12-15',
    }
    item.update(updates)
    return item


class NoNetwork:
    def __init__(self):
        self.requests = self.bytes_read = 0
        self.started = time.monotonic()
        self.host_stats = {}
        self.calls = []

    def get(self, host, path, **kwargs):
        self.calls.append((host, path, kwargs))
        self.requests += 1
        self.host_stats.setdefault(host, {'requests': 0, 'bytes_read': 0})['requests'] += 1
        if path == '/robots.txt':
            body = (b'User-agent: *\nDisallow: /de/unternehmen-karriere/\n'
                    b'Allow: /de/impressum\nSitemap: https://www.buerkert.de/sitemap.xml\n')
            return {'status': 200, 'body': body, 'bytes_read': len(body), 'elapsed': .01,
                    'truncated': False}
        body = b'Automated crawling and commercial reuse are not permitted. Contact legal@example.org.'
        self.bytes_read += len(body)
        self.host_stats[host]['bytes_read'] += len(body)
        return {'status': 200, 'body': body, 'content_type': 'text/plain', 'bytes_read': len(body),
                'elapsed': .01, 'truncated': False, 'redirects': []}


class AdmissionTests(unittest.TestCase):
    def test_unreviewed_manifest_makes_zero_requests(self):
        entry = approved(review_status='unreviewed', approved_by=None, reviewed_on=None)
        client = NoNetwork()
        report = run({'hosts': [entry]}, client)
        self.assertEqual([], client.calls)
        self.assertEqual(0, report['cost']['requests'])
        self.assertEqual('not-set', report['access_review'])
        self.assertTrue(report['human_review_required'])

    def test_only_six_fixed_hosts_can_be_approved(self):
        self.assertEqual('host-outside-fixed-pilot-allowlist',
                         validate_entry(approved(host='unapproved.example')))
        self.assertEqual('host-outside-fixed-pilot-allowlist',
                         validate_entry(approved(host='https://www.buerkert.de')))

    def test_requires_maintainer_and_review_date(self):
        self.assertEqual('approval-not-from-maintainer',
                         validate_entry(approved(approved_by='someone-else')))
        self.assertEqual('invalid-review-date', validate_entry(approved(reviewed_on='yesterday')))

    def test_rejects_arbitrary_urls_and_traversal_as_paths(self):
        for path in ('https://www.buerkert.de/jobs', '//evil.example/jobs', '/a/../jobs',
                     '/jobs?x=1', '/legal#fragment', '/encoded%2fpath'):
            self.assertEqual('invalid-candidate-paths',
                             validate_entry(approved(candidate_paths=[path])))

    def test_legal_paths_must_be_explicit_and_document_like(self):
        self.assertEqual('invalid-legal-document-paths',
                         validate_entry(approved(legal_document_paths=['/jobs/123'])))
        self.assertEqual('candidate-path-also-declared-legal',
                         validate_entry(approved(candidate_paths=['/de/impressum'],
                                                 legal_document_paths=['/de/impressum'])))
        self.assertEqual('invalid-legal-document-paths',
                         validate_entry(approved(legal_document_paths=['/privacy/jobs'])))


class ReadBoundaryTests(unittest.TestCase):
    def test_fetches_only_robots_and_declared_legal_doc(self):
        client = NoNetwork()
        report = run({'hosts': [approved()]}, client)
        self.assertEqual(['/robots.txt', '/de/impressum'], [call[1] for call in client.calls])
        self.assertNotIn('/de/unternehmen-karriere/karriere/stellenangebote', [call[1] for call in client.calls])
        self.assertNotIn('https://www.buerkert.de/sitemap.xml', [call[1] for call in client.calls])
        host = report['hosts'][0]
        self.assertEqual('disallowed', host['candidate_paths'][0]['robots'])
        self.assertEqual(['https://www.buerkert.de/sitemap.xml'], host['sitemaps'])
        self.assertEqual('not-set', host['access_review'])
        self.assertNotIn('body', json.dumps(report))
        self.assertTrue(host['human_review_required'])
        self.assertIn('[email]', host['legal_documents'][0]['clauses'][0])

    def test_allowed_inventory_path_is_evaluated_but_never_requested(self):
        class AllowCandidate(NoNetwork):
            def get(self, host, path, **kwargs):
                if path == '/robots.txt':
                    self.calls.append((host, path, kwargs))
                    self.requests += 1
                    body = b'User-agent: *\nAllow: /\n'
                    return {'status': 200, 'body': body, 'bytes_read': len(body), 'truncated': False}
                return super().get(host, path, **kwargs)
        client = AllowCandidate()
        report = run({'hosts': [approved()]}, client)
        self.assertEqual('allowed', report['hosts'][0]['candidate_paths'][0]['robots'])
        self.assertEqual(['/robots.txt', '/de/impressum'], [call[1] for call in client.calls])

    def test_disallowed_legal_document_is_never_requested(self):
        entry = approved(legal_document_paths=['/de/terms'])
        class BlockLegal(NoNetwork):
            def get(self, host, path, **kwargs):
                self.calls.append((host, path, kwargs))
                self.requests += 1
                if path == '/robots.txt':
                    body = b'User-agent: *\nDisallow: /de/terms\n'
                    return {'status': 200, 'body': body, 'bytes_read': len(body), 'truncated': False}
                self.fail('disallowed document was requested')
        client = BlockLegal()
        report = run({'hosts': [entry]}, client)
        self.assertEqual(['/robots.txt'], [call[1] for call in client.calls])
        self.assertEqual('robots-disallowed', report['hosts'][0]['legal_documents'][0]['reason'])

    def test_unreadable_robots_stops_before_legal_documents(self):
        class BlockRobots(NoNetwork):
            def get(self, host, path, **kwargs):
                self.calls.append((host, path, kwargs))
                self.requests += 1
                return {'status': 403, 'body': b'', 'bytes_read': 0, 'truncated': False}
        client = BlockRobots()
        report = run({'hosts': [approved()]}, client)
        self.assertEqual(['/robots.txt'], [call[1] for call in client.calls])
        self.assertEqual('stop', report['hosts'][0]['robots']['decision'])
        self.assertEqual([], report['hosts'][0]['legal_documents'])

    def test_no_automatic_allowed_state_even_when_checks_pass(self):
        report = run({'hosts': [approved()]}, NoNetwork())
        self.assertEqual('not-set', report['access_review'])
        self.assertTrue(report['human_review_required'])
        self.assertTrue(all(h.get('access_review') != 'allowed' for h in report['hosts']))

    def test_manifest_over_six_hosts_is_rejected_without_requests(self):
        client = NoNetwork()
        report = run({'hosts': [approved()] * 7}, client)
        self.assertEqual('rejected-manifest', report['status'])
        self.assertEqual(0, client.requests)


class EvidenceTests(unittest.TestCase):
    def test_html_extracts_short_clauses_without_page_payload(self):
        text, error = text_from_document(
            b'<html><script>secret</script><p>Automated scraping prohibited. a@b.de</p></html>', 'text/html')
        self.assertIsNone(error)
        self.assertNotIn('secret', text)
        snippets = clause_evidence(text)
        self.assertEqual(1, len(snippets))
        self.assertIn('[email]', snippets[0])
        self.assertLessEqual(len(snippets[0]), 400)

    def test_binary_document_is_not_read_as_terms(self):
        text, error = text_from_document(b'%PDF-1.4', 'application/pdf')
        self.assertEqual('', text)
        self.assertEqual('unsupported-content-type', error)


class NetworkGuardTests(unittest.TestCase):
    def test_external_redirect_is_not_followed(self):
        seen = []
        class FakeOpener:
            def open(self, request, timeout=None):
                seen.append(request.full_url)
                headers = Message()
                headers['Location'] = 'https://other.example/privacy'
                raise HTTPError(request.full_url, 302, 'Found', headers, io.BytesIO())
        client = AccessReviewClient(opener_factory=lambda *a: FakeOpener(), sleeper=lambda _: None)
        result = client.get('www.buerkert.de', '/de/impressum',
                            allowed_paths={'/de/impressum'}, robots_rules=[])
        self.assertEqual(['https://www.buerkert.de/de/impressum'], seen)
        self.assertEqual('redirect-outside-reviewed-host', result['error'])

    def test_redirect_to_unlisted_same_host_path_is_not_followed(self):
        seen = []
        class FakeOpener:
            def open(self, request, timeout=None):
                seen.append(request.full_url)
                headers = Message()
                headers['Location'] = '/de/legal'
                raise HTTPError(request.full_url, 302, 'Found', headers, io.BytesIO())
        client = AccessReviewClient(opener_factory=lambda *a: FakeOpener(), sleeper=lambda _: None)
        result = client.get('www.buerkert.de', '/de/impressum',
                            allowed_paths={'/de/impressum'}, robots_rules=[])
        self.assertEqual(['https://www.buerkert.de/de/impressum'], seen)
        self.assertEqual('redirect-path-not-explicitly-listed', result['error'])

    def test_request_budget_is_checked_before_network(self):
        seen = []
        class FakeOpener:
            def open(self, request, timeout=None):
                seen.append(request.full_url)
                raise AssertionError('network should not start')
        client = AccessReviewClient(opener_factory=lambda *a: FakeOpener(), sleeper=lambda _: None)
        client.requests = 24
        with self.assertRaisesRegex(RuntimeError, 'global-request-budget-exhausted'):
            client.get('www.buerkert.de', '/robots.txt', allowed_paths=set(), robots_request=True)
        self.assertEqual([], seen)

    def test_oversize_content_length_is_not_read(self):
        class FakeResponse:
            headers = {'Content-Type': 'text/plain', 'Content-Length': '20'}
            def getcode(self): return 200
            def read(self, amount=-1): raise AssertionError('oversize body should not be read')
            def close(self): pass
        class FakeOpener:
            def open(self, request, timeout=None): return FakeResponse()
        client = AccessReviewClient(opener_factory=lambda *a: FakeOpener(), sleeper=lambda _: None)
        with patch('scripts.access_review.MAX_RESPONSE_BYTES', 10):
            result = client.get('www.buerkert.de', '/de/impressum',
                                allowed_paths={'/de/impressum'}, robots_rules=[])
        self.assertTrue(result['truncated'])
        self.assertEqual(0, result['bytes_read'])
        self.assertEqual(0, client.bytes_read)

    def test_workflow_has_no_dispatch_inputs_and_read_only_permissions(self):
        workflow = Path('.github/workflows/access-review.yml').read_text(encoding='utf-8')
        self.assertIn('workflow_dispatch:', workflow)
        self.assertNotIn('inputs:', workflow)
        self.assertIn('contents: read', workflow)
        self.assertNotIn('contents: write', workflow)


if __name__ == '__main__':
    unittest.main()
