"""python -m scripts.source_portfolio --output DIR [--scan observations.json]

Offline. Needs the repository history. DIR must be outside any Git repository
unless --public-summary is the only output requested.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

from scripts.source_discovery.identity import Registry
from scripts.source_discovery.store import private_path

from .history import Ledger
from .report import START, build, markdown

SUMMARY = ('window', 'totals', 'families', 'request_types', 'passes', 'flows', 'agencies', 'sectors', 'scan', 'eligibility', 'reservoir', 'headroom', 'allocation', 'anomalies')


def main(argv=None):
    ap = argparse.ArgumentParser(prog='python -m scripts.source_portfolio', description=__doc__.split('\n')[0])
    ap.add_argument('--ref', default='origin/main')
    ap.add_argument('--start', default=START, help='first day of the comparison window')
    ap.add_argument('--scan', help='observations.json of an existing weekly discovery run, already downloaded')
    ap.add_argument('--output', help='private directory for the full JSON and Markdown report')
    ap.add_argument('--public-summary', help='aggregate JSON without the per-source tables')
    args = ap.parse_args(argv)
    target = private_path(args.output) if args.output else None
    ledger = Ledger.load(args.ref)
    scan = json.loads(Path(args.scan).read_text()) if args.scan else None
    end = ledger.last_day
    week = (date.fromisoformat(end) - timedelta(days=7)).isoformat()
    previous = (date.fromisoformat(week) - timedelta(days=5)).isoformat()
    splits = [(a, b) for a, b in ((previous, week), (week, end)) if a > args.start]
    data = build(ledger, start=args.start, scan=scan, registry=Registry.load(), splits=splits)
    if target:
        target.mkdir(parents=True, exist_ok=True, mode=0o700)
        (target / 'portfolio.json').write_text(json.dumps(data, indent=1, sort_keys=True, ensure_ascii=False) + '\n')
        (target / 'portfolio.md').write_text(markdown(data))
    if args.public_summary:
        Path(args.public_summary).write_text(json.dumps({k: data[k] for k in SUMMARY}, indent=1, sort_keys=True, ensure_ascii=False) + '\n')
    print(json.dumps(dict(data['totals'], headroom=data['headroom']), indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
