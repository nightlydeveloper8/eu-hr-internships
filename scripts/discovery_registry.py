"""Persistent, offline discovery registry (PP-24).

Keeps what manual and AI discovery sessions found, so later sessions stop
rediscovering the same employers, ATS tenants and vacancies. It is separate
from the public catalog and from the production source registry and never
writes to either. Import is offline (no network), deterministic and
idempotent. Import never grants an authorization: only ``authorize`` with an
explicit reviewed file does, and ``export-pp16`` re-checks each entry with the
PP-16 admission gate (scripts/candidate_verification.admit).

Reused, not reimplemented: collector.classify.canonical_url/fold,
collector.ats_channel_discovery.identify_channel/safe_url and the PP-16 gate.
Standard library only. Data lives in discovery-registry/, which the Cloudflare
build (src/ + data/) never copies and no production workflow watches.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from collector.ats_channel_discovery import identify_channel, safe_url  # noqa: E402
from collector.classify import COUNTRIES, canonical_url, fold  # noqa: E402

DEFAULT_DIR = ROOT / 'discovery-registry'
SCHEMA_VERSION = 1
KINDS = ('company', 'inventory', 'vacancy')
OPEN_STATES = ('open', 'closed', 'historical', 'unknown')
APPLICATION_STATES = ('verified', 'not-verified', 'unknown')
QUALIFICATION_STATES = ('new', 'to-verify', 'reviewed', 'excluded')
REVIEW_STATES = ('unknown', 'allowed', 'disallowed', 'unreadable')
CLASSES = ('known-vacancy', 'new-vacancy-known-employer', 'new-tenant-known-employer',
           'new-employer', 'excluded-host', 'candidate-to-verify',
           'known-inventory', 'known-employer')
LEGAL = {'gmbh', 'mbh', 'ag', 'se', 'kg', 'co', 'ug', 'ev', 'bv', 'nv', 'sa', 'sas', 'sarl', 'srl', 'spa',
         'ltd', 'llc', 'inc', 'plc', 'oy', 'ab', 'as', 'zoo', 'sp', 'kgaa', 'gbr', 'ohg', 'cv', 'vof'}
MISSING = {'', 'n/a', 'na', 'none', 'null', 'not shown', 'not found', 'not located', 'not identified',
           'non dimostrato', 'unknown', '-'}
SENSITIVE_PARAMS = {'token', 'access_token', 'id_token', 'refresh_token', 'auth', 'authorization', 'key', 'apikey',
                    'api_key', 'session', 'sessionid', 'sid', 'jsessionid', 'password', 'pwd', 'secret', 'signature', 'sig',
                    'code', 'email', 'mail', 'phone', 'user', 'username', 'uid', 'candidate', 'applicant', 'otp', 'jwt'}
MIRROR_PARAMS = {'l', 'lang', 'locale', 'language', 'ref', 'source', 'src', 'jid_source'}
FIELDS = ('employer', 'title', 'country', 'city', 'url', 'inventory_url', 'ats', 'ats_id', 'ats_namespace',
          'observed_on', 'hr_evidence', 'open_state', 'application_state', 'terms_review', 'robots_review',
          'exclusion_reason', 'qualification_state', 'search_id', 'origin', 'record_kind', 'alias')
PRIVATE = re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+|\+?\d[\d ()/.-]{7,}\d')
TOKENISH = re.compile(r'^(?:[A-Za-z0-9_-]{32,}|eyJ[\w-]+\.[\w-]+\.[\w-]+)$')
DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')


def sha(*parts, n=16):
    h = hashlib.sha256()
    for part in parts:
        h.update(part if isinstance(part, bytes) else str(part).encode())
        h.update(b'\0')
    return h.hexdigest()[:n]


def scrub(text):
    """Free text keeps no personal data: e-mails and phone numbers are removed."""
    return PRIVATE.sub('[removed]', str(text))[:300]


def name_key(name):
    tokens = [t for t in re.sub(r'[^a-z0-9]+', ' ', fold(str(name)).replace('&', ' and ')).split() if t]
    kept = [t for t in tokens if t not in LEGAL]
    return '-'.join(kept or tokens)


def canon(url):
    """Canonical URL: collector rules plus language/mirror parameters."""
    if not isinstance(url, str) or not safe_url(url):
        return None
    try:
        p = urlsplit(canonical_url(url.strip()))
    except ValueError:
        return None
    query = [(k, v) for k, v in parse_qsl(p.query) if k.lower() not in MIRROR_PARAMS and k.lower() not in SENSITIVE_PARAMS
             and not PRIVATE.search(v) and not TOKENISH.search(v)]
    return urlunsplit(('https', p.netloc, p.path, urlencode(sorted(query)), ''))


def ats_identity(url):
    """Tenant namespace and vacancy id from a public URL pattern; never fetched."""
    p = safe_url(url) if isinstance(url, str) else None
    if not p:
        return None
    host, segs = p.hostname.lower(), [s for s in p.path.split('/') if s]
    found = identify_channel(url)
    if found:
        ns, vid = found['channel_key'], None
        if found['adapter'] == 'greenhouse' and 'jobs' in segs[1:2] and len(segs) > 2:
            vid = segs[2]
        elif found['adapter'] == 'lever' and len(segs) > 1:
            vid = segs[1]
        elif found['adapter'] == 'personio-xml' and segs[:1] == ['job'] and len(segs) > 1:
            vid = segs[1]
        elif found['adapter'] == 'recruitee' and segs[:1] == ['o'] and len(segs) > 1:
            vid = segs[1]
        return dict(adapter=found['adapter'], tenant=found['tenant'], ns=ns, vid=vid, host=host)
    m = re.fullmatch(r'([a-z0-9-]+)\.(?:softgarden\.io|career\.softgarden\.de)', host)
    if m:
        return dict(adapter='softgarden', tenant=m.group(1), ns='softgarden:' + m.group(1),
                    vid=segs[1] if segs[:1] == ['job'] and len(segs) > 1 and segs[1].isdigit() else None, host=host)
    if host == 'join.com' and segs[:1] == ['companies'] and len(segs) > 1:
        m = re.match(r'(\d+)-', segs[2]) if len(segs) > 2 else None
        return dict(adapter='join', tenant=segs[1].lower(), ns='join:' + segs[1].lower(),
                    vid=m.group(1) if m else None, host=host)
    if host in ('jobs.smartrecruiters.com', 'careers.smartrecruiters.com') and segs:
        m = re.match(r'(\d+)', segs[1]) if len(segs) > 1 else None
        return dict(adapter='smartrecruiters', tenant=segs[0].lower(), ns='smartrecruiters:' + segs[0].lower(),
                    vid=m.group(1) if m else None, host=host)
    m = re.fullmatch(r'([a-z0-9-]+)\.teamtailor\.com', host)
    if m and m.group(1) not in ('www', 'app'):
        mm = re.match(r'(\d+)-', segs[1]) if segs[:1] == ['jobs'] and len(segs) > 1 else None
        return dict(adapter='teamtailor', tenant=m.group(1), ns='teamtailor:' + m.group(1),
                    vid=mm.group(1) if mm else None, host=host)
    m = re.fullmatch(r'([a-z0-9-]+)\.wd\d+\.myworkdayjobs\.com', host)
    if m:
        mm = re.search(r'_([A-Za-z0-9-]+)$', segs[-1]) if segs else None
        return dict(adapter='workday', tenant=m.group(1), ns='workday:' + host,
                    vid=mm.group(1) if mm else None, host=host)
    return dict(adapter='own-site', tenant=host, ns='host:' + host, vid=None, host=host)


def host_excluded(host, excluded):
    host = (host or '').lower()
    for item in excluded:
        suffix = item['host'].lower()
        if host == suffix or host.endswith('.' + suffix):
            return item
    return None


class Knowledge:
    """Read-only view of what production already knows (catalog, sources, companies)."""

    def __init__(self, catalog_jobs=(), sources=(), companies=(), excluded=()):
        self.excluded = list(excluded)
        self.employers, self.tenants, self.hosts, self.vacancy_keys = {}, set(), set(), set()
        self.employer_countries = {}
        for job in catalog_jobs:
            key = name_key(job.get('employer', ''))
            if key:
                self.employers.setdefault(key, 'catalog')
                self.employer_countries.setdefault(key, set()).update(job.get('countries') or [job.get('country')])
            self._vacancy(job.get('url'))
        for s in sources:
            key = name_key(s.get('employer', ''))
            if key:
                self.employers.setdefault(key, 'sources')
            for url in [s.get('career_url')]:
                ident = ats_identity(url) if url else None
                if ident:
                    self.tenants.add(ident['ns'])
            self.hosts.update(h.lower() for h in s.get('allowed_hosts') or [])
        for c in companies:
            for name in [c.get('name')] + list(c.get('aliases') or []):
                key = name_key(name or '')
                if key:
                    self.employers.setdefault(key, 'companies')
            for url in (c.get('website_url'), c.get('career_url')):
                ident = ats_identity(url) if url else None
                if ident:
                    self.tenants.add(ident['ns'])

    def _vacancy(self, url):
        canonical = canon(url) if url else None
        if canonical:
            self.vacancy_keys.add('url:' + canonical)
            ident = ats_identity(canonical)
            if ident and ident['vid']:
                self.vacancy_keys.add('id:%s:%s' % (ident['ns'], ident['vid']))

    @classmethod
    def load(cls, root=ROOT, directory=DEFAULT_DIR):
        def read(path, default):
            return json.loads(path.read_text()) if path.exists() else default
        local = Path(directory) / 'excluded-hosts.json'
        excl = read(local if local.exists() else DEFAULT_DIR / 'excluded-hosts.json', {'hosts': []})['hosts']
        return cls(read(root / 'data/catalog.json', {}).get('jobs', []), read(root / 'data/sources.json', []),
                   read(root / 'data/companies.json', []), excl)


def empty_registry():
    return dict(schema_version=SCHEMA_VERSION, imports={}, companies={}, tenants={}, inventories={},
                vacancies={}, observations={}, review_queue={}, authorizations={}, hosts={})


def load_registry(directory=DEFAULT_DIR):
    path = Path(directory) / 'registry.json'
    reg = json.loads(path.read_text()) if path.exists() else empty_registry()
    reg.setdefault('hosts', {})
    if reg.get('schema_version') != SCHEMA_VERSION:
        raise SystemExit('Unsupported registry schema_version')
    return reg


def save_registry(reg, directory=DEFAULT_DIR, allow_in_repo=False):
    inside = ROOT in Path(directory).resolve().parents or Path(directory).resolve() == ROOT
    if inside and Path(directory).resolve() != DEFAULT_DIR.resolve() and not allow_in_repo:
        raise SystemExit('Refusing to write registry data inside the repository: use an external --dir')
    if inside and Path(directory).resolve() == DEFAULT_DIR.resolve() and reg != empty_registry() and not allow_in_repo:
        raise SystemExit('Refusing to write non-empty registry data into the committed directory: use an external --dir')
    path = Path(directory) / 'registry.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(reg, ensure_ascii=False, indent=1, sort_keys=True) + '\n')


# ---------------------------------------------------------------- import

def load_profile(path):
    profile = json.loads(Path(path).read_text())
    if profile.get('kind') not in ('csv', 'json') or not isinstance(profile.get('fields'), dict):
        raise ValueError('Profile needs kind csv|json and a fields mapping')
    unknown = set(profile['fields']) - set(FIELDS)
    if unknown:
        raise ValueError('Unknown target fields: ' + ', '.join(sorted(unknown)))
    return profile


def read_rows(path, profile):
    raw = Path(path).read_bytes()
    if profile['kind'] == 'csv':
        text = raw.decode('utf-8-sig').splitlines()
        return list(csv.DictReader(text)), raw
    data = json.loads(raw)
    for key in profile.get('json_path', []):
        data = data[key]
    if not isinstance(data, list):
        raise ValueError('JSON input must resolve to a list of objects')
    return [r for r in data if isinstance(r, dict)], raw


def pick(row, spec):
    for column in [spec] if isinstance(spec, str) else spec:
        value = row.get(column)
        if value is not None and str(value).strip().lower() not in MISSING:
            return str(value).strip()
    return None


def map_value(profile, field, value):
    mapping = profile.get('value_maps', {}).get(field)
    if not mapping or value is None:
        return value
    low = value.lower()
    for source, target in mapping.items():
        if low == source.lower() or low.startswith(source.lower()):
            return target
    return None


def map_row(row, profile, defaults):
    """Return (record, warnings, reject_reason). Nothing is invented."""
    rec, warnings = dict(profile.get('constants', {})), []
    for target, spec in profile['fields'].items():
        value = pick(row, spec)
        mapped = map_value(profile, target, value)
        if value is not None and mapped is None:
            warnings.append('unmapped-' + target)
        if mapped is not None:
            rec[target] = mapped
    for key in ('observed_on', 'search_id', 'origin'):
        rec.setdefault(key, defaults.get(key))
    if not rec.get('observed_on') or not DATE.match(rec['observed_on']):
        return None, warnings, 'invalid-observed-on'
    for field, allowed in (('open_state', OPEN_STATES), ('application_state', APPLICATION_STATES),
                           ('qualification_state', QUALIFICATION_STATES), ('terms_review', REVIEW_STATES),
                           ('robots_review', REVIEW_STATES)):
        if rec.get(field) not in allowed:
            if rec.get(field):
                warnings.append('invalid-' + field)
            rec[field] = {'qualification_state': 'new'}.get(field, 'unknown')
    if rec.get('country') and rec['country'].upper() not in COUNTRIES:
        warnings.append('unknown-country')
        rec.pop('country')
    elif rec.get('country'):
        rec['country'] = rec['country'].upper()
    for field in ('url', 'inventory_url'):
        if rec.get(field):
            c = canon(rec[field])
            if not c:
                if not rec.get('employer'):
                    return None, warnings, 'invalid-' + field.replace('_', '-')
                warnings.append('invalid-%s-dropped' % field.replace('_', '-'))
                rec.pop(field)
                continue
            rec[field + '_canonical'] = c
    kind = rec.get('record_kind') or 'auto'
    if kind == 'auto':
        ident = ats_identity(rec['url']) if rec.get('url') else None
        kind = 'vacancy' if (rec.get('ats_id') or (ident and ident['vid'])) else ('inventory' if rec.get('url') or rec.get('inventory_url') else 'company')
    if kind not in KINDS:
        return None, warnings, 'invalid-record-kind'
    rec['record_kind'] = kind
    if not rec.get('employer') and not rec.get('url'):
        return None, warnings, 'missing-employer-and-url'
    if kind == 'vacancy' and not (rec.get('url') or (rec.get('ats_id') and rec.get('employer'))):
        return None, warnings, 'vacancy-without-url-or-id'
    for field in ('title', 'employer', 'city', 'alias', 'hr_evidence', 'exclusion_reason'):
        if rec.get(field):
            rec[field] = scrub(rec[field])
    # A source-supplied authorization flag is data, never a grant.
    if any(str(row.get(k, '')).strip().lower() in ('true', '1', 'yes') for k in ('pilot_authorized', 'authorized')):
        warnings.append('authorization-ignored')
    return rec, warnings, None


def classify(rec, ident, kn, reg, company_id):
    """Deterministic class of a record against production knowledge and the registry."""
    host = ident['host'] if ident else None
    if host and host_excluded(host, kn.excluded):
        return 'excluded-host', 'host excluded'
    if rec.get('employer') and host_excluded(urlsplit(rec.get('inventory_url') or 'https://x.invalid').hostname, kn.excluded):
        return 'excluded-host', 'inventory host excluded'
    if not rec.get('employer') or (rec['record_kind'] == 'vacancy' and not rec.get('url') and not (rec.get('ats_id') and rec.get('ats_namespace'))):
        return 'candidate-to-verify', 'insufficient identity'
    key = name_key(rec['employer'])
    employer_known = key in kn.employers or ('company:' + key) in reg['companies']
    tenant_known = bool(ident) and (ident['ns'] in kn.tenants or ('tenant:' + ident['ns']) in reg['tenants']
                                    or (ident['adapter'] == 'own-site' and (ident['host'] in kn.hosts or ident['host'] in reg.get('hosts', {}))))
    if rec['record_kind'] == 'company':
        return ('known-employer', 'known') if employer_known else ('new-employer', 'unknown employer')
    if rec['record_kind'] == 'vacancy':
        keys = set()
        if rec.get('url_canonical'):
            keys.add('url:' + rec['url_canonical'])
        if ident and (rec.get('ats_id') or ident['vid']):
            keys.add('id:%s:%s' % (ident['ns'], rec.get('ats_id') or ident['vid']))
        if keys & kn.vacancy_keys:
            return 'known-vacancy', 'catalog'
        if any(k in reg['vacancies'].get(v, {}).get('keys', []) for k in keys for v in [vacancy_id(rec, ident)]):
            return 'known-vacancy', 'registry'
    if not employer_known:
        return 'new-employer', 'unknown employer'
    if rec['record_kind'] == 'inventory' and tenant_known:
        return 'known-inventory', 'known tenant'
    return ('new-vacancy-known-employer', 'known tenant') if tenant_known else ('new-tenant-known-employer', 'tenant not known')


def vacancy_id(rec, ident):
    vid = rec.get('ats_id') or (ident or {}).get('vid')
    ns = rec.get('ats_namespace') or (ident or {}).get('ns')
    if vid and ns:
        return 'vacancy:%s:%s' % (ns, vid)
    if rec.get('url_canonical'):
        return 'vacancy:url:' + rec['url_canonical']
    return 'vacancy:name:%s:%s' % (name_key(rec['employer']), rec['ats_id'])


def add_review(reg, batch, reason, entities, detail):
    rid = 'review:' + sha(reason, *sorted(entities), detail)
    reg['review_queue'].setdefault(rid, dict(reason=reason, entities=sorted(entities), detail=detail,
                                             first_batch=batch, status='open'))
    return rid


def merge_list(target, key, values):
    target[key] = sorted(set(target.get(key, [])) | {v for v in values if v})


def apply_record(reg, kn, rec, batch):
    url = rec.get('url') or rec.get('inventory_url')
    ident = ats_identity(url) if url else None
    ident_url = ats_identity(rec['url']) if rec.get('url') else ident
    cls, basis = classify(rec, ident_url or ident, kn, reg, None)
    stamp = dict(first_batch=batch, first_seen_on=rec['observed_on'], first_search_id=rec.get('search_id'),
                 first_origin=rec.get('origin'), first_classification=cls)
    cid = None
    review = []
    if rec.get('employer'):
        key = name_key(rec['employer'])
        cid = 'company:' + key
        c = reg['companies'].setdefault(cid, dict(name=rec['employer'], **stamp))
        c['first_seen_on'] = min(c['first_seen_on'], rec['observed_on'])
        merge_list(c, 'aliases', [rec['employer'], rec.get('alias')])
        merge_list(c, 'countries', [rec.get('country')])
        # Names that extend a known name are not merged: they go to review.
        tokens = key.split('-')
        for other in sorted(set(reg['companies']) | {'company:' + k for k in kn.employers}):
            ot = other[8:].split('-')
            if other != cid and ot != tokens and (ot[:len(tokens)] == tokens or tokens[:len(ot)] == ot):
                review.append(add_review(reg, batch, 'alias-candidate', [cid, other], 'one name extends the other; not merged'))
    tid = None
    if ident and ident['adapter'] != 'own-site':
        tid = 'tenant:' + ident['ns']
        t = reg['tenants'].setdefault(tid, dict(adapter=ident['adapter'], tenant=ident['tenant'], namespace=ident['ns'], **stamp))
        merge_list(t, 'hosts', [ident['host']])
        if cid:
            merge_list(t, 'company_ids', [cid])
            if len(t['company_ids']) > 1:
                review.append(add_review(reg, batch, 'tenant-collision', [tid] + t['company_ids'], 'one tenant, several employers'))
        if rec.get('ats') and rec['ats'].lower() not in (ident['adapter'], 'unknown'):
            merge_list(t, 'reported_ats', [scrub(rec['ats'])])
    if ident and ident['adapter'] == 'own-site':
        reg.setdefault('hosts', {}).setdefault(ident['host'], batch)
    inv = rec.get('inventory_url_canonical') or (rec.get('url_canonical') if rec['record_kind'] == 'inventory' else None)
    iid = None
    if inv:
        iid = 'inventory:' + inv
        i = reg['inventories'].setdefault(iid, dict(url=inv, **stamp))
        if tid:
            i['tenant_id'] = tid
        if cid:
            merge_list(i, 'company_ids', [cid])
    entity = cid if rec['record_kind'] == 'company' else (iid if rec['record_kind'] == 'inventory' else None)
    uncertain = False
    if rec['record_kind'] == 'vacancy':
        vid = vacancy_id(rec, ident_url)
        entity = vid
        v = reg['vacancies'].setdefault(vid, dict(first_class_basis=basis, identity_status='certain',
                                                  company_id=cid, tenant_id=tid, **stamp))
        keys = {'url:' + rec['url_canonical']} if rec.get('url_canonical') else set()
        if ident_url and (rec.get('ats_id') or ident_url['vid']):
            keys.add('id:%s:%s' % (ident_url['ns'], rec.get('ats_id') or ident_url['vid']))
        merge_list(v, 'keys', keys)
        merge_list(v, 'urls', [rec.get('url_canonical')])
        merge_list(v, 'titles', [rec.get('title')])
        if v.get('company_id') and cid and v['company_id'] != cid:
            uncertain = True
            review.append(add_review(reg, batch, 'employer-conflict', [vid, v['company_id'], cid], 'same vacancy under different employers'))
        v.setdefault('company_id', cid)
        if ident_url and rec.get('ats_id') and ident_url['vid'] and rec['ats_id'] != ident_url['vid']:
            uncertain = True
            review.append(add_review(reg, batch, 'ats-id-mismatch', [vid], 'declared id differs from the URL id'))
        locations = {(rec.get('country') or '', fold(rec.get('city') or ''))}
        old = {tuple(x) for x in v.get('locations', [])}
        merged = old | {l for l in locations if l != ('', '')}
        v['locations'] = sorted(map(list, merged))
        countries = {c for c, _ in merged if c}
        cities = {c for _, c in merged if c}
        if len(countries) > 1 or len(cities) > 1:
            review.append(add_review(reg, batch, 'location-conflict', [vid], 'discordant locations across observations'))
            uncertain = True
        if uncertain:
            v['identity_status'] = 'uncertain'
        elif not any(reg['review_queue'][r]['status'] == 'open' and vid in reg['review_queue'][r]['entities'] for r in reg['review_queue']):
            v['identity_status'] = 'certain'
    for ent_id, table in ((cid, 'companies'), (iid, 'inventories')):
        if ent_id and ((ent_id == cid and rec['record_kind'] == 'company') or (ent_id == iid and rec['record_kind'] == 'inventory')):
            e = reg[table][ent_id]
            if (rec['observed_on'], rec['search_id'] or '') >= (e.get('qual_on', ''), e.get('qual_search', '')):
                e.update(qualification_state=rec['qualification_state'], qual_on=rec['observed_on'], qual_search=rec.get('search_id') or '')
    if entity:
        obs = dict(entity=entity, search_id=rec.get('search_id'), origin=rec.get('origin'),
                   observed_on=rec['observed_on'], original_url=rec.get('url_canonical') or rec.get('inventory_url_canonical'),
                   ats_id=rec.get('ats_id'), ats_namespace=(ident_url or {}).get('ns'),
                   country=rec.get('country'), city=rec.get('city'), hr_evidence=rec.get('hr_evidence'),
                   open_state=rec['open_state'], application_state=rec['application_state'],
                   terms_review=rec['terms_review'], robots_review=rec['robots_review'],
                   exclusion_reason=rec.get('exclusion_reason'), qualification_state=rec['qualification_state'])
        oid = 'obs:' + sha(json.dumps(obs, sort_keys=True))
        reg['observations'].setdefault(oid, obs)
        if rec['record_kind'] == 'vacancy':
            latest = max((reg['observations'][o] for o in reg['observations'] if reg['observations'][o]['entity'] == entity),
                         key=lambda o: (o['observed_on'], o['search_id'] or '', o['open_state']))
            v.update(open_state=latest['open_state'], application_state=latest['application_state'],
                     hr_evidence=latest['hr_evidence'], terms_review=latest['terms_review'],
                     robots_review=latest['robots_review'], exclusion_reason=latest['exclusion_reason'],
                     qualification_state=latest['qualification_state'], last_observed_on=latest['observed_on'])
    return cls, entity


def import_file(reg, kn, path, profile, *, search_id, origin, observed_on=None, force=False):
    """Import one CSV/JSON file. Same bytes + profile + labels = no change."""
    rows, raw = read_rows(path, profile)
    defaults = dict(search_id=search_id, origin=origin, observed_on=observed_on)
    batch = sha(raw, json.dumps(profile, sort_keys=True), search_id, origin, observed_on or '')
    if batch in reg['imports'] and not force:
        return dict(batch=batch, skipped=True, rows=len(rows))
    classes, rejects, warnings = Counter(), Counter(), Counter()
    before = {k: len(reg[k]) for k in ('companies', 'tenants', 'inventories', 'vacancies')}
    for row in rows:
        rec, warns, reason = map_row(row, profile, defaults)
        warnings.update(warns)
        if reason:
            rejects[reason] += 1
            continue
        cls, _ = apply_record(reg, kn, rec, batch)
        classes[cls] += 1
    reg['imports'][batch] = dict(file=Path(path).name, search_id=search_id, origin=origin, rows=len(rows),
                                 profile=profile.get('name'), observed_on=observed_on)
    new = {k: len(reg[k]) - before[k] for k in before}
    return dict(batch=batch, skipped=False, rows=len(rows), new_identities=new, classes=dict(sorted(classes.items())),
                rejected=dict(sorted(rejects.items())), warnings=dict(sorted(warnings.items())))


# ---------------------------------------------------------------- authorization / PP-16

def authorize(reg, entries):
    """Record explicit, reviewed authorizations. The only place a grant is created."""
    done, refused = [], []
    for e in entries:
        tid = e.get('tenant_id')
        if e.get('pilot_authorized') is not True or tid not in reg['tenants']:
            refused.append((tid, 'not-authorized-or-unknown-tenant'))
        elif not e.get('reviewed_on') or not DATE.match(str(e['reviewed_on'])) or not e.get('reviewed_by') or PRIVATE.search(str(e['reviewed_by'])):
            refused.append((tid, 'review-missing-or-personal'))
        elif not isinstance(e.get('source'), dict):
            refused.append((tid, 'missing-source'))
        else:
            keep = {k: e[k] for k in ('pilot_authorized', 'source', 'max_requests', 'max_seconds', 'max_bytes', 'reviewed_on', 'reviewed_by') if k in e}
            reg['authorizations'][tid] = keep
            done.append(tid)
    return done, refused


def export_pp16(reg, sources, kn):
    """Only explicitly authorized, reviewed, still-admissible tenants. Never grants."""
    from scripts.candidate_verification import admit
    by_id = {s['id']: s for s in sources}
    open_reviews = {e for r in reg['review_queue'].values() if r['status'] == 'open' for e in r['entities']}
    out, skipped = [], []
    for tid, auth in sorted(reg['authorizations'].items()):
        tenant = reg['tenants'].get(tid)
        entry = {k: auth[k] for k in ('pilot_authorized', 'source', 'max_requests', 'max_seconds', 'max_bytes') if k in auth}
        reason = None
        if not tenant:
            reason = 'unknown-tenant'
        elif tid in open_reviews or any(c in open_reviews for c in tenant.get('company_ids', [])):
            reason = 'open-identity-review'
        elif any(host_excluded(h, kn.excluded) for h in tenant.get('hosts', [])):
            reason = 'excluded-host'
        elif not set(entry.get('source', {}).get('allowed_hosts') or []) <= set(tenant.get('hosts', [])):
            reason = 'source-hosts-outside-tenant'
        else:
            _, reason = admit(entry, by_id)
        (skipped if reason else out).append(dict(tenant_id=tid, reason=reason) if reason else entry)
    return dict(reviewed_on=None, note='Exported from the discovery registry: explicit authorizations only.',
                candidates=out), skipped


# ---------------------------------------------------------------- reports

def report(reg, *, batch=None, since=None):
    def selected(item):
        return (batch is None or item.get('first_batch') == batch) and (since is None or item['first_seen_on'] >= since)
    out = {}
    for kind in ('companies', 'tenants', 'inventories', 'vacancies'):
        items = {k: v for k, v in reg[kind].items() if selected(v)}
        ats = Counter(v.get('adapter') or (reg['tenants'].get(v.get('tenant_id'), {}).get('adapter')) or ('own-site' if kind != 'companies' else 'n/a')
                      for v in items.values())
        countries = Counter()
        for k, v in items.items():
            cs = v.get('countries') or [l[0] for l in v.get('locations', [])] or []
            countries.update(c for c in cs if c) if cs else countries.update(['unknown'])
        out[kind] = dict(new=len(items),
                         by_search=dict(sorted(Counter(v.get('first_search_id') or 'unknown' for v in items.values()).items())),
                         by_origin=dict(sorted(Counter(v.get('first_origin') or 'unknown' for v in items.values()).items())),
                         by_country=dict(sorted(countries.items())), by_ats=dict(sorted(ats.items())))
    vac = {k: v for k, v in reg['vacancies'].items() if selected(v)}
    out['vacancy_classes'] = dict(sorted(Counter(v['first_classification'] for v in vac.values()).items()))
    out['open_reviews'] = sum(r['status'] == 'open' for r in reg['review_queue'].values())
    out['duplicates'] = duplicates(reg)
    out['to_qualify'] = to_qualify(reg)
    return out


def duplicates(reg):
    reasons = Counter(r['reason'] for r in reg['review_queue'].values())
    seen = {}
    for o in reg['observations'].values():
        seen.setdefault(o['entity'], set()).add(o['search_id'])
    multi = Counter(e.split(':', 1)[0] for e, ss in seen.items() if len(ss) > 1)
    return dict(entities_seen_in_several_searches=dict(sorted(multi.items())),
                companies_with_aliases=sum(len(c.get('aliases', [])) > 1 for c in reg['companies'].values()),
                tenants_with_several_companies=sum(len(t.get('company_ids', [])) > 1 for t in reg['tenants'].values()),
                review_by_reason=dict(sorted(reasons.items())))


def to_qualify(reg):
    """Entities still needing qualification: new identities, not excluded, not already reviewed."""
    open_cls = ('new-employer', 'new-vacancy-known-employer', 'new-tenant-known-employer', 'candidate-to-verify')

    def pending(e):
        return e.get('first_classification') in open_cls and e.get('qualification_state', 'new') in ('new', 'to-verify')
    with_channel = {c for t in reg['tenants'].values() for c in t.get('company_ids', [])}
    with_channel |= {c for i in reg['inventories'].values() for c in i.get('company_ids', [])}
    return dict(
        vacancies=sum(pending(e) for e in reg['vacancies'].values()),
        inventories=sum(pending(e) for e in reg['inventories'].values()),
        employers_with_channel=sum(pending(e) and k in with_channel for k, e in reg['companies'].items()),
        employers_without_careers_url=sum(pending(e) and k not in with_channel for k, e in reg['companies'].items()))


def compact(reg, kn, *, countries=None, include_production=True):
    """Short known-entity list to paste before a new AI search. No personal data."""
    lines = ['# Known employers, tenants and vacancies - do not rediscover']
    by_company = {}
    for cid, c in sorted(reg['companies'].items()):
        if countries and not set(c.get('countries', [])) & set(countries):
            continue
        tenants = sorted(t['namespace'] for t in reg['tenants'].values() if cid in t.get('company_ids', []))
        vacs = sorted(v[8:] for v, d in reg['vacancies'].items() if d.get('company_id') == cid)
        by_company[cid] = (c, tenants, vacs)
    for cid, (c, tenants, vacs) in by_company.items():
        lines.append('%s [%s] tenants: %s | vacancies(%d): %s' % (
            c['name'], ','.join(c.get('countries', [])) or '?', ', '.join(tenants) or '-', len(vacs), '; '.join(vacs) or '-'))
    if include_production:
        known = sorted(k for k in kn.employers if 'company:' + k not in reg['companies'])
        lines.append('# Already in production catalog/sources/companies (employer keys, %d)' % len(known))
        lines.append(', '.join(known))
    return '\n'.join(lines) + '\n'


# ---------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--dir', default=str(DEFAULT_DIR), help='registry directory; use one outside the repository for real data')
    ap.add_argument('--allow-in-repo', action='store_true')
    sub = ap.add_subparsers(dest='cmd', required=True)
    imp = sub.add_parser('import')
    imp.add_argument('file')
    imp.add_argument('--profile', required=True)
    imp.add_argument('--search-id', required=True)
    imp.add_argument('--origin', required=True)
    imp.add_argument('--observed-on')
    imp.add_argument('--force', action='store_true')
    imp.add_argument('--dry-run', '--ephemeral', dest='dry_run', action='store_true',
                     help='process in memory only; nothing is written')
    au = sub.add_parser('authorize')
    au.add_argument('review_file')
    ex = sub.add_parser('export-pp16')
    ex.add_argument('--output', default='.staging/discovery-registry/candidate-verification.json')
    rp = sub.add_parser('report')
    rp.add_argument('--batch')
    rp.add_argument('--since')
    cp = sub.add_parser('compact')
    cp.add_argument('--countries')
    cp.add_argument('--no-production', action='store_true')
    sub.add_parser('review')
    args = ap.parse_args(argv)
    directory = Path(args.dir)
    reg, kn = load_registry(directory), Knowledge.load(ROOT, directory)
    if args.cmd == 'import':
        profile = load_profile(args.profile)
        result = import_file(reg, kn, args.file, profile, search_id=args.search_id, origin=args.origin,
                             observed_on=args.observed_on, force=args.force)
        if not args.dry_run and not result['skipped']:
            save_registry(reg, directory, args.allow_in_repo)
        print(json.dumps(result, indent=1, ensure_ascii=False))
    elif args.cmd == 'authorize':
        done, refused = authorize(reg, json.loads(Path(args.review_file).read_text()))
        save_registry(reg, directory, args.allow_in_repo)
        print(json.dumps(dict(authorized=done, refused=refused), indent=1))
    elif args.cmd == 'export-pp16':
        listing, skipped = export_pp16(reg, json.loads((ROOT / 'data/sources.json').read_text()), kn)
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(listing, indent=2, ensure_ascii=False) + '\n')
        print(json.dumps(dict(exported=len(listing['candidates']), skipped=skipped), indent=1))
    elif args.cmd == 'report':
        print(json.dumps(report(reg, batch=args.batch, since=args.since), indent=1, ensure_ascii=False))
    elif args.cmd == 'compact':
        sys.stdout.write(compact(reg, kn, countries=args.countries.split(',') if args.countries else None,
                                 include_production=not args.no_production))
    else:
        print(json.dumps({k: v for k, v in sorted(reg['review_queue'].items()) if v['status'] == 'open'}, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
