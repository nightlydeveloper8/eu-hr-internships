#!/usr/bin/env python3
"""Hourly operational monitor. Reads GitHub and repository state only."""
import datetime as dt
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

UTC = dt.timezone.utc
HOUR = dt.timedelta(hours=1)
TITLES = {
    'sources': '[monitor] Failed sources with internships at risk',
    'eures': '[monitor] EURES budget or overdue rechecks',
    'runs': '[monitor] Missing scheduled workflow runs',
}
SLOTS = {'collect.yml': [(6, 17)], 'eures.yml': [(1, 17), (9, 17), (13, 17), (21, 17)],
         'workday-hosts.yml': [(2, 47)], 'slow-hosts.yml': [(3, 17)]}


def parse(value):
    return dt.datetime.fromisoformat(value.replace('Z', '+00:00'))


def failed(report):
    return report.get('status') == 'failed' or bool(re.search(r'\b(?:HTTP(?: Error)?\s*)[45]\d\d\b', str(report.get('error', '')), re.I))


def source_alerts(sources, catalog, snapshots, now):
    active = {s['id'] for s in sources if s.get('enabled')}
    jobs = {}
    for job in catalog['jobs']:
        if job.get('status') in ('open', 'unverified'):
            for sid in {job.get('source_id'), *(job.get('duplicate_source_ids') or [])} & active:
                jobs.setdefault(sid, set()).add(str(job['id']))
    current = {r['id']: r for r in snapshots[0]['sources']}
    candidates = {sid for sid in jobs if sid in current and failed(current[sid])}
    first = {sid: current[sid].get('checked_at') for sid in candidates}
    unresolved = set(candidates)
    for snapshot in snapshots[1:]:
        rows = {r['id']: r for r in snapshot['sources']}
        for sid in list(unresolved):
            row = rows.get(sid)
            if row is None:
                unresolved.remove(sid)
            elif not failed(row):
                unresolved.remove(sid)
            elif row.get('checked_at') and (not first[sid] or parse(row['checked_at']) < parse(first[sid])):
                first[sid] = row['checked_at']
    lines = []
    for sid in sorted(candidates):
        if first[sid] and now - parse(first[sid]) > 48 * HOUR:
            qualifier = 'almeno dal' if sid in unresolved else 'prima rilevazione'
            lines.append(f"- {sid}: {current[sid].get('error', current[sid].get('status'))}; {qualifier} {first[sid]}; {len(jobs[sid])} record: {', '.join(sorted(jobs[sid]))}")
    return lines


def eures_alerts(reports):
    # reports are timestamped and sorted by newest first; each is one artifact report.
    searches = {}
    recheck = None
    for timestamp, report in reports:
        if report.get('eures_mode') == 'search':
            searches.setdefault(timestamp.date(), report)
        elif report.get('eures_mode') == 'recheck' and recheck is None:
            recheck = report
    dates = sorted(searches, reverse=True)
    lines = []
    def exhausted(report):
        coverage = report.get('query_coverage') or {}
        return bool(report.get('budget_stopped_at')) and coverage.get('reached_7d', 0) < coverage.get('configured', 0)
    if len(dates) >= 2 and (dates[0] - dates[1]).days == 1 and all(exhausted(searches[d]) for d in dates[:2]):
        for day in dates[:2]:
            r = searches[day]; q = r['query_coverage']
            lines.append(f"- Ricerca {day}: query {q['reached_7d']}/{q['configured']}; cursore {r.get('query_cursor')}; budget fermato a {r['budget_stopped_at']}.")
    metric = (recheck or {}).get('recheck_coverage') or {}
    if metric.get('overdue_open', 0) > 0:
        lines.append(f"- Riverifiche scadute: {metric['overdue_open']}; entro 48 ore: {metric.get('rechecked_48h', 'ignoto')}/{metric.get('known', 'ignoto')}.")
    if lines:
        if dates:
            r = searches[dates[0]]; q = r.get('query_coverage') or {}
            lines.append(f"- Ultima ricerca: query {q.get('reached_7d', 'ignoto')}/{q.get('configured', 'ignoto')}; cursore {r.get('query_cursor', 'ignoto')}.")
        lines.append(f"- Ultima riverifica entro 48 ore: {metric.get('rechecked_48h', 'ignoto')}/{metric.get('known', 'ignoto')}.")
    return lines


def missing_slots(runs, now):
    missing = []
    for workflow, times in SLOTS.items():
        for day in (now.date() - dt.timedelta(days=1), now.date()):
            for hour, minute in times:
                slot = dt.datetime.combine(day, dt.time(hour, minute), UTC)
                if not now - 24 * HOUR <= slot <= now - 2 * HOUR:
                    continue
                # Scheduled runs can be delayed; each belongs to its most recent slot.
                following = min((dt.datetime.combine(d, dt.time(h, m), UTC)
                    for d in (day, day + dt.timedelta(days=1)) for h, m in times
                    if dt.datetime.combine(d, dt.time(h, m), UTC) > slot))
                if not any(r['event'] == 'schedule' and slot <= parse(r['createdAt']) < following for r in runs[workflow]):
                    missing.append((workflow, slot))
    return missing


