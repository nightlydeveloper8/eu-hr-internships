from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from urllib.error import HTTPError
import unittest
from unittest.mock import patch

from collector.adapters import Client
from collector.daily import collect_shard, provision, split_collection_sources, workday_sources
from collector.pipeline import ROOT, process_source, read
from collector.runtime import BudgetClient, WorkdayRequestQueue, _RATE_LIMITED_HOSTS
from collector.weekly_discovery import inventory, probe
from collector.workday import excluded_hosts


STAMP = '2026-12-02T03:00:00+00:00'


def source(tenant, enabled=True):
    host = tenant + '.wd3.myworkdayjobs.com'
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
            with queue.slot(client):
                entered.append(name)

        with (ThreadPoolExecutor(max_workers=2) as pool,
              patch.object(queue.condition,'wait',side_effect=watch_wait),
              patch.object(client,'pause')):
            with queue.slot(client):
                first = pool.submit(enter,'first')
                self.assertTrue(first_wait.wait(2))
                second = pool.submit(enter,'second')
                self.assertTrue(second_wait.wait(2))
            first.result(timeout=3)
            second.result(timeout=3)
        self.assertEqual(entered,['first','second'])

    def test_pacing_and_retry_do_not_block_other_tenants(self):
        failing, other = source('first-lane-tenant'), source('second-lane-tenant')
        failed_host = failing['allowed_hosts'][0]
        self.addCleanup(_RATE_LIMITED_HOSTS.discard, failed_host)
        attempts, other_reports = [], []
        clock = [1000.0]

        def fake_sleep(seconds):
            clock[0] += seconds

        def response(client, url, **kwargs):
            self.assertFalse(kwargs['robots'])
            self.assertEqual(kwargs['method'], 'GET')
            attempts.append((url, clock[0]))
            if failed_host in url:
                raise HTTPError(url,429,'Rate limited',{'Retry-After':'75'},None)
            if url.endswith('/robots.txt'):
                return f"Sitemap: {other['career_url']}/siteMap.xml".encode(),200,url
            return b'<urlset/>',200,url

        with (patch('collector.runtime.time.monotonic', side_effect=lambda: clock[0]),
              patch('collector.runtime.time.sleep', side_effect=fake_sleep),
              patch.object(Client,'request',response)):
            queue = WorkdayRequestQueue(delay=10)
            first = BudgetClient(seconds=180,max_requests=10,workday_queue=queue)
            second = BudgetClient(seconds=180,max_requests=10,workday_queue=queue)

            def allow_peer_during_retry(seconds):
                if seconds == 75:
                    retry_time = clock[0] + seconds
                    other_reports.append(process_source(other,second,STAMP)['report'])
                    clock[0] = max(retry_time,clock[0])
                else:
                    fake_sleep(seconds)

            with patch.object(first,'pause',side_effect=allow_peer_during_retry):
                failed = process_source(failing,first,STAMP)['report']

        self.assertEqual(failed['status'],'failed')
        self.assertEqual(other_reports[0]['status'],'ok')
        self.assertEqual(first.http_statuses[429],2)
        self.assertEqual(second.requests,2)
        self.assertEqual([offset for _,offset in attempts], [1000,1010,1020,1075])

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

    def test_queue_rejects_unscoped_or_non_get_requests(self):
        client = BudgetClient(workday_queue=WorkdayRequestQueue())
        url = 'https://test.wd3.myworkdayjobs.com/Careers'
        with self.assertRaisesRegex(ValueError,'single scoped GET'):
            client.request(url)
        with self.assertRaisesRegex(ValueError,'single scoped GET'):
            client.request(url,method='POST',robots=False)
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
