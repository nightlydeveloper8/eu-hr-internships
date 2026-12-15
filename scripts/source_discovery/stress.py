"""Synthetic scale and robustness run. Data is invented (.example domains) and proves nothing about real yield."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import resource
import subprocess
import sys
import tempfile
import time
from itertools import islice
from pathlib import Path

from .identity import Registry
from .queue import build, load_config
from .store import Store, write_batch

COUNTRIES = ('DE', 'FR', 'IT', 'NL', 'ES', 'PL', 'SE', 'BE', 'AT', 'CZ')


def rows(n, seed=31, cycle='synthetic:1', day='2026-12-14'):
    rng = random.Random(seed)
    for i in range(n):
        employer, kind = rng.randrange(max(1, n // 4)), rng.random()
        name = 'Synthetic %s%d %s' % (chr(65 + employer % 26), employer, rng.choice(('GmbH', 'S.p.A.', 'B.V.', 'AB')) if employer % 3 else 'GmbH')
        site = None if kind < .45 else 'https://%ssynthetic%d.example/jobs' % (rng.choice(('', 'www.', 'careers.')), employer)
        hr = rng.random() < .08
        yield dict(ns='eures', vid='syn-%d' % i, cycle=cycle, observed_on=day, countries=[COUNTRIES[employer % 10]], place='Place %d' % (i % 50),
                   employer=None if kind < .05 else name, site=site, channels=['recruitee:synthetic%d.recruitee.com' % employer] if kind > .97 else [],
                   title='Synthetic HR internship %d' % (i % 400) if hr else 'Synthetic role %d' % i, hr=hr, internship=hr or rng.random() < .5,
                   joint=hr, eligibility=rng.choice(('confirmed', 'not_stated', 'unknown')), language=rng.choice(('en', 'de', None)), published_on=day)


def corrupt(rng):
    return rng.choice((None, 42, [], 'text', {'ns': 'eures'}, {'ns': 'eures', 'vid': 'x', 'cycle': 'c', 'observed_on': '2026-99-99'},
                       {'ns': '../x', 'vid': 'a'}, {'ns': 'eures', 'vid': {'a': 1}, 'cycle': [], 'observed_on': 1}))


def measure(n):
    out, registry, config = dict(observations=n), Registry.load(), load_config()

    def timed(name, call):
        start = time.perf_counter()
        value = call()
        out[name + '_seconds'] = round(time.perf_counter() - start, 3)
        return value

    def digest(store):
        return hashlib.sha256(store.dump().encode()).hexdigest()
    with tempfile.TemporaryDirectory(prefix='pp31-stress-') as tmp:
        batch, path = write_batch(Path(tmp) / 'batch.jsonl', rows(n)), Path(tmp) / 'state.db'
        store = Store(path)
        timed('import', lambda: store.add_file(batch))
        out['state_bytes'] = path.stat().st_size
        queue = timed('queue', lambda: build(store.vacancies(), registry, config, as_of='2026-12-15'))
        out['entities'], out['queued'] = len(queue['entities']), sum(e['queued'] for e in queue['entities'])
        first = digest(store)
        out['reimport_same_file_skipped'] = timed('reimport_same_file', lambda: store.add_file(batch))['skipped']
        again = timed('reimport_full_dedup', lambda: store.add(rows(n)))
        out['reimport_changes'] = again['new_vacancies'] + again['new_versions'] + again['new_sightings']
        out['reimport_state_identical'] = digest(store) == first
        out['state_bytes_after_reimport'] = path.stat().st_size
        part = n // 20
        incremental = timed('next_cycle_5_percent', lambda: store.add(islice(rows(n, cycle='synthetic:2', day='2026-12-15'), part)))
        out['next_cycle_new_vacancies'] = incremental['new_vacancies']
        # Different order, every row twice, and 1 corrupt row in 20.
        rng = random.Random(7)
        mixed = [r for r in rows(n) for _ in (0, 1)] + [corrupt(rng) for _ in range(n // 20)]
        rng.shuffle(mixed)
        other = Store(Path(tmp) / 'other.db')
        result = other.add(mixed)
        out['shuffled_duplicated_corrupt_state_identical'] = digest(other) == first
        out['corrupt_rows_rejected'] = sum(result['rejected'].values())
    out['peak_rss_mb'] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('sizes', nargs='*', type=int, default=[1000, 10000, 100000])
    ap.add_argument('--one', action='store_true', help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if args.one:
        print(json.dumps(measure(args.sizes[0])))
        return 0
    # One process per size, so peak memory is not inherited.
    print(json.dumps([json.loads(subprocess.run([sys.executable, '-m', 'scripts.source_discovery.stress', '--one', str(n)], check=True, capture_output=True).stdout)
                      for n in args.sizes], indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
