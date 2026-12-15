import contextlib
import copy
import fnmatch
import hashlib
import io
import json
import random
import re
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from collector import public_sources
from collector.pipeline import process_source
from collector.public_sources import collect_public, jobtech_records
from scripts import discovery_registry as dr
from scripts.source_discovery import handoff, observe, report, vault
from scripts.source_discovery.__main__ import main
from scripts.source_discovery.backtest import History, rankings
from scripts.source_discovery.identity import Registry, Rules, alias_review, loose_name, strict_name
from scripts.source_discovery.queue import build, evidence_snapshot, load_config
from scripts.source_discovery.store import Store, private_path
from scripts.source_discovery.stress import corrupt, rows
from scripts.source_discovery.tap import Sink, TapClient, installed
from test_public_sources import EURES_PAGE, PAGE, FakeEuresClient, eures_source, source as jobtech_source

ROOT = Path(__file__).resolve().parents[1]
DAY = '2026-12-15'


def obs(vid='v1', employer='Alpha Works GmbH', site='https://www.alpha-works.example/karriere', **extra):
    base = dict(ns='eures', vid=vid, cycle='c1', observed_on='2026-12-14', countries=['DE'], place='Berlin', employer=employer, site=site, channels=[],
                title='Praktikum HR ' + vid, hr=True, internship=True, joint=True, eligibility='confirmed', language='de', published_on='2026-12-10')
    base.update(extra)
    return base


def src(sid, employer, url, enabled=True, **extra):
    from urllib.parse import urlsplit
    return dict(dict(id=sid, employer=employer, career_url=url, enabled=enabled, adapter='recruitee', allowed_hosts=[urlsplit(url).hostname], status='active'), **extra)


def registry(sources=(), companies=(), jobs=(), excluded=()):
    return Registry(sources, companies, jobs, excluded)


def queue_of(observations, reg=None, **kw):
    store = Store(':memory:')
    store.add(observations)
    return build(store.vacancies(), reg or registry(), as_of=kw.pop('as_of', DAY), **kw)


def only(queue):
    assert len(queue['entities']) == 1, [e['key'] for e in queue['entities']]
    return queue['entities'][0]


def data_hashes():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT / 'data').glob('*.json'))}


def no_network():
    return patch('socket.socket', side_effect=AssertionError('network access'))


class Observation(unittest.TestCase):
    RAW = {'id': 'RAW-1', 'title': 'Praktikum Human Resources', 'locationMap': {'DE': []}, 'positionOfferingCode': 'internship', 'creationDate': 1765000000000,
           'employer': {'name': 'Beta Software GmbH, Inhaberin Erika Mustermann', 'website': 'http://www.beta-software.example/jobs?token=s3cret#x', 'legalID': 'DE123456789'},
           'description': 'Pflichtpraktikum. Kontakt: erika@beta-software.example, +49 170 1234567. Bewerbung: https://beta.recruitee.com/o/hr?candidate=77 oder https://bewerbung.other.example/x'}

    def test_minimal_fields_and_no_sensitive_values(self):
        o = observe.eures(self.RAW, stage='search', cycle='c', observed_on=DAY)
        self.assertEqual(set(o), set(observe.FIELDS))
        self.assertEqual((o['site'], o['employer'], o['channels']), ('http://www.beta-software.example/jobs', 'Beta Software GmbH', ['recruitee:beta.recruitee.com']))
        self.assertEqual(observe.level(o), 4)
        text = json.dumps(o)
        for secret in ('s3cret', 'DE123456789', 'erika', 'Erika', '1234567', 'Pflichtpraktikum. Kontakt', 'other.example', 'candidate'):
            self.assertNotIn(secret, text)

    def test_detail_keeps_the_website_the_collector_drops(self):
        detail = {'id': 'RAW-1', 'preferredLanguage': 'de', 'creationDate': 1765000000000, 'jvProfiles': {'de': {
            'title': self.RAW['title'], 'description': self.RAW['description'], 'locations': [{'countryCode': 'DE'}], 'employer': self.RAW['employer'], 'positionOfferingCode': 'internship'}}}
        self.assertEqual(observe.eures(detail, stage='detail', cycle='c', observed_on=DAY)['site'], 'http://www.beta-software.example/jobs')

    def test_jobtech_uses_the_same_interface(self):
        found = [observe.jobtech(h, cycle='c', observed_on=DAY, source=jobtech_source()) for h in PAGE['hits']]
        self.assertTrue(any(found))
        self.assertTrue(all(o is None or (o['ns'] == 'jobtech' and set(o) == set(observe.FIELDS)) for o in found))

    def test_hosts_and_channels(self):
        for bad in ('https://user:pw@a.example/', 'ftp://a.example', 'https://10.0.0.1/', 'javascript:alert(1)', 'not a url', None, 5, 'https://a.example:8443/'):
            self.assertIsNone(observe.clean_site(bad), bad)
        self.assertEqual(observe.clean_site('www.a.example'), 'http://www.a.example/')
        self.assertEqual(observe.channel_of('https://acme.wd3.myworkdayjobs.com/en-US/Ext/job/x_JR1'), 'workday:acme.wd3.myworkdayjobs.com')
        self.assertNotEqual(observe.channel_of('https://a.recruitee.com/'), observe.channel_of('https://b.recruitee.com/'))
        self.assertIsNone(observe.channel_of('https://www.alpha.example/jobs'))


