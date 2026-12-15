"""Read only robots and explicitly reviewed legal documents; never inventories."""
from __future__ import annotations

from datetime import date
from html.parser import HTMLParser
import json
import re
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'docs/staging/access-review.json'
OUTPUT = ROOT / '.staging/access-review'
MAINTAINER = 'nightlydeveloper8'
PILOT_HOSTS = frozenset({
    'www.buerkert.de', 'www.wuerth.de', 'new.diehl.com', 'www.tk.de',
    'hr.storck.com', 'karriere.beurer.com',
})
HOST_RE = re.compile(r'^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+$')
LEGAL_TERMS = re.compile(r'(?:imprint|impressum|legal|terms|agb|privacy|datenschutz|cookie|nutzungsbedingungen|conditions)', re.I)
DANGEROUS_DOC_ROUTE = re.compile(r'(?:^|/)(?:jobs?|vacancies?|stellenangebote?|jobangebote?|apply|application|bewerbung|bewerben|submit|posting|search|suche)(?:/|$)', re.I)
CLAUSE = re.compile(r'automati[sz]|crawl|scrap|spider|robot|machine.?read|commercial|re.?publish|redistribut|re.?use|copy|download|text and data mining|vervielfält|wiederverwend|nachdruck|automatisiert|automatische|kommerzielle|gewerbliche|kopier|weiterverbreit', re.I)
EMAIL = re.compile(r'\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b')
PHONE = re.compile(r'(?<!\w)(?:\+?\d[\d ()/.-]{7,}\d)(?!\w)')
UA = 'PeoplePlacementBot/1.0 (+https://people-placement-eu.pages.dev/)'
MAX_HOSTS = 6
MAX_REQUESTS = 24
MAX_SECONDS = 120
MAX_BYTES = 3_000_000
MAX_REQUESTS_PER_HOST = 4
MAX_BYTES_PER_HOST = 512_000
MAX_LEGAL_DOCS_PER_HOST = 3
MAX_RESPONSE_BYTES = 128_000
SOCKET_TIMEOUT = 4
MIN_DELAY = 2


def _robots_tools():
    # Share the project's RFC 9309 parser and challenge classification.
    from collector.robots_access import CHALLENGE, robots_response
    from collector.sitemap_jobposting import robots_allows, robots_policy
    return CHALLENGE, robots_response, robots_allows, robots_policy


def valid_path(value: object) -> bool:
    if not isinstance(value, str) or not value.startswith('/') or value.startswith('//'):
        return False
    if any(ch in value for ch in ('?', '#', '\\', '%', '\x00')):
        return False
    parts = value.split('/')
    return all(part not in ('.', '..') for part in parts)


def valid_evidence_url(value: object) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = urlsplit(value)
        return (parsed.scheme == 'https' and bool(parsed.hostname) and not parsed.username
                and not parsed.password and parsed.port in (None, 443))
    except ValueError:
        return False


def validate_entry(entry: object) -> str | None:
    if not isinstance(entry, dict):
        return 'entry-not-object'
    host = entry.get('host')
    if not isinstance(host, str) or not HOST_RE.fullmatch(host) or host not in PILOT_HOSTS:
        return 'host-outside-fixed-pilot-allowlist'
    if not entry.get('employer') or not valid_evidence_url(entry.get('source_evidence')):
        return 'missing-employer-or-official-evidence'
    candidate = entry.get('candidate_paths')
    docs = entry.get('legal_document_paths')
    if (not isinstance(candidate, list) or not candidate or len(candidate) > 8
            or not all(valid_path(p) for p in candidate)):
        return 'invalid-candidate-paths'
    if (not isinstance(docs, list) or len(docs) > MAX_LEGAL_DOCS_PER_HOST
            or not all(valid_path(p) and LEGAL_TERMS.search(p) and not DANGEROUS_DOC_ROUTE.search(p) for p in docs)):
        return 'invalid-legal-document-paths'
    if set(candidate) & set(docs):
        return 'candidate-path-also-declared-legal'
    if entry.get('review_status') != 'approved':
        return 'not-maintainer-approved'
    if entry.get('approved_by') != MAINTAINER:
        return 'approval-not-from-maintainer'
    try:
        reviewed = date.fromisoformat(entry.get('reviewed_on', ''))
    except (TypeError, ValueError):
        return 'invalid-review-date'
    if reviewed > date.today():
        return 'review-date-in-future'
    return None


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag.lower() in ('script', 'style', 'noscript', 'svg'):
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag.lower() in ('script', 'style', 'noscript', 'svg') and self.hidden:
            self.hidden -= 1

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def text_from_document(body: bytes, content_type: str) -> tuple[str, str | None]:
    media = content_type.split(';', 1)[0].strip().lower()
    if media not in ('text/html', 'application/xhtml+xml', 'text/plain'):
        return '', 'unsupported-content-type'
    decoded = body.decode('utf-8', 'replace')
    if media != 'text/plain':
        parser = TextExtractor()
        parser.feed(decoded)
        decoded = ' '.join(parser.parts)
    return re.sub(r'\s+', ' ', decoded).strip(), None


