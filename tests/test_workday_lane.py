from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, get_ident
from urllib.error import HTTPError, URLError
import unittest
from unittest.mock import MagicMock, patch

from collector.adapters import Client
from collector.daily import collect_shard, provision, split_collection_sources, workday_sources
from collector.pipeline import ROOT, process_source, read
from collector.runtime import BudgetClient, CollectionBudgetExceeded, WorkdayRequestQueue
from collector.weekly_discovery import inventory, probe
from collector.workday import excluded_hosts
from test_workday_adapter import APPLY, JOBS, ROBOTS, SITE_MAP, VACANCY, config, fixture


STAMP = '2026-12-02T03:00:00+00:00'


def source(tenant, enabled=True, cluster='wd3'):
    host = tenant + '.' + cluster + '.myworkdayjobs.com'
    return dict(id=tenant, employer=tenant, adapter='workday', enabled=enabled, allowed_hosts=[host],
                access_review='allowed', career_url=f'https://{host}/Careers', workday_site='Careers')


class WorkdayLaneTests(unittest.TestCase):
    def test_waiting_tenants_get_request_slots_in_arrival_order(self):
        queue = WorkdayRequestQueue()
        client = BudgetClient(seconds=5)
        first_wait, second_wait = Event(), Event()
        wait = queue.condition.wait
        entered = []

        def watch_wait(timeout):
            event = first_wait if not first_wait.is_set() else second_wait
            event.set()
            return wait(timeout)

        def enter(name):
            with queue.slot(client, name):
                entered.append(name)

        with (ThreadPoolExecutor(max_workers=2) as pool,
              patch.object(queue.condition,'wait',side_effect=watch_wait),
              patch.object(client,'pause')):
            with queue.slot(client, 'holder'):
                first = pool.submit(enter,'first')
                self.assertTrue(first_wait.wait(2))
                second = pool.submit(enter,'second')
                self.assertTrue(second_wait.wait(2))
            first.result(timeout=3)
            second.result(timeout=3)
        self.assertEqual(entered,['first','second'])

    def test_all_phases_and_reviewed_redirect_use_paced_http_slots(self):
        pages = fixture(f'<a href="{APPLY}">Postuler</a>').pages
        redirect = JOBS.replace('jobs-1.xml', 'jobs-2.xml')
        pages[redirect] = pages[JOBS]
        pages[ROBOTS] = pages[ROBOTS].replace(b'Crawl-delay: 4', b'Crawl-delay: 25')
        attempts = []
        clock = [1000.0]

        def opener(handler):
            def open_request(request, timeout):
                url = request.full_url
                attempts.append((url, clock[0], request.get_method()))
                clock[0] += 1
                if url == JOBS:
                    handler.redirect_request(request, None, 302, '', {}, redirect)
                response = MagicMock(url=url, status=200, headers={})
                response.__enter__.return_value = response
                response.read.return_value = pages[url]
                return response
            server = MagicMock()
            server.open.side_effect = open_request
            return server

        with (patch('collector.runtime.time.monotonic', side_effect=lambda: clock[0]),
              patch('collector.runtime.time.sleep', side_effect=lambda seconds: clock.__setitem__(0, clock[0] + seconds)),
              patch('collector.adapters.build_opener', side_effect=opener)):
            queue = WorkdayRequestQueue(delay=10)
            client = BudgetClient(seconds=180,max_requests=10,workday_queue=queue)
            part = process_source(config(),client,STAMP,staging=True)
            summary = queue.summary(config()['allowed_hosts'])

        self.assertEqual(part['jobs'][0]['application_verification']['url'], APPLY)
        self.assertEqual(attempts, [(url, 1000 + i * 26, 'GET')
                                    for i, url in enumerate([ROBOTS,SITE_MAP,JOBS,redirect,VACANCY,APPLY])])
        self.assertEqual(summary['requests'], 6)
        self.assertEqual(summary['bytes_read'], sum(len(pages[url]) for url in (ROBOTS,SITE_MAP,redirect,VACANCY,APPLY)))
        self.assertEqual(summary['duration_seconds'], 131)

    def test_retry_after_seconds_and_http_date_pause_lane_without_retrying_host(self):
        rejected = source('retry-after-a')['career_url'] + '?private=value'
        other = source('retry-after-b', cluster='wd5')['career_url']
        wall_time = datetime(2026, 12, 3, 5, tzinfo=timezone.utc)
        for header in ('75',format_datetime(wall_time + timedelta(seconds=75),usegmt=True)):
            with self.subTest(header=header):
                clock = [1000.0]
                attempts = []

                def response(client, url, **kwargs):
                    attempts.append((url, clock[0]))
                    if url == rejected:
                        raise HTTPError(url,429,'Rate limited',{'Retry-After':header},None)
                    return b'ok',200,url

                with (patch('collector.runtime.time.monotonic', side_effect=lambda: clock[0]),
                      patch('collector.runtime.time.sleep', side_effect=lambda seconds: clock.__setitem__(0, clock[0] + seconds)),
                      patch('collector.runtime.datetime', wraps=datetime) as wall_clock,
                      patch.object(Client,'request',response),
                      self.assertLogs('collector.runtime', level='INFO') as logs):
                    wall_clock.now.return_value = wall_time
                    queue = WorkdayRequestQueue(delay=10)
                    client = BudgetClient(seconds=180,workday_queue=queue)
                    client.preserve_request_url = True
                    with self.assertRaises(HTTPError):
                        client.request(rejected,robots=False)
                    with self.assertRaisesRegex(CollectionBudgetExceeded,'earlier in this run'):
                        client.request(rejected,robots=False)
                    client.request(other,robots=False)
                self.assertEqual(attempts, [(rejected,1000),(other,1075)])
                self.assertEqual(client.http_statuses[429],1)
                self.assertIn(f"retry-after-a.wd3.myworkdayjobs.com/Careers status=429 Retry-After={header!r}",logs.output[0])
                self.assertNotIn('private=value',' '.join(logs.output))

    def test_retry_after_beyond_run_budget_stops_wire_reads_until_next_run(self):
        rejected = source('budget-a')['career_url']
        other = source('budget-b', cluster='wd5')['career_url']
        with (patch.object(Client,'request') as transport,
              patch('collector.runtime.time.sleep') as sleep):
            transport.side_effect = HTTPError(rejected,429,'Rate limited',{'Retry-After':'600'},None)
            client = BudgetClient(workday_queue=WorkdayRequestQueue(seconds=120))
            with self.assertRaises(HTTPError):
                client.request(rejected,robots=False)
            with self.assertRaisesRegex(CollectionBudgetExceeded,'Required host delay'):
                client.request(other,robots=False)
            self.assertEqual(transport.call_count,1)
            sleep.assert_not_called()
            transport.side_effect = None
            transport.return_value = b'ok',200,rejected
            fresh = BudgetClient(workday_queue=WorkdayRequestQueue())
            self.assertEqual(fresh.request(rejected,robots=False), (b'ok',200,rejected))

    def test_circuit_breaker_stops_on_three_distinct_clusters(self):
        a = source('breaker-a')
        same = source('breaker-aa')
        b, c, d, e = (source('breaker-' + key, cluster=cluster) for key, cluster in zip('bcde', ('wd1','wd5','wd7','wd9')))
        registry = [a,same,b,c,d,e]
        attempts, started = [], []
        clock = [1000.0]

        def process(source, client, stamp, count, cache):
            started.append((source['id'],get_ident()))
            return process_source(source,client,stamp,count,cache=cache)

        def response(client, url, **kwargs):
            attempts.append((url, clock[0]))
            raise HTTPError(url,429,'Rate limited',{},None)

        with (TemporaryDirectory() as temp,
              patch.dict(os.environ, {'COLLECTOR_CACHE_DIR':str(Path(temp) / 'cache')}),
              patch('collector.daily.ROOT', Path(temp)),
              patch('collector.daily.provision_files', return_value=([],registry)),
              patch('collector.daily.process_source', side_effect=process),
              patch('collector.runtime.time.monotonic', side_effect=lambda: clock[0]),
              patch('collector.runtime.time.sleep', side_effect=lambda seconds: clock.__setitem__(0, clock[0] + seconds)),
              patch.object(Client,'request',response)):
            output = Path(temp) / 'state.json'
            state = collect_shard(shards=1,workers=12,workday_lane=True,workday_delay=20,output=output)
            self.assertEqual(read(output,{}), state)

        self.assertEqual(started, [(s['id'],get_ident()) for s in registry[:4]])
        self.assertEqual(attempts, [('https://' + s['allowed_hosts'][0] + '/robots.txt', 1000 + 20 * i)
                                    for i, s in enumerate((a,b,c))])
        self.assertTrue(state['complete'])
        self.assertTrue(state['workday_summary']['circuit_open'])
        self.assertEqual(state['workday_summary']['http_429'],3)
        self.assertEqual(state['workday_summary']['limited_clusters'],['wd1','wd3','wd5'])
        self.assertEqual(state['workday_summary']['requests'],3)
        self.assertEqual(state['workday_summary']['bytes_read'],0)
        self.assertEqual(state['workday_summary']['duration_seconds'],40)
        reports = {part['report']['id']:part['report'] for part in state['parts']}
        self.assertEqual(reports['breaker-aa']['http_429'],0)
        self.assertEqual(reports['breaker-aa']['rate_limited_skips'],1)
        for skipped in (d,e):
            self.assertEqual(reports[skipped['id']]['access_state'],'not-attempted')
            self.assertEqual(state['workday_summary']['hosts'][skipped['allowed_hosts'][0]]['requests'],0)

    def test_transport_failure_has_no_implicit_fallback(self):
        client = BudgetClient(workday_queue=WorkdayRequestQueue())
        url = source('lane-tls')['career_url']
        with (patch('collector.adapters.build_opener') as opener,
              patch('collector.tls_transport.request') as fallback):
            opener.return_value.open.side_effect = URLError('TLSV1_ALERT_INTERNAL_ERROR')
            with self.assertRaises(URLError):
                client.request(url,robots=False)
            self.assertEqual(opener.return_value.open.call_count,1)
            fallback.assert_not_called()

    def test_lane_routes_enabled_workday_to_one_shared_queue(self):
        first, second, hold = source('lane-a'), source('lane-b'), source('lane-held', False)
        registry = [dict(first,slow_collection_lane=True),second,hold]
        self.assertEqual(split_collection_sources(registry), ([],[]))
        self.assertEqual(workday_sources(registry), registry[:2])
        queues = []

        def process(source, client, stamp, count, cache):
            queues.append(client.workday_queue)
            return dict(report=dict(id=source['id'],status='ok',checked_at=stamp),jobs=[],closure_eligible=[])

        with (TemporaryDirectory() as temp,
                patch.dict(os.environ, {'COLLECTOR_CACHE_DIR':str(Path(temp) / 'cache')}),
                patch('collector.daily.ROOT', Path(temp)),
                patch('collector.daily.provision_files', return_value=([],registry)),
                patch('collector.daily.process_source', side_effect=process)):
            with self.assertRaisesRegex(ValueError,'single collection shard'):
                collect_shard(shards=2,run_id='test',workday_lane=True)
            state = collect_shard(shards=1,workers=2,workday_lane=True,workday_delay=13)
        self.assertTrue(state['complete'])
        self.assertEqual(state['expected_source_ids'],['lane-a','lane-b'])
        self.assertIs(queues[0],queues[1])
        self.assertEqual(queues[0].delay,13)

    def test_recorded_exclusions_are_not_probed_by_weekly_discovery(self):
        _, excluded = inventory([])
        self.assertEqual(len(excluded_hosts()),8)
        self.assertLessEqual(excluded_hosts(),excluded)
        for host in excluded_hosts():
            self.assertEqual(probe(host,{},excluded)['requests'],0)
            with self.assertRaisesRegex(ValueError,'excluded by recorded'):
                Client().request(f'https://{host}/robots.txt',robots=False)
        report = probe('tenant.wd3.myworkdayjobs.com',{},excluded)
        self.assertEqual((report['platform'],report['requests']),('workday',0))
        self.assertIn('429', report['reason'])

    def test_priority_and_wd3_hold(self):
        registry = read(ROOT/'data/sources.json',[])
        companies = {c['id']:c for c in read(ROOT/'data/companies.json',[])}
        held = [s for s in registry if s.get('hold_reason') == 'HTTP 429 sistematico su robots.txt del cluster wd3 dai runner GitHub, 3-4 dicembre 2026']
        self.assertEqual(len(held),11)
        for s in held:
            self.assertFalse(s['enabled'])
            self.assertTrue(s['collection_activation_hold'])
            self.assertTrue(companies[s['company_id']]['collection_activation_hold'])
        self.assertEqual(len([s for s in workday_sources(registry) if '.wd3.' in s['career_url']]),0)
        from scripts.ats_enterprise_discovery import identity
        self.assertIsNone(identity('workday','https://new.wd3.myworkdayjobs.com/Careers/job/example'))
        self.assertEqual(identity('workday','https://new.wd5.myworkdayjobs.com/Careers/job/example'), 'new.wd5.myworkdayjobs.com/careers')
        from scripts.ats_enterprise_yield import measure
        with patch('scripts.ats_enterprise_yield.PublicClient.read_robots') as robots:
            result = measure('workday','new.wd3.myworkdayjobs.com/careers','seed')
        self.assertEqual(result['get'],0)
        self.assertIn('429',result['stop'])
        robots.assert_not_called()

    def test_workday_rollout_order_and_disabled_sources(self):
        ids = ['held-workday-iqvia', 'held-workday-pfizer', 'held-ie-eli-lilly-workday',
               'held-workday-zebra', 'held-workday-hitachi', 'held-workday-stryker', 'held-workday-hp']
        def run(disabled):
            registry = [dict(source(str(index)), id=sid, enabled=sid not in disabled)
                        for index, sid in reversed(list(enumerate(ids)))]
            registry.append(dict(source('other'), id='other'))
            started = []
            def process(source, client, stamp, count, cache):
                started.append(source['id'])
                return dict(report=dict(id=source['id'],status='ok',checked_at=stamp),jobs=[],closure_eligible=[])
            with (TemporaryDirectory() as temp, patch.dict(os.environ, {'COLLECTOR_CACHE_DIR':str(Path(temp)/'cache')}),
                  patch('collector.daily.ROOT',Path(temp)), patch('collector.daily.provision_files',return_value=([],registry)),
                  patch('collector.daily.process_source',side_effect=process)):
                collect_shard(shards=1,workday_lane=True)
            return started
        self.assertEqual(run(set(ids[4:])), ids[:4] + ['other'])
        self.assertEqual(run(set()), ids + ['other'])

    def test_queue_rejects_unscoped_or_non_get_requests(self):
        client = BudgetClient(workday_queue=WorkdayRequestQueue())
        url = 'https://test.wd3.myworkdayjobs.com/Careers'
        with self.assertRaisesRegex(ValueError,'single scoped GET'):
            client.request(url)
        with self.assertRaisesRegex(ValueError,'single scoped GET'):
            client.request(url,method='POST',robots=False)
        with self.assertRaisesRegex(ValueError,'single scoped GET'):
            client.request('https://outside.test/robots.txt',robots=False)
        self.assertEqual(client.requests,0)

    def test_workday_lot_stays_held_under_provisioning(self):
        registry = read(ROOT/'data/sources.json',[])
        companies = read(ROOT/'data/companies.json',[])
        held = [s for s in registry if s.get('status')=='held-workday-monitoring']
        by_company = {c['id']:c for c in companies}
        active = {s['company_id'] for s in registry if s.get('enabled') and s.get('company_id')}
        self.assertTrue(held)
        for s in held:
            self.assertFalse(s['enabled'])
            self.assertTrue(s['collection_activation_hold'])
            self.assertTrue(excluded_hosts().isdisjoint(s['allowed_hosts']))
            company = by_company[s['company_id']]
            self.assertIn(s['id'],company['source_ids'])
            if company['id'] not in active:
                self.assertTrue(company['collection_activation_hold'])
        self.assertEqual(provision(companies,registry),(companies,registry))
