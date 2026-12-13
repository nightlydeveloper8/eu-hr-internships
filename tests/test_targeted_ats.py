import json
from pathlib import Path
import unittest

from collector.classify import (also_open_to_recent_graduates, classify_role,
                                explicitly_admits_enrolled_students)
from collector.daily import provision


class TargetedATS(unittest.TestCase):
    def test_scoped_talent_scout(self):
        title = 'Stage - Chasseur de talents (F/H)'
        text = 'Équipe RH, sourcing et recrutement.'
        self.assertEqual(classify_role(title, text)['category'], 'talent-acquisition')
        self.assertIsNone(classify_role(title + ' (Sales)', text))
        self.assertIsNone(classify_role(title, 'Sourcing de talents artistiques'))
        self.assertIsNone(classify_role('Chasseur de talents', text))

    def test_public_program_evaluation(self):
        title = 'Praktikant:in Organisationsentwicklung, Evaluation & Beteiligung'
        self.assertIsNone(classify_role(title, 'Evaluation von Förderprogrammen'))
        self.assertTrue(classify_role(title, 'Führungskräfteentwicklung'))

    def test_study_paths(self):
        for text in ['Laufendes oder abgeschlossenes Studium', 'Volg je een HBO- of WO-opleiding',
                     "stage de fin d’études dans le cadre d’un cursus en RH"]:
            self.assertTrue(explicitly_admits_enrolled_students(text))
        self.assertTrue(also_open_to_recent_graduates('laufendes oder abgeschlossenes Studium'))
        self.assertFalse(explicitly_admits_enrolled_students('abgeschlossenes Studium'))
        self.assertFalse(also_open_to_recent_graduates('laufendes Studium'))

    def test_no_fallback_for_held_boards(self):
        companies = json.loads(Path('data/companies.json').read_text())
        sources = json.loads(Path('data/sources.json').read_text())
        ids = {'kickmaker-fr', 'nunatak-de', 'imap-institut-de', 'omybag-nl'}
        selected = [c for c in companies if c['id'] in ids]
        boards = [s for s in sources if s.get('company_id') in ids]
        self.assertEqual(len(selected), 4)
        self.assertEqual(len(boards), 4)
        self.assertTrue(all(s['require_enrolled_students'] for s in boards))
        for c in selected:
            linked = [s for s in boards if s['company_id'] == c['id']]
            self.assertEqual([s['id'] for s in linked], c['source_ids'])
            if c.get('collection_activation_hold'):
                self.assertFalse(linked[0]['enabled'])
        self.assertEqual(provision(selected, boards), (selected, boards))
