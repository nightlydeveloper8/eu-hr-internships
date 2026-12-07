"""One-off ATS census for employers without an active source.

One robots.txt read per host and at most one careers-page GET per employer
(redirects followed, max 3). No vacancy pages, no forms, no logins. Writes a
JSON report and a Markdown summary; never touches data/ files.
"""
import argparse
import collections
import concurrent.futures as futures
import datetime as dt
import json
import re
import sys
import threading
import time
import urllib.error
import urllib.request
import urllib.robotparser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from collector.robots_access import CHALLENGE, robots_response  # noqa: E402

AGENT = 'PeoplePlacementBot/1.0 (public HR internship discovery; source: README.md)'
UA_TOKEN = 'PeoplePlacementBot'
PAUSE = 2.0
MAX_BYTES = 1_500_000

# Signatures are matched on the final URL plus links, script and iframe sources.
ATS = {
    # supported in production
    'recruitee': r'\.recruitee\.com|recruitee-cdn|/api/offers',
    'personio': r'\.jobs\.personio\.(?:de|com)|personio\.de/job',
    'greenhouse': r'boards(?:-api)?\.greenhouse\.io|job-boards\.(?:eu\.)?greenhouse\.io',
    'lever': r'jobs\.(?:eu\.)?lever\.co',
    'successfactors': r'successfactors\.(?:com|eu)|jobs\.sap\.com|/sfcareer|rmkcdn\.successfactors',
    'workday': r'\.myworkdayjobs\.com|\.myworkdaysite\.com',
    'traffit': r'\.traffit\.com',
    # not supported
    'teamtailor': r'\.teamtailor\.com|teamtailor-cdn|career\.teamtailor',
    'softgarden': r'\.softgarden\.(?:io|de)|softgarden-cdn',
    'rexx': r'rexx-systems\.com|/rexx/|\.rexx-recruitment',
    'dvinci': r'dvinci-easy\.com|\.dvinci\.de|dvinci-hr',
    'join': r'join\.com/companies|join\.com/api',
    'concludis': r'concludis\.de',
    'hr4you': r'hr4you\.org|hr4you\.de',
    'talentsoft-cegid': r'talent-soft\.com|talentsoft\.(?:com|net)|cegid\.com/.*recrut|\.cegid-hr',
    'taleez': r'taleez\.com',
    'flatchr': r'flatchr\.io',
    'inrecruiting-zucchetti': r'inrecruiting\.com|zucchetti\.(?:it|com)/.*(?:recruit|lavora)',
    'altamira': r'altamirahrm\.com|altamira\.recruiting',
    'umantis-abacus': r'umantis\.com|abacus\.ch/.*recruit',
    'workable': r'apply\.workable\.com|\.workable\.com',
    'jobvite': r'jobs\.jobvite\.com|jobvite\.com',
    'icims': r'\.icims\.com',
    'avature': r'\.avature\.net',
    'phenom': r'phenompeople\.com|cdn\.phenompeople|/phenom',
    'oracle-taleo': r'taleo\.net|oraclecloud\.com/hcmUI|fa\.\w+\.oraclecloud',
    'cornerstone': r'csod\.com',
    'smartrecruiters': r'smartrecruiters\.com',
    'ashby': r'jobs\.ashbyhq\.com|ashbyhq\.com',
    'homerun': r'\.homerun\.co',
    'welcome-to-the-jungle': r'welcometothejungle\.com|welcomekit\.co',
    'jobteaser': r'jobteaser\.com',
    'bamboohr': r'\.bamboohr\.com',
    'breezy': r'\.breezy\.hr',
    'pinpoint': r'pinpointhq\.com',
    'onlyfy-prescreen': r'onlyfy\.(?:jobs|io)|prescreen\.io',
    'eightfold': r'eightfold\.ai',
    'beesite-milchundzucker': r'beesite\.de|milchundzucker',
}
SUPPORTED = {'recruitee', 'personio', 'greenhouse', 'lever', 'successfactors', 'workday', 'traffit'}
LINK = re.compile(r'''(?:href|src|action|data-src)\s*=\s*["']([^"'#]+)''', re.I)
JSONLD = re.compile(r'"@type"\s*:\s*"JobPosting"', re.I)


def read_json(path):
    data = json.loads(Path(path).read_text())
    return data


def rows(data, key):
    return data[key] if isinstance(data, dict) else data


