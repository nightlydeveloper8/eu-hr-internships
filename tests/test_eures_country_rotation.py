import json
import unittest
from pathlib import Path

from collector.public_sources import (
    EURES_LOCAL_TITLES, EURES_PAIR_QUERIES, country_rotation, eures_records,
)
from collector.runtime import CollectionBudgetExceeded

ITEM = json.loads((Path(__file__).parent / 'fixtures/eures/search-page.json').read_text())['jvs'][0]
QUERIES = ['internship hr', 'stage rh', 'praktikum hr', 'stage hrm']


class Search:
    def __init__(self, limit=20, full=True):
        self.calls = []
        self.limit = limit
        self.full = full

    def post_json(self, url, criteria):
        if len(self.calls) >= self.limit:
            raise CollectionBudgetExceeded('limit')
        self.calls.append(criteria)
        if criteria['locationCodes']:
            return {'jvs': [dict(ITEM, id='new', locationMap={'BE': []})]}
        if criteria['keywords'] and criteria['page'] == 1:
            return {'jvs': [ITEM] * (50 if self.full else 1)}
        return {'jvs': []}


def source():
    return dict(id='public-eu-eures', eures_mode='search', target_countries=['BE', 'NL'],
                collection_stamp='2026-12-05T09:00:00Z', queries=QUERIES,
                historical_job_urls=['https://europa.eu/eures/portal/jv-se/jv-details/QkUtSFItMQ?lang=en'],
                query_yield_history=[dict(checked_at=f'2026-12-0{day}T09:00:00Z',
                                          queries={q: [2, 0] for q in QUERIES})
                                     for day in range(1, 5)])


class CountryRotationTests(unittest.TestCase):
    def test_only_configured_titles_and_targets(self):
        self.assertTrue(set(EURES_LOCAL_TITLES.values()) <= set(EURES_PAIR_QUERIES))
        self.assertEqual(list(country_rotation(['GB', 'BE'], QUERIES, [])), [('BE', 'stage rh')])
        self.assertFalse(list(country_rotation(['BE'], ['other'], [])))

    def test_same_budget_unique_candidate_and_rotation(self):
        original, changed = Search(), Search()
        eures_records(dict(source(), target_countries=[]), original)
        result = eures_records(source(), changed)
        self.assertEqual(len(original.calls), len(changed.calls))
        self.assertEqual(original.calls[:5], changed.calls[:5])
        self.assertEqual([c['locationCodes'] for c in changed.calls[5:]], [[], ['BE'], [], ['NL']])
        self.assertEqual(result.stats['country_searches']['BE']['new_candidates'], 1)
        self.assertEqual(result.stats['country_searches']['NL']['new_candidates'], 0)
        self.assertEqual(result.stats['query_coverage']['reached_7d'], 4)
        self.assertEqual(list(country_rotation(['BE'], QUERIES, result.stats['query_yield_history'])),
                         [('BE', 'internship hr')])

    def test_budget_stop_resumes_with_unserved_country(self):
        stats = eures_records(source(), Search(limit=7)).stats
        self.assertEqual(list(stats['country_searches']), ['BE'])
        self.assertEqual(stats['status'], 'partial')
        self.assertEqual(next(country_rotation(['BE', 'NL'], QUERIES, stats['query_yield_history']))[0], 'NL')

    def test_no_short_page_or_productive_displacement(self):
        self.assertFalse(eures_records(source(), Search(full=False)).stats['country_searches'])
        config = source()
        for q in QUERIES:
            config['query_yield_history'][0]['queries'][q] = [2, 1]
        self.assertFalse(eures_records(config, Search()).stats['country_searches'])
