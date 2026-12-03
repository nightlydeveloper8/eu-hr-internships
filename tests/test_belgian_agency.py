"""Belgian agency triage and disabled provisioning."""
import json
import unittest
from pathlib import Path
from collector.employer_pages import belgian_agency_slug_candidate
from collector.daily import provision

ROOT = Path(__file__).resolve().parents[1]

class BelgianAgencyTests(unittest.TestCase):
    def test_triage_requires_stage_and_hr_in_vacancy_slug(self):
        self.assertTrue(belgian_agency_slug_candidate('https://www.randstad.be/werknemers/jobs/stage-hr-antwerpen_gent_123/'))
        self.assertTrue(belgian_agency_slug_candidate('https://www.randstad.be/fr/candidats/jobs/stagiaire-recrutement_bruxelles_123/'))
        self.assertFalse(belgian_agency_slug_candidate('https://www.randstad.be/werknemers/jobs/consultant-hr_gent_123/?stage=1'))
        self.assertFalse(belgian_agency_slug_candidate('https://www.randstad.be/werknemers/jobs/stage-marketing_gent_123/'))

    def test_source_and_employer_remain_held_after_provision(self):
        companies, sources = [json.loads((ROOT / 'data' / f).read_text()) for f in ('companies.json', 'sources.json')]
        company = next(x for x in companies if x['id'] == 'randstad-belgium-be')
        source = next(x for x in sources if x['id'] == 'held-randstad-be-jobposting')
        self.assertTrue(company['collection_activation_hold'])
        self.assertTrue(source['collection_activation_hold'])
        self.assertIs(source['enabled'], False)
        self.assertEqual(provision(companies, sources), (companies, sources))
