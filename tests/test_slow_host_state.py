from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from collector.classify import stable_id
from collector.daily import (
    carry_eures_evidence, collect_shard, eures_recheck_metrics, eures_rechecks,
    eures_sources, fingerprint, merge, provision, split_collection_sources,
)
from collector.pipeline import ROOT, read, write


class SlowHostStateTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.stamp = '2026-11-25T06:30:00+00:00'
        self.snapshot_time = '2026-11-25T03:17:00+00:00'
        sources = read(ROOT/'data/sources.json', [])
        self.slow = next(s for s in sources if s.get('slow_collection_lane'))
        self.regular = next(s for s in sources if s['id'] == 'public-se-jobtech')
        self.eures = next(s for s in sources if s['id'] == 'public-eu-eures')
        self.sources = [self.slow, self.regular]
        url = 'https://www.gigroup.it/offerte-lavoro-dettaglio/milano-stage-risorse-umane/123'
        self.prior = dict(id=stable_id(self.slow['id'],url),external_id=url,
                          source_id=self.slow['id'],employer='Gi Group',title='Stage Risorse Umane',
                          country='IT',countries=['IT'],url=url,apply_url=url,
                          category='hr-generalist',categories=['hr-generalist'],
                          internship_type='internship',internship_confidence='confirmed',
                          workplace_languages=[],status='open',missing_count=2,
                          last_seen_at=self.stamp,last_verified_at=self.stamp,first_discovered_at=self.stamp,
                          verification=dict(state='verified',policy_version=2))
        write(self.root/'catalog.json', {'jobs': [self.prior]})
        self.inputs = self.root/'results'
        write(self.inputs/'shard-0.json', self.payload(self.regular, self.stamp))
        self.state = self.root/'slow.json'

    def payload(self, source, stamp, jobs=()):
        source_id = source['id']
        report = dict(id=source_id, status='ok', checked_at=stamp, records_inspected=len(jobs))
        return dict(schema_version=1, shard=0, shards=1, run_id='test',
                    registry_fingerprint=fingerprint([source]), started_at=stamp,
                    finished_at=stamp, complete=True,
                    parts=[dict(report=report,jobs=list(jobs),closure_eligible=[source_id])])

    def merge_state(self):
        with patch('collector.daily.now', return_value=self.stamp), patch(
                'collector.daily.provision_files', return_value=([],self.sources)):
            result,coverage,_ = merge(self.inputs,1,self.root,'test',slow_state=self.state)
        return result['jobs'],coverage

    def test_missing_snapshot_preserves_id_and_does_not_count_as_absence(self):
        jobs,_ = self.merge_state()
        self.assertEqual([(j['id'],j['status'],j['missing_count']) for j in jobs],
                         [(self.prior['id'],'open',2)])

    def test_old_snapshot_does_not_count_as_absence(self):
        write(self.state, self.payload(self.slow, '2026-11-23T03:17:00+00:00'))
        jobs,coverage = self.merge_state()
        self.assertEqual([(j['id'],j['status'],j['missing_count']) for j in jobs],
                         [(self.prior['id'],'open',2)])
        self.assertNotIn(self.slow['id'], {r['id'] for r in coverage['sources']})

    def test_fresh_snapshot_refreshes_same_id_once(self):
        sighting = dict(self.prior,last_seen_at=self.snapshot_time,last_verified_at=self.snapshot_time)
        write(self.state, self.payload(self.slow,self.snapshot_time,[sighting]))
        jobs,coverage = self.merge_state()
        self.assertEqual([(j['id'],j['status'],j['missing_count']) for j in jobs],
                         [(self.prior['id'],'open',0)])
        self.assertEqual(next(r for r in coverage['sources'] if r['id']==self.slow['id'])['checked_at'],
                         self.snapshot_time)
        write(self.root/'catalog.json', {'jobs': [dict(jobs[0],missing_count=1)]})
        jobs,_ = self.merge_state()
        self.assertEqual(jobs[0]['missing_count'],1)

    def test_eures_lane_merges_independently_and_keeps_prior_ids(self):
        self.sources.append(self.eures)
        regular, slow = split_collection_sources(self.sources)
        self.assertEqual(regular, [self.regular])
        self.assertEqual(slow, [self.slow])
        self.assertEqual(eures_sources(self.sources), [self.eures])
        url = 'https://europa.eu/eures/portal/jv-se/jv-details/ABC'
        prior = dict(self.prior, id=stable_id(self.eures['id'], 'ABC'), external_id='ABC',
                     source_id=self.eures['id'], source_type='eures-search', url=url, apply_url=url,
                     employer='Sample EURES Employer',
                     valid_through='2026-11-24')
        write(self.root/'catalog.json', {'jobs': [self.prior, prior]})
        state = self.root/'eures.json'
        boundary = self.stamp.replace('25T', '23T')
        write(state, self.payload(self.eures, boundary))
        with patch('collector.daily.now', return_value=self.stamp), patch(
                'collector.daily.provision_files', return_value=([],self.sources)):
            result, coverage, _ = merge(self.inputs,1,self.root,'test',eures_state=state)
            self.assertNotIn(self.eures['id'], {row['id'] for row in coverage['sources']})
            previous = next(job for job in result['jobs'] if job['id']==prior['id'])
            self.assertEqual((previous['status'], previous['missing_count']), ('unverified', 2))
            payload = self.payload(self.eures, self.snapshot_time)
            payload['parts'][0]['report']['verified_closed_urls'] = [url]
            write(state, payload)
            result, coverage, _ = merge(self.inputs,1,self.root,'test',eures_state=state)
        closed = next(job for job in result['jobs'] if job['id']==prior['id'])
        self.assertEqual(closed['status'], 'closed')
        self.assertIn('404', closed['closure_reason'])
        self.assertEqual({job['id'] for job in result['jobs']}, {self.prior['id'], prior['id']})

    def test_workday_snapshot_is_independent_and_positive_only(self):
        source = dict(id='workday-test', employer='Test', adapter='workday', enabled=True,
                      allowed_hosts=['test.wd3.myworkdayjobs.com'])
        self.sources.append(source)
        url = 'https://test.wd3.myworkdayjobs.com/Careers/job/Paris/Stage-HR_R-1'
        job = dict(self.prior, id=stable_id(source['id'], 'R-1'), source_id=source['id'],
                   source_type='workday', external_id='R-1', url=url, apply_url=url,
                   last_seen_at=self.snapshot_time, last_verified_at=self.snapshot_time)
        write(self.root/'catalog.json', {'jobs': [self.prior, dict(job,missing_count=2)]})
        workday_state = self.root/'workday.json'
        write(workday_state, self.payload(source,self.snapshot_time))
        with (patch('collector.daily.now', return_value=self.stamp),
              patch('collector.daily.provision_files', return_value=([],self.sources))):
            result, _, _ = merge(self.inputs,1,self.root,'test',workday_state=workday_state)
            jobs = {row['id']:row for row in result['jobs']}
            self.assertEqual(set(jobs), {self.prior['id'],job['id']})
            self.assertEqual(jobs[job['id']]['missing_count'],2)
            write(workday_state, self.payload(source,self.stamp,[job]))
            result, _, _ = merge(self.inputs,1,self.root,'test',workday_state=workday_state)
        self.assertEqual({row['id'] for row in result['jobs']}, {self.prior['id'],job['id']})
        self.assertEqual(next(row for row in result['jobs'] if row['id']==job['id'])['missing_count'],0)

    def test_eures_budget_can_cover_observed_queue_in_two_runs(self):
        from collector.daily import EURES_SEARCH_SECONDS, EURES_SEARCH_MAX_REQUESTS
        source = self.eures
        self.assertEqual((EURES_SEARCH_SECONDS, EURES_SEARCH_MAX_REQUESTS), (3120, 300))
        self.assertEqual((source['collection_seconds'], source['max_requests'], source['collection_delay']), (3120, 300, 10))
        # One robots request per run; 346 known at the observed 7 December run.
        self.assertGreaterEqual(2 * (source['max_requests'] - 1), 346)
        self.assertLessEqual((source['max_requests'] - 1) * source['collection_delay'], EURES_SEARCH_SECONDS)

    def test_rechecks_sort_oldest_first_and_omit_closed(self):
        def job(url, seen, status='open'):
            return dict(source_id=self.eures['id'], url=url, last_seen_at=seen, status=status)
        jobs = [job('open', self.stamp), job('unverified', self.snapshot_time, 'unverified'),
                job('checked', self.snapshot_time), job('closed', self.snapshot_time, 'closed')]
        self.assertEqual(eures_rechecks(jobs, self.eures['id'], {'checked': self.stamp}, self.stamp),
                         ['unverified', 'open', 'checked'])

    def test_search_rescue_only_overdue_open_oldest_first(self):
        jobs = [dict(url=url, source_id=self.eures['id'], status=status,
                     first_discovered_at=f'2026-11-23T{hour}:30:00Z')
                for url, hour, status in [('boundary', 18, 'open'), ('newer', 17, 'open'),
                                          ('checked', 12, 'open'), ('oldest', 13, 'open'),
                                          ('lead', 11, 'unverified'), ('gone', 10, 'closed')]]
        self.assertEqual(eures_rechecks(jobs, self.eures['id'], {'checked': self.snapshot_time},
                                        self.stamp, overdue_open_only=True), ['oldest', 'newer'])

    def test_consecutive_eures_runs_carry_unimported_observations(self):
        older = {
            'report': {'checked_at': self.snapshot_time, 'verified_closed_urls': ['404', 'reappeared']},
            'jobs': [
                {'url': 'first-run', 'last_seen_at': self.snapshot_time},
                {'url': 'closed-next', 'last_seen_at': self.snapshot_time},
                {'url': 'expired', 'last_seen_at': '2026-11-22T03:17:00+00:00'},
            ],
        }
        newer = {'report': {'verified_closed_urls': ['closed-next']},
                 'jobs': [{'url': 'reappeared', 'last_seen_at': self.stamp}]}
        carry_eures_evidence(newer, older, self.stamp)
        self.assertEqual({job['url'] for job in newer['jobs']}, {'first-run', 'reappeared'})
        self.assertEqual(newer['report']['verified_closed_urls'], ['404', 'closed-next'])

    def test_second_lane_run_uses_first_run_lookup_state_before_publish(self):
        jobs = [dict(self.prior, id=stable_id(self.eures['id'], url), url=url, source_id=self.eures['id'],
                     first_discovered_at='2026-11-24T03:17:00+00:00', last_seen_at='2026-11-24T03:17:00+00:00')
                for url in ('https://europa.eu/1', 'https://europa.eu/2')]
        first, second = jobs
        write(self.root/'data/catalog.json', {'jobs': jobs})
        payload = self.payload(self.eures, self.snapshot_time, [first])
        payload['parts'][0]['report']['lookup_checked_at'] = {first['url']: self.snapshot_time}
        payload['parts'][0]['report']['query_cursor'] = 'stage rh'
        write(self.state, payload)

        def process(source, client, stamp, count, cache):
            self.assertEqual(source['priority_recheck_urls'], [second['url'], first['url']])
            self.assertEqual(source['eures_mode'], 'recheck')
            self.assertEqual(source['query_cursor'], 'stage rh')
            report = dict(id=source['id'], status='ok', checked_at=stamp, successful_rechecks=1,
                          lookup_checked_at={**source['lookup_checked_at'], second['url']: stamp})
            return dict(report=report, jobs=[dict(second, last_seen_at=stamp)], closure_eligible=[])

        with (patch('collector.daily.ROOT', self.root),
              patch('collector.daily.now', return_value=self.stamp),
              patch('collector.daily.provision_files', return_value=([], [self.eures])),
              patch('collector.daily.process_source', side_effect=process)):
            latest = collect_shard(shards=1, workers=1, eures_lane=True, eures_mode='recheck', eures_state=self.state)
        part = latest['parts'][0]
        self.assertEqual({job['id'] for job in part['jobs']}, {first['id'], second['id']}, part['report'])
        self.assertEqual(part['report']['recheck_coverage']['rechecked_24h'], 2)

    def test_eures_queue_covers_all_known_ids_even_after_a_missed_recheck(self):
        from datetime import datetime, timedelta
        from collector.daily import EURES_MAX_DURATION

        clock = datetime.fromisoformat(self.stamp)
        start = (clock - timedelta(hours=12)).isoformat()
        jobs = [dict(source_id=self.eures['id'], status='open', url=f'https://europa.eu/{index}',
                     first_discovered_at=start, last_seen_at=start) for index in range(346)]
        lookups = {job['url']: (clock - timedelta(hours=age)).isoformat()
                   for age, job in enumerate(jobs[:48], start=1)}
        ordered = eures_rechecks(jobs, self.eures['id'], lookups, clock.isoformat())
        overdue = {url for url, checked in lookups.items()
                   if clock - datetime.fromisoformat(checked) > timedelta(hours=36)}
        self.assertEqual(set(ordered[:len(overdue)]), overdue)
        self.assertTrue(all(url not in lookups for url in ordered[len(overdue):len(overdue) + 10]))
        capacity = self.eures['max_requests'] - 1
        for gap in (0, 24):
            stamp = (clock + timedelta(hours=gap)).isoformat()
            due = eures_rechecks(jobs, self.eures['id'], lookups, stamp)[:capacity]
            lookups.update(dict.fromkeys(due, stamp))
        end = clock + timedelta(hours=24) + EURES_MAX_DURATION
        report = dict(id=self.eures['id'], lookup_checked_at=lookups, checked_at=end.isoformat(),
                      successful_rechecks=0, last_recheck_run=dict(checked_at=stamp, successful_rechecks=capacity))
        metrics = eures_recheck_metrics(jobs, report, end.isoformat())
        self.assertEqual(metrics['rechecked_48h'], metrics['known'])
        self.assertEqual(metrics['overdue_open'], 0)
        self.assertEqual(metrics['estimated_daily_capacity'], 2 * capacity)

    def test_eures_coverage_windows_and_alert_inputs(self):
        report = {'id': self.eures['id'], 'checked_at': self.stamp, 'successful_rechecks': 1,
                  'lookup_checked_at': {
                      '24h': '2026-11-24T06:30:00+00:00',
                      '37h': '2026-11-23T17:30:00+00:00',
                      '49h': '2026-11-23T05:30:00+00:00',
                  }}
        jobs = [dict(source_id=report['id'], url=url, status=status,
                     last_seen_at='2026-11-23T05:30:00+00:00')
                for url, status in [('24h', 'open'), ('37h', 'open'), ('49h', 'unverified'),
                                    ('never', 'open'), ('404', 'closed')]]
        metrics = eures_recheck_metrics(jobs, report, self.stamp)
        self.assertEqual(metrics, dict(known=4, rechecked_24h=1, rechecked_48h=2,
                                      never_rechecked=1, oldest_hours=49, overdue_open=2,
                                      estimated_daily_capacity=2, minimum_daily_capacity=2.4))

    def test_provisioning_does_not_create_a_duplicate_slow_host_crawler(self):
        companies = read(ROOT/'data/companies.json', [])
        sources = read(ROOT/'data/sources.json', [])
        self.assertEqual(provision(companies,sources), (companies,sources))
        regular,slow = split_collection_sources(sources)
        self.assertIn(self.slow, slow)
        self.assertFalse(any(set(s['allowed_hosts']) & set(self.slow['allowed_hosts']) for s in regular))
        peer = dict(self.slow,id='same-host',slow_collection_lane=False)
        self.assertIn(peer,split_collection_sources(sources+[peer])[1])
