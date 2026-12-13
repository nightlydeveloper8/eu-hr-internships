"""Offline five-slot replay on the last 20 published catalog snapshots."""
from collections import Counter
from datetime import timedelta
import json
import subprocess

from collector.daily import ROOT, collection_time, eures_rechecks

SOURCE = 'public-eu-eures'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def evaluate(catalog, report, delay):
    stamp = collection_time(catalog['updated_at']) + timedelta(hours=delay)
    lookups = report.get('lookup_checked_at', {})
    jobs = [job for job in catalog['jobs'] if job['source_id'] == SOURCE and
            job['status'] == 'open' and job['url'] in lookups]
    due = {job['url']: job for job in jobs
           if collection_time(lookups[job['url']]) < stamp - timedelta(hours=36)}
    old = sorted(due, key=lambda u: (collection_time(lookups[u]), u))[:5]
    new = eures_rechecks(jobs, SOURCE, lookups, stamp.isoformat(), overdue_open_only=True)[:5]
    assert len(old) == len(new)
    totals = Counter(slots=len(old), nonempty=int(bool(old)), scenarios=1)
    for label, urls in [('before', old), ('after', new)]:
        for url in urls:
            age = stamp - collection_time(due[url]['verification']['checked_at'])
            if timedelta(hours=36) < age <= timedelta(hours=48):
                totals[label + '_expiring'] += 1
            if age > timedelta(hours=48):
                totals[label + '_expired'] += 1
    return totals


if __name__ == '__main__':
    totals = Counter()
    commits = git('log', '-20', '--format=%H', 'HEAD', '--', 'data/catalog.json').decode().splitlines()
    for commit in commits:
        catalog = json.loads(git('show', commit + ':data/catalog.json'))
        coverage = json.loads(git('show', commit + ':data/coverage.json'))
        report = next(s for s in coverage['sources'] if s['id'] == SOURCE)
        for delay in (0, 6, 12, 18, 24):
            totals.update(evaluate(catalog, report, delay))
    print(json.dumps(dict(totals, snapshots=len(commits)), indent=2))
