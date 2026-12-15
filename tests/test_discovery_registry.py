"""Offline tests for the persistent discovery registry. Fixtures are synthetic."""
import copy
import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

from scripts import discovery_registry as dr

ROOT = Path(__file__).resolve().parents[1]
HEAD = ['employer', 'title', 'country', 'city', 'original_source_url', 'ats', 'ats_id', 'university_evidence',
        'official_posting_open_now', 'direct_application_verified', 'inventory_url']
PROFILE = json.loads((ROOT / 'discovery-registry/profiles/pp13-germany.json').read_text())
KN = dr.Knowledge(
    catalog_jobs=[{'employer': 'Known GmbH', 'url': 'https://jobs.lever.co/known/aaa-111', 'country': 'DE'}],
    sources=[{'employer': 'Known GmbH', 'career_url': 'https://jobs.lever.co/known', 'allowed_hosts': ['jobs.lever.co']}],
    companies=[{'name': 'Known GmbH', 'aliases': ['Known Group']}],
    excluded=[{'host': 'indeed.com'}])


def write(directory, rows, name='in.csv'):
    path = Path(directory) / name
    buf = io.StringIO()
    w = csv.DictWriter(buf, HEAD)
    w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, '') for k in HEAD})
    path.write_text(buf.getvalue())
    return path


