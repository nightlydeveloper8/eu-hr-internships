"""Retrospective benchmarks on real project history (offline, reads local git objects).

1. Temporal: freeze registry and catalog on a past day, rank the employers
   then visible only through public feeds, count vacancies first seen later.
2. Labelled: rank the employers reviewed by hand on 7 December 2026 with data
   available the day before, compare with the recorded outcome and cost.

Output is aggregate. Ranking functions never receive data after the cutoff.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from collector.public_sources import title_key
from scripts.discovery_registry import DEFAULT_DIR, ROOT

from . import observe
from .identity import Registry, loose_name, strict_name
from .queue import build, load_config
from .store import Store

KS = (10, 25, 50)
DOSSIER = 'docs/staging/proven-hr-hirers-activation-20261207.json'
NO_SOURCE = ('active-source', 'new-vacancy-known-source', 'documented-exclusion')


def git(*args):
    return subprocess.run(['git', '-C', str(ROOT), *args], check=True, capture_output=True).stdout


def snapshots(ref='origin/main'):
    """Last published catalog of each day: {day: commit}."""
    out = {}
    for line in git('log', '--reverse', '--format=%H %cI', ref, '--', 'data/catalog.json').decode().splitlines():
        commit, stamp = line.split(' ')
        out[stamp[:10]] = commit
    return out


def load(commit, name):
    return json.loads(git('show', '%s:data/%s.json' % (commit, name)))


class History:
    def __init__(self, ref='origin/main'):
        self.days, self.cache = snapshots(ref), {}

    def jobs(self, day):
        if day not in self.cache:
            self.cache[day] = load(self.days[day], 'catalog')['jobs']
        return self.cache[day]

    def store(self, until):
        """Feed observations visible up to and including ``until``; one cycle per day."""
        store = Store(':memory:')
        store.add(self.observations(until))
        return store

    def observations(self, until):
        for day in sorted(d for d in self.days if d <= until):
            for job in self.jobs(day):
                if job['status'] == 'open':
                    obs = observe.catalog(job, cycle='day:' + day, observed_on=day)
                    if obs and obs['ns'] in ('eures', 'jobtech') and obs['employer']:
                        yield obs

    def registry(self, day):
        commit = self.days[day]
        excluded = json.loads((DEFAULT_DIR / 'excluded-hosts.json').read_text())['hosts']
        # An exclusion decided after the cutoff was not known at the cutoff.
        return Registry(load(commit, 'sources'), load(commit, 'companies'), self.jobs(day), [x for x in excluded if x['decided_on'] <= day])

    def queue(self, day):
        return build(self.store(day).vacancies(), self.registry(day), load_config(), as_of=day)


def shuffle_key(key):
    return hashlib.sha256(key.encode()).hexdigest()


def rankings(pool):
    """A is evaluated by simulation; ties in B and C break by hash, never alphabetically."""
    return {'B frequency': sorted(pool, key=lambda e: (-e['sightings'], shuffle_key(e['key']))),
            'C university HR evidence': sorted(pool, key=lambda e: (-e['confirmed'], -len(e['hr_vacancies']), shuffle_key(e['key']))),
            'D proposed': sorted(pool, key=lambda e: (-e['score']['priority'], e['key']))}


def enrich(queue, store):
    sightings, confirmed = defaultdict(int), defaultdict(int)
    for v in store.vacancies():
        key = strict_name(v['employer'])
        sightings[key] += len(v['sightings'])
        confirmed[key] += observe.level(v) == 4
    for e in queue['entities']:
        names = {strict_name(n) for n in e['names']}
        e['sightings'], e['confirmed'] = sum(sightings[n] for n in names), sum(confirmed[n] for n in names)
    return queue['entities']


def random_baseline(values, k, seed=31, runs=5000):
    rng = random.Random(seed)
    means = sorted(sum(rng.sample(values, k)) / k for _ in range(runs))
    return dict(mean=round(sum(values) / len(values), 3), low=round(means[int(.025 * runs)], 3), high=round(means[int(.975 * runs)], 3))


def evaluate(pool, label, gain=None):
    """precision@k for every strategy over the same pool and the same k."""
    out = {'pool': len(pool), 'positives': sum(label(e) for e in pool), 'k': {}}
    ranked = rankings(pool)
    for k in KS:
        if k > len(pool):
            out['k'][k] = 'pool smaller than k'
            continue
        row = {'A random': random_baseline([int(label(e)) for e in pool], k)}
        for name, order in ranked.items():
            top = order[:k]
            row[name] = dict(precision=round(sum(label(e) for e in top) / k, 3), productive=sum(label(e) for e in top))
            if gain:
                row[name]['later_vacancies'] = sum(gain(e) for e in top)
        out['k'][k] = row
    return out


def temporal(history, cutoff, mirrors=False):
    """Upper bound by default: any new title counts. With ``mirrors`` a title containing, or contained
    in, an earlier one of the same employer is treated as the same vacancy: a lower bound."""
    last = max(history.days)
    queue = history.queue(cutoff)
    pool = [e for e in enrich(queue, history.store(cutoff)) if e['level'] >= 3 and e['class'] not in NO_SOURCE]
    known_ids = {j['id'] for d in history.days if d <= cutoff for j in history.jobs(d)}
    old = defaultdict(set)
    for d in history.days:
        for j in history.jobs(d) if d <= cutoff else ():
            old[loose_name(j['employer'])].add(frozenset(title_key(j['title']).split()))
    later, reposts, own, seen = defaultdict(set), Counter(), defaultdict(set), set()
    for d in sorted(history.days):
        if d <= cutoff:
            continue
        for j in history.jobs(d):
            if j['id'] in known_ids or j.get('internship_type') != 'internship':
                continue
            key = loose_name(j['employer'])
            words = frozenset(title_key(j['title']).split())
            # A repost or the employer's own copy of a known advertisement is not a new vacancy.
            if any(words == known or (mirrors and (words <= known or known <= words)) for known in old.get(key, ())):
                reposts[key] += j['id'] not in seen
                seen.add(j['id'])
                continue
            later[key].add((title_key(j['title']), j.get('city')))
            if j['source_type'] not in ('eures-search', 'jobtech-search'):
                own[key].add(j['id'])
    def gain(e):
        return len(set().union(*(later.get(loose_name(n), set()) for n in e['names'])))
    result = evaluate(pool, lambda e: gain(e) > 0, gain)
    final = history.registry(last)
    activated = [e for e in pool if any(final.sources[s].get('enabled') for s in final.resolve(e['names'], [], [])['source_ids'])]
    result.update(cutoff=cutoff, last_day=last, horizon_days=(len([d for d in history.days if d > cutoff])),
                  reposts_excluded=sum(reposts[loose_name(n)] for e in pool for n in e['names']),
                  later_vacancies_from_an_own_source=sum(len(own[loose_name(n)]) for e in pool for n in e['names']),
                  source_activated_after_cutoff=len(activated), classes=dict(Counter(e['class'] for e in pool)))
    return result


def labelled(history, cutoff='2026-12-06'):
    dossier = json.loads((ROOT / DOSSIER).read_text())
    outcome = {strict_name(n): r for r in dossier['audit'] for n in r['denominazioni'] + [r['datore']]}
    entities = enrich(history.queue(cutoff), history.store(cutoff))
    pool, seen, missing = [], set(), set()
    for e in sorted(entities, key=lambda e: (-e['score']['priority'], e['key'])):
        row = next((outcome[strict_name(n)] for n in e['names'] if strict_name(n) in outcome), None)
        if not row or row['esito'] == 'gia_attivo' or row['datore'] in seen:
            continue
        seen.add(row['datore'])
        pool.append(dict(e, outcome=row['esito'], employer=row['datore']))
    missing = {r['datore'] for r in dossier['audit'] if r['esito'] != 'gia_attivo'} - seen
    jobs = history.jobs(max(history.days))
    source_of = {s['datore']: s['source_id'] for s in dossier['sources']}
    for r in dossier['audit']:
        if r['esito'] == 'ammesso_hold' and r['datore'] not in source_of:
            source_of[r['datore']] = 'held-proven-' + r['datore'].lower().replace(' ', '-')
    produced = defaultdict(list)
    for j in jobs:
        produced[j['source_id']].append(j)
    feed, feed_open = defaultdict(set), defaultdict(set)
    for d in sorted(history.days):
        for j in history.jobs(d):
            if j['source_type'] in ('eures-search', 'jobtech-search'):
                key = loose_name(j['employer']).split('-')[0]
                feed[key].add(frozenset(title_key(j['title']).split()))
                if d == max(history.days) and j['status'] == 'open':
                    feed_open[key].add(frozenset(title_key(j['title']).split()))

    ids_in_feed = {j['id'] for d in history.days for j in history.jobs(d) if j['source_type'] in ('eures-search', 'jobtech-search')}

    def mirrored(j, where):
        """Same employer stem and one title containing all the words of the other."""
        words = frozenset(title_key(j['title']).split())
        return any(words <= other or other <= words for other in where.get(loose_name(j['employer']).split('-')[0], ()))
    rows = [j for s in source_of.values() for j in produced.get(s, [])]

    def yields(e):
        return len(produced.get(source_of.get(e['employer']), []))
    probes = [dossier['costo_sonde'], dossier['riesame_20261207']['costo_sonde']]
    reviewed = len(pool) + len(missing)
    gets, size = sum(p['get'] for p in probes), sum(p['byte'] for p in probes)
    activated = len(source_of)
    return dict(
        cutoff=cutoff, reviewed=reviewed, not_visible_at_cutoff=len(missing), outcomes=dict(Counter(e['outcome'] for e in pool)),
        admitted=evaluate(pool, lambda e: e['outcome'] == 'ammesso_hold'), produced_hr=evaluate(pool, lambda e: yields(e) > 0, yields),
        excluded_in_top={name: {k: sum(e['outcome'] == 'escluso' for e in order[:k]) for k in KS if k <= len(pool)} for name, order in rankings(pool).items()},
        cost=dict(get=gets, bytes=size, http_seconds=round(sum(p['secondi_http'] for p in probes), 1), get_per_reviewed_employer=round(gets / reviewed, 2),
                  get_per_prepared_source=round(gets / activated, 1)),
        prepared_sources=activated, sources_with_hr_vacancy=sum(bool(produced.get(s)) for s in source_of.values()), vacancies=len(rows),
        open_now=sum(j['status'] == 'open' for j in rows), direct_now=sum(bool(j.get('application_verification')) and j['status'] == 'open' for j in rows),
        first_seen_after_activation_day=sum(j['first_discovered_at'][:10] > '2026-12-07' for j in rows),
        same_vacancy_seen_in_feed=sum(mirrored(j, feed) or j['id'] in ids_in_feed for j in rows),
        open_in_both_channels_today=sum(j['status'] == 'open' and mirrored(j, feed_open) for j in rows))


def supply(history):
    """How many named employers with HR internships the feeds reveal, and how fast."""
    first, vac = {}, defaultdict(set)
    for day in sorted(history.days):
        for j in history.jobs(day):
            if j['source_type'] in ('eures-search', 'jobtech-search') and not observe.UNDISCLOSED.match(j['employer']):
                key = loose_name(j['employer'])
                first.setdefault(key, day)
                vac[key].add((title_key(j['title']), j.get('city')))
    start = min(first.values())
    weekly = Counter(date.fromisoformat(d).isocalendar()[1] for d in first.values() if d != start)
    jobs = history.jobs(max(history.days))
    feed = [j for j in jobs if j['source_type'] in ('eures-search', 'jobtech-search')]
    return dict(named_employers=len(first), first_day=start, visible_first_day=sum(d == start for d in first.values()), new_by_iso_week=dict(sorted(weekly.items())),
                single_vacancy_employers=sum(len(v) == 1 for v in vac.values()), feed_records=len(feed),
                feed_records_without_employer=sum(bool(observe.UNDISCLOSED.match(j['employer'])) for j in feed))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--ref', default='origin/main')
    ap.add_argument('--cutoffs', default='2026-11-20,2026-11-27,2026-12-04')
    ap.add_argument('--output')
    args = ap.parse_args(argv)
    history = History(args.ref)
    result = dict(ref=git('rev-parse', args.ref).decode().strip(), supply=supply(history),
                  temporal=[dict(temporal(history, c), positives_lower_bound=temporal(history, c, True)['positives']) for c in args.cutoffs.split(',')], labelled=labelled(history))
    text = json.dumps(result, indent=1, sort_keys=True, ensure_ascii=False)
    if args.output:
        Path(args.output).write_text(text + '\n')
    print(text)
    return 0


if __name__ == '__main__':
    sys.exit(main())
