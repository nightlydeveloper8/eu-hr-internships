"""Deterministic, conservative reconciliation between observed and registered identities.

Two independent signals (name and domain, or an exact ATS tenant) confirm a
match. One signal, or any textual resemblance, is only a probable match for a
human. Matching annotates an observed employer; it never merges registry data.
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from collector.classify import fold
from scripts.discovery_registry import DEFAULT_DIR, LEGAL, ROOT, host_excluded, name_key

from .observe import channel_of, clean_site, host_of

CONFIRMED, PROBABLE, UNRESOLVED = 'confirmed', 'probable', 'unresolved'
HOLD_STATUSES = ('held-workday-monitoring', 'reviewed-hold', 'access-review-required')
PRODUCTION_FEEDS = ('eures-search', 'jobtech-search')


class Rules:
    def __init__(self, data):
        self.data = data
        self.sets = {k: frozenset(data[k]) for k in ('shared_ats', 'intermediaries', 'generic', 'multi_tenant')}
        self.university = frozenset(data['university_labels'])
        self.second_level = frozenset(data['second_level_labels'])
        self.agency = [tuple(tokens(x)) for x in data['agency_name_terms']]
        self.branch = frozenset(data['branch_terms'])
        self.excluded_names = [(tuple(tokens(x['name'])), x.get('countries'), x['reason']) for x in data['excluded_names']]

    @classmethod
    def load(cls, path=DEFAULT_DIR / 'engine/host-rules.json'):
        return cls(json.loads(Path(path).read_text()))

    def belongs(self, host, kind):
        parts = host.split('.')
        return any('.'.join(parts[i:]) in self.sets[kind] for i in range(len(parts) - 1))

    def host_type(self, host):
        for kind, label in (('shared_ats', 'ats'), ('intermediaries', 'intermediary'), ('generic', 'generic'), ('multi_tenant', 'multi-tenant')):
            if self.belongs(host, kind):
                return label
        label = self.registrable(host).split('.')[0]
        if label in self.university or label.split('-')[0] in self.university or re.match(r'(?:uni(?:versi|bw|ka)|hochschule)', label):
            return 'university'
        return 'own'

    def registrable(self, host):
        """Registrable domain by a short documented rule; shared platforms keep the full host."""
        host = re.sub(r'^www\d?\.', '', host)
        if self.belongs(host, 'shared_ats') or self.belongs(host, 'multi_tenant'):
            return host
        parts = host.split('.')
        if len(parts) >= 3 and len(parts[-1]) == 2 and parts[-2] in self.second_level:
            return '.'.join(parts[-3:])
        return '.'.join(parts[-2:])

    def excluded_name(self, name, countries):
        """Documented group exclusions, matched on whole leading words only."""
        words = tuple(tokens(name))
        for prefix, scope, reason in self.excluded_names:
            if words[:len(prefix)] == prefix and (scope is None or set(scope) & set(countries)):
                return reason
        return None

    def is_agency(self, name):
        words = tokens(name)
        return any(tuple(words[i:i + len(term)]) == term for term in self.agency for i in range(len(words) - len(term) + 1))

    def blocked_platform(self, channel):
        provider, _, tenant = channel.partition(':')
        key = 'workday-wd3' if provider == 'workday' and '.wd3.' in tenant else provider
        return self.data['blocked_platforms'].get(key)


def tokens(name):
    return re.sub(r'[^a-z0-9]+', ' ', fold(str(name or '')).replace('&', ' and ')).split()


@lru_cache(maxsize=200000)
def strict_name(name):
    """Exact declared name, legal form included."""
    return ' '.join(tokens(name))


MORE_LEGAL = frozenset({'oyj', 'aps', 'sro', 'kft', 'zrt', 'doo', 'eood', 'ood', 'asbl', 'vzw', 'sl', 'slu', 'sau', 'sasu', 'eurl', 'publ', 'spzoo', 'ek'})
DOTTED = re.compile(r'\b(?:[a-z]\.[ ]?){2,}(?:[a-z]\b)?')
SPZOO = re.compile(r'\bsp\.? ?z\.? ?o\.? ?o\b\.?')


@lru_cache(maxsize=200000)
def loose_name(name):
    """Registry name key that also reads dotted legal forms: ``S.p.A.``, ``B.V.``, ``Sp. z o.o.``.

    The PP-24 ``name_key`` splits them into single letters, which made one
    company look like two. Registry ids built with ``name_key`` are untouched.
    """
    value = SPZOO.sub(' spzoo ', fold(str(name or '')))
    value = DOTTED.sub(lambda m: re.sub(r'[. ]', '', m.group(0)) + ' ', value)
    key = name_key(value)
    kept = [w for w in key.split('-') if w not in MORE_LEGAL]
    return '-'.join(kept) or key


def branch_base(name, rules):
    """``X Niederlassung Y`` -> name key of X. A hint for review, never an identity."""
    words = tokens(name)
    for i, word in enumerate(words):
        if word in rules.branch and i:
            return '-'.join(w for w in words[:i] if w not in LEGAL) or None
    return None


def name_fits_domain(name, domain):
    """The domain label is the compact name, one distinctive word of it, or its initials."""
    label = re.sub(r'[^a-z0-9]', '', domain.split('.')[0])
    words = [w for w in tokens(name) if w not in LEGAL]
    if not label or not words:
        return False
    compact = ''.join(words)
    initials = ''.join(w[0] for w in words)
    return (label == compact or (len(label) >= 5 and compact.startswith(label)) or (len(label) >= 4 and label in words)
            or (len(label) >= 3 and label == initials) or (len(words[0]) >= 5 and label.startswith(words[0])))


class Registry:
    """Read-only indexes over production data. ``sources``/``companies`` may be historical snapshots."""

    def __init__(self, sources=(), companies=(), jobs=(), excluded=(), rules=None):
        self.rules = rules or Rules.load()
        self.excluded = list(excluded)
        self.sources = {s['id']: s for s in sources if s.get('adapter') not in PRODUCTION_FEEDS}
        self.by_channel, self.by_host, self.by_domain = defaultdict(set), defaultdict(set), defaultdict(set)
        self.by_name, self.by_prefix = defaultdict(set), defaultdict(set)
        self.company_sources, self.names, self.company_domains = defaultdict(set), defaultdict(set), defaultdict(set)
        self.excluded_domains, self.dossier_exclusions = {}, {}
        for item in self.excluded:
            self.excluded_domains.setdefault(self.rules.registrable(item['host']), item)
        for c in companies:
            for name in [c.get('name')] + list(c.get('aliases') or []):
                self._name(name, c['id'])
            for url in (c.get('website_url'), c.get('career_url')):
                self._url(url, c['id'], None)
            for sid in c.get('source_ids') or []:
                if sid in self.sources:
                    self.company_sources[c['id']].add(sid)
        owner = {sid: cid for cid, sids in sorted(self.company_sources.items(), reverse=True) for sid in sids}
        for s in self.sources.values():
            cid = s.get('company_id') or owner.get(s['id']) or self._company_of(s) or 'source:' + s['id']
            self.company_sources[cid].add(s['id'])
            for name in [s.get('employer')] + list(s.get('employer_aliases') or []):
                self._name(name, cid)
            for url in [s.get('career_url'), s.get('feed_url')] + list(s.get('sitemaps') or []):
                self._url(url, cid, s['id'])
            for host in s.get('allowed_hosts') or []:
                self._host(str(host).lower(), cid, s['id'])
            if s.get('adapter') in ('greenhouse', 'lever') and s.get('board'):
                self.by_channel['%s:%s' % (s['adapter'], str(s['board']).lower())].add((cid, s['id']))
        self.supported = {s['adapter'] for s in self.sources.values() if s.get('enabled')} - {'universal-employer'}
        self.catalog_ids, self.direct_jobs, self.open_by_country = set(), defaultdict(int), defaultdict(int)
        for j in jobs:
            feed = {'eures-search': 'eures', 'jobtech-search': 'jobtech'}.get(j.get('source_type'))
            self.catalog_ids.add((feed or 'catalog', str(j['external_id']) if feed else j['id']))
            if not feed and j.get('source_id') in self.sources:
                self.direct_jobs[j['source_id']] += 1
            if j.get('status') == 'open':
                for country in j.get('countries') or []:
                    self.open_by_country[country] += 1

    @classmethod
    def load(cls, root=ROOT, directory=DEFAULT_DIR, rules=None):
        def read(path, default):
            return json.loads(Path(path).read_text()) if Path(path).exists() else default
        local = Path(directory) / 'excluded-hosts.json'
        excluded = read(local if local.exists() else DEFAULT_DIR / 'excluded-hosts.json', {'hosts': []})['hosts']
        # The weekly production discovery keeps a longer list: honour the union.
        from collector.weekly_discovery import EXCLUDED
        from collector.workday import excluded_hosts
        listed = {x['host'] for x in excluded}
        excluded = excluded + [dict(host=h, type='exclusion', reason='production discovery exclusion list')
                               for h in sorted((EXCLUDED | set(excluded_hosts())) - listed)]
        registry = cls(read(root / 'data/sources.json', []), read(root / 'data/companies.json', []),
                       read(root / 'data/catalog.json', {}).get('jobs', []), excluded, rules)
        for path in registry.rules.data.get('reviewed_dossiers', []):
            for row in read(root / path, {}).get('audit', []):
                if row.get('esito') == 'escluso':
                    for name in {row['datore'], *row.get('denominazioni', [])}:
                        registry.dossier_exclusions[loose_name(name)] = path
        return registry

    def _company_of(self, source):
        """Registered company with both the name and the domain of an unlinked source."""
        host = host_of(clean_site(source.get('career_url')))
        if not host or self.rules.host_type(host) != 'own':
            return None
        owners = {c for c, _ in self.by_domain.get(self.rules.registrable(host), ())}
        match = self.by_name.get(loose_name(source.get('employer')), set()) & owners
        return next(iter(match)) if len(match) == 1 else None

    def _name(self, name, cid):
        key = loose_name(name)
        if not key:
            return
        self.names[cid].add(key)
        if cid not in self.by_name[key]:
            self.by_name[key].add(cid)
            words = key.split('-')
            for i in range(1, len(words)):
                self.by_prefix['-'.join(words[:i])].add(cid)

    def _host(self, host, cid, sid):
        host = re.sub(r'^www\d?\.', '', host)
        kind = self.rules.host_type(host)
        if kind in ('ats', 'intermediary', 'generic'):
            return
        self.by_host[host].add((cid, sid))
        domain = self.rules.registrable(host)
        self.by_domain[domain].add((cid, sid))
        self.company_domains[cid].add(domain)

    def _url(self, url, cid, sid):
        channel = channel_of(url) if url else None
        if channel:
            self.by_channel[channel].add((cid, sid))
            return
        host = host_of(clean_site(url)) if url else None
        if host:
            self._host(host, cid, sid)

    def exclusion(self, hosts, channels, names, countries):
        """Documented bans and holds. Blocking, never a score. Fails closed on the whole domain."""
        for host in sorted(hosts):
            item = host_excluded(host, self.excluded) or self.excluded_domains.get(self.rules.registrable(host))
            if item and not (self.rules.belongs(host, 'shared_ats') and not host_excluded(host, self.excluded)):
                return dict(kind=item['type'], reason=item['reason'], basis='host')
        for channel in sorted(channels):
            reason = self.rules.blocked_platform(channel)
            if reason:
                return dict(kind='hold', reason=reason, basis='platform')
        for name in sorted(names):
            reason = self.rules.excluded_name(name, countries)
            if reason:
                return dict(kind='exclusion', reason=reason, basis='group-name')
            if loose_name(name) in self.dossier_exclusions:
                return dict(kind='exclusion', reason='reviewed and excluded: ' + self.dossier_exclusions[loose_name(name)], basis='dossier')
        return None

    def source_exclusion(self, source_ids):
        rows = [self.sources[s] for s in sorted(source_ids)]
        for s in rows:
            if str(s.get('status') or '').startswith('excluded-'):
                return dict(kind='exclusion', reason='source %s: %s' % (s['id'], s['status']), basis='registry')
        if rows and not any(s.get('enabled') for s in rows) and any(s.get('status') in HOLD_STATUSES for s in rows):
            s = next(s for s in rows if s.get('status') in HOLD_STATUSES)
            return dict(kind='hold', reason='source %s: %s' % (s['id'], s['status']), basis='registry')
        return None

    def resolve(self, names, hosts, channels):
        """Match one observed employer. Returns level, basis, company_ids, source_ids, hints, conflict."""
        own = sorted(h for h in (re.sub(r'^www\d?\.', '', x) for x in hosts) if self.rules.host_type(h) in ('own', 'university', 'multi-tenant'))
        keys = {loose_name(n) for n in names} - {''}
        named = {c for k in keys for c in self.by_name.get(k, ())}
        hints = []

        def result(lvl, basis, companies, sources=(), conflict=None):
            companies = sorted(c for c in companies if c)
            linked = set(sources) or {s for c in companies for s in self.company_sources.get(c, ())}
            return dict(level=lvl, basis=basis, company_ids=companies, source_ids=sorted(s for s in linked if s), hints=hints[:5], conflict=conflict)

        tenants = {pair for c in channels for pair in self.by_channel.get(c, ())}
        if tenants:
            owners = {c for c, _ in tenants}
            if named and not named & owners:
                return result(PROBABLE, 'tenant-and-name-disagree', owners | named, {s for _, s in tenants}, 'registered tenant belongs to another employer')
            # One tenant shared by several registered employers identifies the source, not the employer.
            lvl = CONFIRMED if len(owners) == 1 else PROBABLE
            return result(lvl, 'ats-tenant', owners, {s for _, s in tenants if s})
        exact = {c for h in own for c, _ in self.by_host.get(h, ())}
        domain = {c for h in own for c, _ in self.by_domain.get(self.rules.registrable(h), ())}
        both = named & domain
        if len(both) == 1:
            return result(CONFIRMED, 'name-and-host' if both & exact else 'name-and-domain', both)
        if domain:
            if named and not both:
                return result(PROBABLE, 'domain-and-name-disagree', domain | named, conflict='name and domain point to different registered employers')
            hints.append('same domain, different declared name: group, subsidiary or rename')
            return result(PROBABLE, 'same-domain' if len(domain) == 1 else 'shared-domain', domain)
        if named:
            if len(named) > 1:
                return result(PROBABLE, 'ambiguous-name', named)
            if own:
                cid = next(iter(named))
                labels = {d.split('.')[0] for d in self.company_domains.get(cid, ())}
                if {self.rules.registrable(h).split('.')[0] for h in own} & labels:
                    return result(PROBABLE, 'national-domain', named)
                if labels:
                    hints.append('same name, unrelated domain: may be a different company')
                    return result(PROBABLE, 'same-name-different-domain', named)
            return result(PROBABLE, 'name-only', named)
        similar = self.similar(keys, names)
        if similar:
            hints.append('name extends or is extended by a registered name; not merged')
            return result(PROBABLE, 'name-extension', similar)
        return result(UNRESOLVED, 'no-registered-match', ())

    def similar(self, keys, names=()):
        """Registered names that extend or are extended by this one, through a prefix index."""
        found = set()
        for key in keys:
            words = key.split('-')
            if len(words) >= 2 or len(words[0]) >= 5:
                found |= self.by_prefix.get(key, set())
            for i in range(len(words) - 1, 0, -1):
                prefix = '-'.join(words[:i])
                if (i >= 2 or len(words[0]) >= 5) and prefix in self.by_name:
                    found |= self.by_name[prefix]
                    break
        for name in names:
            base = branch_base(name, self.rules)
            if base:
                found |= self.by_name.get(base, set())
        return found if len(found) <= 10 else set()


def alias_review(pp24, registry):
    """Sort the alias candidates of a PP-24 registry by independent evidence. Nothing is merged."""
    domains = defaultdict(set)
    for item in pp24['inventories'].values():
        host = host_of(clean_site(item['url']))
        for cid in item.get('company_ids', []) if host else ():
            domains[cid].add(registry.rules.registrable(host))

    def facts(key):
        name = (pp24['companies'].get(key) or {}).get('name') or key.partition(':')[2].replace('-', ' ')
        found = set(domains.get(key, ()))
        for cid in registry.by_name.get(loose_name(name), ()):
            found |= registry.company_domains.get(cid, set())
        return loose_name(name), found
    out = defaultdict(list)
    for item in pp24['review_queue'].values():
        if item['reason'] != 'alias-candidate':
            continue
        (a, x), (b, y) = (facts(k) for k in item['entities'])
        labels = {d.split('.')[0] for d in x} & {d.split('.')[0] for d in y}
        kind = ('legal-form-only' if a == b else 'shared-domain' if x & y else 'national-domains' if labels
                else 'different-domains' if x and y else 'text-only')
        out[kind].append(item['entities'])
    case_only = sum(len(c.get('aliases', [])) > 1 and len({fold(n) for n in c['aliases']}) == 1 for c in pp24['companies'].values())
    return dict(pairs=dict(out), companies_with_spelling_variants_only=case_only)
