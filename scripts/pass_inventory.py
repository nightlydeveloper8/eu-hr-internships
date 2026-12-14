"""Run with python -m scripts.pass_inventory. No catalog writes or application requests."""
import argparse
import re
import json
import time
from pathlib import Path

from collector.classify import fold, classify_role
from collector.pass_fr import FEED, candidates, inspect_detail
from collector.runtime import BudgetClient
from scripts.inventory_comparison import compare

STATE = Path('.staging/pass-state.json')


def shortlist(body):
    """Expand staging only. Government HR terminology is not application proof."""
    total, rows = candidates(body, include_unclassified=True)
    selected = []
    for row in rows:
        title = fold(row['title'])
        if classify_role('Stage – ' + row['title']):
            selected.append(row)
        elif re.search(r'\b(?:pfrh|gestionnaire du personnel|egalite professionnelle)\b', title):
            selected.append(dict(row, sector_review=True))
    return total, selected


def plan(rows, state, now):
    """Earliest deadline first. Never refresh an observation on a digest match."""
    queue = []
    for row in rows:
        old = state.get(row['id'], {})
        checked = old.get('at', 0)
        if checked > now or old.get('digest') != row['digest']:
            checked = 0
        if not checked or now - checked >= 36 * 3600:
            queue.append((checked, row))
    return [row for _, row in sorted(queue, key=lambda pair: pair[0])]


def run(client, state, limit, catalog):
    client.redirect_scope_allowed = lambda url: False

    def get(url):
        if not client.permitted(url):
            raise ValueError('Robots refusal')
        body, status, final = client.request(url, timeout=25)
        if status != 200 or final != url or getattr(client, 'response_challenge', False):
            raise ValueError('Unexpected response')
        return body

    total, rows = shortlist(get(FEED))
    previous = state.get('_inventory_snapshot', {})
    comparison = compare(rows, previous, catalog)
    titles = {fold(j['title']) for j in catalog}
    urls = {j['url'] for j in catalog}
    queue = plan(rows, state, time.time())
    for row in queue[:limit]:
        result = inspect_detail(row, get(row['url']).decode('utf-8'))
        state[row['id']] = dict(at=time.time(), digest=row['digest'], result=result)
    state['_inventory_snapshot'] = {row['id']: {'digest': row['digest']} for row in rows}
    # Do not interpret a missing RSS row as proof of closure.
    return dict(inventory=total, candidates=len(rows), due=len(queue), comparison=comparison,
                deferred=max(0, len(queue)-limit), inspected=min(limit, len(queue)),
                observations=[dict(ref=r['ref'], url=r['url'],
                                   sector_review=r.get('sector_review', False),
                                   possible_duplicate=r['url'] in urls or fold(r['title']) in titles,
                                   result=state[r['id']]['result'] if r in queue[:limit] else 'not-read')
                              for r in rows])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--details', default=5, type=int, choices=range(11))
    args = parser.parse_args()
    client = BudgetClient(seconds=160, max_requests=2 + args.details, delay=3)
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    start = time.monotonic()
    try:
        report = run(client, state, args.details, json.loads(Path('data/catalog.json').read_text())['jobs'])
        STATE.parent.mkdir(exist_ok=True)
        tmp = STATE.with_suffix('.tmp')
        tmp.write_text(json.dumps(state))
        tmp.replace(STATE)
        report.update(requests=client.requests, bytes=client.bytes, seconds=round(time.monotonic() - start, 3))
        print(json.dumps(report, indent=2))
    finally:
        import sys
        print(client.requests, client.bytes, round(time.monotonic() - start, 3), file=sys.stderr)


if __name__ == '__main__':
    main()
