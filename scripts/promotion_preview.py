"""Simulate Dutch inventory admission. No registry changes or persistent catalog."""
import json
import re
import subprocess
import time
from copy import deepcopy
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from collector.classify import canonical_url, fold
from collector.pipeline import finalize, now, process_source
from collector.runtime import BudgetClient
from collector.verification import verified_job
from scripts import nl_public_inventory as nl

SOURCE = dict(id='staging-nl-public', employer='Werken voor Nederland',
              adapter='employer-sitemap', allowed_hosts=[nl.HOST], sitemaps=[nl.MAP],
              target_countries=['NL'], career_url=nl.ROOT, enabled=False)


class Capture(BudgetClient):
    def __init__(self):
        super().__init__(seconds=160, max_requests=12, delay=3)
        self.pages = {}

    def request(self, url, **kwargs):
        body, status, final = super().request(url, **kwargs)
        if status == 200 and url == final and (url == nl.MAP or url.startswith(nl.ROOT + '/vacatures/')):
            self.pages[url] = body
        return body, status, final


class Replay:
    def __init__(self, pages):
        self.pages = pages

    def request(self, url, **kwargs):
        if url not in self.pages:
            raise ValueError('Outside captured evidence')
        return self.pages[url], 200, url


def screen(rows, pages, previous, stamp):
    hits = set(nl.shortlist(pages[nl.MAP])[1])
    urls = {canonical_url(j['url']) for j in previous}
    titles = {fold(j['title']) for j in previous if 'NL' in j['countries']}
    ids = {j['id'] for j in previous}
    accepted = []
    for row in rows:
        url = row['url']
        if (url not in hits or url not in pages or row['possible_duplicate'] is not False
                or canonical_url(url) in urls or fold(row['title']) in titles or row['id'] in ids):
            continue
        checked = row['checked_at']
        evidence = nl.inspect(url, pages[url], checked)
        if not evidence or dict(evidence, possible_duplicate=False) != row:
            continue
        if datetime.fromisoformat(row['listing']['valid_through']).date() <= datetime.fromisoformat(stamp).date():
            continue
        employer = row['employer']
        source = dict(SOURCE, employer=employer, employer_tokens=[employer.lower()],
                      job_url_pattern='^' + re.escape(url) + '$')
        client = Replay({nl.MAP: pages[nl.MAP], url: pages[url]})
        part = process_source(source, client, checked, staging=True)
        if part['report']['status'] != 'ok' or len(part['jobs']) != 1:
            continue
        job, = part['jobs']
        if (not verified_job(job, stamp) or job.get('application_verification')
                or job['verification']['reason'] != evidence['listing']['method']
                or job['countries'] != ['NL'] or job['internship_type'] != 'internship'
                or any(job[k] != row[k] for k in ('id', 'url', 'title', 'employer'))):
            continue
        ids.add(job['id'])
        urls.add(canonical_url(url))
        titles.add(fold(job['title']))
        accepted.append(job)
    return accepted


def simulate(prior, accepted, stamp):
    registry = json.loads(Path('data/sources.json').read_text())
    with TemporaryDirectory() as directory:
        root = Path(directory)
        snapshots = []
        for label, jobs in [('before', []), ('after', accepted)]:
            out = root / label
            out.mkdir()
            report = dict(id=SOURCE['id'], status='partial', checked_at=stamp,
                          complete=False, closure_complete=False, records_inspected=len(jobs))
            parts = [dict(report=report, jobs=deepcopy(jobs), closure_eligible=[])] if jobs else []
            result, _ = finalize(registry + [SOURCE], [], deepcopy(prior), {}, parts, stamp, out)
            # Compare at one clock even if the empty control retained the previous update time.
            result['updated_at'] = stamp
            snapshots.append({j['id']: j for j in result['jobs']})
            (out / 'catalog.json').write_text(json.dumps(result))
        before, after = snapshots
        if (any(j['id'] not in before for j in prior['jobs'])
                or any(after.get(key) != value for key, value in before.items())):
            raise ValueError('Historical records lost or changed')
        metrics = json.loads(subprocess.check_output([
            'node', 'scripts/catalog_growth.mjs', str(root/'before/catalog.json'),
            str(root/'after/catalog.json')]))
        total = metrics['total']
        if total['newDirect'] or total['net'] != len(after) - len(before):
            raise ValueError('Unexpected direct or invisible admission')
        return dict(total=total, NL=metrics['byCountry']['NL'], lostIds=metrics['lostIds'],
                    withheld=len(accepted)-total['net'])


if __name__ == '__main__':
    prior = json.loads(Path('data/catalog.json').read_text())
    client = Capture()
    start = time.monotonic()
    state_path = Path('.staging/nl-state.json')
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    report = nl.run(client, prior['jobs'], state)
    state_path.parent.mkdir(exist_ok=True)
    temporary = state_path.with_suffix('.tmp')
    temporary.write_text(json.dumps(state))
    temporary.replace(state_path)
    stamp = now()
    rows = report['observations']
    jobs = screen(rows, client.pages, prior['jobs'], stamp)
    report.update(preview=simulate(prior, jobs, stamp), rejected=len(rows)-len(jobs),
                  requests=client.requests, bytes=client.bytes, seconds=round(time.monotonic()-start, 3))
    print(json.dumps(report, indent=2, ensure_ascii=False))