def clause_evidence(text: str) -> list[str]:
    snippets = []
    for match in CLAUSE.finditer(text):
        start, end = max(0, match.start() - 150), min(len(text), match.end() + 180)
        snippet = text[start:end].strip()
        snippet = EMAIL.sub('[email]', snippet)
        snippet = PHONE.sub('[phone]', snippet)
        snippet = snippet[:400]
        if snippet and snippet not in snippets:
            snippets.append(snippet)
        if len(snippets) == 5:
            break
    return snippets


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class AccessReviewClient:
    """GET-only, exact-host reader with fixed global and per-host budgets."""
    def __init__(self, opener_factory=build_opener, sleeper=time.sleep):
        self.started = time.monotonic()
        self.deadline = self.started + MAX_SECONDS
        self.requests = 0
        self.bytes_read = 0
        self.host_stats: dict[str, dict] = {}
        self.last_request = None
        self.opener = opener_factory(ProxyHandler({}), NoRedirect())
        self.sleeper = sleeper

    def _check(self, host: str):
        if self.requests >= MAX_REQUESTS:
            raise RuntimeError('global-request-budget-exhausted')
        if self.bytes_read >= MAX_BYTES:
            raise RuntimeError('global-byte-budget-exhausted')
        if time.monotonic() >= self.deadline:
            raise RuntimeError('global-time-budget-exhausted')
        stats = self.host_stats.setdefault(host, dict(requests=0, bytes_read=0, statuses=[], seconds=0.0))
        if stats['requests'] >= MAX_REQUESTS_PER_HOST:
            raise RuntimeError('host-request-budget-exhausted')
        if stats['bytes_read'] >= MAX_BYTES_PER_HOST:
            raise RuntimeError('host-byte-budget-exhausted')

    def _sleep(self, host: str, delay: float):
        now = time.monotonic()
        waits = [MIN_DELAY]
        if self.last_request is not None:
            waits.append(MIN_DELAY - (now - self.last_request))
        last_host = getattr(self, '_host_last', {}).get(host)
        if last_host is not None:
            waits.append(delay - (now - last_host))
        wait = max(0.0, *waits)
        if wait:
            self._check(host)
            if wait >= self.deadline - time.monotonic():
                raise RuntimeError('global-time-budget-would-expire-during-crawl-delay')
            self.sleeper(wait)
        self._check(host)

    def _read_bounded(self, response, cap: int) -> tuple[bytes, bool]:
        chunks = []
        size = 0
        while size < cap:
            remaining_time = self.deadline - time.monotonic()
            if remaining_time <= 0:
                raise RuntimeError('global-time-budget-exhausted-during-read')
            stream = getattr(response, 'fp', None)
            sock = None
            for _ in range(3):
                sock = getattr(getattr(stream, 'raw', None), '_sock', None)
                if sock is not None:
                    break
                stream = getattr(stream, 'fp', None)
                if stream is None:
                    break
            if sock is not None:
                sock.settimeout(min(SOCKET_TIMEOUT, remaining_time))
            reader = getattr(response, 'read1', response.read)
            chunk = reader(min(8192, cap - size))
            if not chunk:
                return b''.join(chunks), False
            chunks.append(chunk)
            size += len(chunk)
        return b''.join(chunks), True

    def get(self, host: str, path: str, *, allowed_paths: set[str], delay: float = MIN_DELAY,
            robots_rules: list[tuple[str, str]] | None = None, robots_request=False) -> dict:
        if host not in PILOT_HOSTS or not HOST_RE.fullmatch(host):
            return dict(status=None, bytes_read=0, elapsed=0.0, error='host-outside-allowlist')
        if not valid_path(path) or (path != '/robots.txt' and path not in allowed_paths):
            return dict(status=None, bytes_read=0, elapsed=0.0, error='path-outside-explicit-perimeter')
        if path != '/robots.txt' and robots_rules is not None:
            _, _, allows, _ = _robots_tools()
            if not allows(robots_rules, f'https://{host}{path}'):
                return dict(status=None, bytes_read=0, elapsed=0.0, error='robots-disallowed')
        history = []
        current = path
        total_bytes = 0
        started = time.monotonic()
        for _ in range(6):
            if current != '/robots.txt' and current not in allowed_paths:
                return dict(status=history[-1]['status'] if history else None,
                            bytes_read=total_bytes, elapsed=round(time.monotonic()-started, 3),
                            error='redirect-path-not-explicitly-listed', redirects=history)
            if current != '/robots.txt' and robots_rules is not None:
                _, _, allows, _ = _robots_tools()
                if not allows(robots_rules, f'https://{host}{current}'):
                    return dict(status=history[-1]['status'] if history else None,
                                bytes_read=total_bytes, elapsed=round(time.monotonic()-started, 3),
                                error='redirect-path-disallowed-by-robots', redirects=history)
            self._sleep(host, delay)
            self.requests += 1
            stats = self.host_stats[host]
            stats['requests'] += 1
            self.last_request = time.monotonic()
            if not hasattr(self, '_host_last'):
                self._host_last = {}
            self._host_last[host] = self.last_request
            remaining_time = max(0.1, self.deadline - self.last_request)
            max_host_bytes = MAX_BYTES_PER_HOST - stats['bytes_read']
            max_global_bytes = MAX_BYTES - self.bytes_read
            cap = min(MAX_RESPONSE_BYTES, max_host_bytes, max_global_bytes)
            url = f'https://{host}{current}'
            request = Request(url, headers={'User-Agent': UA, 'Accept': 'text/plain,*/*;q=0.1'}, method='GET')
            attempt_start = time.monotonic()
            try:
                response = self.opener.open(request, timeout=min(SOCKET_TIMEOUT, remaining_time))
                status = response.getcode()
                headers = response.headers
            except HTTPError as exc:
                response, status, headers = exc, exc.code, exc.headers
            except (URLError, TimeoutError, OSError) as exc:
                elapsed = time.monotonic() - attempt_start
                stats['seconds'] += elapsed
                return dict(status=None, bytes_read=total_bytes, elapsed=round(time.monotonic()-started, 3),
                            error=type(exc).__name__, redirects=history)
            stats['statuses'].append(status)
            stats['seconds'] += time.monotonic() - attempt_start
            location = headers.get('Location', '') if headers else ''
            if status in (301, 302, 303, 307, 308) and location:
                target = urlsplit(urljoin(url, location))
                safe = (target.scheme == 'https' and target.hostname == host and target.port in (None, 443)
                        and not target.username and not target.password and not target.query and not target.fragment)
                history.append(dict(status=status, location=location))
                try:
                    response.close()
                except Exception:
                    pass
                if not safe:
                    return dict(status=status, bytes_read=total_bytes, elapsed=round(time.monotonic()-started, 3),
                                error='redirect-outside-reviewed-host', redirects=history)
                current = target.path or '/'
                if robots_request and current != '/robots.txt':
                    return dict(status=status, bytes_read=total_bytes, elapsed=round(time.monotonic()-started, 3),
                                error='robots-redirect-outside-robots-path', redirects=history)
                continue
            body = b''
            truncated = False
            content_type = headers.get('Content-Type', '') if headers else ''
            content_length = headers.get('Content-Length', '') if headers else ''
            can_read = (200 <= status < 300 and (robots_request or content_type.split(';', 1)[0].strip().lower()
                        in ('text/html', 'application/xhtml+xml', 'text/plain')))
            if can_read:
                try:
                    if content_length.isdecimal() and int(content_length) > cap:
                        truncated = True
                    elif cap <= 0:
                        truncated = True
                    else:
                        body, truncated = self._read_bounded(response, cap)
                        total_bytes += len(body)
                        stats['bytes_read'] += len(body)
                        self.bytes_read += len(body)
                except (TimeoutError, OSError) as exc:
                    try:
                        response.close()
                    except Exception:
                        pass
                    return dict(status=status, bytes_read=total_bytes, elapsed=round(time.monotonic()-started, 3),
                                error=type(exc).__name__, redirects=history)
            try:
                response.close()
            except Exception:
                pass
            return dict(status=status, body=body, content_type=content_type, bytes_read=total_bytes,
                        truncated=truncated, elapsed=round(time.monotonic()-started, 3),
                        redirects=history, url=f'https://{host}{current}')
        return dict(status=history[-1]['status'] if history else None, bytes_read=total_bytes,
                    elapsed=round(time.monotonic()-started, 3), error='redirect-limit-exceeded', redirects=history)


