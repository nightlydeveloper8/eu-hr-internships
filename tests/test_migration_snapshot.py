import unittest
from collector.pipeline import migration_snapshot


class MigrationSnapshotTests(unittest.TestCase):
    def test_only_unpublished_polish_replacement_is_due(self):
        old = 'https://www.randstad.pl/old/praktykant-hr_city_12345'
        new = 'https://www.randstad.pl/new/praktykant-hr_city_ef1965f1-216c-49c2-8417-6bce0f301608'
        src = dict(id='held-randstad-pl-jobposting', known_job_urls=[old])
        other = new.replace('city', 'another')
        bad = new.replace('www.randstad.pl', 'other.invalid')
        state = {k:dict(checked_at='2026-12-13T15:00:00Z') for k in (new, other, bad)}
        rows = [dict(url=k, agency_sitemap_current=True) for k in state]
        self.assertEqual(set(migration_snapshot(src, rows, state)), {other,bad})
        self.assertIn(new, state)
        for source in (dict(src, id='other'), dict(src, known_job_urls=[old,new])):
            self.assertEqual(migration_snapshot(source, rows, state), state)
        self.assertEqual(migration_snapshot(src,[dict(url=new, agency_sitemap_current=False)],state),state)
