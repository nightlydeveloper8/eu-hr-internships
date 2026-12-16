import copy
import fnmatch
import hashlib
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.source_discovery.identity import Registry
from scripts.source_portfolio import agencies, allocation, economics, groups, quality
from scripts.source_portfolio.__main__ import main
from scripts.source_portfolio.history import Ledger, direct, timelines
from scripts.source_portfolio.overlap import attribution, matching, relations
from scripts.source_portfolio.report import build, markdown

ROOT = Path(__file__).resolve().parents[1]
START = '2026-12-01'


def job(jid, source='own', employer='Alpha Works', title='HR intern payroll', city='Gent', status='open', first='2026-12-01', country='BE', kind='recruitee', **extra):
    return dict(dict(id=jid, external_id=jid, source_id=source, source_name=source, source_type=kind, source_posting_id=None, employer=employer, title=title, city=city, country=country, countries=[country],
                     url='https://%s.example/%s' % (source, jid), apply_url='https://%s.example/%s/apply' % (source, jid), status=status, link_status='verified', internship_type='internship',
                     verification=dict(state='verified', reason='x'), first_discovered_at=first + 'T06:00:00+00:00', last_seen_at='2026-12-08T06:00:00+00:00', last_verified_at='t0', published_at=first), **extra)


def feed(jid, **extra):
    return job(jid, 'public-eu-eures', kind='eures-search', **extra)


def ledger(days, runs=None, sources=()):
    snaps = [('c', d + 'T06:00:00+00:00', {j['id']: j for j in jobs}) for d, jobs in sorted(days.items())]
    return Ledger(snaps, runs or {}, sources)


def run(requests=10, status='ok', **extra):
    return dict(dict(status=status, requests=requests, bytes_read=requests * 1000, duration_seconds=requests), **extra)


class Flows(unittest.TestCase):
    def test_stock_flow_and_turnover_are_separate(self):
        stale = dict(status='unverified', link_status='stale', verification=dict(reason='Verification timestamp is future, invalid or older than 48 hours'))
        days = {'2026-12-01': [job('a'), job('b')], '2026-12-04': [job('a', last_verified_at='t1'), job('b', **stale), job('c', first='2026-12-04')],
                '2026-12-05': [job('a', status='closed'), job('b'), job('c')]}
        m = timelines(ledger(days))['own']
        self.assertEqual({k: len(m[k]) for k in ('ever_open', 'backlog', 'entered', 'renewals', 'lost_freshness', 'recovered', 'closed', 'vanished')},
                         dict(ever_open=3, backlog=2, entered=1, renewals=1, lost_freshness=1, recovered=1, closed=1, vanished=0))

    def test_repeated_publications_do_not_add(self):
        one = ledger({'2026-12-01': [job('a')]})
        many = ledger({'2026-12-0%d' % i: [job('a')] for i in range(1, 8)})
        self.assertEqual(len(timelines(one)['own']['ever_open']), len(timelines(many)['own']['ever_open']))

    def test_a_carried_report_is_one_run(self):
        runs = {('own', '2026-12-01T01'): run()}
        self.assertEqual(len(ledger({'2026-12-01': [], '2026-12-02': []}, runs).window('own', START)), 1)


