"""Deadline telemetry is diagnostic only; replay ordinary agency reads."""
import json
import unittest
from unittest.mock import Mock, patch

from collector import agency_deadlines
from collector.pipeline import process_source


class AgencyDeadlineDiagnosticsTests(unittest.TestCase):
    url = 'https://agency.example/jobs/123'
    stamp = '2026-11-23T18:00:00Z'
    source = dict(id='agency', employer='Agency', adapter='employer-sitemap',
                  allowed_hosts=['agency.example'], italian_agency_slug_triage=True,
                  staffing_agency=True, slow_collection_lane=True,
                  jobposting_date_format='%d/%m/%Y')

    def replay(self, deadline, *, present=True, posted='12/11/2026',
               listed=True, visible='', meta='', telemetry=True):
        post = {'@type': 'JobPosting', 'title': 'Stage HR',
                'description': 'Tirocinio curriculare.',
                'hiringOrganization': {'name': 'Agency'},
                'jobLocation': {'address': {'addressCountry': 'IT'}},
                'identifier': {'value': '123'}, 'datePosted': posted}
        if present:
            post['validThrough'] = deadline
        body = (f'<h1>Stage HR</h1><p>{visible}</p>{meta}'
                '<script type="application/ld+json">' + json.dumps(post)
                + '</script>').encode()
        record = dict(source_id='agency', external_id=self.url, employer='Agency',
                      url=self.url, apply_url=self.url, needs_page=True,
                      agency_sitemap_current=listed)
        client = Mock()
        client.request.return_value = (body, 200, self.url)
        with patch('collector.pipeline.collect', return_value=[record]):
            with patch('collector.agency_deadlines.enabled', return_value=telemetry):
                result = process_source(self.source, client, self.stamp)
        return result, client.request.call_count

    def test_existing_listing_proof_and_requests_unchanged(self):
        for deadline, expected in [('2026-12-01', 'open'),
                                   ('1970-04-01', 'unverified'),
                                   ('2026-11-22', 'closed'),
                                   ('31/12/2026', 'unverified')]:
            with self.subTest(deadline=deadline):
                before, requests_before = self.replay(deadline, telemetry=False)
                after, requests_after = self.replay(deadline)
                observations = after.pop('internal_agency_deadlines')
                self.assertEqual(after, before)
                self.assertEqual(requests_before, requests_after)
                self.assertEqual(after['jobs'][0]['status'], expected)
                self.assertFalse(observations['rows'][0]['direct_application'])
                self.assertNotIn('internal_agency_deadlines', after['report'])
                self.assertNotIn('agency_deadline_diagnostics', after['jobs'][0])

    def test_absence_null_and_discarded_deadline_differ(self):
        for raw, present, expected_raw, expected_normalized in (
                (None, False, 'absent', 'missing'),
                (None, True, 'null', 'missing'),
                ('', True, 'empty', 'missing'),
                ('1970-04-01', True, 'present', 'discarded'),
                ('31/12/2026', True, 'present', 'unparseable')):
            with self.subTest(raw=raw, present=present):
                part, _ = self.replay(raw, present=present)
                row = part['internal_agency_deadlines']['rows'][0]
                self.assertEqual(row['deadline']['raw'], expected_raw)
                self.assertEqual(row['deadline']['normalized'], expected_normalized)
                if raw == '31/12/2026':
                    self.assertEqual(row['deadline']['shape'], 'day-first-slash')

    def test_other_metadata_is_not_opening_proof(self):
        part, _ = self.replay(None, present=False, posted=None, listed=False,
                              meta='<meta name="applicationDeadline" content="2026-12-31">')
        row = part['internal_agency_deadlines']['rows'][0]
        self.assertTrue(row['meta_deadline_hint'])
        self.assertEqual(row['deadline']['raw'], 'absent')
        self.assertFalse(row['current_listing'])
        self.assertEqual(part['jobs'][0]['status'], 'unverified')

    def test_existing_recent_publication_fallback_is_observed_not_added(self):
        before, n_before = self.replay(None, telemetry=False)
        after, n_after = self.replay(None)
        row = after.pop('internal_agency_deadlines')['rows'][0]
        self.assertEqual(before, after)
        self.assertEqual(n_before, n_after)
        self.assertEqual(row['deadline']['raw'], 'null')
        self.assertEqual(row['publication']['normalized'], 'parsed')
        self.assertTrue(row['current_listing'])
        self.assertEqual(after['jobs'][0]['status'], 'open')

    def test_offset_and_expiry_are_distinct(self):
        part, _ = self.replay('2026-11-23T18:30:00+0100')
        row = part['internal_agency_deadlines']['rows'][0]
        self.assertEqual(row['deadline']['timezone'], 'explicit-offset')
        self.assertEqual(row['deadline']['normalized'], 'expired')
        self.assertEqual(part['jobs'][0]['status'], 'closed')

    def test_visible_closure_wins(self):
        part, _ = self.replay('2026-12-01', visible="L'annuncio non è più disponibile.")
        self.assertEqual(part['jobs'][0]['status'], 'closed')
        self.assertFalse(part['internal_agency_deadlines']['rows'][0]['current_listing'])

    def test_diagnostic_failure_cannot_change_proof(self):
        before, n_before = self.replay('2026-12-01', telemetry=False)
        with patch('collector.agency_deadlines.observe', side_effect=ValueError('bad diagnostic')):
            after, n_after = self.replay('2026-12-01')
        row = after.pop('internal_agency_deadlines')['rows'][0]
        self.assertEqual(row['observation'], 'diagnostic-error')
        self.assertEqual(before, after)
        self.assertEqual(n_before, n_after)

    def test_scope_and_bound(self):
        self.assertTrue(agency_deadlines.enabled(self.source))
        self.assertFalse(agency_deadlines.enabled(dict(self.source, staffing_agency=False)))
        self.assertFalse(agency_deadlines.enabled(dict(self.source, adapter='lever')))
        telemetry = dict(rows=[], omitted=0)
        for i in range(agency_deadlines.MAX_ROWS + 1):
            agency_deadlines.append_event(telemetry, str(i), {}, {'state': 'incomplete'}, None)
        self.assertEqual(len(telemetry['rows']), agency_deadlines.MAX_ROWS)
        self.assertEqual(telemetry['omitted'], 1)
