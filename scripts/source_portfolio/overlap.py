"""Distinct opportunities behind catalog records, without changing the catalog.

certain       same identity key, or a copy already folded by the collector
probable      same employer, one title containing the other, different source, and a
              shared place or a pairing that is unique on both sides
repost        same source, same title and same city under another id
inconclusive  the feed hides the employer, or the place cannot be compared

Attribution is symmetric: a record present in two sources is exclusive to
neither, whichever was read first.
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict

from collector.classify import fold
from collector.pipeline import identity_keys
from collector.public_sources import title_key
from scripts.source_discovery.identity import loose_name
from scripts.source_discovery.observe import UNDISCLOSED

from .history import FEEDS, direct

NOISE = frozenset('h f m w d x i n b v nb the a an de het een la le les un une der die das in im fur for per di da del of en et und e y te op bij voor al s di il lo'.split())
# Words that only say "HR internship": sharing them alone is not evidence of identity.
GENERIC = frozenset('hr human resources rh hrm stage stages stagiair stagiaire stagiair e intern internship praktikum praktikant praktikantin stagista tirocinio '
                    'recruitment recruiting recruiter recrutement recruteur becario becari rrhh personal people'.split())


def words(title):
    return frozenset(w for w in title_key(title).split() if w not in NOISE)


def stem(employer):
    """First distinctive word of the employer name."""
    parts = [p for p in loose_name(employer).split('-') if p not in ('the', 'groupe', 'group', 'grupo', 'gruppo', 'stichting')]
    return parts[0] if parts else ''


def places(job):
    return frozenset(w for w in re.sub(r'[^a-z0-9]+', ' ', fold(job.get('city') or '')).split() if len(w) >= 4 and w not in ('kreisfreie', 'stadt', 'kreis', 'zuid', 'noord', 'provincia'))


def compatible(a, b):
    return bool(a) and bool(b) and (a <= b or b <= a)


class Union:
    def __init__(self, items):
        self.parent = {i: i for i in items}

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def join(self, a, b):
        a, b = sorted((self.find(a), self.find(b)))
        self.parent[b] = a

    def groups(self):
        out = defaultdict(list)
        for i in self.parent:
            out[self.find(i)].append(i)
        return out


def relations(jobs):
    """Pairs of records by strength. ``jobs`` is {id: job}; only records given are compared."""
    out = dict(certain=set(), probable=set(), repost=set(), inconclusive=set())
    keys = defaultdict(list)
    for jid, job in sorted(jobs.items()):
        for key in identity_keys(job):
            keys[key].append(jid)
    for ids in keys.values():
        out['certain'].update((ids[0], other) for other in ids[1:])
    named, hidden, by_country = defaultdict(list), [], defaultdict(list)
    for jid, job in sorted(jobs.items()):
        if UNDISCLOSED.match(job['employer']):
            hidden.append(jid)
        else:
            for c in job['countries']:
                named[(stem(job['employer']), c)].append(jid)
                by_country[c].append(jid)
    facts = {jid: (words(j['title']), places(j)) for jid, j in jobs.items()}
    pairs = []
    for ids in named.values():
        for i, a in enumerate(ids):
            for b in ids[i + 1:]:
                (ta, pa), (tb, pb) = facts[a], facts[b]
                same = jobs[a]['source_id'] == jobs[b]['source_id']
                if same:
                    if title_key(jobs[a]['title']) == title_key(jobs[b]['title']) and fold(jobs[a].get('city') or '') == fold(jobs[b].get('city') or ''):
                        out['repost'].add((a, b))
                elif compatible(ta, tb):
                    pairs.append((a, b, bool(pa & pb)))
    partners = Counter(i for a, b, _ in pairs for i in (a, b))
    for a, b, near in pairs:
        # Feeds publish a region and sites a town: without a shared word the place
        # cannot be compared, so only a one-to-one pairing with the full name counts.
        unique = partners[a] == partners[b] == 1 and loose_name(jobs[a]['employer']) == loose_name(jobs[b]['employer'])
        out['probable' if near or unique else 'inconclusive'].add((a, b))
    for a in hidden:
        ta, pa = facts[a]
        for c in jobs[a]['countries']:
            for b in by_country[c]:
                tb, pb = facts[b]
                # A hidden employer never confirms identity; a distinctive shared title is only a lead.
                if jobs[a]['source_id'] != jobs[b]['source_id'] and ta and (ta == tb or (len((ta & tb) - GENERIC) >= 2 and compatible(ta, tb))):
                    out['inconclusive'].add((a, b))
    out['probable'] -= out['certain']
    out['repost'] -= out['certain']
    return out


def sources_of(job, feed_ids):
    """Every source known to carry the record, copies folded by the collector included."""
    found = {job['source_id']} | set(job.get('duplicate_source_ids') or ())
    if any('europa.eu/eures' in u for u in (job.get('public_listing_urls') or []) + (job.get('related_listing_urls') or [])):
        found |= {s for s in feed_ids if 'eures' in s}
    return found


def matching(left, edges):
    """Largest number of ``left`` records that can have a different twin each."""
    owner = {}

    def place(a, seen):
        for b in sorted(edges.get(a, ())):
            if b not in seen:
                seen.add(b)
                if b not in owner or place(owner[b], seen):
                    owner[b] = a
                    return True
        return False
    return sum(place(a, set()) for a in sorted(left))


def attribution(jobs):
    """Leave-one-out value of every source over open records.

    ``exclusive_max`` discounts certain twins only, ``exclusive_likely`` also
    probable ones and reposts, ``exclusive_min`` also as many inconclusive twins
    as can hold at once, one advertisement matching at most one other. ``lost_without`` is what the catalog
    would lose, in distinct opportunities, if the source disappeared.
    """
    current = {i: j for i, j in jobs.items() if j['status'] == 'open'}
    rel = relations(current)
    feed_ids = {j['source_id'] for j in jobs.values() if j['source_type'] in FEEDS}
    result = {}
    for name, kinds in (('max', ('certain',)), ('likely', ('certain', 'repost', 'probable'))):
        union = Union(current)
        for kind in kinds:
            for a, b in rel[kind]:
                union.join(a, b)
        groups = union.groups()
        root = {i: g for g, ids in groups.items() for i in ids}
        carriers = {g: set().union(*(sources_of(current[i], feed_ids) for i in ids)) for g, ids in groups.items()}
        proof = {g: {s for i in ids if direct(current[i]) for s in [current[i]['source_id']]} for g, ids in groups.items()}
        result[name] = dict(
            opportunities=len(groups),
            attributed=Counter(s for c in carriers.values() for s in c),
            exclusive=Counter(next(iter(c)) for c in carriers.values() if len(c) == 1),
            direct_exclusive=Counter(next(iter(p)) for p in proof.values() if len(p) == 1))
    # Inconclusive twins between the distinct opportunities of the likely reading.
    edges = defaultdict(set)
    for a, b in rel['inconclusive']:
        a, b = root[a], root[b]
        if a != b:
            edges[a].add(b)
            edges[b].add(a)
    feed = {g for g in groups if carriers[g] & feed_ids}
    doubtful = {}
    for source in {s for c in carriers.values() for s in c}:
        own = {g for g in groups if carriers[g] == {source}}
        doubtful[source] = matching(own, {g: edges[g] - own for g in own})
    floor = len(groups) - matching(feed, {g: edges[g] - feed for g in feed})
    sources = set(result['max']['attributed'])
    rows = {s: dict(attributed=result['likely']['attributed'][s], exclusive_min=result['likely']['exclusive'][s] - doubtful[s], exclusive_likely=result['likely']['exclusive'][s],
                    exclusive_max=result['max']['exclusive'][s], shared=result['likely']['attributed'][s] - result['likely']['exclusive'][s],
                    direct_exclusive=result['likely']['direct_exclusive'][s]) for s in sorted(sources)}
    for row in rows.values():
        row['remaining_without'] = result['likely']['opportunities'] - row['exclusive_likely']
    return dict(records=len(current), opportunities=dict({k: v['opportunities'] for k, v in result.items()}, min=floor), pairs={k: len(v) for k, v in rel.items()}, sources=rows, relations=rel)
