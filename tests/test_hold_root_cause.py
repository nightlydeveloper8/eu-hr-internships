import unittest
from unittest.mock import patch
from scripts import hold_root_cause as audit


class HoldRootCauseTests(unittest.TestCase):
    def test_hold_reintroduction_preserves_history_and_creation_disabled(self):
        rows = {
            'a:data/companies.json': [{'id': 'x', 'collection_activation_hold': True}],
            'b:data/companies.json': [{'id': 'x', 'collection_activation_hold': False}],
            'c:data/companies.json': [{'id': 'x', 'collection_activation_hold': True}],
        }
        def fake_git(*args):
            if args[0] == 'log':
                return 'a\t2026-01-01\tfirst\nb\t2026-01-02\treleased\nc\t2026-01-03\treheld\n'
            import json
            return json.dumps(rows[args[1]])
        with patch.object(audit, 'git', side_effect=fake_git):
            events = audit.transitions('data/companies.json', 'collection_activation_hold')['x']
        self.assertEqual([x['value'] for x in events], [True, False, True])
        self.assertEqual(events[-1]['sha'], 'c')

    def test_mass_origin_does_not_assert_legal_permission(self):
        code, reason = audit.category({'sha': audit.PR146, 'message': ''})
        self.assertEqual(code, 'G')
        self.assertIn('cataloghi', reason)
        self.assertNotIn('consentito', reason)
        self.assertEqual(audit.category(None)[0], 'H')

    def test_source_and_company_holds_never_imply_authorization(self):
        companies = [{'id':'c', 'collection_activation_hold':True}]
        sources = [{'id':'s', 'company_id':'c', 'enabled':False}]
        event = {'sha':audit.PR146, 'date':'2026-11-25', 'message':'mass', 'value':True}
        rows = audit.make_rows(companies,sources,{'c':[event]}, {}, {}, {})
        self.assertEqual(rows[0]['category'], 'G')
        self.assertIn('nessuna autorizzazione implicita', rows[0]['future_review'])
        self.assertEqual(rows[0]['historical_catalog_ids'], 0)

    def test_disabled_creation_is_distinguished_from_unobserved(self):
        def fake_git(*args):
            if args[0] == 'log': return 'a\t2026-01-01\tcreated\n'
            return '[{"id":"s", "enabled": false}]'
        with patch.object(audit,'git',side_effect=fake_git):
            events = audit.transitions('data/sources.json','enabled',include_initial_false=True)
        self.assertEqual(events['s'][0]['value'], False)
        self.assertEqual(events['s'][0]['date'], '2026-01-01')

if __name__ == '__main__': unittest.main()
