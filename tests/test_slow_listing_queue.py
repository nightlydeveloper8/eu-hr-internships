import unittest
from collector.pipeline import slow_listing_queue


class SlowListingQueueTests(unittest.TestCase):
    def test_full_batch_keeps_discovery_and_renews_oldest_first(self):
        rows = [dict(url=str(i), agency_sitemap_current=i!=8) for i in range(10)]
        state = {str(i):dict(checked_at=f'2026-12-11T0{i}:00:00Z') for i in range(10)}
        state['7']['checked_at']='2026-12-12T02:00:00Z'
        def queue(n):
            return slow_listing_queue(rows, rows[:n], state, {'4','6','7','8','9'},
                                      '2026-12-12T03:00:00Z', 6)
        self.assertEqual(queue(5),rows[:5])
        self.assertEqual(queue(6),[rows[4],rows[6],*rows[:4],rows[5]])
        self.assertEqual(len(queue(10)),10)
        self.assertEqual(queue(10)[:2],[rows[4],rows[6]])

    def test_expired_only_moves_one_due_indexed_row_after_renewals(self):
        rows = [dict(url=str(i), agency_sitemap_current=i != 2) for i in range(10)]
        def order(n):
            result = slow_listing_queue(rows, rows[:n], {}, {'1'}, '2026-12-13T03:00:00Z',
                                        6, ['2', '7', '8', '9'])
            return [r['url'] for r in result]
        self.assertEqual(order(7), list('1023456'))
        self.assertEqual(order(10), list('1702345689'))
        self.assertEqual(order(5), list('01234'))
