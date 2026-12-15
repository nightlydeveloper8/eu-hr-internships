import copy
import json
import unittest
from itertools import product
from pathlib import Path
from unittest.mock import patch

from collector.classify import italian_student_eligibility, student_eligibility_for_country
from collector.eligibility import (DETAIL_ADAPTERS, EXCERPT, assess, clauses, education_fields, enforced_scope, published_value,
                                   summary, validate_requirement)
from collector.pipeline import finalize, process_source
from scripts.eligibility_backtest import labelled, replay

ROOT = Path(__file__).resolve().parents[1]
ROWS = json.loads((ROOT / 'data/eligibility-evaluation.json').read_text())
STAMP = '2026-12-15T06:00:00+00:00'
ROLE = {'internship_type': 'internship'}
ADAPTERS = ('eures-search', 'jobtech-search', 'recruitee', 'personio-xml', 'greenhouse', 'lever', 'ashby', 'smartrecruiters', 'amazon-search', 'hlb-index', 'employer-index',
            'employer-sitemap', 'universal-employer', 'workable-public') + DETAIL_ADAPTERS


def record(title='HR intern', text='We offer a desk.', countries=('NL',), **extra):
    return dict(dict(source_id='s', external_id='1', employer='Acme', title=title, location='', text=text, url='https://x.example/job/1', apply_url='https://x.example/job/1', countries=list(countries),
                     city='X', country=None, language=None, published_at='2026-12-10', valid_through=None, employment='', work_mode=None, needs_page=False), **extra)


def run(adapter, *records, **source):
    source = dict(dict(id='s', employer='Acme', adapter=adapter, allowed_hosts=['x.example'], enabled=True), **source)
    with patch('collector.pipeline.collect', lambda *a, **k: copy.deepcopy(list(records))), patch('collector.pipeline.enrich', lambda r, *a, **k: r):
        return process_source(source, None, STAMP, verify=False)


class Labelled(unittest.TestCase):
    def test_every_scored_example(self):
        for row in ROWS:
            if row['group'] == 'ambiguous':
                continue
            got = assess(row['title'], row['text'], row['countries'])
            with self.subTest(title=row['title'], text=row['text'][:80]):
                self.assertEqual(got['state'], row['state'])
                self.assertEqual(got['level'], row.get('level', got['level']))

    def test_set_is_multilingual_and_has_both_sides(self):
        groups = {}
        for row in ROWS:
            groups.setdefault(row['group'], set()).update(row['countries'])
        self.assertGreaterEqual(len(groups['positive']), 8)
        self.assertGreaterEqual(len(groups['negative']), 10)
        score = labelled(ROWS)
        self.assertEqual(score['shared assessment']['wrong'], [])
        self.assertGreater(score['existing national rules on every adapter']['total']['false_positive'], 0)

    def test_labels_hold_no_contact_details(self):
        self.assertNotRegex(json.dumps(ROWS), r'[\w.+-]+@[\w-]+\.\w|https?://')


