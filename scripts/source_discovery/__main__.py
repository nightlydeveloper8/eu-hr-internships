"""Command line. Private data paths must be outside the repository; console output is aggregate."""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from scripts.discovery_registry import ROOT

from . import handoff, observe, report, vault
from .identity import Registry, alias_review, strict_name
from .queue import build, evidence_snapshot, load_config
from .store import REVIEW_STATES, Store, private_path, write_batch
from .tap import Sink, installed


def show(data):
    print(json.dumps(data, indent=1, sort_keys=True))


def write_private(path, text):
    path = private_path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with os.fdopen(os.open(path, os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o600), 'w', encoding='utf-8') as handle:
        handle.write(text)


def catalog_rows(path):
    """Observations from a catalog or an eures-state shard already on disk."""
    data = json.loads(Path(path).read_text())
    if 'parts' in data:
        batches = [(p['report'].get('checked_at'), p['jobs']) for p in data['parts']]
    else:
        batches = [(data.get('updated_at'), data.get('jobs', []))]
    for stamp, jobs in batches:
        for job in jobs:
            if job.get('status') != 'open':
                continue
            try:
                obs = observe.catalog(job, cycle='catalog:' + stamp[:19], observed_on=stamp[:10])
            except (KeyError, ValueError, TypeError):
                continue
            if obs:
                yield obs


def replay(paths, sink):
    """Shadow mode: recorded responses, one JSON object per file or line, no network."""
    sources = {s['adapter']: s for s in json.loads((ROOT / 'data/sources.json').read_text()) if s['adapter'] in observe.EXTRACTORS}
    for path in paths:
        text = Path(path).read_text()
        try:
            pages = [json.loads(text)]
        except ValueError:
            pages = []
            for line in text.splitlines():
                try:
                    pages.append(json.loads(line))
                except ValueError:
                    sink.stats['unreadable_pages'] += bool(line.strip())
        for page in pages:
            if not isinstance(page, dict):
                sink.stats['unreadable_pages'] += 1
            elif isinstance(page.get('jvs'), list):
                for row in page['jvs']:
                    sink.see(observe.eures, row, 'search', sources['eures-search'])
            elif 'jvProfiles' in page:
                sink.see(observe.eures, page, 'detail', sources['eures-search'])
            elif isinstance(page.get('hits'), list):
                for row in page['hits']:
                    sink.see(observe.jobtech, row, 'search', sources['jobtech-search'])
            else:
                sink.stats['unreadable_pages'] += 1