def run_host(entry: dict, client: AccessReviewClient) -> dict:
    host = entry['host']
    CHALLENGE, response_policy, _, policy = _robots_tools()
    start_requests, start_bytes, started = client.requests, client.bytes_read, time.monotonic()
    host_report = dict(employer=entry['employer'], host=host, source_evidence=entry['source_evidence'],
                       status='completed', review_status='human-review-required', access_review='not-set',
                       candidate_paths=[], legal_documents=[], sitemaps=[], robots=None)
    robots = client.get(host, '/robots.txt', allowed_paths=set(), robots_request=True)
    host_report['robots'] = {k: v for k, v in robots.items() if k != 'body'}
    body = robots.get('body', b'')
    text = body.decode('utf-8-sig', 'replace')
    challenge = bool(CHALLENGE.search(text))
    decision = ('stop' if robots.get('truncated') or robots.get('error')
                else response_policy(robots.get('status') or 0, text, challenge))
    host_report['robots']['decision'] = decision
    rules, sitemaps, delay = policy(text) if decision in ('parse', 'allow') else ([], [], MIN_DELAY)
    host_report['sitemaps'] = list(dict.fromkeys(sitemaps))
    host_report['crawl_delay_seconds'] = delay
    _, _, allows, _ = _robots_tools()
    for path in entry['candidate_paths']:
        allowed = decision == 'allow' or (decision == 'parse' and allows(rules, f'https://{host}{path}'))
        host_report['candidate_paths'].append(dict(path=path, robots='allowed' if allowed else ('disallowed' if decision == 'parse' else 'unreadable-or-blocked'), requested=False))
    if decision == 'stop' or robots.get('error') or robots.get('truncated'):
        host_report['stop_reason'] = robots.get('error') or ('robots-document-over-budget' if robots.get('truncated') else 'robots-unreadable-or-challenge')
    else:
        for path in entry['legal_document_paths']:
            _, _, allows, _ = _robots_tools()
            if decision == 'parse' and not allows(rules, f'https://{host}{path}'):
                host_report['legal_documents'].append(dict(path=path, fetched=False, status=None, reason='robots-disallowed', clauses=[]))
                continue
            if decision == 'allow':
                # RFC 9309 treats ordinary 4xx robots responses as no restrictions.
                pass
            if robots.get('truncated'):
                host_report['legal_documents'].append(dict(path=path, fetched=False, status=None, reason='robots-truncated', clauses=[]))
                continue
            result = client.get(host, path, allowed_paths=set(entry['legal_document_paths']), delay=delay,
                                robots_rules=rules if decision == 'parse' else None)
            if result.get('truncated'):
                reason = 'document-at-byte-cap; evidence-incomplete'
                snippets = []
            elif result.get('error'):
                reason = result['error']
                snippets = []
            elif result.get('status') != 200:
                reason = 'document-not-http-200'
                snippets = []
            else:
                text, parse_error = text_from_document(result.get('body', b''), result.get('content_type', ''))
                reason = parse_error or 'read; human-review-required'
                snippets = clause_evidence(text) if not parse_error else []
            host_report['legal_documents'].append(dict(path=path, fetched=True, status=result.get('status'),
                content_type=result.get('content_type'), bytes_read=result.get('bytes_read', 0),
                seconds=result.get('elapsed'), reason=reason, clauses=snippets,
                redirects=result.get('redirects', [])))
    host_report['cost'] = dict(requests=client.requests-start_requests, bytes_read=client.bytes_read-start_bytes,
                               seconds=round(time.monotonic()-started, 3))
    host_report['human_review_required'] = True
    return host_report


