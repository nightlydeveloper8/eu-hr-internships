"""Aggregate EURES fields before reduction; never export identifiers or domains."""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
ATS = ('myworkdayjobs.com', 'greenhouse.io', 'lever.co', 'teamtailor.com',
       'successfactors.com', 'successfactors.eu', 'sapsf.eu', 'recruitee.com', 'personio.de', 'personio.com')
FIELDS = {'name': ('employer', 'name'), 'website': ('employer', 'website'),
          'legal_id': ('employer', 'legalID'), 'national_source': ('nationalSource',),
          'original_url': ('originalUrl',), 'application_url': ('applicationUrl',)}
URL_FIELDS = {'website', 'original_url', 'application_url'}
INTERMEDIARIES = ('indeed.com', 'linkedin.com', 'glassdoor.com', 'europa.eu', 'jooble.org')


def normal_host(domain):
    # Strip only www; never collapse registrable domains or shared ATS tenants.
    return domain[4:] if domain.startswith('www.') else domain


def belongs(domain, suffixes):
    return any(domain == x or domain.endswith('.' + x) for x in suffixes)


def host(value):
    if not isinstance(value, str):
        return None
    try:
        p = urlsplit(value)
        h = p.hostname
        if p.scheme not in ('http', 'https') or not h or p.username or p.password:
            return None
        if not re.fullmatch(r'[a-z0-9.-]+', h.lower()) or '.' not in h:
            return None
        return h.lower().rstrip('.')
    except (TypeError, ValueError):
        return None


def registered_hosts():
    result = set()
    for filename in ('sources.json', 'companies.json'):
        for row in json.loads((ROOT / 'data' / filename).read_text()):
            result.update(x.lower() for x in row.get('allowed_hosts', []) if isinstance(x, str))
            for field in ('career_url', 'website_url'):
                if h := host(row.get(field)):
                    result.add(h)
    return result


def catalog_eures_ids():
    catalog = json.loads((ROOT / 'data' / 'catalog.json').read_text())
    return {hashlib.sha256(str(job['external_id']).encode()).digest()
            for job in catalog['jobs'] if job.get('source_type') == 'eures-search'
            and job.get('external_id')}


def value_state(obj, path, url=False):
    for part in path:
        if not isinstance(obj, dict) or part not in obj:
            return 'absent', None
        obj = obj[part]
    if obj is None:
        return 'null', None
    if obj == '' or obj == [] or obj == {} or (isinstance(obj, str) and not obj.strip()):
        return 'empty', None
    if url:
        h = host(obj)
        return ('valid', h) if h else ('invalid', None)
    if not isinstance(obj, (str, int)) or isinstance(obj, bool):
        return 'invalid', None
    return 'valid', None


