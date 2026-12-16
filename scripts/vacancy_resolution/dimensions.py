"""Independent, conservative assessment of a lead. Never grants access."""
from datetime import date
from urllib.parse import urlsplit
from scripts.discovery_registry import ats_identity, canon
from scripts.candidate_verification import STAGING_ADAPTERS

QUEUES = ('vacancy-current-verification', 'inventory-qualification', 'access-review',
          'inactive-reassessment', 'closed', 'excluded', 'insufficient-evidence')


def assess(row, result, as_of, supported):
    claimed = row.get('classification', '').strip().lower()
    deadline = None
    try:
        deadline = date.fromisoformat(row.get('deadline', '')[:10])
    except (ValueError, TypeError):
        pass
    temporal = 'closed-reported' if claimed in ('closed', 'expired', 'closed_unavailable') else 'deadline-passed' if deadline and deadline < as_of else 'unknown'
    if temporal == 'unknown' and result['category'] == 'historical-closed':
        temporal = 'catalog-closed'
    if temporal == 'unknown' and result['category'] == 'existing-open':
        temporal = 'catalog-open-historical'
    declared = row.get('ats', '').strip()
    detected_set = set()
    for u in (row.get('official_vacancy_url'), row.get('official_careers_url'), row.get('inventory_url')):
        info = ats_identity(u) if u else None
        if not info or info['adapter'] == 'own-site': continue
        h = urlsplit(u).hostname or ''
        if info['adapter'] == 'access-review':
            if h.endswith('.smartrecruiters.com'): detected_set.add('smartrecruiters')
            elif h == 'jobs.ashbyhq.com': detected_set.add('ashby')
        elif info['adapter'] != 'unsupported-provider': detected_set.add(info['adapter'])
    detected = sorted(detected_set)
    compatible = sorted(set(detected) & supported)
    if compatible:
        compatibility = 'adapter-recognized'
    elif detected:
        compatibility = 'no-active-adapter-for-detected-provider'
    elif declared:
        compatibility = 'undetermined-declared-provider'
    else:
        compatibility = 'unknown'
    source = result['category'] if result['category'] in ('new-active-source', 'new-inactive-source', 'new-supported-ats', 'new-unsupported-ats') else 'unresolved-or-review'
    access_claim = row.get('access_review_status', '')
    blocked = result['category'] == 'excluded' or any(t in access_claim.lower() for t in ('not_approved', 'disallowed', 'unauthorized', 'excluded'))
    access = 'blocked-or-excluded' if blocked else 'review-required'
    closed = temporal in ('closed-reported', 'deadline-passed', 'catalog-closed')
    insufficient = not row.get('company') or not row.get('title') or not row.get('official_vacancy_url')
    queues = []
    if result['category'] == 'excluded': queues.append('excluded')
    else:
        if closed: queues.append('closed')
        elif insufficient: queues.append('insufficient-evidence')
        else: queues.append('vacancy-current-verification')
        if row.get('inventory_url') or row.get('official_careers_url'): queues.append('inventory-qualification')
        queues.append('access-review')
        if result['category'] == 'new-inactive-source': queues.append('inactive-reassessment')
    # Blocked sources can still provide historical closure, never a request to visit.
    if result['category'] == 'excluded' and closed: queues.append('closed')
    return dict(source_state=source, vacancy_identity=('certain-catalog-match' if len(result['catalog_exact_ids']) == 1 else 'ambiguous' if result['catalog_possible_ids'] or len(result['catalog_exact_ids']) > 1 or result['identity'].get('conflict') else 'unresolved'),
                temporal_state=temporal, student_evidence='declared-unverified' if row.get('student_evidence') else 'unknown',
                application_evidence='public-form-claimed' if claimed == 'verified_public_form' else 'declared-unverified' if row.get('application_evidence') else 'unknown',
                access_review=access, access_review_claim=access_claim, staging_admission='not-admitted',
                ats_declared=declared or None, ats_detected=detected, compatible_adapters=compatible, staging_adapter_candidates=sorted(set(detected) & set(STAGING_ADAPTERS)), adapter_compatibility=compatibility,
                queues=queues)


def vacancy_url(row):
    u = canon(row.get('official_vacancy_url'))
    if not u: return None
    p = urlsplit(u)
    # A home page or generic careers path is not a vacancy identifier.
    if p.path.rstrip('/').lower() in ('', '/careers', '/jobs', '/vacancies', '/vacatures', '/career', '/job-search') and not p.query:
        return None
    return u


def deduplicate(items):
    """Group same exact vacancy URL only when key fields do not disagree.

    Original rows and their conclusions stay in members; no weak name/title match
    merges records. Conflicts are kept as separate groups and flagged.
    """
    groups, by_url = [], {}
    fields = ('company', 'title', 'city', 'region', 'country', 'classification', 'deadline', 'original_job_id')
    for item in items:
        row = item['input']; url = vacancy_url(row)
        candidates = by_url.get(url, []) if url else []
        def compatible(g):
            # Missing fields are not evidence of agreement; require equal identifying and temporal fields.
            other = g['members'][0]['input']
            return all(row.get(k, '').strip().casefold() == other.get(k, '').strip().casefold() for k in fields)
        target = next((g for g in candidates if compatible(g)), None)
        if target is None:
            target = dict(group_id='g%04d' % (len(groups) + 1), members=[], conflict_with_input=bool(candidates))
            for g in candidates: g['conflict_with_input'] = True
            groups.append(target)
            if url: by_url.setdefault(url, []).append(target)
        target['members'].append(item)
    for g in groups:
        g['queues'] = sorted({q for x in g['members'] for q in x['dimensions']['queues']})
    # Conflicting observations for one URL cannot feed an apparently current queue.
    for siblings in by_url.values():
        if len(siblings) > 1 and any('closed' in g['queues'] or 'excluded' in g['queues'] for g in siblings):
            for g in siblings:
                g['queues'] = sorted((set(g['queues']) - {'vacancy-current-verification'}) | {'insufficient-evidence'})
    return groups