class Tap(unittest.TestCase):
    def test_records_requests_and_classification_are_unchanged(self):
        plain, tapped, sink = FakeEuresClient(), FakeEuresClient(), Sink('c', DAY, 0)
        stamp = '2026-11-17T08:00:00+00:00'
        expected = process_source(eures_source(), plain, stamp)
        with installed(sink):
            actual = process_source(eures_source(), tapped, stamp)
        self.assertEqual(expected['jobs'], actual['jobs'])
        self.assertEqual(expected['report'], actual['report'])
        self.assertEqual((plain.posts, plain.gets), (tapped.posts, tapped.gets))
        self.assertTrue(sink.observations())
        self.assertIs(public_sources.collect_public, collect_public)

    def test_repeated_rows_are_classified_once_per_cycle(self):
        sink = Sink('c', DAY, 0)
        for _ in range(3):
            sink.see(observe.eures, Observation.RAW, 'search', None)
        self.assertEqual((len(sink.rows), sink.stats['repeated_rows']), (1, 2))

    def test_jobtech_unchanged(self):
        class Client:
            def __init__(self):
                self.calls = []

            def json(self, url):
                self.calls.append(url)
                return copy.deepcopy(PAGE)
        a, b, sink = Client(), Client(), Sink('c', DAY, 0)
        self.assertEqual(list(jobtech_records(jobtech_source(), a)), list(jobtech_records(jobtech_source(), TapClient(b, sink, jobtech_source()))))
        self.assertEqual(a.calls, b.calls)
        self.assertTrue(sink.rows)

    def test_observer_failure_never_reaches_the_collection(self):
        client, sink = FakeEuresClient(), Sink('c', DAY)
        with patch.object(observe, 'eures', side_effect=RuntimeError), installed(sink):
            part = process_source(eures_source(), client, '2026-11-17T08:00:00+00:00')
        self.assertTrue(part['jobs'])
        self.assertFalse(sink.rows)
        self.assertGreater(sink.stats['unreadable_rows'], 0)

    def test_attributes_and_other_adapters_pass_through(self):
        client = FakeEuresClient()
        tapped = TapClient(client, Sink('c', DAY), {})
        tapped.delay = 9
        self.assertEqual(client.delay, 9)
        self.assertIs(tapped.posts, client.posts)