def daily_recovery_due(runs, markers, now, workflow):
    """One bounded recovery per daily lane; never treat a failure as fresh."""
    if any(run.get('status') != 'completed' for run in runs):
        return False
    last = max((parse(run['createdAt']) for run in runs
                if run.get('conclusion') == 'success'), default=None)
    if last is None or now - last <= 26 * HOUR:
        return False
    key = workflow.removesuffix('.yml')
    attempts = [parse(run['createdAt']) for run in runs
                if run.get('event') == 'workflow_dispatch']
    for marker in markers:
        match = re.fullmatch(r'<!-- dispatch ' + re.escape(key) + r' ([^ ]+) -->', marker)
        if match:
            attempts.append(parse(match.group(1)))
    # Persisted intents include ambiguous API failures. Allow a bounded retry
    # on the following day, not an unlimited sequence of requests.
    return not any(stamp >= last and now - stamp < 24 * HOUR for stamp in attempts)


def dispatch_daily(repo, workflow, runs, markers, now, lines, issues, link):
    if not daily_recovery_due(runs, markers, now, workflow):
        return False
    # Refresh immediately before dispatch; a delayed scheduled run may have appeared.
    latest = json.loads(gh('run', 'list', '--repo', repo, '--workflow', workflow,
                           '--branch', 'main', '--limit', '100', '--json',
                           'databaseId,createdAt,event,conclusion,status'))
    if not daily_recovery_due(latest, markers, now, workflow):
        return False
    marker = f"<!-- dispatch {workflow.removesuffix('.yml')} {now.isoformat()} -->"
    markers.append(marker)
    lines.extend([f'- Avvio di recupero {workflow} richiesto.', *markers, f'Run: {link}'])
    sync_issue(repo, TITLES['runs'], lines, issues)
    gh('workflow', 'run', workflow, '--repo', repo, '--ref', 'main')
    return True


def eures_recovery(reports, runs, markers, now):
    """Choose one stale mode; successful artifact reports are the evidence of a run."""
    if any(run.get('status') != 'completed' for run in runs):
        return None
    due = []
    for mode in ('recheck', 'search'):
        last = max((stamp for stamp, report in reports if report.get('eures_mode') == mode), default=None)
        if last is not None and now - last <= 14 * HOUR:
            continue
        dispatched = [parse(match.group(1)) for marker in markers
                      if (match := re.fullmatch(r'<!-- dispatch eures ' + mode + r' ([^ ]+) -->', marker))]
        if any(last is None or stamp >= last for stamp in dispatched):
            continue
        due.append((last or dt.datetime.min.replace(tzinfo=UTC), mode))
    return min(due)[1] if due else None


def gh(*args):
    return subprocess.check_output(['gh', *args], text=True)


def sync_issue(repo, title, lines, issues):
    found = [x for x in issues if not x.get('pull_request') and x['title'] == title]
    if lines:
        body = '\n'.join(lines)
        if found:
            gh('api', '--method', 'PATCH', f'repos/{repo}/issues/{found[0]["number"]}', '-f', f'body={body}', '-f', 'state=open')
        else:
            gh('api', '--method', 'POST', f'repos/{repo}/issues', '-f', f'title={title}', '-f', f'body={body}')
    elif found and found[0].get('state', 'open') == 'open':
        gh('api', '--method', 'PATCH', f'repos/{repo}/issues/{found[0]["number"]}', '-f', 'state=closed')


def dispatch_eures(repo, reports, runs, markers, now, lines, issues, link):
    mode = eures_recovery(reports, runs, markers, now)
    if not mode:
        return False
    marker = f'<!-- dispatch eures {mode} {now.isoformat()} -->'
    markers.append(marker)
    lines.extend([f'- Avvio di recupero EURES {mode} richiesto.', *markers, f'Run: {link}'])
    sync_issue(repo, TITLES['runs'], lines, issues)
    gh('workflow', 'run', 'eures.yml', '--repo', repo, '--ref', 'main', '-f', f'mode={mode}')
    return True


