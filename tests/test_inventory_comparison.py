import unittest

from scripts.inventory_comparison import compare


class InventoryComparison(unittest.TestCase):
    def test_two_cycles_and_conservative_absence(self):
        first = [dict(id='a', digest='one', url='https://example.org/a'),
                 dict(id='b', digest='one', url='https://example.org/b')]
        baseline = compare(first, {}, [])
        self.assertEqual([x['change'] for x in baseline['rows']], ['new', 'new'])
        state = {x['id']: {'digest': x['digest']} for x in first}
        unchanged = compare(first, state, [])
        self.assertEqual([x['change'] for x in unchanged['rows']], ['unchanged', 'unchanged'])
        next_rows = [dict(first[0], digest='two'), dict(id='c', digest='one', url='https://example.org/c')]
        changed = compare(next_rows, state, [])
        self.assertEqual([x['change'] for x in changed['rows']], ['changed', 'new'])
        self.assertEqual(changed['missing_ids'], ['b'])  # Not evidence of closure.

    def test_url_and_semantic_match_are_separate(self):
        catalog = [dict(id='old', url='https://example.org/a', employer='Ministry',
                        title='HR intern', city='Paris')]
        rows = [dict(id='new', digest='x', url='https://other.org/b', employer='Ministry',
                     title='HR intern', city='Paris')]
        result = compare(rows, {}, catalog)['rows'][0]
        self.assertFalse(result['exact_url'])
        self.assertEqual(result['possible_duplicates'], ['old'])
        rows[0]['city'] = ''
        self.assertFalse(compare(rows, {}, catalog)['rows'][0]['possible_duplicates'])

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            compare([dict(id='a'), dict(id='a')], {}, [])