class Overlap(unittest.TestCase):
    def value(self, *jobs):
        return attribution({j['id']: j for j in jobs})

    def test_attribution_is_symmetric(self):
        a, b = job('a'), feed('b', title='HR intern payroll (HR officer)')
        for order in ((a, b), (b, a)):
            v = self.value(*order)
            self.assertEqual(v['opportunities'], dict(max=2, likely=1, min=1))
            self.assertEqual([v['sources'][s]['exclusive_likely'] for s in ('own', 'public-eu-eures')], [0, 0])
            self.assertEqual(v['sources']['own']['remaining_without'], 1)

    def test_branches_in_different_towns_stay_distinct(self):
        v = self.value(job('a', city='Gent'), job('b', city='Brugge'))
        self.assertEqual(v['opportunities']['likely'], 2)
        self.assertEqual(self.value(job('a'), job('b'))['opportunities']['likely'], 1)

    def test_hidden_employer_is_never_a_confirmed_twin(self):
        v = self.value(job('a'), feed('b', employer='Employer not disclosed (see EURES advertisement)'))
        self.assertEqual((v['opportunities']['likely'], v['opportunities']['min'], v['pairs']['inconclusive']), (2, 1, 1))
        self.assertEqual((v['sources']['own']['exclusive_min'], v['sources']['own']['exclusive_likely']), (0, 1))

    def test_one_feed_record_cannot_absorb_many_branches(self):
        v = self.value(*[job('b%d' % i, city=c) for i, c in enumerate(('Gent', 'Brugge', 'Aalst', 'Genk'))], feed('e', city='Arr. Kortrijk'))
        self.assertEqual((v['opportunities']['likely'], v['opportunities']['min']), (5, 4))
        self.assertEqual(v['sources']['own']['exclusive_min'], 3)

    def test_different_employers_and_countries(self):
        self.assertFalse(any(relations({j['id']: j for j in (job('a'), feed('b', employer='Beta'), feed('c', country='NL'))}).values()))

    def test_copies_already_folded_by_the_collector(self):
        v = self.value(job('a', duplicate_source_ids=['public-se-jobtech']))
        self.assertEqual((v['sources']['own']['exclusive_likely'], v['sources']['own']['shared']), (0, 1))

    def test_matching(self):
        self.assertEqual(matching({1, 2, 3}, {1: {'x'}, 2: {'x', 'y'}, 3: {'x'}}), 2)

    def test_input_is_not_modified(self):
        jobs = {j['id']: j for j in (job('a'), feed('b'))}
        before = copy.deepcopy(jobs)
        attribution(jobs)
        self.assertEqual(jobs, before)


class Economics(unittest.TestCase):
    def test_missing_measures_are_not_zero(self):
        runs = {('own', '2026-12-01T01'): run(10), ('own', '2026-12-02T01'): dict(status='failed')}
        l = ledger({'2026-12-01': [job('a')], '2026-12-05': [job('a'), job('n', title='HR intern rewards')]}, runs, [dict(id='own', employer='Alpha', adapter='recruitee', enabled=True), dict(id='idle', adapter='lever', enabled=True)])
        moves = timelines(l, START)
        row = economics.per_source(l, moves, attribution(l.last), START)['own']
        self.assertEqual((row['runs'], row['runs_with_requests'], row['requests'], row['requests_per_run'], row['failed_rate']), (2, 1, 10, 10, .5))
        self.assertEqual((row['entered'], row['entered_exclusive'], row['new_exclusive_per_100_get']), (1, 1, 10))
        self.assertIsNone(economics.ratio(5, 0))
        self.assertEqual(economics.total([('t', dict(status='failed'))], 'requests'), (None, 0))
        self.assertNotIn('idle', economics.per_source(l, moves, attribution(l.last), START))

    def test_survival_censors_open_records(self):
        l = ledger({'2026-12-01': [job('a'), job('b'), job('c')], '2026-12-05': [job('a', status='closed'), job('b', status='closed'), job('c')], '2026-12-09': [job('a', status='closed'), job('b', status='closed'), job('c')]})
        self.assertEqual(economics.survival(l, {'a', 'b', 'c'}), dict(records=3, closures=2, median_days=4))
        self.assertIsNone(economics.survival(l, {'c'})['median_days'])


