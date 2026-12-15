"""Controlled hand-off from the discovery queue to the existing review tools.

discovery -> identity -> review queue -> PP-30 -> terms review -> PP-16 ->
exclusivity -> activation proposal. This module computes where a candidate
stands and prepares files for a person. It never grants, enables, visits,
publishes or starts anything.
"""
from __future__ import annotations

import json
from urllib.parse import urlsplit

from scripts.discovery_registry import host_excluded

from .queue import OPEN_STATES, explain

REGISTRY_FORMAT = 'source-discovery-queue/1'
STAGES = (
    ('discovery', 'vacancy already received by an authorised collection', 'HR internship evidence level 3 or 4'),
    ('identity', 'entity with evidence', 'no identity conflict, duplicate or documented exclusion'),
    ('review-queue', 'open state and official channel observed', 'maintainer accepts the candidate'),
    ('pp30-access-check', 'maintainer adds host and legal paths to the PP-30 manifest and approves it', 'robots.txt readable and candidate path allowed'),
    ('terms-review', 'PP-30 report available', 'maintainer records access_review, permission_basis, review_notes, reviewed_on'),
    ('pp16-technical-check', 'explicit registry authorization and PP-16 admission gate', 'complete inventory read within the budget'),
    ('exclusivity', 'PP-16 report available', 'at least one open HR internship not reconciled with the catalog'),
    ('activation-proposal', 'exclusive vacancy demonstrated', 'separate maintainer decision; the source stays disabled until then'),
)


def registry_rows(queue, limit=None):
    """Rows for ``discovery_registry.py import`` with the source-discovery-v1 profile."""
    rows = []
    for e in queue['entities']:
        if not e['queued']:
            continue
        site = next((s for s in e['sites'] if s.startswith('https://')), None)
        rows.append(dict(
            entity=e['key'], employer=e['names'][0] if e['names'] else None, country=e['countries'][0] if e['countries'] else None,
            inventory_url=site, observed_on=e['last_on'], first_observed_on=e['first_on'], qualification_state='to-verify',
            evidence='level %d, %d distinct HR vacancies, %d cycles' % (e['level'], len(e['hr_vacancies']), e['cycles']),
            discovery_class=e['class'], identity_level=e['match']['level'], identity_basis=e['match']['basis'],
            matched_company_ids=e['match']['company_ids'], channels=e['channels'], countries=e['countries'],
            state=e['state'], already_surfaced=e['already_surfaced'], why=explain(e)))
        if limit and len(rows) >= limit:
            break
    return dict(format=REGISTRY_FORMAT, as_of=queue['as_of'], note='Private working data. No entry is an authorization.', candidates=rows)


def pp30_drafts(queue, excluded=(), limit=6):
    """Draft entries with the PP-30 manifest fields. Always unreviewed; legal paths are left to the maintainer."""
    hosts, missing = [], []
    for e in queue['entities']:
        if not e['queued'] or e['class'] == 'identity-conflict':
            continue
        site = next((s for s in e['sites'] if s.startswith('https://')), None)
        if not site:
            missing.append(dict(entity=e['key'], reason='no HTTPS official page observed'))
            continue
        parts = urlsplit(site)
        if host_excluded(parts.hostname, excluded):
            continue
        hosts.append(dict(employer=e['names'][0] if e['names'] else None, host=parts.hostname, source_evidence=site,
                          candidate_paths=[parts.path or '/'], legal_document_paths=[], review_status='unreviewed',
                          approved_by=None, reviewed_on=None))
        if len(hosts) >= limit:
            break
    return dict(reviewed_on=None, note='Draft from PP-31 discovery. Nothing is authorised; the fixed PP-30 host allowlist must be extended by the maintainer.',
                hosts=hosts), missing


def stage(e, *, accepted=False, access=None, authorized=False, technical=None):
    """Current stage and the exact missing condition. Inputs are reports and decisions made elsewhere."""
    if e['level'] < 3:
        return 'discovery', 'no HR internship evidence yet'
    if e['blocked']:
        return 'identity', 'blocked: ' + e['blocked']['reason']
    if e['class'] in ('identity-conflict', 'duplicate', 'candidate-to-review') and not accepted:
        return 'identity', 'identity review required: ' + e['match']['basis']
    if e['state'] not in OPEN_STATES and not accepted:
        return 'review-queue', 'review closed: ' + str(e['state_reason'])
    if not accepted:
        return 'review-queue', 'maintainer decision'
    if not e['sites'] and not e['channels']:
        return 'review-queue', 'official channel still to be identified'
    if not access:
        return 'pp30-access-check', 'PP-30 report'
    if not authorized:
        return 'terms-review', 'maintainer terms review and explicit authorization'
    if not technical:
        return 'pp16-technical-check', 'PP-16 report'
    if not technical.get('potentially_exclusive'):
        return 'exclusivity', 'no vacancy outside the catalog demonstrated'
    return 'activation-proposal', 'separate maintainer authorization'


def dump(data):
    return json.dumps(data, indent=1, ensure_ascii=False, sort_keys=True) + '\n'
