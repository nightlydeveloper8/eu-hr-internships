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
    def __init__(self, registered):
        self.registered = registered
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

    def result(self):
        rows = []
        for (stage, country), group in sorted(self.groups.items()):
            fields = {field: {state: group['counts'][(field, state)] for state in
                              ('absent', 'null', 'empty', 'invalid', 'valid')} for field in FIELDS}
            rows.append(dict(stage=stage, country=country, distinct_ids=len(group['seen']), fields=fields,
                             company_domains=len(group['domains']), ats_domains=len(group['ats']),
                             registered_domains=sum(group['domains'].values()),
                             potentially_new_domains=sum(not x for x in group['domains'].values())))
        return dict(responses=dict(self.responses), groups=rows,
                    limitations='Exact paths only; unknown structures are absent. Host matching is exact.')