class Identity(unittest.TestCase):
    def setUp(self):
        self.reg = registry(
            [src('s-alpha', 'Alpha Works', 'https://alphaworks.recruitee.com/', company_id='alpha'),
             src('s-shared', 'Gamma', 'https://jobs.lever.co/gamma', adapter='lever', board='gamma')],
            [dict(id='alpha', name='Alpha Works', aliases=['AW Group'], website_url='https://www.alpha-works.de/', career_url='https://www.alpha-works.de/jobs', source_ids=['s-alpha']),
             dict(id='delta', name='Delta', website_url='https://delta.com', career_url='https://delta.com/jobs', source_ids=[]),
             dict(id='candy', name='Continental Candy Industries', website_url='https://ccandy.nl', career_url='https://ccandy.nl', source_ids=[])])

    def check(self, names, hosts=(), channels=()):
        r = self.reg.resolve(names, hosts, channels)
        return r['level'], r['basis']

    def test_three_levels(self):
        self.assertEqual(self.check(['Alpha Works GmbH'], ['www.alpha-works.de']), ('confirmed', 'name-and-host'))
        self.assertEqual(self.check(['AW Group'], ['alpha-works.de']), ('confirmed', 'name-and-host'))
        self.assertEqual(self.check(['Alpha Works'], ['careers.alpha-works.de']), ('confirmed', 'name-and-domain'))
        self.assertEqual(self.check(['Alpha Works'], [], ['recruitee:alphaworks.recruitee.com']), ('confirmed', 'ats-tenant'))
        self.assertEqual(self.check(['Alpha Works']), ('probable', 'name-only'))
        self.assertEqual(self.check(['Alpha Works'], ['alpha-works.fr']), ('probable', 'national-domain'))
        self.assertEqual(self.check(['Alpha Logistik GmbH'], ['alpha-works.de']), ('probable', 'same-domain'))
        self.assertEqual(self.check(['Nobody Knows AG'], ['nobody.example']), ('unresolved', 'no-registered-match'))

    def test_textual_similarity_never_confirms(self):
        self.assertEqual(self.check(['Continental AG']), ('probable', 'name-extension'))
        self.assertEqual(self.check(['Delta'], ['delta-electronics.example']), ('probable', 'same-name-different-domain'))
        self.assertEqual(self.check(['Alpha Works GmbH Niederlassung Rosenheim']), ('probable', 'name-extension'))

    def test_contradictions_are_conflicts(self):
        self.assertTrue(self.reg.resolve(['Delta'], ['alpha-works.de'], [])['conflict'])
        self.assertTrue(self.reg.resolve(['Delta'], [], ['lever:gamma'])['conflict'])

    def test_legal_forms_and_registry_ids(self):
        for a, b in (('GI GROUP S.P.A.', 'Gi Group'), ('Amac B.V.', 'Amac'), ('SAP s.r.o.', 'SAP'), ('Foo Sp. z o.o.', 'Foo'), ('Diakonie e. V.', 'Diakonie')):
            self.assertEqual(loose_name(a), loose_name(b))
        self.assertNotEqual(strict_name('Foo GmbH'), strict_name('Foo AG'))
        self.assertEqual(dr.name_key('GI GROUP S.P.A.'), 'gi-group-s-p-a')  # PP-24 ids are not rewritten

    def test_alias_candidates_are_sorted_not_merged(self):
        pp24 = dr.empty_registry()
        for key, name in (('a', 'Delta'), ('b', 'Delta s.r.o.'), ('c', 'Delta Kitchens')):
            pp24['companies']['company:' + key] = dict(name=name, aliases=[name])
        for i, pair in enumerate((('a', 'b'), ('a', 'c'))):
            pp24['review_queue'][str(i)] = dict(reason='alias-candidate', entities=['company:' + x for x in pair])
        before = copy.deepcopy(pp24)
        result = alias_review(pp24, self.reg)['pairs']
        self.assertEqual({k: len(v) for k, v in result.items()}, {'legal-form-only': 1, 'text-only': 1})
        self.assertEqual(pp24, before)

    def test_shared_platforms_are_not_collapsed(self):
        rules = Rules.load()
        self.assertEqual(rules.registrable('careers.foo.de'), 'foo.de')
        self.assertEqual(rules.registrable('www.foo.co.uk'), 'foo.co.uk')
        self.assertEqual(rules.registrable('a.recruitee.com'), 'a.recruitee.com')
        self.assertEqual(rules.registrable('a.wixsite.com'), 'a.wixsite.com')
        q = queue_of([obs('1', 'A GmbH', 'https://a.recruitee.com/', channels=['recruitee:a.recruitee.com']), obs('2', 'B GmbH', 'https://b.recruitee.com/', channels=['recruitee:b.recruitee.com'])])
        self.assertEqual({e['key'] for e in q['entities']}, {'tenant:recruitee:a.recruitee.com', 'tenant:recruitee:b.recruitee.com'})

    def test_intermediary_site_is_not_the_employer(self):
        self.assertEqual(only(queue_of([obs(site='https://www.stepstone.de/x')]))['key'], 'name:alpha works gmbh|DE')

    def test_anonymous_vacancies_create_no_employer(self):
        q = queue_of([obs(employer=None, site=None), obs('2', employer='Employer not disclosed (see EURES advertisement)', site=None)])
        self.assertEqual((q['entities'], q['anonymous_vacancies']), ([], 2))

    def test_name_only_vacancy_joins_one_exact_employer_only(self):
        q = queue_of([obs('1'), obs('2', site=None), obs('3', 'Alpha Works AG', None)])
        by = {e['key']: e for e in q['entities']}
        self.assertEqual(by['site:alpha-works.example']['vacancy_ids'], 2)
        self.assertEqual(by['name:alpha works ag|DE']['class'], 'duplicate')

    def test_many_employers_on_one_domain_are_flagged(self):
        e = only(queue_of([obs(str(i), n + ' GmbH') for i, n in enumerate(('Red', 'Green', 'Blue'))]))
        self.assertTrue(e['multi_employer'])


