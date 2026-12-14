from datetime import datetime, timedelta, timezone
import unittest

from collector.pipeline import agency_checkpoint, agency_sitemap_due


def at(hours):
    return (datetime(2026, 12, 11, 23, 27, tzinfo=timezone.utc) + timedelta(hours=hours)).isoformat()


class AgencyRenewals(unittest.TestCase):
    row = {'url': 'vacancy', 'sitemap_lastmod': 'same'}
    proofs = {'vacancy': at(0)}

    def due(self, hours, read=0, proofs=None, checkpoint=None):
        state = checkpoint or {'lastmod': 'same', 'checked_at': at(read)}
        return agency_sitemap_due([self.row], {'vacancy': state}, {'vacancy'}, at(hours),
                                  self.proofs if proofs is None else proofs)

    def test_real_run_spacing(self):
        self.assertFalse(self.due(19))
        self.assertTrue(self.due(20))
        self.assertTrue(self.due(20.9))
        self.assertFalse(self.due(20.9, proofs={}))
        self.assertTrue(self.due(24, proofs={}))

    def test_cache_read_is_not_a_published_renewal(self):
        self.assertFalse(self.due(35, 23))
        self.assertTrue(self.due(36, 23))
        self.assertFalse(self.due(46, 41))
        self.assertTrue(self.due(47, 41))
        self.assertTrue(self.due(51, 41))
        self.assertFalse(self.due(51, 41, {'vacancy': at(41)}))

    def test_checkpoint_and_backoff(self):
        state = agency_checkpoint(self.row, at(37), self.proofs, {'checked_at': at(28)})
        self.assertFalse(self.due(46, checkpoint=state))
        self.assertTrue(self.due(61, checkpoint=state))
        self.assertFalse(self.due(80, 70))
        self.assertFalse(self.due(42, 30, {'vacancy': 'bad'}))
        self.assertFalse(self.due(42, 30, {'vacancy': at(50)}))

    def test_urgent_before_discovery_no_invented_url(self):
        rows = [{'url': 'new'}, self.row, {'url': 'other'}]
        state = {'vacancy': {'lastmod': 'same', 'checked_at': at(28)},
                 'other': {'checked_at': at(0)}}
        result = agency_sitemap_due(rows, state, {'vacancy'}, at(40), dict(self.proofs, absent=at(0)))
        self.assertEqual(result, [self.row, rows[0]])
        self.assertEqual(agency_sitemap_due(rows, state, {'vacancy'}, at(40)), [rows[0]])

    def test_modified_remains_immediate(self):
        self.assertEqual(self.due(2, checkpoint={'lastmod': 'old', 'checked_at': at(1)}), [self.row])

    def test_failed_publish_replays_once_without_trusting_or_republishing_cache(self):
        state = agency_checkpoint(self.row, at(40), self.proofs, {'checked_at': at(0)})
        def due(hours, checkpoint, published):
            return agency_sitemap_due([self.row], {'vacancy': checkpoint}, {'vacancy'}, at(hours),
                                      self.proofs, at(published))
        self.assertFalse(due(40.5, state, 23))
        self.assertFalse(due(42, state, 40))
        self.assertEqual(due(42, state, 23), [self.row])
        retry = agency_checkpoint(self.row, at(42), self.proofs, state)
        self.assertFalse(due(49, retry, 23))
        self.assertTrue(due(63, retry, 42))