class Meaning(unittest.TestCase):
    def check(self, text, state, level=None, country='NL', title='HR stage'):
        got = assess(title, text, [country])
        self.assertEqual(got['state'], state, text)
        if level:
            self.assertEqual(got['level'], level, text)
        return got

    def test_internship_words_are_not_evidence(self):
        for title, country in (('HR Internship', 'IE'), ('Stage HR', 'IT'), ('Stage RH', 'FR'), ('HR stage', 'NL'), ('Praktikum HR', 'DE'), ('Prácticas RRHH', 'ES'), ('Staż HR', 'PL')):
            self.check('', 'not_stated', 'unspecified', country, title)

    def test_dutch_levels(self):
        self.check('Je volgt een hbo-opleiding HRM.', 'required', 'university')
        self.check('Je volgt een WO opleiding.', 'required', 'university')
        self.check('Je volgt een mbo- of hbo-opleiding.', 'required', 'university_and_vocational')
        self.check('Je volgt een mbo-opleiding niveau 4.', 'required', 'vocational_only')
        self.check('Je volgt een relevante opleiding.', 'required', 'unspecified')
        self.check('Voor mbo-studenten €300 per maand. Voor hbo-studenten €450 per maand.', 'admitted', 'university_and_vocational')

    def test_german_wo_is_not_a_dutch_degree(self):
        self.check('Wo du stehst, zählt: du bist immatrikuliert.', 'required', 'university', 'DE')
        self.assertEqual(assess('Praktikum', 'Wo arbeitest du?', ['DE'])['level'], 'unspecified')

    def test_vocational_only_is_not_published_as_confirmed(self):
        got = self.check('Je volgt een mbo-opleiding niveau 4 en zoekt een meewerkstage.', 'required', 'vocational_only')
        self.assertEqual(published_value(got), 'not_stated')

    def test_preference_alternative_and_negation(self):
        self.check('Eine Immatrikulation ist von Vorteil.', 'preferred', country='DE')
        self.check('Currently enrolled in a degree, ideally in HR.', 'required', 'university', 'IE')
        self.check('Laufendes oder abgeschlossenes Studium.', 'admitted', country='DE')
        self.check('Das Praktikum ist ohne Immatrikulation möglich.', 'not_stated', country='DE')
        self.check('Je volgt een hbo-opleiding. Uitsluitend voor pas afgestudeerden.', 'conflicting')

    def test_duties_about_other_students_are_not_requirements(self):
        for text, country in (('Du betreust unsere Werkstudenten und Studierenden.', 'DE'), ('Gestion des conventions de stage avec les écoles.', 'FR'),
                              ('Gestione dei tirocini curriculari e rapporti con le università.', 'IT'), ('Je begeleidt hbo-studenten.', 'NL'), ('You will support students enrolled in our programme.', 'IE')):
            self.check(text, 'not_stated', country=country, title='HR intern')

    def test_registration_is_not_enrolment(self):
        text = '- Binnen 2 minuten ben je ingeschreven - Geen cv of motivatie verplicht'
        self.assertEqual(student_eligibility_for_country('NL', 'Stagiair Recruitment', text), 'confirmed')
        self.check(text, 'not_stated')
        self.check('Are enrolled in “Categorie Protette” (L.68/99).', 'not_stated', country='IT')

    def test_countries_without_a_national_rule(self):
        got = self.check('Currently enrolled in a Master degree.', 'required', 'university', 'CH')
        self.assertIs(got['national_rule'], False)
        self.assertEqual(published_value(self.check('We offer a desk.', 'not_stated', country='DK')), 'not_stated')

    def test_several_countries(self):
        self.assertEqual(assess('HR intern', 'You are enrolled at a university.', ['DE', 'NL'])['state'], 'required')
        self.assertEqual(assess('HR-Praktikum Ausbildung', '', ['DE', 'CH'])['state'], 'conflicting')

    def test_structured_level_never_confirms_enrolment(self):
        got = assess('HR-stagiair', 'We offer a desk.', ['NL'], education=['HBO'])
        self.assertEqual((got['state'], got['level'], got['level_basis']), ('not_stated', 'university', 'structured'))
        self.assertEqual(assess('HR-stagiair', 'Je volgt een opleiding.', ['NL'], education=['HBO', 'WO'])['level'], 'university')


class Evidence(unittest.TestCase):
    def test_quotation_is_short_and_without_contacts(self):
        text = 'Wij bieden ' + 'veel ' * 120 + 'en je volgt een hbo-opleiding HRM, mail jan@acme.nl of bel +31 6 1234 5678 of https://acme.nl'
        got = assess('HR stage', text, ['NL'])
        self.assertLessEqual(len(got['evidence']), EXCERPT)
        self.assertNotRegex(got['evidence'], r'@|https?:|\d{4} ?\d{4}')
        self.assertIn('hbo-opleiding', got['evidence'])
        validate_requirement(got)
        named = assess('HR stage', 'Je volgt een hbo-opleiding, neem contact op met mevr. Jansen', ['NL'])
        self.assertEqual(named['state'], 'required')
        self.assertNotIn('evidence', named)

    def test_glued_bullets_are_split_and_dutch_compounds_are_not(self):
        self.assertIn('Je volgt een hbo- of wo-opleiding', clauses('Wie ben jij- Je volgt een hbo- of wo-opleiding- Je bent sociaal'))
        self.assertEqual(clauses('MBO 4/ HBO- opleiding'), ['MBO 4/ HBO- opleiding'])

    def test_invalid_public_values_are_rejected(self):
        good = assess('HR stage', 'Je volgt een hbo-opleiding.', ['NL'])
        for bad in (dict(good, state='maybe'), dict(good, level='phd'), dict(good, evidence='x' * 400), dict(good, evidence='mail a@b.nl')):
            with self.assertRaises(AssertionError):
                validate_requirement(bad)

    def test_education_fields(self):
        self.assertEqual(education_fields({'educationRequirements': ['HBO', 'WO']}), ['HBO', 'WO'])
        self.assertEqual(education_fields({'educationRequirements': {'credentialCategory': 'bachelor degree'}}), ['bachelor degree'])
        self.assertEqual(education_fields({'educationRequirements': 'x' * 500}), [])
        self.assertEqual(education_fields({}), [])


def scope_before(countries, record, role, source):
    """The adapter-gated chain that ran until this change, kept as the reference."""
    from collector.sf_rmk import student_scope
    countries = list(countries)
    if source['adapter'] in DETAIL_ADAPTERS:
        countries, _ = student_scope(countries, record, role)
        return countries, None if countries else 'student-eligibility-excluded', False
    if countries == ['IT']:
        out = italian_student_eligibility(record['title'], record['text']) == 'excluded'
        return ([], 'italian-student-eligibility-excluded', True) if out else (countries, None, False)
    if 'NO' in countries:
        if student_eligibility_for_country('NO', record['title'], record['text'], record['employment']) == 'excluded':
            countries.remove('NO')
        return countries, None if countries else 'student-eligibility-excluded', False
    if len(countries) == 1 and (source.get('agency_slug_country') == countries[0] or (countries[0] == 'FR' and source['adapter'] == 'employer-sitemap')):
        if student_eligibility_for_country(countries[0], record['title'], record['text'], record['employment']) == 'excluded':
            return [], 'student-eligibility-excluded', True
    return countries, None, False