def run(manifest: dict, client: AccessReviewClient | None = None) -> dict:
    client = client or AccessReviewClient()
    entries = manifest.get('hosts', []) if isinstance(manifest, dict) else []
    reports, seen, selected = [], set(), []
    if not isinstance(entries, list) or len(entries) > MAX_HOSTS:
        return dict(status='rejected-manifest', error='invalid-host-list-or-too-many-hosts', hosts=[],
                    cost=dict(requests=0, bytes_read=0, seconds=0.0), human_review_required=True,
                    access_review='not-set')
    for entry in entries:
        error = validate_entry(entry)
        if error:
            state = 'pending-maintainer-review' if error in ('not-maintainer-approved', 'approval-not-from-maintainer', 'invalid-review-date') else 'rejected'
            reports.append(dict(employer=entry.get('employer') if isinstance(entry, dict) else None,
                                host=entry.get('host') if isinstance(entry, dict) else None,
                                status=state, reason=error, requests=0, bytes_read=0))
            continue
        host = entry['host']
        if host in seen:
            reports.append(dict(employer=entry['employer'], host=host, status='rejected',
                                reason='duplicate-host-entry', requests=0, bytes_read=0))
            continue
        seen.add(host)
        selected.append(entry)
    if len(selected) > MAX_HOSTS:
        selected = []
        reports.append(dict(status='rejected', reason='too-many-approved-hosts', requests=0, bytes_read=0))
    for entry in selected:
        try:
            reports.append(run_host(entry, client))
        except RuntimeError as exc:
            stats = client.host_stats.get(entry['host'], {})
            reports.append(dict(employer=entry['employer'], host=entry['host'], status='budget-stopped',
                                reason=str(exc),
                                requests=stats.get('requests', 0), bytes_read=stats.get('bytes_read', 0),
                                cost=dict(requests=stats.get('requests', 0),
                                          bytes_read=stats.get('bytes_read', 0),
                                          seconds=round(stats.get('seconds', 0.0), 3)),
                                robots_statuses=list(stats.get('statuses', [])),
                                human_review_required=True, access_review='not-set'))
    return dict(status='completed', hosts=reports,
                cost=dict(requests=client.requests, bytes_read=client.bytes_read,
                          seconds=round(time.monotonic()-client.started, 3)),
                limits=dict(max_requests=MAX_REQUESTS, max_bytes=MAX_BYTES, max_seconds=MAX_SECONDS,
                            max_requests_per_host=MAX_REQUESTS_PER_HOST, max_bytes_per_host=MAX_BYTES_PER_HOST,
                            max_legal_documents_per_host=MAX_LEGAL_DOCS_PER_HOST),
                human_review_required=True, access_review='not-set',
                note='Robots and explicitly listed legal documents only. Candidate paths and declared sitemaps are never fetched; no automatic authorization is produced.')


