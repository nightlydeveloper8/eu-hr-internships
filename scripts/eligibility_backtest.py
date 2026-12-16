"""Offline before/after of the shared student-eligibility assessment.

    python3 -m scripts.eligibility_backtest [--ref origin/main] [--output FILE]

Reads the labelled set, the published catalog and its Git history. No network,
no write outside --output. The stored text is one short excerpt per listing, so
the catalog replay is a lower bound: the full text is only seen in a run.
"""
import argparse
import json
import subprocess
import sys
import time
import tracemalloc
from collections import Counter
from pathlib import Path

from collector.classify import student_eligibility_for_country
from collector.eligibility import assess, published_value

ROOT = Path(__file__).resolve().parents[1]
CONFIRMED = ('required', 'admitted')


def git(*args):
    return subprocess.run(('git', *args), cwd=ROOT, check=True, capture_output=True, text=True).stdout


def labelled(rows):
    """Score "enrolled students may apply", with and without the new reading."""
    out = {}
    for name in ('existing national rules on every adapter', 'shared assessment'):
        total, by_country = Counter(), {}
        wrong = []
        for row in rows:
            if row['group'] == 'ambiguous':
                continue
            if name == 'shared assessment':
                got = assess(row['title'], row['text'], row['countries'])['state'] in CONFIRMED
            else:
                got = student_eligibility_for_country(row['countries'][0], row['title'], row['text']) == 'confirmed'
            want = row['state'] in CONFIRMED
            key = ('true' if got == want else 'false') + '_' + ('positive' if got else 'negative')
            total[key] += 1
            by_country.setdefault(row['countries'][0], Counter())[key] += 1
            if got != want:
                wrong.append(dict(country=row['countries'][0], title=row['title'], text=row['text'][:120], predicted=got))
        out[name] = dict(total=dict(total), by_country={k: dict(v) for k, v in sorted(by_country.items())}, wrong=wrong if name == 'shared assessment' else len(wrong))
    exact = [r for r in rows if r['group'] != 'ambiguous']
    out['exact_state_and_level'] = sum((a := assess(r['title'], r['text'], r['countries']))['state'] == r['state'] and a['level'] == r.get('level', a['level']) for r in exact)
    out['scored'], out['ambiguous'] = len(exact), [dict(title=r['title'], expected=r['state'], got=assess(r['title'], r['text'], r['countries'])['state'], note=r.get('note')) for r in rows if r['group'] == 'ambiguous']
    return out


def replay(jobs, adapters):
    """What the stored excerpts and titles support. Earlier confirmations from full text stay."""
    rows = [j for j in jobs if j['status'] == 'open']
    before, after, level, by_country, by_adapter = Counter(), Counter(), Counter(), {}, {}
    moved, direct_before, direct_after, observed, contradicted = Counter(), Counter(), Counter(), [], []
    for job in rows:
        old = job.get('student_eligibility') or 'missing'
        verdict = assess(job['title'], job.get('enrollment') or '', job['countries'])
        new = published_value(verdict) or 'missing'
        if old == 'confirmed' and new != 'confirmed':
            # The run read the full text; only a stored sentence that says otherwise counts against it.
            if job.get('enrollment'):
                contradicted.append(dict(id=job['id'], title=job['title'], state=verdict['state'], level=verdict['level']))
            new = old
        country, adapter = '+'.join(job['countries']), adapters.get(job['source_id'], job['source_type'])
        before[old] += 1
        after[new] += 1
        moved[old + ' -> ' + new] += 1
        for table, key in ((by_country, country), (by_adapter, adapter)):
            cell = table.setdefault(key, Counter())
            cell['open'] += 1
            cell['confirmed_before'] += old == 'confirmed'
            cell['confirmed_after'] += new == 'confirmed'
            cell['missing_before'] += old == 'missing'
            cell['missing_after'] += new == 'missing'
        if new == 'confirmed':
            level[verdict['level'] if verdict['state'] in CONFIRMED else 'not stored'] += 1
        if verdict['state'] in CONFIRMED and verdict['level'] == 'vocational_only':
            moved['vocational only, not counted as confirmed'] += 1
        if job.get('application_verification'):
            direct_before[old] += 1
            direct_after[new] += 1
        if verdict['state'] in ('excluded', 'conflicting', 'preferred'):
            observed.append(dict(id=job['id'], title=job['title'], countries=job['countries'], state=verdict['state']))
    return dict(open=len(rows), before=dict(before), after=dict(after), moves=dict(moved), levels_of_confirmed=dict(level), without_stored_excerpt=sum(not j.get('enrollment') for j in rows),
                direct=dict(before=dict(direct_before), after=dict(direct_after)), by_country={k: dict(v) for k, v in sorted(by_country.items(), key=lambda x: -x[1]['open'])},
                by_adapter={k: dict(v) for k, v in sorted(by_adapter.items(), key=lambda x: -x[1]['open'])}, observed_not_enforced=observed, earlier_confirmations_contradicted=contradicted)