class Exclusions(unittest.TestCase):
    def test_documented_exclusions_block_whatever_the_score(self):
        reg = Registry.load()
        cases = [obs(site='https://www.kering.com/en/talent/'), obs(site='https://careers.adecco.com/'), obs(site='https://bat.com/'), obs(employer='Hays AG', site=None),
                 obs(employer='ADECCO', site=None), obs(employer='EVENTIM Benelux', site=None, countries=['NL']), obs(site='https://www.vestas.com/en/careers'),
                 obs(site='https://jobs.smartrecruiters.com/Alpha/1', channels=['smartrecruiters:alpha']), obs(channels=['workday:alpha.wd3.myworkdayjobs.com']), obs(channels=['ashby:alpha'])]
        for case in cases:
            e = only(queue_of([dict(case, vid=str(i), title='HR internship %d' % i) for i in range(6)], reg))
            self.assertTrue(e['blocked'], case)
            self.assertEqual((e['state'], e['queued']), ('blocked', False))

    def test_a_review_here_cannot_lift_a_block(self):
        reg = registry(excluded=[dict(host='www.alpha-works.example', type='exclusion', reason='terms')])
        e = only(queue_of([obs()], reg, reviews={'site:alpha-works.example': dict(state='reopened', reviewed_on=DAY, reason='x', evidence={})}))
        self.assertEqual((e['class'], e['state']), ('documented-exclusion', 'blocked'))

    def test_country_scope_and_production_union(self):
        rules = Rules.load()
        self.assertIsNone(rules.excluded_name('Manpower', ['FR']))
        self.assertTrue(rules.excluded_name('Manpower', ['BE']))
        self.assertIsNone(rules.excluded_name('Haysom Ltd', ['DE']))
        from collector.weekly_discovery import EXCLUDED
        self.assertLessEqual(EXCLUDED, {x['host'] for x in Registry.load().excluded})


