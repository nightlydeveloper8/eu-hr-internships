"""Seven-day window gate for the PASS/NL public inventory staging pilot.

Pure standard library and offline: the decision depends only on the
repository variables, the triggering event and the current UTC time.
Safe by default: anything missing, malformed or outside the window
means no source requests.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timedelta, timezone

WINDOW = timedelta(days=7)
MORNING, EVENING = '43 4 * * *', '43 16 * * *'
PLANNED = {'pass': 14, 'nl': 7}


def parse_start(value):
    """Return an aware UTC datetime for 'YYYY-MM-DDTHH:MM:SSZ', else None."""
    if not isinstance(value, str) or not value.endswith('Z'):
        return None
    try:
        start = datetime.strptime(value, '%Y-%m-%dT%H:%M:%SZ')
    except ValueError:
        return None
    return start.replace(tzinfo=timezone.utc)


def slot_index(start, now, source):
    """1-based scheduled slot for a source at or before now, or None."""
    if now < start:
        return None
    count = 0
    day = start.replace(hour=0, minute=0, second=0)
    end = start + WINDOW
    while day < end:
        times = [(4, 43)] + ([(16, 43)] if source == 'pass' else [])
        for hour, minute in times:
            moment = day.replace(hour=hour, minute=minute)
            if start <= moment < end and moment <= now:
                count += 1
        day += timedelta(days=1)
    return count or None


def decide(env, now):
    """Return the pilot decision as a dict; 'run' is True only inside the window."""
    flag = env.get('PP_INVENTORY_STAGING', '')
    raw = env.get('PP_INVENTORY_PILOT_START', '')
    event = env.get('EVENT_NAME', '')
    schedule = env.get('EVENT_SCHEDULE', '')
    start = parse_start(raw)
    end = start + WINDOW if start else None
    out = {
        'pilot_status': 'disabled', 'start': raw or None,
        'end': end.strftime('%Y-%m-%dT%H:%M:%SZ') if end else None,
        'planned_slots': PLANNED, 'trigger': event or None,
        'checked_at': now.strftime('%Y-%m-%dT%H:%M:%SZ'), 'run': False,
    }
    if flag != 'enabled':
        out['pilot_status'] = 'stopped' if flag else 'disabled'
        return out
    if start is None:
        out['pilot_status'] = 'invalid-configuration'
        return out
    if event == 'schedule' and schedule not in (MORNING, EVENING):
        out['pilot_status'] = 'invalid-configuration'
        return out
    if event not in ('schedule', 'workflow_dispatch'):
        out['pilot_status'] = 'invalid-configuration'
        return out
    if now < start:
        out['pilot_status'] = 'not-started'
        return out
    if now >= end:
        out['pilot_status'] = 'expired'
        return out
    out['pilot_status'] = 'active'
    out['run'] = True
    return out


def record(report, ledger, decision, source, scheduled, status, run_key, now):
    """Annotate a staging report and append the run to the per-source ledger.

    Only scheduled runs fill a slot; a retry of the same slot does not add one,
    and manual runs are logged but never counted.
    """
    start = parse_start(decision.get('start') or '')
    previous = [e for e in ledger if e.get('run_key') == run_key]
    if previous:
        index = previous[0].get('slot_index')
    else:
        index = slot_index(start, now, source) if (start and scheduled) else None
    entries = [e for e in ledger if e.get('run_key') != run_key]
    entries.append({'run_key': run_key, 'slot_index': index, 'status': status,
                    'at': now.strftime('%Y-%m-%dT%H:%M:%SZ')})
    executed = sorted({e['slot_index'] for e in entries
                       if e['slot_index'] and e['status'] == 'succeeded'})
    report['pilot'] = {k: decision.get(k) for k in
                       ('pilot_status', 'start', 'end', 'trigger', 'checked_at')}
    report['pilot'].update({'planned_slots': PLANNED[source], 'slot_index': index,
                            'executed_slots': len(executed)})
    return report, entries


def main():
    if sys.argv[1:2] == ['record']:
        source, scheduled, status, run_key, report_path, ledger_path = sys.argv[2:8]
        decision = json.loads(os.environ.get('PILOT_DECISION') or '{}')
        with open(report_path, encoding='utf-8') as handle:
            report = json.load(handle)
        try:
            with open(ledger_path, encoding='utf-8') as handle:
                ledger = json.load(handle)
        except (OSError, ValueError):
            ledger = []
        report, ledger = record(report, ledger, decision, source, scheduled == 'true',
                                status, run_key, datetime.now(timezone.utc))
        for path, data in ((report_path, report), (ledger_path, ledger)):
            with open(path, 'w', encoding='utf-8') as handle:
                json.dump(data, handle, sort_keys=True)
        return 0
    decision = decide(os.environ, datetime.now(timezone.utc))
    text = json.dumps(decision, sort_keys=True)
    print(text)
    target = os.environ.get('GITHUB_OUTPUT')
    if target:
        with open(target, 'a', encoding='utf-8') as handle:
            handle.write(f"run={'true' if decision['run'] else 'false'}\n")
            handle.write(f'pilot={text}\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