def history(ref):
    """Every listing ever published with a stored excerpt, counted once per distinct text."""
    seen = {}
    commits = git('log', '--first-parent', '--format=%H', ref, '--', 'data/catalog.json').split()
    for commit in commits:
        for job in json.loads(git('show', commit + ':data/catalog.json'))['jobs']:
            if job.get('enrollment'):
                seen[(job['id'], job['enrollment'])] = job
    rows = list(seen.values())
    verdicts = [(assess(j['title'], j['enrollment'], j['countries']), j) for j in rows]
    old = lambda j: student_eligibility_for_country(j['countries'][0], j['title'], j['enrollment']) if len(j['countries']) == 1 else None
    return dict(snapshots=len(commits), listings=len({j['id'] for j in rows}), distinct_texts=len({j['enrollment'] for j in rows}), listing_texts=len(rows),
                states=dict(Counter(v['state'] for v, _ in verdicts)), levels=dict(Counter(v['level'] for v, _ in verdicts if v['state'] in CONFIRMED)),
                confirmed_by_existing_rules=sum(old(j) == 'confirmed' for _, j in verdicts), confirmed_by_assessment=sum(published_value(v) == 'confirmed' for v, _ in verdicts),
                existing_rules_only=sorted({(j['title'], j['enrollment'][:140], v['state'], v['level']) for v, j in verdicts if old(j) == 'confirmed' and published_value(v) != 'confirmed'}))


def cost(size=6000, count=600):
    """CPU and memory on synthetic full-length postings, built from labelled sentences."""
    rows = json.loads((ROOT / 'data/eligibility-evaluation.json').read_text())
    filler = ' '.join(r['text'] for r in rows if r['group'] == 'negative' and r['text'])
    texts = [((filler * 8)[i % 400:][:size] + ' ' + rows[i % len(rows)]['text'], rows[i % len(rows)]) for i in range(count)]
    start = time.process_time()
    for text, row in texts:
        assess(row['title'], text, row['countries'])
    seconds = time.process_time() - start
    tracemalloc.start()
    for text, row in texts[:50]:
        assess(row['title'], text, row['countries'])
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return dict(postings=count, characters=size, cpu_ms_per_posting=round(1000 * seconds / count, 2), peak_kb=round(peak / 1024), http_requests=0)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--ref', default='origin/main')
    ap.add_argument('--output')
    ap.add_argument('--no-history', action='store_true')
    args = ap.parse_args(argv)
    catalog = json.loads(git('show', args.ref + ':data/catalog.json'))
    adapters = {s['id']: s['adapter'] for s in json.loads(git('show', args.ref + ':data/sources.json'))}
    data = dict(catalog_updated_at=catalog['updated_at'], labelled=labelled(json.loads((ROOT / 'data/eligibility-evaluation.json').read_text())), replay=replay(catalog['jobs'], adapters), cost=cost())
    if not args.no_history:
        data['history'] = history(args.ref)
    text = json.dumps(data, ensure_ascii=False, indent=1) + '\n'
    if args.output:
        Path(args.output).write_text(text)
    else:
        print(text)
    return 0


if __name__ == '__main__':
    sys.exit(main())
