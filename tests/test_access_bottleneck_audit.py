import unittest
from scripts.access_bottleneck_audit import classify, rows

class AccessAuditTest(unittest.TestCase):
    def test_distinguishes_robots_and_other_http(self):
        self.assertIn('robots-403', classify('robots.txt unavailable: 403'))
        self.assertNotIn('robots-403', classify('HTTP Error 403: Forbidden'))
        self.assertIn('robots-disallow', classify('robots.txt disallows https://example.test/jobs'))
    def test_no_inferred_host_and_no_url_secrets(self):
        reports = [{'id':'s','adapter':'a','checked_at':'2026-01-01', 'page_errors':[
            {'url':'https://first.test/jobs', 'error':'robots.txt unavailable: 403'},
            {'url':'https://first.test/jobs', 'error':'robots.txt disallows https://second.test/path?token=secret'}]}]
        result = rows(reports, [{'id':'s','target_countries':['NL']}], [{'id':'c','source_ids':['s']}], [{'id':'j','source_id':'s'}])
        by_category = {x['category']:x for x in result}
        self.assertEqual(by_category['robots-403']['host'], '')
        self.assertEqual(by_category['robots-disallow']['host'], 'second.test')
        self.assertNotIn('secret', str(result))
        self.assertEqual(by_category['robots-403']['historical_catalog_ids'], 1)
    def test_deduplicates_same_source_category_and_host(self):
        errors = [{'url':'https://a.test/x','error':'robots.txt unavailable: 429'}] * 2
        self.assertEqual(len(rows([{'id':'s','page_errors':errors}], [], [], [])), 1)

if __name__ == '__main__': unittest.main()
