import json
import unittest
from unittest.mock import patch
from collector.adapters import Client
from collector.route_signals import RouteObserver
from collector.runtime import BudgetClient
from collector.sitemap_forms import SitemapProofs, ADAPTERS

STAMP = '2026-12-31T08:00:00+00:00'
URL = 'https://example.org/job/12345'
CHILD = URL+'/apply'
SOURCE = dict(id='s',enabled=True,allowed_hosts=['example.org'],access_review='allowed')
FORM = ('<form action="/job/12345/apply" method="post"><input name="email" type="email">'
        '<input name="name"><input name="cv" type="file"><input type="hidden" name="job_id" '
        'value="12345"><button type="submit">Apply</button></form>')
HEADING = '<h1>HR Internship</h1>'
POST = dict(identifier={'value':'12345'},title='HR Internship',url=URL,**{'@type':'JobPosting'})
PAGE = HEADING+'<script type="application/ld+json">'+json.dumps(POST)+'</script>'
LINK = '<a href="/job/12345/apply">Apply</a>'


def job(adapter,**changes):
    row = dict(id='1',source_id='s',source_type=adapter,source_posting_id='12345',
               last_verified_at=STAMP,status='open',link_status='verified',url=URL,
               title='HR Internship',apply_url=URL,verification=dict(policy_version=2,
               reason='official-sitemap-live-jobposting',state='verified',checked_at=STAMP))
    return dict(row,**changes)


class Proofs(unittest.TestCase):
    def run_case(self,adapter,html,second=None,source=None,**changes):
        row=job(adapter,**changes)
        client=BudgetClient()
        observer=RouteObserver('s',[row])
        client.route_observer=observer
        proof=observer.sitemap_proofs=SitemapProofs(observer.targets,STAMP)
        responses=[(html.encode(),200,URL)]
        if second:
            responses.append((second.encode(),200,CHILD))
        with patch.object(Client,'request',side_effect=responses) as http:
            for _,_,url in responses:
                client.request(url,robots=False)
            result=proof.apply(dict(SOURCE,adapter=adapter,**(source or {})),[row])
            self.assertEqual(http.call_count,len(responses))
        self.assertNotIn('input',str(vars(proof)))
        return result,row

    def test_both_sitemaps(self):
        for adapter in ADAPTERS:
            count,row=self.run_case(adapter,PAGE+FORM)
            self.assertEqual(count,1)
            self.assertEqual(row['application_verification']['url'],URL)
            count,row=self.run_case(adapter,PAGE+LINK,HEADING+FORM)
            self.assertEqual(count,1)
            self.assertEqual(row['apply_url'],CHILD)
            self.assertEqual(row['application_verification']['checked_at'],STAMP)

    def test_never_turn_hints_into_evidence(self):
        for html in [PAGE+LINK, PAGE+FORM.replace('12345','12346'), PAGE+FORM.replace('<button','<button disabled'),
                     PAGE+FORM.replace('method="post"','method="get"'),PAGE+FORM+FORM,
                     PAGE+FORM+'Applications closed',PAGE+FORM+'captcha',PAGE+'<div hidden>'+FORM+'</div>',
                     PAGE.replace('12345','12346')+FORM, PAGE.replace('HR Internship','Office')+FORM]:
            self.assertEqual(self.run_case(ADAPTERS[0],html)[0],0)
        for link in [LINK.replace('/job/','https://other.example/job/'),LINK.replace('12345','12346'),'']:
            self.assertEqual(self.run_case(ADAPTERS[1],PAGE+link,HEADING+FORM)[0],0)

    def test_access_and_freshness(self):
        for src in [dict(access_review='unknown'),dict(slow_collection_lane=True),dict(collection_activation_hold=True)]:
            self.assertEqual(self.run_case(ADAPTERS[0],PAGE+FORM,source=src)[0],0)
        for change in [dict(status='closed'),dict(last_verified_at='2026-12-31T07:00:00+00:00'),
                       dict(valid_through='2026-12-29'),dict(source_posting_id='99999'),
                       dict(application_verification=dict(method='existing'))]:
            self.assertEqual(self.run_case(ADAPTERS[1],PAGE+FORM,**change)[0],0)
        self.assertEqual(self.run_case('watched-vacancy',PAGE+FORM)[0],0)

    def test_repeat_read_invalidates(self):
        proof=SitemapProofs({URL:'1'},STAMP)
        proof.observe(URL,((PAGE+FORM).encode(),200,URL))
        proof.observe(URL,(b'',403,URL))
        self.assertEqual(proof.apply(dict(SOURCE,adapter=ADAPTERS[0]),[job(ADAPTERS[0])]),0)

    def test_shard_uses_only_normal_responses(self):
        from collector.daily import collect_shard
        from pathlib import Path
        from tempfile import TemporaryDirectory

        def process(source,client,stamp,*args,**kwargs):
            client.request(URL,robots=False)
            return dict(jobs=[job(source['adapter'])], report=dict(id='s',status='ok'))

        for adapter in ADAPTERS:
            source=dict(SOURCE,adapter=adapter,employer='Example',career_url='https://example.org')
            def read(path,default):
                return {'jobs':[job(adapter)]} if path.name=='catalog.json' else default
            with TemporaryDirectory() as tmp, patch('collector.daily.provision_files',return_value=([],[source])), \
                    patch('collector.daily.read',side_effect=read), patch('collector.daily.now',return_value=STAMP), \
                    patch('collector.daily.process_source',side_effect=process), \
                    patch.object(Client,'request',return_value=((PAGE+FORM).encode(),200,URL)) as request:
                output=Path(tmp)/'shard.json'
                collect_shard(shards=1,source_ids=['s'],output=output,run_id='offline')
                part,=json.loads(output.read_text())['parts']
                self.assertEqual(request.call_count,1)
                self.assertEqual(part['report']['sitemap_forms_confirmed'],1,part['report'])
                self.assertEqual(part['jobs'][0]['application_verification']['checked_at'],STAMP)
                self.assertNotIn('<form',output.read_text())

    def test_explicit_conflicting_proof_is_not_overwritten(self):
        verification = dict(job(ADAPTERS[0])['verification'],
                            application_reason='Application page does not identify the same vacancy')
        self.assertEqual(self.run_case(ADAPTERS[0],PAGE+FORM,verification=verification)[0],0)

    def test_challenge_and_legacy_review(self):
        url=URL
        proof=SitemapProofs({url:'1'},STAMP)
        client=BudgetClient()
        client.route_observer=RouteObserver('s',[job(ADAPTERS[0])])
        client.route_observer.sitemap_proofs=proof
        src=dict(SOURCE,adapter='employer-sitemap',reviewed_on='2026-12-01',permission_basis='Reviewed public site')
        del src['access_review']
        with patch.object(Client,'request',return_value=((PAGE+FORM).encode(),200,url)):
            client.response_challenge=True
            client.request(url,robots=False)
            self.assertEqual(proof.apply(src,[job(ADAPTERS[0])]),0)
            client.response_challenge=False
            client.request(url,robots=False)
            self.assertEqual(proof.apply(src,[job(ADAPTERS[0])]),1)