def run(reg, path, search='s1', origin='ai', date='2026-12-15'):
    return dr.import_file(reg, KN, path, PROFILE, search_id=search, origin=origin, observed_on=date)


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = self.tmp.name

    def reg(self):
        return dr.empty_registry()

    def test_idempotent_import_is_byte_identical(self):
        p = write(self.dir, [{'employer': 'Alfa AG', 'title': 'Praktikum HR', 'country': 'DE', 'city': 'Berlin',
                              'original_source_url': 'https://alfa.jobs.personio.de/job/777'}])
        a = self.reg()
        run(a, p)
        first = json.dumps(a, sort_keys=True)
        again = run(a, p)
        self.assertTrue(again['skipped'])
        self.assertEqual(first, json.dumps(a, sort_keys=True))
        dr.import_file(a, KN, p, PROFILE, search_id='s1', origin='ai', observed_on='2026-12-15', force=True)
        self.assertEqual(first, json.dumps(a, sort_keys=True))
        # a fresh registry from scratch gives the same bytes
        b = self.reg()
        run(b, p)
        self.assertEqual(first, json.dumps(b, sort_keys=True))

    def test_duplicates_in_same_file_and_equivalent_urls(self):
        urls = ['https://Alfa.jobs.personio.de/job/777?utm_source=x', 'https://alfa.jobs.personio.de/job/777/',
                'https://alfa.jobs.personio.de/job/777?language=en#apply', 'https://alfa.jobs.personio.de/job/777?lang=de']
        p = write(self.dir, [{'employer': 'Alfa AG', 'original_source_url': u} for u in urls])
        reg = self.reg()
        run(reg, p)
        self.assertEqual(len(reg['vacancies']), 1)
        self.assertEqual(len(reg['tenants']), 1)

    def test_aliases_merge_legal_suffix_and_keep_extensions_for_review(self):
        reg = self.reg()
        p = write(self.dir, [{'employer': 'Alfa AG'}, {'employer': 'Alfa GmbH'}, {'employer': 'Alfa Logistics GmbH'}])
        run(reg, p)
        self.assertEqual(sorted(reg['companies']), ['company:alfa', 'company:alfa-logistics'])
        self.assertEqual(sorted(reg['companies']['company:alfa']['aliases']), ['Alfa AG', 'Alfa GmbH'])
        reasons = {r['reason'] for r in reg['review_queue'].values()}
        self.assertIn('alias-candidate', reasons)

    def test_tenant_collision_goes_to_review(self):
        reg = self.reg()
        p = write(self.dir, [{'employer': 'Alfa AG', 'original_source_url': 'https://jobs.lever.co/shared/1'},
                             {'employer': 'Beta SE', 'original_source_url': 'https://jobs.lever.co/shared/2'}])
        run(reg, p)
        self.assertEqual(len(reg['tenants']), 1)
        self.assertIn('tenant-collision', {r['reason'] for r in reg['review_queue'].values()})

    def test_historical_vacancy_keeps_history(self):
        reg = self.reg()
        url = 'https://jobs.lever.co/alfa/abc-1'
        run(reg, write(self.dir, [{'employer': 'Alfa AG', 'original_source_url': url, 'official_posting_open_now': 'open'}], 'a.csv'),
            search='s1', date='2026-11-01')
        run(reg, write(self.dir, [{'employer': 'Alfa AG', 'original_source_url': url, 'official_posting_open_now': 'closed'}], 'b.csv'),
            search='s2', date='2026-12-01')
        self.assertEqual(len(reg['vacancies']), 1)
        v = next(iter(reg['vacancies'].values()))
        self.assertEqual(v['open_state'], 'closed')
        self.assertEqual(len([o for o in reg['observations'].values() if o['entity'].startswith('vacancy:')]), 2)
        self.assertEqual(v['first_seen_on'], '2026-11-01')
        # importing the older file last must not reopen it
        run(reg, write(self.dir, [{'employer': 'Alfa AG', 'original_source_url': url, 'official_posting_open_now': 'open'}], 'a2.csv'),
            search='s3', date='2026-11-01')
        self.assertEqual(next(iter(reg['vacancies'].values()))['open_state'], 'closed')

    def test_conflicting_locations_are_flagged_not_overwritten(self):
        reg = self.reg()
        url = 'https://jobs.lever.co/alfa/abc-2'
        run(reg, write(self.dir, [{'employer': 'Alfa AG', 'original_source_url': url, 'country': 'DE', 'city': 'Berlin'}], 'a.csv'), search='s1')
        run(reg, write(self.dir, [{'employer': 'Alfa AG', 'original_source_url': url, 'country': 'AT', 'city': 'Wien'}], 'b.csv'), search='s2')
        v = next(iter(reg['vacancies'].values()))
        self.assertEqual(len(v['locations']), 2)
        self.assertEqual(v['identity_status'], 'uncertain')
        self.assertIn('location-conflict', {r['reason'] for r in reg['review_queue'].values()})

    def test_missing_fields(self):
        reg = self.reg()
        p = write(self.dir, [{'title': 'x'}, {'employer': 'Alfa AG', 'original_source_url': 'ftp://bad'},
                             {'employer': 'Alfa AG', 'original_source_url': 'n/a', 'title': 'ok'}])
        res = run(reg, p)
        self.assertEqual(res['rejected'], {'missing-employer-and-url': 1})
        self.assertEqual(res['warnings'], {'invalid-url-dropped': 1})
        self.assertEqual(list(reg['companies']), ['company:alfa'])
        bad = run(self.reg(), write(self.dir, [{'employer': 'Alfa AG'}], 'd.csv'), date='bad')
        self.assertEqual(bad['rejected'], {'invalid-observed-on': 1})

    def test_classification_categories(self):
        reg = self.reg()
        p = write(self.dir, [
            {'employer': 'Known GmbH', 'original_source_url': 'https://jobs.lever.co/known/aaa-111?utm_source=z'},
            {'employer': 'Known GmbH', 'original_source_url': 'https://jobs.lever.co/known/bbb-222'},
            {'employer': 'Known Group', 'original_source_url': 'https://known.jobs.personio.de/job/9'},
            {'employer': 'Novel SE', 'original_source_url': 'https://jobs.lever.co/novel/ccc-333'},
            {'employer': 'Via Indeed', 'original_source_url': 'https://de.indeed.com/viewjob?jk=1'},
            {'employer': 'Thin', 'original_source_url': 'https://own.example.com/careers'}])
        res = run(reg, p)['classes']
        self.assertEqual(res.get('known-vacancy'), 1)
        self.assertEqual(res.get('new-vacancy-known-employer'), 1)
        self.assertEqual(res.get('new-tenant-known-employer'), 1)
        self.assertEqual(res.get('new-employer'), 2)
        self.assertEqual(res.get('excluded-host'), 1)

    def test_cross_session_rediscovery_is_known_vacancy(self):
        reg = self.reg()
        row = {'employer': 'Alfa AG', 'original_source_url': 'https://jobs.lever.co/alfa/abc-3'}
        run(reg, write(self.dir, [row], 'a.csv'), search='s1')
        res = run(reg, write(self.dir, [row, {'employer': 'Alfa AG', 'original_source_url': 'https://jobs.lever.co/alfa/abc-4'}], 'b.csv'), search='s2')
        self.assertEqual(res['classes'], {'known-vacancy': 1, 'new-vacancy-known-employer': 1})
        rep = dr.report(reg, batch=None)
        self.assertEqual(rep['vacancies']['new'], 2)
        self.assertEqual(rep['vacancies']['by_search'], {'s1': 1, 's2': 1})

    def test_import_never_authorizes_and_ignores_source_flag(self):
        reg = self.reg()
        p = write(self.dir, [{'employer': 'Alfa AG', 'original_source_url': 'https://alfa.softgarden.io/job/123'}])
        text = p.read_text().replace('inventory_url', 'inventory_url,pilot_authorized', 1)
        lines = text.splitlines()
        lines[1] += ',true'
        p.write_text('\n'.join(lines) + '\n')
        res = run(reg, p)
        self.assertEqual(reg['authorizations'], {})
        self.assertEqual(res['warnings'].get('authorization-ignored'), 1)
        listing, skipped = dr.export_pp16(reg, [], KN)
        self.assertEqual(listing['candidates'], [])

    def test_export_requires_explicit_review_and_gate(self):
        reg = self.reg()
        run(reg, write(self.dir, [{'employer': 'Alfa AG', 'original_source_url': 'https://alfa.softgarden.io/job/123'}]))
        tid = 'tenant:softgarden:alfa'
        self.assertIn(tid, reg['tenants'])
        good = {'tenant_id': tid, 'pilot_authorized': True, 'reviewed_on': '2026-12-15', 'reviewed_by': 'maintainer',
                'source': {'id': 'pilot-alfa', 'adapter': 'softgarden', 'employer': 'Alfa AG', 'enabled': False,
                           'career_url': 'https://alfa.softgarden.io/', 'allowed_hosts': ['alfa.softgarden.io'],
                           'access_review': 'allowed', 'permission_basis': 'public career page',
                           'review_notes': 'reviewed', 'reviewed_on': '2026-12-15'},
                'max_requests': 6, 'max_seconds': 60, 'max_bytes': 1000000}
        done, refused = dr.authorize(reg, [good, dict(good, tenant_id='tenant:nope'), dict(good, pilot_authorized='yes'),
                                           dict(good, reviewed_by='a@b.example')])
        self.assertEqual(done, [tid])
        self.assertEqual(len(refused), 3)
        listing, skipped = dr.export_pp16(reg, [], KN)
        self.assertEqual(len(listing['candidates']) + len(skipped), 1)
        # an open identity review blocks the export
        reg['review_queue']['r'] = {'reason': 'tenant-collision', 'entities': [tid], 'status': 'open'}
        listing, skipped = dr.export_pp16(reg, [], KN)
        self.assertEqual(listing['candidates'], [])
        self.assertEqual(skipped[0]['reason'], 'open-identity-review')

    def test_no_personal_data_and_no_network(self):
        reg = self.reg()
        p = write(self.dir, [{'employer': 'Alfa AG', 'title': 'write to jane@x.example or +49 30 1234 5678',
                              'original_source_url': 'https://jobs.lever.co/alfa/z-9'}])
        run(reg, p)
        self.assertNotIn('jane@x.example', json.dumps(reg))
        self.assertNotIn('1234 5678', json.dumps(reg))
        src = (ROOT / 'scripts/discovery_registry.py').read_text()
        for banned in ('import requests', 'urllib.request', 'http.client', 'socket', 'subprocess'):
            self.assertNotIn(banned, src)

    def test_compact_list_is_deterministic(self):
        reg = self.reg()
        run(reg, write(self.dir, [{'employer': 'Alfa AG', 'country': 'DE', 'original_source_url': 'https://jobs.lever.co/alfa/z-9'}]))
        a = dr.compact(reg, KN)
        self.assertEqual(a, dr.compact(copy.deepcopy(reg), KN))
        self.assertIn('Alfa AG', a)
        self.assertIn('lever:alfa', a)
        self.assertIn('known-group', a)


