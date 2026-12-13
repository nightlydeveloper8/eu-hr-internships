import sqlite3
import unittest
from scripts.vacancy_index import benchmark, initialize, ingest, queue, restore


class ArchiveTests(unittest.TestCase):
    def test_scoped_urls_and_idempotence(self):
        db = sqlite3.connect(':memory:')
        initialize(db)
        url = 'https://acmehr.recruitee.com/o/hr-internship'
        for _ in range(2):
            ingest(db, '2026-12-13', [url+'?token=secret', url+'#form', url.replace('com','com.invalid'),
                                      'https://jobs.ashbyhq.com/foo/hr-internship',
                                      'https://acmehr.recruitee.com/o/software-internship'], set())
        restore(db, [dict(ats='recruitee', tenant='acmehr.recruitee.com', crawls=['CC-MAIN-2026-43'])])
        row, = queue(db, set(), set())
        self.assertEqual(row['unmatched'], [url])
        self.assertFalse(row['enabled'])
        self.assertEqual(row['snapshots'], 2)
        self.assertEqual(queue(db, set(), {url})[0]['matches'], 1)

    def test_no_future_information(self):
        sources = [dict(id=k, adapter='sf-rmk', enabled=True) for k in ('a','b')]
        old = dict(id='1', source_id='b', status='open')
        result = benchmark(sources,[old],[old,dict(old,id='2',source_id='a')],1)
        self.assertEqual((result['sources'],result['captured'],result['possible']),(['b'],0,1))

    def test_portable_keys_do_not_claim_local_observations_as_crawls(self):
        from scripts.vacancy_index import export_keys
        db = sqlite3.connect(':memory:')
        initialize(db)
        ingest(db, '2026-12-13', ['https://acmehr.recruitee.com/o/hr-internship'], set())
        item = dict(ats='recruitee', tenant='acmehr.recruitee.com', crawls=['CC-MAIN-2026-43'])
        restore(db, [item, item])
        self.assertEqual(export_keys(db), dict(tenants=[item]))