class Perimeter(unittest.TestCase):
    def test_exclusions_are_identical_on_every_route(self):
        rows = json.loads((ROOT / 'data/evaluation.json').read_text())
        for row, adapter, agency in product(rows, ADAPTERS, (None, 'NL', 'ES')):
            if agency and adapter != 'employer-sitemap':
                continue
            source = dict(adapter=adapter, agency_slug_country=agency)
            for countries in ([row.get('student_country', 'IT')], ['NO'], ['DE', 'NO']):
                item = dict(title=row['title'], text=row.get('text', ''), employment=row.get('employment', ''))
                self.assertEqual(enforced_scope(list(countries), item, ROLE, source), scope_before(countries, item, ROLE, source), (adapter, countries, row['title']))

    def test_new_routes_observe_exclusions_without_dropping(self):
        item = record('Chargé de recrutement - Stage évolutif vers alternance H/F', 'Missions RH.', ['FR'])
        job = run('eures-search', item)['jobs'][0]
        self.assertEqual(job['student_requirement']['state'], 'excluded')
        self.assertNotIn('student_eligibility', job)
        part = run('employer-sitemap', item)
        self.assertEqual((part['jobs'], part['report']['candidate_filter_reasons']), ([], {'student-eligibility-excluded': 1}))

    def test_every_adapter_gets_the_same_assessment(self):
        item = record('HR stagiair', 'Je volgt een hbo-opleiding HRM.')
        seen = set()
        for adapter in ADAPTERS:
            part = run(adapter, item)
            self.assertEqual(part['report']['status'], 'ok', (adapter, part['report'].get('error')))
            job = part['jobs'][0]
            self.assertEqual(job['student_eligibility'], 'confirmed', adapter)
            self.assertEqual(part['report']['student_requirements'], dict(assessed=1, states={'required': 1}, levels={'university': 1}, exclusions_observed_only=0))
            seen.add(json.dumps({k: v for k, v in job['student_requirement'].items() if k != 'provenance'}, sort_keys=True))
            self.assertIn(job['student_requirement']['provenance'], ('feed', 'live'))
            self.assertNotIn('text', job)
        self.assertEqual(len(seen), 1)

    def test_structured_levels_reach_the_assessment(self):
        from collector.universal import job_from_json
        source = dict(id='s', employer='Acme', adapter='universal-employer', allowed_hosts=['x.example'])
        posting = dict(title='HR stagiair', description='Je volgt een opleiding.', educationRequirements=['Hbo'], jobLocation={'address': {'addressCountry': 'NL'}}, hiringOrganization={'name': 'Acme'})
        item = job_from_json(posting, 'https://x.example/job/1', source)
        self.assertEqual(item['education_levels'], ['Hbo'])
        self.assertEqual(run('recruitee', dict(record(), **item))['jobs'][0]['student_requirement']['level_basis'], 'structured')

    def test_verification_is_untouched(self):
        a = run('recruitee', record(text='Je volgt een hbo-opleiding.'))['jobs'][0]
        b = run('recruitee', record(text='Je krijgt een bureau.'))['jobs'][0]
        for key in ('status', 'verification', 'link_status', 'last_verified_at', 'apply_url', 'id'):
            self.assertEqual(a[key], b[key])
        self.assertEqual(a['status'], 'unverified')

    def test_published_catalog_keeps_ids_and_counts(self):
        import tempfile
        source = dict(id='s', employer='Acme', adapter='recruitee', allowed_hosts=['x.example'], enabled=True)
        part = run('recruitee', record('HR stagiair', 'Je volgt een hbo-opleiding HRM.'))
        with tempfile.TemporaryDirectory() as folder:
            result, coverage = finalize([source], [source], {'jobs': copy.deepcopy(part['jobs'])}, {'sources': []}, [part], STAMP, Path(folder))
        self.assertEqual([j['id'] for j in result['jobs']], [j['id'] for j in part['jobs']])
        self.assertIn('student_requirements', coverage['quality'])
        self.assertEqual(summary(result['jobs'])['assessed'], 1)


class Replay(unittest.TestCase):
    def test_earlier_confirmation_from_full_text_is_kept(self):
        jobs = [dict(id='a', status='open', title='HR stage', countries=['NL'], source_id='s', source_type='recruitee', student_eligibility='confirmed'),
                dict(id='b', status='open', title='HR stage', countries=['NL'], source_id='s', source_type='recruitee', enrollment='Je volgt een hbo-opleiding.')]
        got = replay(jobs, {})
        self.assertEqual(got['after'], {'confirmed': 2})
        self.assertEqual(got['earlier_confirmations_contradicted'], [])


if __name__ == '__main__':
    unittest.main()