class RepoSafetyTests(unittest.TestCase):
    def test_registry_not_in_build_or_production_triggers(self):
        build = (ROOT / 'scripts/build.py').read_text()
        self.assertNotIn('discovery-registry', build)
        collect = (ROOT / '.github/workflows/collect.yml').read_text()
        self.assertNotIn('discovery-registry', collect)
        self.assertNotIn('scripts/discovery_registry', collect)
        self.assertFalse(str(dr.DEFAULT_DIR.relative_to(ROOT)).startswith(('data', 'src', 'collector', 'docs')))

    def test_committed_registry_loads(self):
        reg = dr.load_registry()
        self.assertEqual(reg['schema_version'], dr.SCHEMA_VERSION)

    def test_profile_targets_known_fields_only(self):
        dr.load_profile(ROOT / 'discovery-registry/profiles/pp13-germany.json')
        with self.assertRaises(ValueError):
            tmp = Path(tempfile.mkdtemp()) / 'p.json'
            tmp.write_text(json.dumps({'kind': 'csv', 'fields': {'pilot_authorized': 'x'}}))
            dr.load_profile(tmp)


EXCL = json.loads((ROOT / 'discovery-registry/excluded-hosts.json').read_text())['hosts']


class PP27Tests(unittest.TestCase):
    def test_exclusions_keep_their_exact_scope(self):
        hit = lambda h: dr.host_excluded(h, EXCL) is not None
        self.assertTrue(hit('careers.bat.com'))
        self.assertFalse(hit('www.bat.com'))
        self.assertTrue(hit('www.michaelpage.pl'))
        self.assertFalse(hit('www.michaelpage.com'))
        self.assertFalse(hit('www.randstad.com'))
        self.assertTrue(hit('www.randstad.cz'))
        self.assertTrue(hit('jobs.adecco.com'))
        self.assertFalse(hit('careers.kering.com'))
        self.assertFalse(hit('www.fuchs.com'))
        self.assertTrue(hit('acme.wd3.myworkdayjobs.com'))
        self.assertFalse(hit('acme.wd5.myworkdayjobs.com'))

    def test_sensitive_url_params_removed(self):
        u = dr.canon('https://jobs.example.com/p/1?token=abc&email=a@b.example&session=1&q=hr&x=' + 'A' * 40 + '#frag')
        self.assertEqual(u, 'https://jobs.example.com/p/1?q=hr')

    def test_stored_urls_are_sanitized(self):
        reg = dr.empty_registry()
        tmp = tempfile.mkdtemp()
        p = write(tmp, [{'employer': 'Alfa AG', 'original_source_url': 'https://jobs.lever.co/alfa/z-1?token=secret&utm_source=x'}])
        run(reg, p)
        self.assertNotIn('secret', json.dumps(reg))

    def test_external_dir_and_in_repo_guard(self):
        reg = dr.empty_registry()
        reg['companies']['company:x'] = {}
        with tempfile.TemporaryDirectory() as d:
            dr.save_registry(reg, d)
            self.assertEqual(dr.load_registry(d)['companies'], {'company:x': {}})
        with self.assertRaises(SystemExit):
            dr.save_registry(reg, dr.DEFAULT_DIR)
        with self.assertRaises(SystemExit):
            dr.save_registry(reg, ROOT / 'docs')

    def test_ephemeral_cli_writes_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            p = write(d, [{'employer': 'Alfa AG'}])
            before = (dr.DEFAULT_DIR / 'registry.json').read_text()
            prof = ROOT / 'discovery-registry/profiles/pp13-germany.json'
            dr.main(['--dir', d, 'import', str(p), '--profile', str(prof), '--search-id', 's', '--origin', 'o',
                     '--observed-on', '2026-12-15', '--ephemeral'])
            self.assertFalse((Path(d) / 'registry.json').exists())
            self.assertEqual(before, (dr.DEFAULT_DIR / 'registry.json').read_text())

    def test_queue_json_profile_with_nested_rows(self):
        prof = dr.load_profile(ROOT / 'discovery-registry/profiles/discovery-queue-json.json')
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / 'q.json'
            f.write_text(json.dumps({'candidates': [
                {'employer_name': 'Alfa AG', 'job_title': 'Praktikum HR', 'country_code': 'de',
                 'apply_url': 'https://jobs.lever.co/alfa/q-1', 'origin': 'eures-queue'}, 'junk']}))
            reg = dr.empty_registry()
            res = dr.import_file(reg, KN, f, prof, search_id='eures', origin='x', observed_on='2026-12-15')
        self.assertEqual(res['new_identities']['vacancies'], 1)
        self.assertEqual(next(iter(reg['vacancies'].values()))['first_origin'], 'eures-queue')
        self.assertEqual(reg['authorizations'], {})

    def test_real_profiles_load_and_gitignore_protects_private_data(self):
        for name in ('pp13-germany', 'cee-members', 'discovery-queue-json'):
            dr.load_profile(ROOT / ('discovery-registry/profiles/%s.json' % name))
        self.assertIn('discovery-registry/private/', (ROOT / '.gitignore').read_text())
        self.assertEqual(dr.load_registry()['companies'], {})


if __name__ == '__main__':
    unittest.main()
