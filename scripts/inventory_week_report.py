"""Summarize staging report JSON files without assuming missing days succeeded."""
import argparse
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from scripts.inventory_comparison import clean_url


def summarize(reports, start):
    days = {(start + timedelta(days=n)).isoformat(): {'pass:04:43': [], 'pass:16:43': [], 'nl:04:43': []} for n in range(7)}
    unassigned = []
    for report in reports:
        day, source, slot = report.get('day'), report.get('source'), report.get('slot')
        key = f'{source}:{slot}'
        if day not in days or key not in days[day]:
            unassigned.append(report)
        else:
            days[day][key].append(report)
    slots = {day: {key: ('missing' if not entries else 'duplicate' if len(entries) > 1 else
                          'succeeded' if entries[0].get('status') == 'succeeded' else 'failed'
                          if entries[0].get('status') == 'failed' else 'unknown')
                   for key, entries in values.items()} for day, values in days.items()}
    reports = [entries[0] for day, values in days.items() for key, entries in values.items()
               if slots[day][key] == 'succeeded']
    days = {day: {} for day in days}
    seen, urls, references = {}, {}, {}
    totals = dict(new_ids=0, exact_duplicates=0, attempts=0, inconclusive=0, renewals=0, absences=0, confirmed_closures=0)
    evidence = []
    for report in sorted(reports, key=lambda x: (x['day'], x.get('generated_at', ''), x['source'])):
        day, source = report['day'], report['source']
        if day not in days or source not in ('pass', 'nl'):
            raise ValueError('Unexpected source/day')
        current = {key: report.get(key) for key in
                             ('inventory', 'candidates', 'shortlisted', 'due', 'deferred',
                              'requests', 'bytes', 'seconds')}
        current['observations'] = len(report.get('observations', []))
        current['verified_direct'] = sum(
            item.get('direct') is True for item in report.get('observations', []))
        comparisons = report.get('comparison', {}).get('rows', [])
        current['identity_certain'] = sum(item.get('identity') == 'certain' for item in comparisons)
        current['identity_probable'] = sum(item.get('identity') == 'probable' for item in comparisons)
        current['identity_unresolved'] = sum(item.get('identity') == 'unresolved' for item in comparisons)
        events = dict.fromkeys(totals, 0)
        for item in report.get('observations', []):
            local_id = item.get('id') or item.get('ref')
            if not local_id:
                continue
            key = source + ':' + str(local_id)
            url = clean_url(item.get('url'))
            issuer = item.get('identifier_issuer')
            reference = item.get('posting_identifier')
            ref = (issuer, reference) if issuer and reference else None
            attempted = bool(item.get('checked_at') or item.get('result') in ('matched-detail', 'review'))
            listing = item.get('listing') or {}
            try:
                checked = datetime.fromisoformat(item['checked_at'])
                if checked.tzinfo is None:
                    raise ValueError('Missing timezone')
                checked_day = checked.astimezone(timezone.utc).date()
                deadline = date.fromisoformat(listing['valid_through'][:10])
                verified = (checked_day == date.fromisoformat(day) and deadline > checked_day and
                            listing.get('method') == 'official-sitemap-live-jobposting')
            except (KeyError, TypeError, ValueError):
                verified = False
            if attempted:
                events['attempts'] += 1
                if not verified:
                    events['inconclusive'] += 1
            if key in seen:
                if attempted and verified and seen[key] and checked > seen[key]:
                    events['renewals'] += 1
            else:
                events['new_ids'] += 1
                if (url and url in urls) or (ref and ref in references):
                    events['exact_duplicates'] += 1
            seen[key] = checked if verified else seen.get(key)
            if url:
                urls[url] = key
            if ref:
                references[ref] = key
            axes = item.get('evidence', {})
            evidence.append(dict(source=source, id=str(local_id), day=day,
                                 university=axes.get('university', 'unknown'),
                                 hr=axes.get('hr', 'unknown'), freshness=axes.get('freshness', 'unknown'),
                                 opening=axes.get('opening', 'unknown'), application=axes.get('application', 'unknown')))
            closure = item.get('closure_evidence', {})
            if closure.get('same_vacancy') is True and closure.get('explicit_closed') is True:
                events['confirmed_closures'] += 1
        events['absences'] = len(report.get('comparison', {}).get('missing_ids', []))
        for name, count in events.items():
            totals[name] += count
        current['events'] = events
        days[day].setdefault(source, []).append(current)
    return {'start': start.isoformat(), 'days': days,
            'complete': all(status == 'succeeded' for day in slots.values() for status in day.values()) and not unassigned,
            'slots': slots, 'unassigned_reports': len(unassigned),
            'totals': totals, 'distinct_observed_ids': len(seen), 'evidence': evidence,
            'distinct_verified_internships': None,
            'note': 'IDs are source-scoped; unresolved aliases may duplicate jobs. Verified distinct internships are unknown. Missing days are unknown; absence is not closure.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', required=True, type=date.fromisoformat)
    parser.add_argument('reports', nargs='+', type=Path)
    args = parser.parse_args()
    print(json.dumps(summarize([json.loads(p.read_text()) for p in args.reports], args.start), indent=2))
