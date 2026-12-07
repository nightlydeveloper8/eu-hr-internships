#!/usr/bin/env python3
"""One manual robots-only observation per held wd3 tenant; never activate sources."""
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

TENANTS = tuple(f'{name}.wd3.myworkdayjobs.com' for name in (
    'a1group', 'aalto', 'adient', 'ag', 'airliquidehr', 'circlek', 'covestro',
    'damen', 'ferring', 'fnz', 'freshfields', 'giorgiglobal', 'infobip', 'ing',
    'kiongroup', 'lighting', 'philips', 'posti', 'pwc', 'roche', 'rockwoolgroup',
    'sanofi', 'saxobank', 'teliacompany', 'valeo'))
AGENT = 'PeoplePlacementBot/1.0 (public HR internship discovery; source: README.md)'


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def probe(path, opener=None, sleep=time.sleep):
    opener = opener or build_opener(NoRedirect())
    result = {'version': 1, 'results': [], 'complete': False}
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    def save():
        path.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')

    save()
    rate_limits = 0
    forbidden = 0
    for index, host in enumerate(TENANTS):
        if index:
            sleep(60)
        started = datetime.now(timezone.utc).isoformat()
        start = time.monotonic()
        status = None
        retry_after = None
        error = None
        try:
            request = Request(f'https://{host}/robots.txt', headers={'User-Agent': AGENT}, method='GET')
            with opener.open(request, timeout=30) as response:
                status = response.status
                retry_after = response.headers.get('Retry-After')
        except HTTPError as exc:
            status = exc.code
            retry_after = exc.headers.get('Retry-After') if exc.headers else None
            exc.close()
        except (URLError, TimeoutError, OSError) as exc:
            error = type(exc).__name__
        result['results'].append({'host': host, 'status': status, 'retry_after': retry_after,
                                  'started_at': started, 'elapsed_seconds': round(time.monotonic() - start, 3),
                                  'error': error})
        if status == 429:
            rate_limits += 1
        if status == 403:
            forbidden += 1
        result['complete'] = len(result['results']) == len(TENANTS)
        save()
        if rate_limits >= 2 or forbidden >= 2:
            break
    return result


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Uso: python scripts/wd3_reprobe.py <artefatto.json>')
    probe(sys.argv[1])
