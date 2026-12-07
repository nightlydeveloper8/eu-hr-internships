import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('ats_census', Path(__file__).resolve().parents[1] / 'scripts' / 'ats_census.py')
census = importlib.util.module_from_spec(spec)
spec.loader.exec_module(census)


class AtsCensusTests(unittest.TestCase):
    def test_final_url_platform_wins(self):
        body = '<a href="https://boards.greenhouse.io/x">old</a>'
        self.assertEqual(census.classify('https://acme.teamtailor.com/jobs', body)[0], 'teamtailor')

    def test_linked_platform_and_fallbacks(self):
        self.assertEqual(census.classify('https://acme.example/careers', '<iframe src="https://acme.softgarden.io/de/vacancies"></iframe>')[0], 'softgarden')
        self.assertEqual(census.classify('https://acme.example/careers', '<script>{"@type": "JobPosting"}</script>')[0], 'own-jsonld')
        self.assertEqual(census.classify('https://acme.example/careers', '<p>Jobs</p>')[0], 'own-or-unknown')

    def test_summary_counts_hr_evidence(self):
        rows = [dict(ats='rexx', hr_evidence=True, countries=['DE']), dict(ats='rexx', hr_evidence=False, countries=['AT'])]
        table = census.summary(rows)
        self.assertEqual((table[0]['employers'], table[0]['hr_evidence'], table[0]['supported']), (2, 1, False))


if __name__ == '__main__':
    unittest.main()