class Fetcher:
    def __init__(self):
        self.robots = {}
        self.lock = threading.Lock()
        self.host_lock = collections.defaultdict(threading.Lock)
        self.last = {}
        self.requests = 0
        self.bytes = 0

    def _get(self, url, limit=MAX_BYTES):
        host = urlsplit(url).hostname or ''
        with self.host_lock[host]:
            wait = PAUSE - (time.monotonic() - self.last.get(host, 0))
            if wait > 0:
                time.sleep(wait)
            request = urllib.request.Request(url, headers={'User-Agent': AGENT, 'Accept': 'text/html,*/*;q=0.8'})
            try:
                with urllib.request.urlopen(request, timeout=20) as response:
                    body = response.read(limit)
                    status, final = response.status, response.geturl()
            except urllib.error.HTTPError as error:
                body, status, final = error.read(20000) if error.fp else b'', error.code, url
            finally:
                self.last[host] = time.monotonic()
                with self.lock:
                    self.requests += 1
            with self.lock:
                self.bytes += len(body)
            return status, final, body.decode('utf-8', 'replace')

    def allowed(self, url):
        parts = urlsplit(url)
        origin = f'{parts.scheme}://{parts.netloc}'
        if origin not in self.robots:
            try:
                status, _, body = self._get(origin + '/robots.txt', 500_000)
                decision = robots_response(status, body)
            except Exception:  # timeouts, DNS, TLS: robots not readable
                decision, body = 'stop', ''
            parser = None
            if decision == 'parse':
                parser = urllib.robotparser.RobotFileParser()
                parser.parse(body.splitlines())
            self.robots[origin] = (decision, parser)
        decision, parser = self.robots[origin]
        if decision == 'allow':
            return True, 'robots-4xx-allow'
        if decision == 'stop':
            return False, 'robots-unreadable'
        return parser.can_fetch(UA_TOKEN, url), 'robots-parsed'


def classify(final_url, body):
    haystack = final_url + ' ' + ' '.join(LINK.findall(body))
    found = [name for name, pattern in ATS.items() if re.search(pattern, haystack, re.I)]
    # Prefer the platform of the final URL when several are linked.
    for name in found:
        if re.search(ATS[name], final_url, re.I):
            return name, found
    return (found[0] if found else ('own-jsonld' if JSONLD.search(body) else 'own-or-unknown')), found


def census_one(fetcher, company):
    url = company.get('career_url') or company.get('website_url')
    base = dict(id=company['id'], name=company.get('name'), url=url,
                countries=company.get('target_countries') or [],
                hr_evidence=bool(company.get('hr_internship_evidence')))
    if not url or not url.startswith('http'):
        return dict(base, ats='no-url')
    try:
        ok, why = fetcher.allowed(url)
        if not ok:
            return dict(base, ats='robots', robots=why)
        # urllib follows redirects; the final URL is recorded for attribution.
        status, final, body = fetcher._get(url)
        if CHALLENGE.search(body):
            return dict(base, ats='challenge', status=status, final_url=final)
        if status >= 400:
            return dict(base, ats='unreachable', status=status, final_url=final)
        ats, linked = classify(final, body)
        cluster = None
        if ats == 'workday':
            match = re.search(r'\.(wd\d+)\.myworkday', final + body)
            cluster = match.group(1) if match else None
        return dict(base, ats=ats, linked=linked, status=status, final_url=final, workday_cluster=cluster)
    except Exception as error:  # network errors are recorded, never retried
        return dict(base, ats='unreachable', error=type(error).__name__)


def summary(results):
    table = collections.defaultdict(lambda: dict(employers=0, hr_evidence=0, countries=collections.Counter()))
    for row in results:
        entry = table[row['ats']]
        entry['employers'] += 1
        entry['hr_evidence'] += row['hr_evidence']
        entry['countries'].update(row['countries'])
    out = []
    for name, entry in sorted(table.items(), key=lambda kv: (-kv[1]['hr_evidence'], -kv[1]['employers'])):
        out.append(dict(ats=name, supported=name in SUPPORTED, employers=entry['employers'],
                        hr_evidence=entry['hr_evidence'], top_countries=dict(entry['countries'].most_common(6))))
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', default='.staging/ats-census')
    parser.add_argument('--workers', type=int, default=6)  # distinct hosts in parallel; 2 s per host
    parser.add_argument('--limit', type=int, default=0)
    args = parser.parse_args()
    companies = rows(read_json(ROOT / 'data/companies.json'), 'companies')
    sources = rows(read_json(ROOT / 'data/sources.json'), 'sources')
    active = {s['id'] for s in sources if s.get('enabled')}
    cohort = [c for c in companies if not (set(c.get('source_ids') or []) & active)]
    cohort.sort(key=lambda c: (not c.get('hr_internship_evidence'), c['id']))
    if args.limit:
        cohort = cohort[:args.limit]
    fetcher = Fetcher()
    started = time.monotonic()
    with futures.ThreadPoolExecutor(args.workers) as pool:
        results = list(pool.map(lambda c: census_one(fetcher, c), cohort))
    report = dict(generated_at=dt.datetime.now(dt.timezone.utc).isoformat(), cohort=len(cohort),
                  requests=fetcher.requests, bytes=fetcher.bytes,
                  seconds=round(time.monotonic() - started, 1), table=summary(results), employers=results)
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'ats-census.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
    lines = [f"# Censimento ATS — {report['generated_at'][:10]}", '',
             f"Datori: {report['cohort']} · richieste: {report['requests']} · byte: {report['bytes']} · secondi: {report['seconds']}", '',
             '| ATS | Supportato | Datori | Con prova HR | Paesi principali |', '| --- | --- | ---: | ---: | --- |']
    for row in report['table']:
        countries = ', '.join(f'{k} {v}' for k, v in row['top_countries'].items())
        lines.append(f"| {row['ats']} | {'sì' if row['supported'] else 'no'} | {row['employers']} | {row['hr_evidence']} | {countries} |")
    (out / 'ats-census.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