def main():
    now = dt.datetime.now(UTC); repo = os.environ['GITHUB_REPOSITORY']
    read = lambda p: json.loads(Path(p).read_text())
    sources, catalog, coverage = read('data/sources.json'), read('data/catalog.json'), read('data/coverage.json')
    cache = Path('.cache/operational-monitor/sources.json')
    if cache.exists():
        cached = read(cache)
        # Cached timestamps are still evaluated against the current clock.
        snapshots = cached['snapshots']
    else:
        # GitHub history only, never employer endpoints. Resolve each outage to its
        # last successful snapshot or conservatively mark the first observation.
        commits = json.loads(gh('api', f'repos/{repo}/commits?path=data/coverage.json&per_page=100'))
        active = {s['id'] for s in sources if s.get('enabled')}
        at_risk = {sid for j in catalog['jobs'] if j.get('status') in ('open', 'unverified') for sid in [j.get('source_id'), *(j.get('duplicate_source_ids') or [])]} & active
        unresolved = {r['id'] for r in coverage['sources'] if r['id'] in at_risk and failed(r)}
        relevant = set(unresolved)
        snapshots = [{'sources': [r for r in coverage['sources'] if r['id'] in relevant]}]
        for commit in commits:
            if not unresolved:
                break
            if commit['sha'] == os.environ.get('GITHUB_SHA'):
                continue
            raw = gh('api', '-H', 'Accept: application/vnd.github.raw+json', f'repos/{repo}/contents/data/coverage.json?ref={commit["sha"]}')
            snapshot = json.loads(raw)
            rows = {r['id']: r for r in snapshot['sources'] if r['id'] in relevant}
            snapshots.append({'sources': list(rows.values())})
            unresolved = {sid for sid in unresolved if sid in rows and failed(rows[sid])}
            if parse(snapshot['generated_at']) < now - 30 * 24 * HOUR:
                break
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps({'snapshots': snapshots}))
    source_lines = source_alerts(sources, catalog, snapshots, now)
    runs = {wf: json.loads(gh('run', 'list', '--repo', repo, '--workflow', wf, '--branch', 'main', '--limit', '100', '--json', 'databaseId,createdAt,event,conclusion,status')) for wf in SLOTS}
    reports = []
    artifacts_complete = True
    with tempfile.TemporaryDirectory() as directory:
        for run in runs['eures.yml']:
            if parse(run['createdAt']) < now - 72 * HOUR or run['conclusion'] != 'success':
                continue
            target = Path(directory) / str(run['databaseId'])
            try:
                gh('run', 'download', str(run['databaseId']), '--repo', repo, '--name', 'eures-state', '--dir', str(target))
                for part in read(target / 'state.json')['parts']:
                    reports.append((parse(run['createdAt']), part['report']))
            except (subprocess.CalledProcessError, OSError, KeyError, ValueError) as error:
                artifacts_complete = False
                print(f'EURES artifact unavailable for run {run["databaseId"]}: {error}')
    reports.sort(key=lambda r: r[0], reverse=True)
    missing = missing_slots(runs, now)
    issues = json.loads(gh('api', '--paginate', '--slurp', f'repos/{repo}/issues?state=all&per_page=100'))
    issues = [i for page in issues for i in page]
    link = f"https://github.com/{repo}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    sync_issue(repo, TITLES['sources'], source_lines + ([f'Run: {link}'] if source_lines else []), issues)
    eures_lines = eures_alerts(reports)
    search_days = sorted({timestamp.date() for timestamp, r in reports if r.get('eures_mode') == 'search'}, reverse=True)
    has_recheck = any(r.get('eures_mode') == 'recheck' and now - timestamp <= 48 * HOUR for timestamp, r in reports)
    # Incomplete or stale artifacts are not evidence that an alert has recovered.
    complete = (artifacts_complete and has_recheck and len(search_days) >= 2 and search_days[0] >= now.date() - dt.timedelta(days=1)
                and (search_days[0] - search_days[1]).days == 1)
    if eures_lines or complete:
        sync_issue(repo, TITLES['eures'], eures_lines + ([f'Run: {link}'] if eures_lines else []), issues)
    lines = [f'- {wf}: slot {slot.isoformat()}' for wf, slot in missing]
    # Persist recovery intents before the API call; bound retries per daily lane.
    existing = next((i for i in issues if i['title'] == TITLES['runs'] and not i.get('pull_request')), None)
    old_body = (existing or {}).get('body') or ''
    markers = re.findall(r'<!-- dispatch (?:collect|workday-hosts|slow-hosts|eures (?:search|recheck)) [^>]+ -->', old_body)
    if dispatch_daily(repo, 'collect.yml', runs['collect.yml'], markers, now, lines, issues, link):
        return
    if artifacts_complete and dispatch_eures(repo, reports, runs['eures.yml'], markers, now, lines, issues, link):
        return
    # Preserve existing EURES priority. At most one dispatch per monitor invocation.
    for workflow in ('workday-hosts.yml', 'slow-hosts.yml'):
        if dispatch_daily(repo, workflow, runs[workflow], markers, now, lines, issues, link):
            return
    if lines:
        lines.extend(markers + [f'Run: {link}'])
    sync_issue(repo, TITLES['runs'], lines, issues)


if __name__ == '__main__':
    main()