class Matrix(unittest.TestCase):
    def setUp(self):
        self.evidence = agencies.load_evidence()

    def test_evidence_is_documented_and_exclusions_match_policy(self):
        keys = [(r['group'], r['country'], r['host']) for r in self.evidence['rows']]
        self.assertEqual(len(keys), len(set(keys)))
        registry = Registry.load()
        for r in self.evidence['rows']:
            self.assertIn(r['access'], ('allowed', 'excluded', 'blocked', 'uncertain'))
            path = r['dossier']
            self.assertTrue(path.startswith('discovery.yml run') or (ROOT / path).exists(), path)
            banned = registry.exclusion([r['host'].split('/')[0]], [], [], [])
            # adecco.com is excluded from discovery while two reviewed country routes are active.
            if banned and banned['kind'] == 'exclusion' and not r['host'].startswith('www.adecco.com/'):
                self.assertEqual(r['access'], 'excluded', r['host'])

    def test_exclusions_never_become_interventions(self):
        l = ledger({'2026-12-01': [job('a')]})
        rows = agencies.matrix(l, attribution(l.last), self.evidence)
        targets = {x['host'] for x in agencies.interventions(rows, [])}
        self.assertFalse(targets & {r['host'] for r in self.evidence['rows'] if r['access'] in ('excluded', 'blocked')})

    def test_group_membership_gives_no_priority(self):
        base = dict(access='uncertain', reason='r', pp30=True, active_sources=[], disabled_sources=[], feed_hr_listings_ever=0)
        order = agencies.interventions([dict(base, group='Randstad', country='AT', host='h1', hr_slug_candidates=0), dict(base, group='Tiny', country='AT', host='h2', hr_slug_candidates=2)], [])
        self.assertEqual([x['host'] for x in order], ['h2', 'h1'])

    def test_documented_block_prevails_over_signals(self):
        host = dict(host='jobs.vodafone.com', candidates=9, prepared=False, tried_without_yield=False, next_step='x', reason='y')
        self.assertEqual(len(agencies.interventions([], [host])), 1)
        self.assertEqual(agencies.interventions([], [host], self.evidence['employer_hosts']), [])

    def test_signals_respect_exclusions_and_failed_attempts(self):
        sources = [dict(id='tried', adapter='employer-sitemap', enabled=False, allowed_hosts=['b.example'])]
        l = ledger({'2026-12-01': [job('a')]}, {('tried', '2026-11-%02dT01' % i): run() for i in range(1, 16)}, sources)
        scan = {h: dict(candidates=n, urls=99, platform=None, reason='x') for h, n in (('www.kering.com', 9), ('b.example', 8), ('c.example', 1), ('agency.example', 5))}
        found = groups.signals(scan, l, Registry.load(), {'agency.example'})
        self.assertEqual([h['host'] for h in found['hosts']], ['c.example', 'b.example'])


class Eligibility(unittest.TestCase):
    def test_silence_is_never_upgraded(self):
        self.assertEqual(quality.stored_evidence(job('a')), 'no stored evidence')
        self.assertEqual(quality.stored_evidence(job('a', enrollment='Wij zoeken een collega.')), 'excerpt not decisive')
        self.assertEqual(quality.stored_evidence(job('a', country='NL', enrollment='Je bent ingeschreven aan een hbo.')), 'enrolment confirmed')
        self.assertEqual(quality.stored_evidence(job('a', country='NL', title='HR bijbaan')), 'excluded by title or excerpt')

    def test_branches_follow_the_pipeline(self):
        self.assertEqual(quality.branch(job('a', country='NL'), dict(adapter='recruitee')), 'not computed: country rule exists')
        self.assertEqual(quality.branch(job('a', country='NL'), dict(adapter='employer-sitemap', agency_slug_country='NL')), 'computed: agency or French sitemap rule')
        self.assertEqual(quality.branch(job('a', country='CH'), dict(adapter='eures-search')), 'not computed: no country rule or several countries')

    def test_study_level(self):
        self.assertEqual([quality.study_level(dict(enrollment=x)) for x in ('hbo-opleiding', 'mbo-opleiding', 'ingeschreven', None)], ['university named', 'vocational only', 'level not named', 'no excerpt'])