class Telemetry:
    def __init__(self, registered, catalog_ids=None):
        self.registered = registered
        self.normalized_registered = {normal_host(x) for x in registered}
        self.catalog_ids = catalog_ids
        self.funnel = {}
        self.groups = {}
        self.responses = Counter()

    def observe(self, stage, item, fallback=None):
        if not isinstance(item, dict):
            return
        payload = item
        if stage == 'detail':
            profiles = item.get('jvProfiles') or {}
            if not isinstance(profiles, dict):
                return
            payload = profiles.get(item.get('preferredLanguage')) or next(iter(profiles.values()), {})
            if not isinstance(payload, dict):
                return
        identifier = item.get('id') or fallback
        if not isinstance(identifier, (str, int)) or not str(identifier).strip():
            return
        location = payload.get('locationMap') or {}
        countries = list(location) if isinstance(location, dict) else []
        if stage == 'detail':
            countries = [x.get('countryCode') for x in payload.get('locations', []) if isinstance(x, dict)]
        countries = {str(c).upper() for c in countries if re.fullmatch(r'[A-Za-z]{2}', str(c))} or {'unknown'}
        digest = hashlib.sha256(str(identifier).encode()).digest()
        for country in countries:
            group = self.groups.setdefault((stage, country), {'seen': set(), 'counts': Counter(), 'domains': {}, 'ats': set()})
            if digest in group['seen']:
                continue
            group['seen'].add(digest)
            for field, path in FIELDS.items():
                status, domain = value_state(payload, path, field in URL_FIELDS)
                group['counts'][(field, status)] += 1
                if domain:
                    hashed = hashlib.sha256(domain.encode()).digest()
                    if field == 'website':
                        group['domains'][hashed] = domain in self.registered
                    if any(domain == x or domain.endswith('.' + x) for x in ATS):
                        group['ats'].add(hashed)

    def classify(self, stage, payload, record, known_urls):
        """Count normalized records, retaining only hashed identities in memory."""
        if not record:
            return
        from .classify import (CATEGORIES, fold, plain, placement_signal, classify_role,
                               student_eligibility_for_country, explicitly_admits_enrolled_students)
        title, text, employment = (record.get('title', ''), record.get('text', ''), record.get('employment', ''))
        t, body, kind = map(lambda x: fold(plain(x)), (title, text, employment))
        internship = placement_signal(t, body, kind)
        # HR on its own is a title-pattern signal, not the joint policy classifier.
        hr_signal = any(re.search(pattern, t) for _, pattern in CATEGORIES.values())
        role = classify_role(title, text, employment)
        joint = bool(role and role.get('internship_type') == 'internship')
        employer = payload.get('employer') if isinstance(payload, dict) else {}
        employer = employer if isinstance(employer, dict) else {}
        domain = host(employer.get('website'))
        domain = normal_host(domain) if domain else None
        eid = hashlib.sha256(str(record['external_id']).encode()).digest()
        dhash = hashlib.sha256(domain.encode()).digest() if domain else None
        name = employer.get('name')
        name_hash = hashlib.sha256(fold(name).encode()).digest() if isinstance(name, str) and name.strip() else None
        for country in record.get('countries', []):
            group = self.funnel.setdefault((stage, country), {'seen': set(), 'ids': {}, 'domains': {}, 'employers': {}, 'ats': set(), 'intermediary': set(), 'known': set(), 'new': set()})
            if eid in group['seen']:
                continue
            group['seen'].add(eid)
            eligibility = student_eligibility_for_country(country, title, text, employment)
            if eligibility is None:
                eligibility = 'confirmed' if explicitly_admits_enrolled_students(text) else 'unknown'
            levels = ['normalized']
            if internship: levels.append('internship_signal')
            if hr_signal: levels.append('hr_title_signal')
            if joint:
                levels.extend(['hr_internship', 'eligibility_' + eligibility])
                if eligibility != 'excluded': levels.append('eligible_hr_internship')
                if known_urls is not None and record.get('url') not in known_urls: levels.append('not_in_known_eures_urls')
                if self.catalog_ids is not None and eid not in self.catalog_ids: levels.append('no_exact_eures_id_in_catalog')
            for level in levels:
                group['ids'].setdefault(level, set()).add(eid)
                if dhash: group['domains'].setdefault(level, set()).add(dhash)
            if dhash:
                if domain in self.normalized_registered: group['known'].add(dhash)
                else: group['new'].add(dhash)
                if belongs(domain, ATS): group['ats'].add(dhash)
                if belongs(domain, INTERMEDIARIES): group['intermediary'].add(dhash)
                if name_hash: group['employers'].setdefault(dhash, set()).add(name_hash)

    def result(self):
        rows = []
        for (stage, country), group in sorted(self.groups.items()):
            fields = {field: {state: group['counts'][(field, state)] for state in
                              ('absent', 'null', 'empty', 'invalid', 'valid')} for field in FIELDS}
            rows.append(dict(stage=stage, country=country, distinct_ids=len(group['seen']), fields=fields,
                             company_domains=len(group['domains']), ats_domains=len(group['ats']),
                             registered_domains=sum(group['domains'].values()),
                             potentially_new_domains=sum(not x for x in group['domains'].values())))
        funnel = []
        for (stage, country), group in sorted(self.funnel.items()):
            qualified = group['domains'].get('eligible_hr_internship', set())
            multi = {key for key, names in group['employers'].items() if len(names) > 1}
            by_level = {level: dict(total=len(domains), known=len(domains & group['known']),
                                    potentially_new=len(domains & group['new']),
                                    ats=len(domains & group['ats']),
                                    intermediary=len(domains & group['intermediary']),
                                    multiple_employers=len(domains & multi))
                        for level, domains in group['domains'].items()}
            funnel.append(dict(stage=stage, country=country,
                ids={k: len(v) for k, v in group['ids'].items()},
                domains={k: len(v) for k, v in group['domains'].items()},
                domains_by_level=by_level,
                known_domains=len(group['known']), potentially_new_domains=len(group['new']),
                qualified_new_domains=len(qualified & group['new']),
                ats_domains=len(group['ats']), intermediary_domains=len(group['intermediary']),
                multiple_employer_domains=sum(len(v) > 1 for v in group['employers'].values())))
        return dict(responses=dict(self.responses), groups=rows, funnel=funnel,
                    limitations='Exact paths only; unknown structures are absent. Host matching is exact.')
