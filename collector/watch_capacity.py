"""Retire only confirmed ends during regular publication. No network calls."""
from datetime import datetime, timedelta, timezone
from .classify import canonical_url
from .pipeline import read, write
from .watched_vacancies import load_watchlist


def stamp(value):
    t = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if not t.tzinfo:
        raise ValueError('Missing timezone')
    return t.astimezone(timezone.utc)


def review(rows, report, previous, jobs):
    now = stamp(report['checked_at'])
    old = previous.get('end_streaks', {})
    if previous.get('checked_at') and stamp(previous['checked_at']) >= now:
        return rows
    ended = set(report.get('ended_vacancies', []))
    unread = {x['url'] for x in report.get('unread_vacancies', [])}
    active = {canonical_url(j['url']) for j in jobs if j.get('status') == 'open'}
    kept, retired, streaks = [], [], {}
    for row in rows:
        url = row['url']
        if url in ended and url not in unread:
            prior = old.get(url, {})
            if prior.get('added_on') != row['added_on']:
                prior = {}
            first = stamp(prior['first']) if prior else now
            days = prior.get('days', 0) + int(prior.get('day') != now.date().isoformat())
            if (days >= 3 and now-first >= timedelta(hours=48)
                    and canonical_url(url) not in active):
                retired.append(url)
                continue
            streaks[url] = dict(first=first.isoformat(), day=now.date().isoformat(),
                                days=days, added_on=row['added_on'])
        kept.append(row)
    report.update(end_streaks=streaks, retired_urls=retired, monitored_next=len(kept))
    return kept


def update(folder, coverage, previous):
    path = folder/'watched-vacancies.json'
    def source(data):
        return next((r for r in data.get('sources', []) if r['id']=='doc-watched-vacancies'), {})
    report = source(coverage)
    if report.get('status') not in ('ok','partial') or not path.exists():
        return
    rows = load_watchlist(path)
    if report.get('feed_records') != len(rows):
        return
    kept = review(rows, report, source(previous), read(folder/'catalog.json', {})['jobs'])
    if len(kept) != len(rows):
        write(path, kept)
