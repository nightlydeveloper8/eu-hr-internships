"""Summarize staging report JSON files without assuming missing days succeeded."""
import argparse
import json
from datetime import date, timedelta
from pathlib import Path


def summarize(reports, start):
    days = {(start + timedelta(days=n)).isoformat(): {} for n in range(7)}
    for report in reports:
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
        days[day].setdefault(source, []).append(current)
    return {'start': start.isoformat(), 'days': days,
            'complete': all(all(source in day for source in ('pass', 'nl')) for day in days.values()),
            'note': 'Missing days are unknown; observations are not distinct new jobs.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', required=True, type=date.fromisoformat)
    parser.add_argument('reports', nargs='+', type=Path)
    args = parser.parse_args()
    print(json.dumps(summarize([json.loads(p.read_text()) for p in args.reports], args.start), indent=2))
