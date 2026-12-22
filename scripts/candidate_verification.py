"""Bounded staging verification of an explicit, reviewed list of candidate sources.

Reuses the production adapters through ``process_source(..., staging=True)``:
robots.txt, reviewed hosts, redirect scope, classification and policy v2
verification are the collector's own. This script only adds the admission
gate for the reviewed list, a byte cap, catalog overlap and a report.
Nothing is written to the registry or to the public catalog.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from collector.classify import canonical_url  # noqa: E402
from collector.runtime import BudgetClient, CollectionBudgetExceeded  # noqa: E402

LIST_PATH = ROOT / 'docs/staging/candidate-verification.json'
# Adapters whose disabled sources the collector already reads in staging.
STAGING_ADAPTERS = ('sitemap-jobposting', 'workday', 'traffit', 'softgarden', 'homerun', 'teamtailor', 'recruitee',
                    'watched-vacancy')
CAPS = dict(max_requests=12, max_seconds=180, max_bytes=5_000_000)
REVIEW_FIELDS = ('permission_basis', 'review_notes', 'reviewed_on')
HOST = re.compile(r'^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+$')


class ByteBudgetClient(BudgetClient):
    """BudgetClient that also stops once the response bytes exceed a cap."""

    def __init__(self, seconds, max_requests, max_bytes, delay=2):
        super().__init__(seconds=seconds, max_requests=max_requests, delay=delay)
        self.max_bytes = max_bytes

    @property
    def response_read_limit(self):
        # Read at most one byte past the remaining budget, so an oversized
        # body is detected without downloading the rest of it.
        return max(0, self.max_bytes - self.bytes) + 1

    def _send(self, *args, **kwargs):
        # The collector's Client reads up to 20 MB per response. Only for this
        # staging client, cap each read at the remaining byte budget. The
        # production collector is untouched.
        from collector import adapters
        original = adapters.build_opener
        limit = self.response_read_limit

        class Capped:
            def __init__(self, response):
                self._response = response
            def __getattr__(self, name):
                return getattr(self._response, name)
            def __enter__(self):
                self._response.__enter__()
                return self
            def __exit__(self, *exc):
                return self._response.__exit__(*exc)
            def read(self, amount=-1):
                return self._response.read(limit if amount is None or amount < 0 else min(amount, limit))

        class Opener:
            def __init__(self, opener):
                self._opener = opener
            def open(self, *a, **k):
                return Capped(self._opener.open(*a, **k))

        adapters.build_opener = lambda *a, **k: Opener(original(*a, **k))
        try:
            return super()._send(*args, **kwargs)
        finally:
            adapters.build_opener = original

    def check(self):
        super().check()
        if self.bytes >= self.max_bytes:
            raise CollectionBudgetExceeded('Byte budget exhausted; checkpoint retained')

    def request(self, *args, **kwargs):
        result = super().request(*args, **kwargs)
        if self.bytes > self.max_bytes:
            raise CollectionBudgetExceeded('Byte budget exceeded by a response; body discarded')
        return result


def admit(entry, registry_by_id, held_company_ids=frozenset(), held_source_ids=frozenset()):
    """Return (source, None) for an admissible entry, else (None, reason)."""
    if not isinstance(entry, dict) or entry.get('pilot_authorized') is not True:
        return None, 'not-authorized'
    if 'source_id' in entry and 'source' in entry:
        return None, 'ambiguous-entry'
    if 'source_id' in entry:
        source = registry_by_id.get(entry['source_id'])
        if source is None:
            return None, 'unknown-source'
    else:
        source = entry.get('source')
        if not isinstance(source, dict) or not source.get('id'):
            return None, 'missing-source'
        if source['id'] in registry_by_id:
            return None, 'inline-id-collides-with-registry'
    if (source.get('collection_activation_hold') or source.get('company_id') in held_company_ids
            or source['id'] in held_source_ids):
        return None, 'collection-activation-hold'
    if source.get('enabled') is not False:
        return None, 'source-not-disabled'
    if source.get('adapter') not in STAGING_ADAPTERS:
        return None, 'adapter-not-staging-capable'
    if source.get('access_review') != 'allowed':
        return None, 'access-review-not-allowed'
    if any(not source.get(field) for field in REVIEW_FIELDS):
        return None, 'terms-review-incomplete'
    hosts = source.get('allowed_hosts')
    if not hosts or not all(isinstance(h, str) and HOST.match(h) for h in hosts):
        return None, 'invalid-allowed-hosts'
    if source.get('adapter') == 'recruitee':
        if source.get('feed_format') != 'recruitee-public-xml' or source.get('application_check') != 'recruitee-linked':
            return None, 'recruitee-review-config-required'
        try:
            feed = urlsplit(source.get('feed_url', ''))
            evidence = urlsplit(source.get('ownership_evidence_url', ''))
            if (feed.scheme != 'https' or feed.hostname not in hosts or feed.port not in (None, 443)
                    or feed.username or feed.password or feed.path != '/api/feeds/offers.xml'
                    or feed.query or feed.fragment):
                return None, 'invalid-recruitee-feed'
            if (source.get('ownership_scope') != 'reviewed-hosts' or evidence.scheme != 'https'
                    or not evidence.hostname or evidence.username or evidence.password
                    or evidence.port not in (None, 443) or not source.get('ownership_review_notes')):
                return None, 'ownership-review-incomplete'
            if any(date.fromisoformat(source.get(key, '')) > datetime.now(timezone.utc).date()
                   for key in ('ownership_reviewed_on', 'reviewed_on')):
                return None, 'ownership-review-incomplete'
        except (ValueError, TypeError):
            return None, 'ownership-review-incomplete'
    for key, cap in CAPS.items():
        value = entry.get(key)
        if not isinstance(value, int) or not 0 < value <= cap:
            return None, f'invalid-{key}'
    return source, None


def block_reason(report, statuses):
    error = (report.get('error') or '').lower()
    if report.get('status') == 'ok':
        return None
    for code in (401, 403, 429, 451):
        if statuses.get(code):
            return f'http-{code}'
    for pattern, reason in (('budget', 'budget-exhausted'), ('robots', 'robots'),
                            ('captcha|challenge|security verification', 'challenge'),
                            ('login|sign in|anmelden', 'login'), ('redirect|outside the reviewed host', 'redirect-off-scope'),
                            ('incomplete', 'incomplete-response'), ('unexpected', 'unexpected-response-or-redirect'), ('duplicate', 'duplicate-ids')):
        if re.search(pattern, error):
            return reason
    return 'error' if report.get('status') == 'failed' else 'partial'


def summarize(source, report, jobs, catalog_jobs, client, seconds, stamp):
    from collector.classify import fold
    from collector.pipeline import identity_keys
    from collector.verification import verified_job
    known = set()
    for j in catalog_jobs:
        known |= identity_keys(j)
    titles = {(fold(j.get('employer', '')), fold(j.get('title', ''))) for j in catalog_jobs}

    def reconcile(job):
        if identity_keys(job) & known:
            return 'certain-match'
        if (fold(job.get('employer', '')), fold(job.get('title', ''))) in titles:
            return 'probable-duplicate'
        return 'unreconciled'

    states = {j['id']: reconcile(j) for j in jobs}
    present = [j for j in jobs if states[j['id']] == 'certain-match']
    probable = [j for j in jobs if states[j['id']] == 'probable-duplicate']
    exclusive = [j for j in jobs if states[j['id']] == 'unreconciled']
    statuses = dict(client.http_statuses)
    reason = block_reason(report, statuses)
    error = report.get('error') or ''
    return dict(
        source_id=source['id'], adapter=source['adapter'], hosts=source['allowed_hosts'],
        robots='disallowed-or-unreadable' if re.search('robots', error, re.I) else ('read' if client.requests else 'not-read'),
        terms_review=dict(reviewed_on=source['reviewed_on'], permission_basis_present=True),
        http_statuses={str(k): v for k, v in sorted(statuses.items())},
        inventory_readable=report.get('status') == 'ok' and report.get('inventory_complete', True) is not False,
        inventory_vacancies=report.get('collected', 0),
        inspected=report.get('records_inspected', 0),
        filter_reasons=report.get('candidate_filter_reasons', {}),
        hr_internship_candidates=len(jobs),
        student_eligibility={k: sum(j.get('student_eligibility') == k for j in jobs) for k in ('confirmed', 'not_stated')},
        open_verified=sum(verified_job(j, stamp) for j in jobs),
        leads=sum(not verified_job(j, stamp) for j in jobs),
        application_proofs=sum(bool(j.get('application_verification')) and verified_job(j, stamp) for j in jobs),
        already_in_catalog=len(present), probable_duplicates=len(probable),
        potentially_exclusive=len(exclusive),
        exclusivity_note='unreconciled candidates, not demonstrated exclusivity',
        unreconciled_sample=[dict(id=j['id'], title=j['title'], url=j['url'], country=j.get('country'),
                               workplace_languages=j.get('workplace_languages'),
                               language_requirements=j.get('language_requirements')) for j in exclusive[:20]],
        requests=client.requests, bytes=client.bytes, seconds=round(seconds, 3),
        status=report.get('status'), blocked_reason=reason, error=error[:200] or None,
    )


def markdown(rows):
    """Self-contained summary: every indicator needed to judge a source."""
    out = []
    for r in rows:
        out.append(f"### {r['source_id']}\n")
        if 'inventory_vacancies' not in r:
            out.append(f"- **Esito:** non eseguita — `{r['blocked_reason']}`; 0 GET\n")
            continue
        http = ', '.join(f'{k}×{v}' for k, v in r['http_statuses'].items()) or 'nessuna'
        reasons = ', '.join(f'{k} {v}' for k, v in sorted(r['filter_reasons'].items())) or 'nessuno'
        eligibility = r['student_eligibility']
        out.append('\n'.join([
            f"- **Esito:** {r['status']}; blocco: `{r['blocked_reason'] or 'nessuno'}`" + (f" — {r['error']}" if r['error'] else ''),
            f"- **Accesso:** host {', '.join(r['hosts'])}; robots {r['robots']}; termini rivisti il {r['terms_review']['reviewed_on']}; HTTP {http}",
            f"- **Inventario:** leggibile {'sì' if r['inventory_readable'] else 'no'}; vacancy {r['inventory_vacancies']}; ispezionate {r['inspected']}",
            f"- **Scarti:** {reasons}",
            f"- **Stage HR candidati:** {r['hr_internship_candidates']} (idoneità confermata {eligibility['confirmed']}, non indicata {eligibility['not_stated']})",
            f"- **Annunci aperti verificati:** {r['open_verified']}",
            f"- **Candidature dirette verificate (policy v2):** {r['application_proofs']}",
            f"- **Lead non verificati:** {r['leads']}",
            f"- **Riconciliazione:** match certo {r['already_in_catalog']}; probabile duplicato {r['probable_duplicates']}; "
            f"non riconciliati (potenzialmente esclusivi, non dimostrati) {r['potentially_exclusive']}",
            f"- **Costo:** {r['requests']} GET, {r['bytes']} byte, {r['seconds']} s",
        ]) + '\n')
        for job in r['unreconciled_sample'][:10]:
            out.append(f"  - non riconciliato: {job['title']} — {job['url']}\n")
    return '\n'.join(out) if out else 'Nessuna fonte nell\'elenco revisionato.\n'


def run(entries, registry, catalog_jobs, process, client_factory, clock=time.monotonic,
        held_company_ids=frozenset(), held_source_ids=frozenset()):
    by_id = {s['id']: s for s in registry}
    rows, seen = [], set()
    for entry in entries:
        source, reason = admit(entry, by_id, held_company_ids, held_source_ids)
        label = (source or {}).get('id') or (entry or {}).get('source_id') or ((entry or {}).get('source') or {}).get('id') or '?'
        if source and source['id'] in seen:
            source, reason = None, 'duplicate-entry'
        if source is None:
            rows.append(dict(source_id=label, blocked_reason=reason, requests=0, bytes=0, seconds=0))
            continue
        seen.add(source['id'])
        client = client_factory(entry)
        if source['adapter'] == 'recruitee':
            # Never follow uncounted redirects, including robots redirects. Fail closed.
            client.redirect_scope_allowed = lambda url: False
        stamp = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        start = clock()
        try:
            part = process(source, client, stamp, staging=True)
            report, jobs = part['report'], part['jobs']
        except CollectionBudgetExceeded as exc:
            report, jobs = dict(status='failed', error=str(exc)), []
        rows.append(summarize(source, report, jobs, catalog_jobs, client, clock() - start, stamp))
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--list', default=str(LIST_PATH))
    parser.add_argument('--output', default='.staging/candidate-verification')
    parser.add_argument('--offline', action='store_true', help='Admission check only; no network.')
    args = parser.parse_args(argv)
    listing = json.loads(Path(args.list).read_text())
    registry = json.loads((ROOT / 'data/sources.json').read_text())
    catalog = json.loads((ROOT / 'data/catalog.json').read_text())
    companies = json.loads((ROOT / 'data/companies.json').read_text())
    held = {c['id'] for c in companies if c.get('collection_activation_hold')}
    held_sources = {sid for c in companies if c.get('collection_activation_hold')
                    for sid in c.get('source_ids', [])}
    entries = listing.get('candidates', [])
    if args.offline:
        by_id = {s['id']: s for s in registry}
        rows = [dict(source_id=(e.get('source_id') or (e.get('source') or {}).get('id')), blocked_reason=admit(e, by_id, held, held_sources)[1])
                for e in entries]
    else:
        from collector.pipeline import process_source
        rows = run(entries, registry, catalog['jobs'], process_source,
                   lambda e: ByteBudgetClient(e['max_seconds'], e['max_requests'], e['max_bytes']),
                   held_company_ids=held, held_source_ids=held_sources)
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    result = dict(generated_at=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                  list_reviewed_on=listing.get('reviewed_on'), candidates=len(entries), rows=rows,
                  totals=dict(requests=sum(r.get('requests', 0) for r in rows),
                              bytes=sum(r.get('bytes', 0) for r in rows)))
    (out / 'report.json').write_text(json.dumps(result, indent=2, ensure_ascii=False))
    (out / 'summary.md').write_text('## Verifica fonti candidate (staging)\n\n' + markdown(rows))
    print(json.dumps(result['totals']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
