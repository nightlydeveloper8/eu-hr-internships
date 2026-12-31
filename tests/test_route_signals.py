import unittest
from unittest.mock import patch
from collector.route_signals import RouteObserver, inspect
from collector.runtime import BudgetClient
from collector.adapters import Client


class Routes(unittest.TestCase):
    def test_passive(self):
        url = 'https://example.org/job/2'
        target = dict(id='a', url=url, status='open', source_id='s')
        client = BudgetClient()
        client.route_observer = RouteObserver('s', [target])
        body = b'<form><input type=email><input type=file><button>Apply</button></form>'
        response = (body, 200, url)
        with patch.object(Client, 'request', return_value=response) as request:
            self.assertEqual(client.request(url, robots=False), response)
            self.assertEqual(request.call_count, 1)
        self.assertEqual(client.route_observer.results, {'a': ['inline-review']})
        self.assertNotIn('application_verification', target)
        for method, result in [('POST', response), ('GET', (body,403,url)), ('GET',(body,200,url+'/'))]:
            obs = RouteObserver('s',[target])
            obs.observe(method,url,result)
            self.assertEqual(obs.results, {})

    def test_scope(self):
        for path, suffix, expected in [
            ('jobs.lever.co/acme/12345678-1234-1234-1234-123456789abc','/apply','lever'),
            ('acme.recruitee.com/o/hr','/c/new','recruitee'),
            ('acme.jobs.personio.de/job/12','/application','personio'),
            ('job-boards.greenhouse.io/acme/jobs/12','#app','greenhouse')]:
            url = 'https://' + path
            self.assertEqual(inspect(url, f'<a href="{url+suffix}">Apply</a>'), [expected])
            self.assertEqual(inspect(url, '<a href="https://other.org/job">Apply</a>'), ['external-review'])
            self.assertEqual(inspect(url, '<a href="/login">Apply</a>'), ['blocked'])
            self.assertEqual(inspect(url, '<form><input type=email><input type=file><button disabled>Apply</button></form>'), [])
