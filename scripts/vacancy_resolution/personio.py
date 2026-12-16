"""Read-only Personio identity hints; host aliases require independent review."""
from urllib.parse import parse_qsl, urlsplit
import re
from scripts.source_discovery.identity import loose_name

HOST = re.compile(r'^([a-z0-9](?:[a-z0-9-]*[a-z0-9])?)\.jobs\.personio\.(de|com)$')
PATH = re.compile(r'^/job/([0-9]+)/?$')
LANG = re.compile(r'^[A-Za-z]{2}(?:[-_][A-Za-z]{2})?$')


def parse(url, *, job=True):
    if not isinstance(url, str) or not url or url != url.strip() or any(ord(c) < 33 for c in url): return None
    try:
        p = urlsplit(url)
        if p.scheme != 'https' or not p.hostname or p.username or p.password or p.port is not None or p.fragment: return None
        match = HOST.fullmatch(p.hostname.lower())
        if not match or p.netloc.lower() != p.hostname.lower(): return None
        q = parse_qsl(p.query, keep_blank_values=True, strict_parsing=True) if p.query else []
        if len(q) > 1 or any(k.lower() != 'language' or not LANG.fullmatch(v) for k, v in q): return None
        path = PATH.fullmatch(p.path)
        if job and not path: return None
        if not job and p.path not in ('', '/'): return None
        return dict(tenant=match.group(1), host=p.hostname.lower(), job_id=path.group(1) if path else None, family='personio')
    except (ValueError, TypeError): return None


def reconcile(row, companies, sources, jobs):
    """Produce evidence and candidates, never transfer access between hosts.

    Cross-host equality of tenant label and numeric ID is a strong *hint*, not
    proof of a shared namespace. Nothing in the input can approve an alias.
    """
    parsed = parse(row.get('official_vacancy_url'))
    result = dict(state='not-personio-or-invalid', tenant=None, job_id=None,
                  company_candidates=[], source_candidates=[], company_evidence_matches=[],
                  possible_catalog_ids=[], exact_catalog_ids=[], activation_hold=False, registered_source_enabled=None)
    if not parsed: return result
    result.update(state='unresolved', tenant=parsed['tenant'], job_id=parsed['job_id'])
    original = str(row.get('original_job_id') or '').strip()
    if original and original != parsed['job_id']:
        result['state'] = 'conflicting-original-id'; return result
    matching, tenant_owners = [], set()
    for c in companies:
        names = [c.get('name')] + list(c.get('aliases') or [])
        name_matches = bool(row.get('company')) and loose_name(row['company']) in {loose_name(n) for n in names if n}
        for sid in c.get('source_ids') or []:
            source = sources.get(sid)
            if not source or source.get('adapter') != 'personio-xml': continue
            board = parse(source.get('career_url'), job=False)
            if not board or board['tenant'] != parsed['tenant']: continue
            tenant_owners.add(c['id'])
            if name_matches: matching.append((c,source,board))
    ids = {c['id'] for c,_,_ in matching}; sids = {s['id'] for _,s,_ in matching}
    result['company_candidates'] = sorted(ids); result['source_candidates'] = sorted(sids)
    result['activation_hold'] = any(bool(c.get('collection_activation_hold') or s.get('collection_activation_hold')) for c,s,_ in matching)
    if len(tenant_owners) > 1 or len(ids) > 1 or len(sids) > 1:
        result['state'] = 'ambiguous-tenant-or-company'; return result
    if not matching:
        result['state'] = 'tenant-owner-name-conflict' if tenant_owners and row.get('company') else 'unresolved'; return result
    company, source, board = matching[0]
    result['activation_hold'] = bool(company.get('collection_activation_hold') or source.get('collection_activation_hold'))
    result['registered_source_enabled'] = source.get('enabled') is True
    result['registered_host'] = board['host']
    result['host_relationship'] = 'same-host' if board['host'] == parsed['host'] else 'unverified-cross-host'
    evidence = parse(company.get('evidence_url'))
    if evidence and evidence['tenant'] == parsed['tenant'] and evidence['job_id'] == parsed['job_id']:
        result['company_evidence_matches'] = [dict(company_id=company['id'], host=evidence['host'], identity='same-host' if evidence['host'] == parsed['host'] else 'possible-cross-host')]
    for j in jobs:
        jp = parse(j.get('url'))
        if j.get('source_id') != source['id'] or not jp or jp['tenant'] != parsed['tenant'] or jp['job_id'] != parsed['job_id']: continue
        if jp['host'] == parsed['host']: result['exact_catalog_ids'].append(j['id'])
        else: result['possible_catalog_ids'].append(j['id'])
    result['exact_catalog_ids'].sort(); result['possible_catalog_ids'].sort()
    result['state'] = 'same-host' if board['host'] == parsed['host'] else 'probable-cross-host'
    return result
