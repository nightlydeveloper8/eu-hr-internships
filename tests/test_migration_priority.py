import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

from collector.daily import collect_shard


class MigrationPriorityTests(unittest.TestCase):
    def test_priority_only_reorders_inventory_without_extra_requests(self):
        from collector.pipeline import process_source
        from collector.universal import Inventory
        url = 'https://careers.example.com/jobs/hr-28744'
        other = 'https://careers.example.com/jobs/hr-other'
        source = dict(id='new', employer='Example', adapter='sitemap-jobposting',
                      allowed_hosts=['careers.example.com'], known_job_urls=[url])
        records = Inventory([dict(url=other, title='HR internship', needs_page=True),
                             dict(url=url, title='HR internship', needs_page=True)],
                            dict(status='partial'))
        cache = Mock()
        cache.hits = 0
        cache.exists.return_value = False
        cache.timestamp.return_value = 0
        order = []
        def enrich(record, *_args, **_kwargs):
            order.append(record['url'])
            raise ValueError('detail unavailable')
        with patch('collector.pipeline.collect', return_value=records), \
             patch('collector.pipeline.enrich', side_effect=enrich):
            result = process_source(source, Mock(), '2026-12-14T00:00:00+00:00', cache=cache)
        self.assertEqual(order, [url, other])
        self.assertEqual(result['jobs'], [])
        self.assertNotEqual(result['report']['status'], 'ok')

    def test_replacement_receives_only_nonclosed_exact_host_urls(self):
        source = dict(id='new', employer='Example', adapter='sitemap-jobposting',
                      enabled=True, allowed_hosts=['careers.example.com'],
                      replaces_source_ids=['old'])
        jobs = [dict(source_id='old', url='https://careers.example.com/jobs/hr-28744',
                     title='HR Intern', status='unverified', last_verified_at='2026-01-01T00:00:00+00:00'),
                dict(source_id='old', url='https://other.example.com/jobs/hr', title='Other', status='open'),
                dict(source_id='old', url='https://careers.example.com/jobs/closed', title='Closed', status='closed'),
                dict(source_id='unrelated', url='https://careers.example.com/jobs/unrelated', title='Other', status='open')]
        company = dict(id='example', name='Example', source_ids=['new'])
        seen = []
        def read(path, default):
            return {'jobs': jobs} if path.name == 'catalog.json' else default
        def process(src, client, stamp, prev_count, cache):
            seen.append(src)
            return dict(report=dict(id=src['id'], status='partial', checked_at=stamp), jobs=[], closure_eligible=[])
        with tempfile.TemporaryDirectory() as d, \
             patch('collector.daily.provision_files', return_value=([company], [source])), \
             patch('collector.daily.read', side_effect=read), \
             patch('collector.daily.process_source', side_effect=process):
            collect_shard(shards=1, output=Path(d)/'shard.json')
        self.assertEqual(seen[0]['known_job_urls'], ['https://careers.example.com/jobs/hr-28744'])
        self.assertEqual(seen[0]['known_job_titles'], {})
        self.assertNotIn('listing_proofs', seen[0])
        self.assertNotIn('renewal_urls', seen[0])

    def test_real_danone_is_carried_without_changing_snapshot(self):
        import json
        from collector.pipeline import ROOT
        sources = json.loads((ROOT/'data/sources.json').read_text())
        jobs = json.loads((ROOT/'data/catalog.json').read_text())['jobs']
        source = next(s for s in sources if s['id'] == 'sitemap-careers-danone-com')
        old = next(j for j in jobs if j['id'] == 'fc0802251335577ff651')
        self.assertIn(old['source_id'], source['replaces_source_ids'])
        self.assertIn('careers.danone.com', source['allowed_hosts'])
        self.assertEqual(old['status'], 'unverified')

    def test_alias_aligns_only_after_a_new_observation(self):
        from collector.pipeline import align_observations
        old = dict(id='old-id', source_id='old', source_posting_id='28744',
                   url='https://careers.example.com/jobs/28744', status='unverified',
                   first_discovered_at='2026-11-01T00:00:00+00:00',
                   last_seen_at='2026-11-01T00:00:00+00:00')
        fresh = dict(old, id='new-id', source_id='new',
                     last_seen_at='2026-12-14T00:00:00+00:00',
                     identity_aliases=['posting:old:28744'])
        previous, current = align_observations([old], [fresh])
        self.assertEqual(previous[0]['id'], 'old-id')
        self.assertEqual(current[0]['id'], 'old-id')
        self.assertEqual(current[0]['last_seen_at'], '2026-12-14T00:00:00+00:00')
        self.assertEqual(current[0]['status'], 'unverified')
        self.assertNotIn('last_verified_at', current[0])
        previous, current = align_observations([old], [])
        self.assertEqual(previous[0]['last_seen_at'], old['last_seen_at'])
        self.assertEqual(current, [])


if __name__ == '__main__':
    unittest.main()