class Allocation(unittest.TestCase):
    def setUp(self):
        sources = [dict(id=s, adapter='recruitee', enabled=True) for s in ('own', 'quiet', 'late')]
        days, runs = {}, {}
        for d in range(1, 13):
            day = '2026-12-%02d' % d
            days[day] = [job('a'), job('p', title='HR intern people', application_verification={'url': 'x'})] + ([job('l', 'late', first='2026-12-09')] if d >= 9 else [])
            for s, n in (('own', 5), ('quiet', 95), ('late', 10)):
                runs[(s, day + 'T01')] = run(n)
        self.ledger = ledger(days, runs, sources)

    def test_decisions_do_not_use_the_future(self):
        result = allocation.backtest(self.ledger, START, '2026-12-06', '2026-12-12', (1.0, .1))
        changed = copy.deepcopy(self.ledger.snapshots)
        for _, stamp, jobs in changed:
            if stamp > '2026-12-07':
                jobs['late2'] = job('late2', 'quiet')
        cost, limit = {'own': 5, 'quiet': 95, 'late': 10}, dict.fromkeys(('own', 'quiet', 'late'), 1.0)
        for name in allocation.STRATEGIES:
            plans = [allocation.plan(Ledger(s, self.ledger.runs, self.ledger.sources.values()).until('2026-12-06'), 12, name, cost, limit) for s in (self.ledger.snapshots, changed)]
            self.assertEqual(*plans)
            self.assertLessEqual(sum(plans[0][s] * cost[s] for s in cost), 12 + 1e-6)
        low = result['results']['10%']
        self.assertEqual(low['B volume']['direct_listing_days'], 1.0)
        self.assertLess(low['A current']['listing_days'], low['B volume']['listing_days'])

    def test_budget_above_history_is_unused_not_rewarded(self):
        r = allocation.backtest(self.ledger, START, '2026-12-06', '2026-12-12', (1.0, 1.5))['results']
        for name in allocation.STRATEGIES:
            self.assertEqual(r['100%'][name]['new_listings'], r['150%'][name]['new_listings'])
            self.assertAlmostEqual(r['150%'][name]['unused_budget'], .333, 2)

    def test_exploration_keeps_quiet_sources_alive(self):
        cost, limit = {'own': 5, 'quiet': 95, 'late': 10}, dict.fromkeys(('own', 'quiet', 'late'), 1.0)
        train = self.ledger.until('2026-12-06')
        self.assertGreater(allocation.plan(train, 5, 'E balanced', cost, limit)['late'], 0)
        self.assertEqual(allocation.plan(train, 2, 'B volume', cost, limit)['late'], 0)

    def test_synthetic_gain_is_concave(self):
        g = [allocation.synthetic_gain(x, .01, 1000) for x in (0, 1000, 2000)]
        self.assertGreater(g[1] - g[0], g[2] - g[1])


class Tool(unittest.TestCase):
    def test_report_is_offline_and_leaves_data_untouched(self):
        hashes = lambda: {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT / 'data').glob('*.json')}
        before = hashes()
        days = {'2026-12-%02d' % d: [job('a'), feed('b', employer='Beta')] for d in range(1, 13)}
        l = ledger(days, {('own', d + 'T01'): run() for d in days}, [dict(id='own', employer='Alpha', adapter='recruitee', enabled=True)])
        with patch('socket.socket', side_effect=AssertionError('network access')):
            data = build(l, start=START, scan={'c.example': dict(candidates=2, urls=50, platform=None, reason='x')}, registry=Registry.load(), splits=[('2026-12-06', '2026-12-12')])
            text = markdown(data)
        self.assertEqual(text.count('\n## '), 8)
        self.assertEqual(data['totals']['distinct']['likely'], 2)
        json.dumps(data)
        self.assertEqual(before, hashes())

    def test_private_output_is_refused_inside_the_repository(self):
        with self.assertRaises(SystemExit):
            main(['--output', str(ROOT / 'docs')])

    def test_code_has_no_network_writes_or_activation(self):
        for path in (ROOT / 'scripts/source_portfolio').glob('*.py'):
            self.assertNotRegex(path.read_text(), r"urlopen|urllib\.request|http\.client|playwright|\bsocket\b|data/\S+'\)\.write|\['enabled'\] *=", path.name)

    def test_direct_needs_proof(self):
        self.assertFalse(direct(job('a')))
        self.assertTrue(direct(job('a', application_verification={'url': 'x'})))
        self.assertFalse(direct(job('a', status='unverified', application_verification={'url': 'x'})))

    def test_paths_do_not_start_production_collection(self):
        patterns = re.findall(r"^\s+- '([\w./*-]+)'\s*$", (ROOT / '.github/workflows/collect.yml').read_text(), re.M)
        ours = ['scripts/source_portfolio/report.py', 'discovery-registry/engine/agency-countries.json', 'docs/source-portfolio.md', 'tests/test_source_portfolio.py']
        self.assertTrue(any('collector' in p for p in patterns))
        self.assertFalse([(f, p) for f in ours for p in patterns if fnmatch.fnmatch(f, p.replace('**', '*'))])


if __name__ == '__main__':
    unittest.main()