def make_queue(args):
    store, registry = Store(args.state), Registry.load()
    queue = build(store.vacancies(args.as_of), registry, load_config(), as_of=args.as_of,
                  reviews=store.reviews(args.as_of), surfaced=store.surfaced())
    return store, registry, queue


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    tail = []
    if '--' in argv:
        at = argv.index('--')
        argv, tail = argv[:at], argv[at + 1:]
    today = datetime.now(timezone.utc).date().isoformat()
    ap = argparse.ArgumentParser(prog='python -m scripts.source_discovery', description='Offline source discovery (PP-31)')
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('tap', help='run "collector.daily ARGS" unchanged and write minimal observations: tap --batch F -- collect ...')
    p.add_argument('--batch', required=True)
    p.add_argument('--min-level', type=int, default=1)
    p = sub.add_parser('shadow', help='extract observations from recorded responses, offline')
    p.add_argument('responses', nargs='+')
    p.add_argument('--batch', required=True)
    p.add_argument('--cycle', required=True)
    p.add_argument('--observed-on', required=True)
    p.add_argument('--min-level', type=int, default=1)
    for name in ('import', 'import-catalog', 'report', 'export', 'review', 'expire'):
        p = sub.add_parser(name)
        p.add_argument('--state', required=True, help='private SQLite file outside any Git repository')
        if name.startswith('import'):
            p.add_argument('files', nargs='+')
        else:
            p.add_argument('--as-of', default=today)
        if name == 'report':
            p.add_argument('--private')
            p.add_argument('--public')
            p.add_argument('--top', type=int, default=10)
        if name == 'export':
            p.add_argument('--registry')
            p.add_argument('--pp30')
            p.add_argument('--limit', type=int, default=25)
            p.add_argument('--mark', action='store_true', help='remember the exported candidates as surfaced')
        if name == 'review':
            p.add_argument('entity')
            p.add_argument('decision', choices=REVIEW_STATES)
            p.add_argument('--reason', required=True)
    p = sub.add_parser('import-history', help='daily feed observations from the local git history of the public catalog')
    p.add_argument('--state', required=True)
    p.add_argument('--ref', default='origin/main')
    p = sub.add_parser('import-dossier', help='record earlier manual outcomes so the same employers are not proposed again')
    p.add_argument('--state', required=True)
    p.add_argument('dossier')
    p = sub.add_parser('alias-review', help='sort the alias candidates of a PP-24 registry by independent evidence')
    p.add_argument('registry')
    p.add_argument('--output', help='private file with the pairs')
    for name in ('seal', 'unseal'):
        p = sub.add_parser(name)
        p.add_argument('source')
        p.add_argument('target')
        p.add_argument('--certificate', required=True)
        if name == 'unseal':
            p.add_argument('--key', required=True)
    args = ap.parse_args(argv)

    if args.cmd == 'tap':
        from collector import daily
        private_path(args.batch)
        now = datetime.now(timezone.utc)
        sink = Sink('run:' + (os.environ.get('COLLECTOR_RUN_ID') or now.strftime('%Y%m%dT%H%M%S')), now.date().isoformat(), args.min_level)
        saved, sys.argv = sys.argv, ['collector.daily', *tail]
        try:
            with installed(sink):
                daily.main()
        finally:
            sys.argv = saved
            try:
                write_batch(args.batch, sink.observations())
            except Exception:
                sink.stats['batch_write_failed'] += 1
        show(dict(observations=len(sink.rows), **sink.stats))
    elif args.cmd == 'shadow':
        sink = Sink(args.cycle, args.observed_on, args.min_level)
        replay(args.responses, sink)
        write_batch(args.batch, sink.observations())
        show(dict(observations=len(sink.rows), **sink.stats))
    elif args.cmd in ('import', 'import-catalog'):
        store = Store(args.state)
        for i, path in enumerate(args.files, 1):
            try:
                result = store.add_file(path) if args.cmd == 'import' else store.add(catalog_rows(path))
            except (OSError, ValueError, KeyError, TypeError) as exc:
                result = dict(failed=type(exc).__name__)  # one bad batch never stops the others
            show(dict(batch=i, **result))
    elif args.cmd == 'report':
        _, registry, queue = make_queue(args)
        summary = report.public(queue, registry)
        if args.private:
            write_private(args.private, report.private_markdown(queue, registry, args.top))
        if args.public:
            Path(args.public).write_text(report.public_markdown(summary))
        show(summary)
    elif args.cmd == 'export':
        store, registry, queue = make_queue(args)
        rows = handoff.registry_rows(queue, args.limit)
        drafts, missing = handoff.pp30_drafts(queue, registry.excluded)
        if args.registry:
            write_private(args.registry, handoff.dump(rows))
        if args.pp30:
            write_private(args.pp30, handoff.dump(drafts))
        if args.mark:
            keys = {r['entity'] for r in rows['candidates']}
            store.mark_surfaced([(e['key'], e['fingerprint']) for e in queue['entities'] if e['key'] in keys], args.as_of)
        show(dict(registry_candidates=len(rows['candidates']), new_since_last_export=sum(not r['already_surfaced'] for r in rows['candidates']),
                  pp30_drafts=len(drafts['hosts']), without_official_page=len(missing), authorizations_granted=0))
    elif args.cmd == 'review':
        store, _, queue = make_queue(args)
        entity = next((e for e in queue['entities'] if e['key'] == args.entity), None)
        if not entity:
            raise SystemExit('Unknown entity key')
        store.review(args.entity, args.decision, args.as_of, args.reason, evidence_snapshot(entity))
        show(dict(reviewed=1, state=args.decision))
    elif args.cmd == 'import-history':
        from .backtest import History
        store, history = Store(args.state), History(args.ref)
        show(store.add(history.observations(max(history.days))))
    elif args.cmd == 'import-dossier':
        store, data = Store(args.state), json.loads(Path(args.dossier).read_text())
        queue = build(store.vacancies(data['data']), Registry.load(), load_config(), as_of=data['data'])
        outcome = {strict_name(n): r for r in data['audit'] for n in [r['datore'], *r['denominazioni']]}
        states = dict(escluso='excluded', ammesso_hold='accepted', gia_attivo='accepted')
        done = 0
        for e in queue['entities']:
            row = next((outcome[strict_name(n)] for n in e['names'] if strict_name(n) in outcome), None)
            if row:
                missing = (row.get('riesame') or {}).get('condizione_mancante')
                store.review(e['key'], states.get(row['esito'], 'rejected'), data['data'],
                             'manual review: %s%s' % (row['esito'], ' (%s)' % missing if missing else ''), evidence_snapshot(e))
                done += 1
        show(dict(reviews=done, dossier_rows=len(data['audit'])))
    elif args.cmd == 'alias-review':
        result = alias_review(json.loads(Path(args.registry).read_text()), Registry.load())
        if args.output:
            write_private(args.output, handoff.dump(result))
        show(dict(result, pairs={k: len(v) for k, v in result['pairs'].items()}))
    elif args.cmd == 'expire':
        store = Store(args.state)
        show(dict(expired_vacancies=store.expire(args.as_of, load_config()['retention']['observations_days'])))
    elif args.cmd == 'seal':
        vault.seal(args.source, args.certificate, args.target)
        show(dict(sealed=1))
    else:
        vault.unseal(args.source, args.certificate, args.key, args.target)
        show(dict(unsealed=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
