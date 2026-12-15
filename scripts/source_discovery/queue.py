"""Group observations into employers, classify, score and explain them.

``build`` is a pure function of observations, registry snapshot, reviews,
configuration and date. Scores order human work; they are not probabilities.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from collector.public_sources import title_key
from scripts.discovery_registry import DEFAULT_DIR

from .identity import PROBABLE, UNRESOLVED, loose_name, name_fits_domain, strict_name
from .observe import host_of, level

CLASSES = ('new-company', 'known-company-no-source', 'new-tenant-known-company', 'new-vacancy-known-source',
           'disabled-source-to-reassess', 'active-source', 'documented-exclusion', 'duplicate', 'identity-conflict',
           'candidate-to-review')
ACTIONABLE = ('new-company', 'known-company-no-source', 'new-tenant-known-company', 'disabled-source-to-reassess',
              'identity-conflict', 'candidate-to-review')
OPEN_STATES = ('pending', 'reopened', 'seasonal-review')
WEAK = ('name-extension', 'ambiguous-name', 'shared-domain')


def load_config(path=DEFAULT_DIR / 'engine/priorities.json'):
    return json.loads(Path(path).read_text())


def group(vacancies, rules):
    """Return (entities, anonymous count). Key: own domain, else ATS tenant, else exact name and country."""
    entities, loose, anonymous = {}, [], 0

    def put(key, kind, v):
        e = entities.setdefault(key, dict(key=key, kind=kind, vacancies=[]))
        e['vacancies'].append(v)
    for v in vacancies:
        host = host_of(v['site'])
        kind = rules.host_type(host) if host else None
        if kind in ('own', 'university', 'multi-tenant'):
            put('site:' + rules.registrable(host), 'site', v)
        elif kind == 'ats' and v['channels']:
            put('tenant:' + v['channels'][0], 'tenant', v)
        elif v['employer']:
            loose.append(v)
        else:
            anonymous += 1
    # A vacancy without website joins a domain only when the exact declared
    # name (legal form included) and country point to exactly one entity.
    index, similar = defaultdict(set), defaultdict(set)
    for e in entities.values():
        for v in e['vacancies']:
            if v['employer']:
                for c in v['countries'] or ['??']:
                    index[(strict_name(v['employer']), c)].add(e['key'])
                    similar[(loose_name(v['employer']), c)].add(e['key'])
    for v in loose:
        countries = v['countries'] or ['??']
        hits = {k for c in countries for k in index.get((strict_name(v['employer']), c), ())}
        if len(hits) == 1:
            put(next(iter(hits)), None, v)
        else:
            put('name:%s|%s' % (strict_name(v['employer']), '+'.join(countries)), 'name', v)
    for e in entities.values():
        if e['kind'] == 'name':
            twins = {k for v in e['vacancies'] for c in v['countries'] or ['??'] for k in similar.get((loose_name(v['employer']), c), ())}
            e['twin'] = next(iter(twins)) if len(twins) == 1 else None
    return entities, anonymous


def describe(e, registry):
    """Aggregate one entity. HR evidence counts distinct advertisements, not reposts."""
    rows = e['vacancies']
    e['names'] = sorted({v['employer'] for v in rows if v['employer']})
    e['sites'] = sorted({v['site'] for v in rows if v['site']})
    e['hosts'] = sorted({host_of(s) for s in e['sites']})
    e['channels'] = sorted({c for v in rows for c in v['channels']})
    e['countries'] = sorted({c for v in rows for c in v['countries']})
    e['first_on'], e['last_on'] = min(v['first_on'] for v in rows), max(v['last_on'] for v in rows)
    cycles = {s for v in rows for s in v['sightings']}
    e['cycles'], e['dates'] = len(cycles), len({d for d, _ in cycles})
    e['vacancy_ids'] = len(rows)
    e['level'] = max(level(v) for v in rows)
    hr = {}
    for v in rows:
        if level(v) >= 3:
            fp = '%s|%s|%s' % (title_key(v['title']), v['place'] or '', '+'.join(v['countries']))
            old = hr.get(fp)
            hr[fp] = max(old or '', v['published_on'] or v['first_on'], v['last_on'])
    e['hr_vacancies'] = hr
    e['english'] = any(v['language'] == 'en' for v in rows if level(v) >= 3)
    e['in_catalog'] = sum((v['ns'], v['vid']) in registry.catalog_ids for v in rows)
    e['agency'] = any(registry.rules.is_agency(n) for n in e['names'])
    e['multi_employer'] = e['kind'] == 'site' and len({loose_name(n).split('-')[0] for n in e['names']}) >= 3
    e['university'] = any(registry.rules.host_type(h) == 'university' for h in e['hosts'])


def classify(e, registry):
    """Assign one class and, when applicable, a blocking condition."""
    match = registry.resolve(e['names'], e['hosts'], e['channels'])
    e['match'] = match
    e['blocked'] = (registry.exclusion(e['hosts'], e['channels'], e['names'], e['countries'])
                    or (registry.source_exclusion(match['source_ids']) if match['basis'] not in WEAK else None))
    sources = [registry.sources[s] for s in match['source_ids'] if s in registry.sources]
    active = [s for s in sources if s.get('enabled')]
    known = {ch for ch in e['channels'] if registry.by_channel.get(ch)}
    e['active_source_ids'] = sorted(s['id'] for s in active)
    e['proven_inventory'] = sum(registry.direct_jobs.get(s, 0) for s in match['source_ids']) if match['basis'] not in WEAK else 0
    e['failed_sources'] = [s['id'] for s in sources if not s.get('enabled') and str(s.get('status')) in ('endpoint-review-required', 'reviewed-disabled')]
    fresh = e['vacancy_ids'] - e['in_catalog']
    if e['blocked'] and e['blocked']['kind'] == 'exclusion':
        return 'documented-exclusion'
    if match['conflict']:
        return 'identity-conflict'
    if e.get('twin'):
        e['duplicate_of'] = e['twin']
        return 'duplicate'
    if match['level'] == UNRESOLVED:
        return 'new-company'
    if match['basis'] in WEAK or match['basis'] in ('same-domain', 'same-name-different-domain', 'national-domain'):
        return 'candidate-to-review'
    if set(e['channels']) - known and not active:
        return 'new-tenant-known-company'
    if active:
        return 'new-vacancy-known-source' if fresh and e['level'] >= 3 else 'active-source'
    return 'disabled-source-to-reassess' if sources else 'known-company-no-source'


def days(a, b):
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def score(e, registry, config, as_of):
    """Three separate 0-100 indices plus a documented combination, each with its reasons."""
    w, why = config['evidence'], dict(evidence=[], **{'yield': []}, cost=[])

    def add(kind, points, reason):
        if points:
            why[kind].append('%+.0f %s' % (points, reason))
        return points
    labels = {4: 'HR internship open to enrolled students', 3: 'HR internship, student eligibility not stated',
              2: 'internship without HR evidence', 1: 'HR title without internship evidence', 0: 'no usable signal'}
    ev = add('evidence', w['level'][str(e['level'])], labels[e['level']])
    if e['hosts'] and any(name_fits_domain(n, registry.rules.registrable(h)) for n in e['names'] for h in e['hosts']):
        ev += add('evidence', w['name_matches_domain'], 'declared name fits the declared domain')
    elif e['hosts'] and e['names']:
        ev += add('evidence', w['name_and_domain'], 'name and domain declared, not visibly related')
    elif e['names']:
        ev += add('evidence', w['name_only'], 'name only, no domain')
    if e['channels']:
        ev += add('evidence', w['known_channel'], 'ATS tenant linked by the advertisement')
    if e['dates'] >= 2:
        ev += add('evidence', w['second_date'], 'seen on two or more dates')
    if e['dates'] >= 3:
        ev += add('evidence', w['third_date'], 'seen on three or more dates')
    if e['match']['level'] == PROBABLE and e['match']['basis'] != 'name-only':
        ev += add('evidence', w['uncertain_identity'], 'identity needs review: ' + e['match']['basis'])

    y, half = config['yield'], config['yield']['half_life_days']
    recent = sum(0.5 ** (max(0, days(d, as_of)) / half) for d in e['hr_vacancies'].values())
    yi = add('yield', y['per_vacancy'] * min(y['max_vacancies'], recent),
             '%d distinct HR internship(s), weighted by recency' % len(e['hr_vacancies']))
    if len(e['hr_vacancies']) >= 2 and e['dates'] >= 2:
        yi += add('yield', y['repeat_cycles'], 'several vacancies over independent dates')
    if e['hr_vacancies'] and not e['active_source_ids']:
        yi += add('yield', y['not_covered_by_direct_source'], 'no active direct source')
    if e['proven_inventory']:
        yi += add('yield', y['proven_inventory'], 'its own source produced HR vacancies before')
    if e['countries'] and e['hr_vacancies']:
        scarce = min(registry.open_by_country.get(c, 0) for c in e['countries'])
        yi += add('yield', y['scarce_country_max'] * max(0, 1 - scarce / y['scarce_country_open']), 'country with %d open listings' % scarce)
    if e['english']:
        yi += add('yield', y['english_posting'], 'advertisement in English')
    if e['active_source_ids'] and e['match']['basis'] not in WEAK:
        yi += add('yield', y['already_monitored'], 'already monitored by an active source')
    if e['kind'] == 'name' and e['agency']:
        yi += add('yield', y['intermediary'], 'agency without an identifiable channel')
    elif e['agency']:
        yi += add('yield', y['agency'], 'staffing agency')
    if e['multi_employer']:
        yi += add('yield', y['multi_employer_host'], 'one domain used by several employers')

    c = config['cost']
    providers = {ch.partition(':')[0] for ch in e['channels']}
    if providers & registry.supported:
        co = add('cost', c['supported_ats'], 'ATS adapter already in production')
    elif providers:
        co = add('cost', c['known_ats_without_adapter'], 'ATS without production adapter')
    elif e['hosts']:
        co = add('cost', c['own_site'], 'own site, platform unknown')
    else:
        co = add('cost', c['no_site'], 'official site still to be found by hand')
    if e['failed_sources']:
        co += add('cost', c['structural_failures'], 'earlier structural failure in the registry')
    clamp = lambda x: round(max(0, min(100, x)), 1)
    ev, yi, co = clamp(ev), clamp(yi), clamp(co)
    k = config['weights']
    return dict(evidence=ev, **{'yield': yi}, cost=co, priority=round(k['evidence'] * ev + k['yield'] * yi + k['cost'] * (100 - co), 2), why=why)


def evidence_snapshot(e):
    return dict(level=e['level'], hr=sorted(hashlib.sha256(x.encode()).hexdigest()[:12] for x in e['hr_vacancies']), channels=e['channels'])


def fingerprint(e):
    return hashlib.sha256(json.dumps([e['class'], evidence_snapshot(e)], sort_keys=True).encode()).hexdigest()[:16]


def review_state(e, review, config, as_of):
    """Closed reviews reopen only for new evidence or a justified seasonal re-examination."""
    if e['blocked']:
        # Lifted only by editing the documented exclusions or the source registry, never by evidence or review here.
        return 'blocked', e['blocked']['reason']
    if not review or review['state'] == 'reopened':
        return 'pending', (review or {}).get('reason')
    if review['state'] == 'excluded':
        return 'blocked', review['reason']
    old, now, cfg = review['evidence'], evidence_snapshot(e), config['review']
    new = set(now['hr']) - set(old.get('hr', []))
    reasons = []
    if now['level'] > old.get('level', 0) and now['level'] >= 3:
        reasons.append('stronger evidence')
    if set(now['channels']) - set(old.get('channels', [])):
        reasons.append('new ATS tenant')
    if len(new) >= cfg['reopen_min_new_vacancies']:
        reasons.append('%d new HR vacancies' % len(new))
    if reasons:
        return 'reopened', ', '.join(reasons) + ' since ' + review['reviewed_on']
    if (review['state'] == 'unproductive' and days(review['reviewed_on'], as_of) >= cfg['seasonal_after_days']
            and date.fromisoformat(as_of).month in cfg['seasonal_months']):
        return 'seasonal-review', 'unproductive since %s, hiring season' % review['reviewed_on']
    return 'closed', review['state'] + ': ' + review['reason']


def build(vacancies, registry, config=None, *, as_of, reviews=None, surfaced=None):
    """Return the complete queue, ranked. Deterministic for identical inputs."""
    config, reviews, surfaced = config or load_config(), reviews or {}, surfaced or {}
    entities, anonymous = group(vacancies, registry.rules)
    out = []
    for e in entities.values():
        describe(e, registry)
        e['class'] = classify(e, registry)
        e['score'] = score(e, registry, config, as_of)
        alternates = [e['key']] + ['name:%s|%s' % (strict_name(n), '+'.join(e['countries'])) for n in e['names']]
        found = sorted((reviews[k] for k in alternates if k in reviews), key=lambda r: r['reviewed_on'])
        e['review'] = found[-1] if found else None
        e['state'], e['state_reason'] = review_state(e, e['review'], config, as_of)
        e['fingerprint'] = fingerprint(e)
        e['already_surfaced'] = surfaced.get(e['key'], (None,))[0] == e['fingerprint']
        e['queued'] = e['state'] in OPEN_STATES and e['class'] in ACTIONABLE and e['level'] >= config['queue']['min_level']
        del e['vacancies']
        out.append(e)
    out.sort(key=lambda e: (not e['queued'], -e['score']['priority'], e['key']))
    return dict(entities=out, anonymous_vacancies=anonymous, as_of=as_of)


def explain(e):
    """One readable sentence per index."""
    s = e['score']
    return 'priority %.1f | evidence %.0f: %s | potential %.0f: %s | cost %.0f: %s' % (
        s['priority'], s['evidence'], '; '.join(s['why']['evidence']) or '-', s['yield'], '; '.join(s['why']['yield']) or '-',
        s['cost'], '; '.join(s['why']['cost']) or '-')


def counts(queue):
    rows = queue['entities']
    return dict(entities=len(rows), classes=dict(sorted(Counter(e['class'] for e in rows).items())),
                identity=dict(sorted(Counter(e['match']['level'] for e in rows).items())),
                states=dict(sorted(Counter(e['state'] for e in rows).items())), queued=sum(e['queued'] for e in rows))
