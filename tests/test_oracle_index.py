import unittest

from scripts.oracle_index import group, posting


class OracleIndexTests(unittest.TestCase):
    def test_aliases_and_existing_application(self):
        base = "https://a.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/"
        first = base + "en/sites/CX_1/job/123"
        alias = base + "ro-RO/sites/Brand/job/123/?source=test"
        rows = group([first, alias, first.replace("a.fa.", "b.fa.")], [{"apply_url": alias}])
        self.assertEqual([(2, True), (1, False)], [(r["hits"], r["catalog_match"]) for r in rows])

    def test_reject_non_postings(self):
        url = "https://a.oraclecloud.com/hcmUI/CandidateExperience/sites/CX/job/4"
        for raw in (None, url + "/apply", url.replace(".com", ".com.example.org"),
                    url.replace("https", "http"), url.replace("job/4", "jobs"), url + "x"):
            self.assertIsNone(posting(raw))