class Queue(unittest.TestCase):
    def setUp(self):
        self.company = dict(id='alpha', name='Alpha Works', website_url='https://alpha-works.example/', career_url='https://alpha-works.example/', source_ids=['s'])

    def klass(self, o, sources=(), company=None, jobs=()):
        return only(queue_of([o], registry(sources, [company] if company else [], jobs)))['class']

    def test_classes(self):
        active = src('s', 'Alpha Works', 'https://alpha-works.example/jobs', company_id='alpha')
        self.assertEqual(self.klass(obs()), 'new-company')
        self.assertEqual(self.klass(obs(), company=dict(self.company, source_ids=[])), 'known-company-no-source')
        self.assertEqual(self.klass(obs(), [active], self.company), 'new-vacancy-known-source')
        known = dict(id='x', external_id='v1', source_type='eures-search', source_id='public-eu-eures', status='open', countries=['DE'])
        self.assertEqual(self.klass(obs(), [active], self.company, [known]), 'active-source')
        self.assertEqual(self.klass(obs(), [dict(active, enabled=False)], self.company), 'disabled-source-to-reassess')
        self.assertEqual(self.klass(obs(channels=['recruitee:new.recruitee.com']), [dict(active, enabled=False)], self.company), 'new-tenant-known-company')
        self.assertEqual(self.klass(obs(employer='Other Name GmbH'), [active], self.company), 'candidate-to-review')

    def test_held_source_blocks(self):
        held = src('s', 'Alpha Works', 'https://alpha-works.example/jobs', enabled=False, company_id='alpha', status='held-workday-monitoring')
        self.assertEqual(only(queue_of([obs()], registry([held], [self.company])))['state'], 'blocked')

    def test_cycles_do_not_duplicate_and_reposts_count_once(self):
        e = only(queue_of([obs(cycle='c%d' % i, observed_on='2026-12-1%d' % i) for i in range(4)] + [obs('repost', title='Praktikum HR v1')]))
        self.assertEqual((e['vacancy_ids'], e['cycles'], len(e['hr_vacancies'])), (2, 4, 1))

    def test_non_hr_and_ineligible_employers_stay_out_of_the_queue(self):
        self.assertFalse(only(queue_of([obs(hr=False, joint=False, title='Praktikum Vertrieb')]))['queued'])
        e = only(queue_of([obs(eligibility='excluded')]))
        self.assertEqual((e['level'], e['queued']), (0, False))

    def test_indices_are_separate_and_explained(self):
        e = only(queue_of([obs()]))
        self.assertEqual(set(e['score']), {'evidence', 'yield', 'cost', 'priority', 'why'})
        self.assertIn('enrolled students', handoff.explain(e))
        local, english = only(queue_of([obs(language='de')])), only(queue_of([obs(language='en')]))
        self.assertGreater(english['score']['priority'], local['score']['priority'])
        self.assertTrue(local['queued'])

    def test_decay(self):
        fresh, old = only(queue_of([obs()])), only(queue_of([obs()], as_of='2027-04-15'))
        self.assertGreater(fresh['score']['yield'], old['score']['yield'])

    def test_reviews_close_until_new_evidence(self):
        first = only(queue_of([obs()]))
        done = {first['key']: dict(state='rejected', reviewed_on=DAY, reason='no channel', evidence=evidence_snapshot(first))}
        self.assertEqual(only(queue_of([obs(), obs(cycle='c2', observed_on='2026-12-16')], reviews=done))['state'], 'closed')
        self.assertEqual(only(queue_of([obs(), obs('v2')], reviews=done))['state'], 'closed')
        again = only(queue_of([obs(), obs('v2'), obs('v3')], reviews=done))
        self.assertEqual((again['state'], again['queued']), ('reopened', True))
        self.assertEqual(only(queue_of([obs(channels=['recruitee:n.recruitee.com'])], reviews=done))['state'], 'reopened')

    def test_seasonal_review_only_for_unproductive(self):
        first = only(queue_of([obs()]))
        def state(kind, day):
            return only(queue_of([obs()], as_of=day, reviews={first['key']: dict(state=kind, reviewed_on='2026-12-01', reason='r', evidence=evidence_snapshot(first))}))['state']
        self.assertEqual(state('unproductive', '2027-02-05'), 'seasonal-review')
        self.assertEqual(state('unproductive', '2026-12-20'), 'closed')
        self.assertEqual(state('excluded', '2027-02-05'), 'blocked')


class Persistence(unittest.TestCase):
    def test_order_duplicates_and_corruption_do_not_change_the_state(self):
        clean = Store(':memory:')
        clean.add(rows(300))
        data = [r for r in rows(300) for _ in (0, 1)] + [corrupt(random.Random(i)) for i in range(40)]
        random.Random(3).shuffle(data)
        other = Store(':memory:')
        result = other.add(data)
        self.assertEqual(sum(result['rejected'].values()), 40)
        self.assertEqual(clean.dump(), other.dump())
        self.assertEqual(clean.add(rows(300))['new_sightings'], 0)
        reg = registry()
        one, two = (json.dumps(build(s.vacancies(), reg, as_of=DAY), sort_keys=True) for s in (clean, other))
        self.assertEqual(one, two)

    def test_interrupted_import_rolls_back(self):
        def broken():
            yield obs()
            raise KeyboardInterrupt
        store = Store(':memory:')
        with self.assertRaises(KeyboardInterrupt):
            store.add(broken())
        self.assertEqual(list(store.vacancies()), [])
        self.assertEqual(store.add([obs()])['new_vacancies'], 1)

    def test_expiry(self):
        store = Store(':memory:')
        store.add([obs('old', observed_on='2026-01-01'), obs('new')])
        self.assertEqual(store.expire(DAY, 180), 1)
        self.assertEqual([v['vid'] for v in store.vacancies()], ['new'])

    def test_refuses_paths_inside_a_repository(self):
        for path in (ROOT / 'x.db', ROOT / 'dist/x.db', ROOT / 'discovery-registry/private/x.db'):
            with self.assertRaises(SystemExit):
                private_path(path)