def markdown(report: dict) -> str:
    lines = ['# Pre-verifica documenti di accesso', '',
             f"Stato: **{report.get('status')}** · revisione umana obbligatoria · access_review: `{report.get('access_review', 'not-set')}`",
             f"Costo totale: {report.get('cost', {}).get('requests', 0)} GET · {report.get('cost', {}).get('bytes_read', 0)} byte letti · {report.get('cost', {}).get('seconds', 0)} s",
             '', 'Le sitemap sono registrate ma non scaricate. I percorsi candidati sono valutati contro robots.txt ma non richiesti.', '']
    for host in report.get('hosts', []):
        lines.extend([f"## {host.get('employer', 'N/D')} — `{host.get('host', 'N/D')}`", ''])
        if host.get('status') == 'budget-stopped':
            lines.append(f"Interrotto per budget: `{host.get('reason')}`; costo parziale {host.get('cost', {}).get('requests', 0)} GET, {host.get('cost', {}).get('bytes_read', 0)} byte.")
            lines.append('Revisione umana obbligatoria; `access_review` non viene impostato.')
            lines.append('')
            continue
        if host.get('status') in ('pending-maintainer-review', 'rejected'):
            lines.extend([f"Non eseguito: `{host.get('reason')}`; 0 richieste.", ''])
            continue
        robots = host.get('robots') or {}
        lines.append(f"robots: HTTP {robots.get('status')} ({robots.get('decision', 'n/d')}). Costo: {host.get('cost', {}).get('requests', 0)} GET, {host.get('cost', {}).get('bytes_read', 0)} byte, {host.get('cost', {}).get('seconds', 0)} s.")
        lines.append('')
        if host.get('sitemaps'):
            lines.append('Sitemap dichiarate (non scaricate): ' + ', '.join(f"`{s}`" for s in host['sitemaps']))
        for path in host.get('candidate_paths', []):
            lines.append(f"- Percorso candidato `{path['path']}`: robots {path['robots']}; non richiesto.")
        for doc in host.get('legal_documents', []):
            lines.append(f"- Documento `{doc['path']}`: HTTP {doc.get('status')}; {doc.get('reason')}; {doc.get('bytes_read', 0)} byte.")
            for clause in doc.get('clauses', []):
                lines.append(f"  - Evidenza da revisionare: “{clause}”")
        lines.append('Revisione umana obbligatoria; `access_review` non viene impostato.')
        lines.append('')
    return '\n'.join(lines).rstrip() + '\n'


def main() -> int:
    try:
        manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError) as exc:
        print(f'Manifest unavailable: {type(exc).__name__}', file=sys.stderr)
        return 2
    report = run(manifest)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (OUTPUT / 'summary.md').write_text(markdown(report), encoding='utf-8')
    print(markdown(report))
    return 0 if report.get('status') == 'completed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
