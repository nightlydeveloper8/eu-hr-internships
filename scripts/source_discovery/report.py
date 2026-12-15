"""Maintainer reports: a detailed private one and an aggregate public one."""
from __future__ import annotations

from collections import Counter

from .handoff import STAGES, stage
from .queue import counts, explain

NEW_CLASSES = ('new-company',)


def public(queue, registry):
    """Aggregates only: no name, domain, tenant, vacancy id, title or URL."""
    rows = queue['entities']
    proven = [e for e in rows if e['level'] >= 3]
    queued = [e for e in rows if e['queued']]

    def providers(items):
        return {c.partition(':')[0] for e in items for c in e['channels']}
    return dict(
        as_of=queue['as_of'], **counts(queue), anonymous_vacancies=queue['anonymous_vacancies'],
        employers_with_hr_internship_evidence=len(proven),
        employers_with_confirmed_student_eligibility=sum(e['level'] == 4 for e in rows),
        new_with_evidence=sum(e['class'] in NEW_CLASSES for e in proven),
        blocked_with_evidence=sum(bool(e['blocked']) for e in proven),
        with_observed_domain=sum(bool(e['hosts']) for e in proven),
        with_supported_ats=sum(bool({c.partition(':')[0] for c in e['channels']} & registry.supported) for e in proven),
        with_unsupported_ats=sum(bool(e['channels']) and not {c.partition(':')[0] for c in e['channels']} & registry.supported for e in proven),
        ats_providers=sorted(providers(proven)),
        classes_with_evidence=dict(sorted(Counter(e['class'] for e in proven).items())),
        identity_with_evidence=dict(sorted(Counter(e['match']['level'] for e in proven).items())),
        queued_by_country=dict(sorted(Counter(c for e in queued for c in e['countries']).items())),
        queued_already_surfaced=sum(e['already_surfaced'] for e in queued),
        stages=dict(Counter(stage(e)[0] for e in rows)))


def public_markdown(p):
    lines = ['# Source discovery — aggregate report', '', 'As of %s. Aggregates only; no employer, domain or vacancy is named.' % p['as_of'], '',
             '| Question | Count |', '| --- | ---: |']
    for label, key in (('Employers observed', 'entities'), ('With HR internship evidence', 'employers_with_hr_internship_evidence'),
                       ('… and confirmed student eligibility', 'employers_with_confirmed_student_eligibility'),
                       ('… and no match in registry or aliases', 'new_with_evidence'), ('… and blocked by a documented exclusion or hold', 'blocked_with_evidence'),
                       ('… and an observed own domain', 'with_observed_domain'), ('… and an ATS already supported', 'with_supported_ats'),
                       ('Waiting for review', 'queued'), ('Vacancies without a declared employer', 'anonymous_vacancies')):
        lines.append('| %s | %d |' % (label, p[key]))
    lines += ['', '## Classes of employers with evidence', '', '| Class | Count |', '| --- | ---: |']
    lines += ['| %s | %d |' % kv for kv in p['classes_with_evidence'].items()]
    return '\n'.join(lines) + '\n'


def private_markdown(queue, registry, top=10):
    p = public(queue, registry)
    lines = [public_markdown(p).replace('aggregate report', 'PRIVATE detailed report').replace('Aggregates only; no employer, domain or vacancy is named.', 'Private working data: do not commit or upload.'),
             '## Next %d candidates' % top, '', 'Ordering is heuristic and uncalibrated. Expected benefits are hypotheses until PP-16 measures them.', '']
    for i, e in enumerate([e for e in queue['entities'] if e['queued']][:top], 1):
        name, missing = stage(e)
        lines += ['### %d. %s' % (i, ', '.join(e['names'][:3]) or e['key']),
                  '- Class `%s`, identity %s (%s), state %s%s' % (e['class'], e['match']['level'], e['match']['basis'], e['state'], ', already surfaced' if e['already_surfaced'] else ''),
                  '- Countries %s; domain %s; ATS %s' % (', '.join(e['countries']) or '?', ', '.join(e['hosts']) or 'not observed', ', '.join(e['channels']) or 'not observed'),
                  '- Seen %s to %s in %d cycles; %d distinct HR vacancies, %d ids already in the catalog' % (e['first_on'], e['last_on'], e['cycles'], len(e['hr_vacancies']), e['in_catalog']),
                  '- ' + explain(e), '- Stage `%s`; missing: %s' % (name, missing), '']
        lines += ['  - ' + h for h in e['match']['hints']]
    lines += ['## Stages', ''] + ['- `%s`: in: %s; out: %s' % s for s in STAGES]
    return '\n'.join(lines) + '\n'