class HandOff(unittest.TestCase):
    def test_export_feeds_the_pp24_registry_without_authorizations(self):
        q = queue_of([obs(), obs('2', 'Beta GmbH', 'https://beta.example/')])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'queue.json'
            path.write_text(handoff.dump(handoff.registry_rows(q)))
            profile = dr.load_profile(ROOT / 'discovery-registry/profiles/source-discovery-v1.json')
            reg, kn = dr.empty_registry(), dr.Knowledge()
            result = dr.import_file(reg, kn, path, profile, search_id='PP-31', origin='source-discovery')
            self.assertEqual((result['rejected'], len(reg['companies']), len(reg['inventories'])), ({}, 2, 2))
            before = json.dumps(reg, sort_keys=True)
            self.assertTrue(dr.import_file(reg, kn, path, profile, search_id='PP-31', origin='source-discovery')['skipped'])
            self.assertEqual(before, json.dumps(reg, sort_keys=True))
            self.assertEqual(reg['authorizations'], {})
            self.assertEqual(dr.export_pp16(reg, [], kn)[0]['candidates'], [])

    def test_pp30_drafts_are_never_approved(self):
        drafts, missing = handoff.pp30_drafts(queue_of([obs(), obs('2', 'Beta GmbH', None)]))
        self.assertEqual(len(missing), 1)
        entry = drafts['hosts'][0]
        self.assertEqual((entry['review_status'], entry['approved_by'], entry['reviewed_on'], entry['legal_document_paths']), ('unreviewed', None, None, []))
        self.assertEqual(entry['candidate_paths'], ['/karriere'])
        try:
            from scripts.access_review import validate_entry
        except ImportError:
            return  # PP-30 (#247) is not part of this branch
        self.assertIsNotNone(validate_entry(entry))

    def test_stages_need_external_decisions(self):
        e = only(queue_of([obs()]))
        steps = [{}, dict(accepted=True), dict(accepted=True, access={'ok': 1}), dict(accepted=True, access={'ok': 1}, authorized=True),
                 dict(accepted=True, access={'ok': 1}, authorized=True, technical={'potentially_exclusive': []}),
                 dict(accepted=True, access={'ok': 1}, authorized=True, technical={'potentially_exclusive': ['x']})]
        self.assertEqual([handoff.stage(e, **s)[0] for s in steps],
                         ['review-queue', 'pp30-access-check', 'terms-review', 'pp16-technical-check', 'exclusivity', 'activation-proposal'])

    def test_code_never_writes_a_grant(self):
        for path in (ROOT / 'scripts/source_discovery').glob('*.py'):
            text = path.read_text()
            self.assertNotRegex(text, r"access_review['\"]?\s*[:=]\s*['\"]allowed|enabled['\"]?\s*[:=]\s*True|pilot_authorized['\"]?\s*[:=]\s*True", path.name)
            self.assertNotRegex(text, r'\b(?:urlopen|urllib\.request|http\.client|requests\.|playwright|socket)\b', path.name)


