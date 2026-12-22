"""Why student eligibility is missing, what stored evidence supports, and data anomalies. Read-only."""
from __future__ import annotations

import re
from collections import Counter

from collector.classify import LOCAL_STUDENT_RULES, explicitly_admits_enrolled_students, fold, student_eligibility_for_country

from .history import days_between, direct
from .overlap import places

DETAIL_FAMILIES = ('sf-rmk', 'sitemap-jobposting', 'workday', 'traffit', 'softgarden', 'homerun', 'teamtailor',
                   'watched-vacancy')
UNIVERSITY = re.compile(r'\b(?:hbo|wo|universit\w*|hochschul\w*|fachhochschul\w*|bachelor\w*|master\w*|studium|studierende\w*|laurea\w*|grado universitario|ecole|immatrikul\w*)\b')
VOCATIONAL = re.compile(r'\bmbo\b')


def rule_exists(job):
    return len(job['countries']) == 1 and (job['countries'][0] == 'IT' or job['countries'][0] in LOCAL_STUDENT_RULES)


def branch(job, source):
    """The pipeline branch that decides whether eligibility is computed for this record."""
    adapter, countries = source.get('adapter') or job['source_type'], job['countries']
    if adapter in DETAIL_FAMILIES:
        return 'computed: sitemap and feed detail family'
    if countries == ['IT']:
        return 'computed: Italian rule'
    if 'NO' in countries:
        return 'computed: Norwegian rule'
    if rule_exists(job) and (source.get('agency_slug_country') == countries[0] or (countries[0] == 'FR' and adapter == 'employer-sitemap')):
        return 'computed: agency or French sitemap rule'
    return 'not computed: country rule exists' if rule_exists(job) else 'not computed: no country rule or several countries'


def stored_evidence(job):
    """Re-read the stored enrolment sentence with the existing rules. Never upgrades silence."""
    excerpt = job.get('enrollment') or ''
    if len(job['countries']) != 1:
        return 'several countries'
    verdict = student_eligibility_for_country(job['countries'][0], job['title'], excerpt, '')
    if verdict == 'excluded':
        return 'excluded by title or excerpt'
    if not excerpt:
        return 'no stored evidence'
    if verdict == 'confirmed' or explicitly_admits_enrolled_students(excerpt):
        return 'enrolment confirmed'
    return 'excerpt not decisive'


def study_level(job):
    text = fold(job.get('enrollment') or '')
    if UNIVERSITY.search(text):
        return 'university named'
    return 'vocational only' if VOCATIONAL.search(text) else 'level not named' if text else 'no excerpt'


def eligibility(jobs, sources, exclusive):
    rows = [j for j in jobs.values() if j['status'] == 'open']
    missing = [j for j in rows if not j.get('student_eligibility')]
    evidence = {j['id']: stored_evidence(j) for j in missing}
    confirmed = {j['id'] for j in rows if j.get('student_eligibility') == 'confirmed'}
    offline = confirmed | {i for i, v in evidence.items() if v == 'enrolment confirmed'}
    explicit = {j['id'] for j in rows if (j.get('language_requirements') or {}).get('requirements_status') == 'explicit'}
    proof = {j['id'] for j in rows if direct(j)}
    only = {j['id'] for j in rows if j['id'] in exclusive}

    def funnel(student):
        steps, current = [], {j['id'] for j in rows if j['internship_type'] == 'internship'}
        steps.append(('open HR internship', len(current)))
        for name, part in (('student enrolment confirmed', student), ('direct application', proof), ('explicit language requirement', explicit), ('exclusive opportunity', only)):
            current = current & part
            steps.append((name, len(current)))
        pairs = {'confirmed and direct': len(student & proof), 'confirmed and explicit language': len(student & explicit), 'confirmed and exclusive': len(student & only),
                 'direct and explicit language': len(proof & explicit), 'direct and exclusive': len(proof & only)}
        return dict(cumulative=steps, pairs=pairs)
    return dict(
        open=len(rows), field=dict(Counter(str(j.get('student_eligibility')) for j in rows)), direct_field=dict(Counter(str(j.get('student_eligibility')) for j in rows if j['id'] in proof)),
        branches=dict(Counter(branch(j, sources.get(j['source_id'], {})) + ' / ' + str(j.get('student_eligibility')) for j in rows)),
        missing_by_country=dict(Counter('+'.join(j['countries']) for j in missing).most_common()), stored_evidence=dict(Counter(evidence.values())),
        direct_stored_evidence=dict(Counter(evidence[i] for i in proof if i in evidence)), study_level_of_confirmable=dict(Counter(study_level(j) for j in missing if evidence[j['id']] == 'enrolment confirmed')),
        catalog=funnel(confirmed), with_stored_evidence=funnel(offline))


def anomalies(jobs, value, sources, day):
    rows = [j for j in jobs.values() if j['status'] == 'open']
    rel, out = value['relations'], Counter()
    ages = []
    for j in rows:
        text = str(j.get('published_at') or '')
        if not re.match(r'^\d{4}-\d{2}-\d{2}', text):
            out['publication date missing or not ISO'] += 1
        else:
            ages.append((days_between(text[:10], day), j['source_id']))
    out['published more than 90 days ago'] = sum(a > 90 for a, _ in ages)
    out['published more than 180 days ago'] = sum(a > 180 for a, _ in ages)
    out['same source, title and city under two ids'] = len(rel['repost'])
    out['probable copies open in two sources'] = len(rel['probable'])
    out['open although the existing country rule would exclude it'] = sum(not j.get('student_eligibility') and stored_evidence(j) == 'excluded by title or excerpt' for j in rows)
    out['open without any city'] = sum(not places(j) for j in rows)
    hosts = Counter(h for s in sources.values() if s.get('enabled') for h in (s.get('allowed_hosts') or ()))
    out['hosts read by more than one active source'] = sum(n > 1 for n in hosts.values())
    old = Counter(s for a, s in ages if a > 90)
    return dict(counts=dict(out), old_listings_by_source=dict(old.most_common(8)))


def reservoir(ledger):
    """Listings still returned by their source but without accepted evidence. Leads, not openings."""
    latest = {s: runs[-1][0][:10] for s, runs in ledger.by_source.items()}
    rows = [j for j in ledger.last.values() if j['status'] == 'unverified' and j['source_id'] in latest]
    today = [j for j in rows if j['last_seen_at'][:10] == latest[j['source_id']] == ledger.last_day]
    slow = [j for j in rows if ledger.sources.get(j['source_id'], {}).get('slow_collection_lane') and not j.get('last_verified_at')]
    reason = lambda j: re.sub(r'\d{3,}|https?://\S+', '…', str((j.get('verification') or {}).get('reason')))[:80]
    return dict(unverified=len([j for j in ledger.last.values() if j['status'] == 'unverified']), returned_on_last_day=len(today), reasons=dict(Counter(map(reason, today)).most_common(8)),
                by_source=dict(Counter(j['source_id'] for j in today).most_common(8)), slow_lane_never_verified=len(slow), slow_lane_published_within_180_days=sum(
                    bool(re.match(r'^\d{4}-\d{2}-\d{2}', str(j.get('published_at') or ''))) and days_between(j['published_at'][:10], ledger.last_day) <= 180 for j in slow))
