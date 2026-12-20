import unittest
from scripts.ppi_intake import registry, drafts, route
from scripts.candidate_verification import admit


class IntakeTests(unittest.TestCase):
    host = 'example.recruitee.com'
    url = 'https://' + host + '/o/stage'
    row = dict(employer='Example', official_vacancy_signal=url, form_signal=url + '/c/new',
               inventory_signal='https://' + host + '/sitemap.xml', pilot_authorized=False,
               access_review='unreviewed', ats_signal='Recruitee')

    def test_disabled(self):
        entries = drafts([self.row, self.row], {})['candidates']
        self.assertEqual(len(entries), 1)
        self.assertFalse(entries[0]['source']['enabled'])
        self.assertEqual(admit(entries[0], {})[1], 'not-authorized')
        self.assertEqual(admit(dict(entries[0], pilot_authorized=True), {})[1], 'access-review-not-allowed')

    def test_registry(self):
        src = dict(id='s', enabled=True, allowed_hosts=[self.host])
        self.assertEqual(registry([src], [])[self.host], 'enabled')
        company = dict(id='c', collection_activation_hold=True, source_ids=['s'])
        hosts = registry([src], [company])
        self.assertEqual(hosts[self.host], 'held')
        self.assertFalse(drafts([self.row], hosts)['candidates'])

    def test_scope(self):
        for url in ['http://'+self.host+'/o/a','https://x@'+self.host+'/o/a',
                    'https://'+self.host+'.invalid/o/a', 'https://example.org/o/a']:
            self.assertNotEqual(route(url, {}), 'recruitee')
        with self.assertRaises(ValueError):
            drafts([dict(self.row, form_signal='https://elsewhere.invalid')], {})