class EndToEnd(unittest.TestCase):
    def run_cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            main([str(a) for a in args])
        return out.getvalue()

    def test_shadow_to_export_offline_and_private(self):
        before = data_hashes()
        page = dict(jvs=[Observation.RAW, {'id': None}, 'broken'])
        with tempfile.TemporaryDirectory() as tmp, no_network():
            tmp = Path(tmp)
            (tmp / 'good.json').write_text(json.dumps(page))
            (tmp / 'bad.json').write_text('{not json\n[]\n')
            (tmp / 'eures.json').write_text(json.dumps(EURES_PAGE))
            text = self.run_cli('shadow', tmp / 'bad.json', tmp / 'good.json', tmp / 'eures.json', '--batch', tmp / 'b.jsonl', '--cycle', 'c1', '--observed-on', '2026-12-14')
            text += self.run_cli('import', '--state', tmp / 's.db', tmp / 'b.jsonl', tmp / 'missing.jsonl')
            text += self.run_cli('report', '--state', tmp / 's.db', '--as-of', DAY, '--private', tmp / 'private.md', '--public', tmp / 'public.md')
            first = self.run_cli('export', '--state', tmp / 's.db', '--as-of', DAY, '--registry', tmp / 'r.json', '--pp30', tmp / 'p.json', '--mark')
            second = self.run_cli('export', '--state', tmp / 's.db', '--as-of', DAY)
            self.assertGreater(json.loads(first)['new_since_last_export'], 0)
            self.assertEqual(json.loads(second)['new_since_last_export'], 0)
            self.assertIn('Beta Software', (tmp / 'private.md').read_text())
            for public in (text + first + second, (tmp / 'public.md').read_text()):
                self.assertNotRegex(public, r'(?i)beta|\.example|recruitee\.com|RAW-1|erika')
            for name in ('s.db', 'b.jsonl', 'private.md', 'r.json', 'p.json'):
                self.assertEqual(stat.S_IMODE((tmp / name).stat().st_mode), 0o600, name)
            self.assertNotIn('"allowed"', (tmp / 'r.json').read_text() + (tmp / 'p.json').read_text())
        self.assertEqual(before, data_hashes())

    def test_tap_command_runs_the_collector_arguments(self):
        seen = []
        with tempfile.TemporaryDirectory() as tmp, patch('collector.daily.main', side_effect=lambda: seen.append(list(__import__('sys').argv[1:]))):
            self.run_cli('tap', '--batch', Path(tmp) / 'b.jsonl', '--', 'collect', '--shards', '1')
            self.assertTrue((Path(tmp) / 'b.jsonl').exists())
        self.assertEqual(seen, [['collect', '--shards', '1']])

    @unittest.skipUnless(shutil.which('openssl'), 'openssl not installed')
    def test_sealed_batch_needs_the_private_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            for who in ('a', 'b'):
                subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-subj', '/CN=test', '-days', '1', '-keyout', tmp / (who + '.key'), '-out', tmp / (who + '.crt')], check=True, capture_output=True)
            (tmp / 'b.jsonl').write_text(json.dumps(obs()))
            vault.seal(tmp / 'b.jsonl', tmp / 'a.crt', tmp / 'x.cms')
            self.assertNotIn(b'alpha', (tmp / 'x.cms').read_bytes().lower())
            vault.unseal(tmp / 'x.cms', tmp / 'a.crt', tmp / 'a.key', tmp / 'out.jsonl')
            self.assertEqual((tmp / 'out.jsonl').read_text(), (tmp / 'b.jsonl').read_text())
            with self.assertRaises(SystemExit):
                vault.unseal(tmp / 'x.cms', tmp / 'b.crt', tmp / 'b.key', tmp / 'no.jsonl')
            self.assertFalse((tmp / 'no.jsonl').exists())

    def test_paths_do_not_trigger_production_collection_or_enter_the_site(self):
        workflow = (ROOT / '.github/workflows/collect.yml').read_text()
        patterns = re.findall(r"^\s+- '?([\w./*-]+)'?\s*$", workflow, re.M)
        ours = ['scripts/source_discovery/queue.py', 'discovery-registry/engine/priorities.json', 'discovery-registry/profiles/source-discovery-v1.json',
                'docs/source-discovery-engine.md', 'tests/test_source_discovery.py']
        self.assertTrue(any('collector' in p for p in patterns))
        self.assertFalse([(f, p) for f in ours for p in patterns if fnmatch.fnmatch(f, p.replace('**', '*'))])
        build_script = (ROOT / 'scripts/build.py').read_text()
        self.assertNotIn('discovery-registry', build_script)
        self.assertNotIn('source_discovery', build_script)


class Benchmark(unittest.TestCase):
    class Fake(History):
        def __init__(self, future):
            job = lambda i, day, employer: dict(id='j%s' % i, external_id='e%s' % i, source_type='eures-search', source_id='public-eu-eures', employer=employer, title='HR intern %s' % i,
                                                countries=['BE'], city='Gent', status='open', internship_type='internship', first_discovered_at=day)
            self.days = {'2026-11-20': 'a', '2026-12-01': 'b'}
            self.cache = {'2026-11-20': [job(1, '2026-11-20', 'Alpha'), job(2, '2026-11-20', 'Beta')]}
            self.cache['2026-12-01'] = [job(n, '2026-12-01', 'Alpha') for n in range(5, 5 + future)]

        def registry(self, day):
            return registry(jobs=self.jobs(day))

    def test_ranking_never_sees_the_future(self):
        a, b = (json.dumps(self.Fake(n).queue('2026-11-20'), sort_keys=True) for n in (0, 9))
        self.assertEqual(a, b)

    def test_rankings_use_one_pool(self):
        pool = [dict(key=str(i), sightings=i % 3, confirmed=0, hr_vacancies={}, score=dict(priority=i)) for i in range(20)]
        self.assertTrue(all(sorted(x['key'] for x in order) == sorted(str(i) for i in range(20)) for order in rankings(pool).values()))


if __name__ == '__main__':
    unittest.main()
