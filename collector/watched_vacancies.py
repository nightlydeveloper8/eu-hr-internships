"""Single official vacancy pages approved one by one.

``data/watched-vacancies.json`` lists exact employer URLs found by the people
who maintain the catalogue. Nothing is discovered here: per host one robots.txt
read, then one GET per listed page. Explicitly reviewed form links may use spare budget afterwards. A page counts as a current listing only
while it answers 200 at the same address with one matching, unexpired
schema.org JobPosting. A listing alone never proves an application form.

A removed or expired page is left out, so the normal absence rule closes it
(three daily observations, 48 hours). An unreadable page makes the run partial
and disables absence-based closure for that day.

A row with ``notice_title`` is a notice only: the employer's terms reserve its
texts, so the catalogue shows our own title, plain facts and the official link,
never the original title or a sentence from the posting.
"""
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit

from .adapters import _record
from .classify import COUNTRIES, canonical_url, fold, plain
from .employer_pages import education_fields, jobposting_dates
from .runtime import BudgetClient, CollectionBudgetExceeded
from .universal import Document, Inventory, named_vacancy_closed
from .verification import expired

WATCHLIST = Path(__file__).resolve().parents[1] / 'data/watched-vacancies.json'
MAX_AGE = timedelta(days=180)
REQUIRED = {'url', 'employer', 'title', 'country', 'added_on', 'access_note'}
OPTIONAL = {'city', 'notice_title'}
EXCERPT_KEYS = ('evidence', 'english_sufficiency_evidence')


def load_watchlist(path=WATCHLIST):
    rows = json.loads(Path(path).read_text(encoding='utf-8'))
    seen = set()
    for row in rows:
        if not REQUIRED <= set(row) <= REQUIRED | OPTIONAL or not all(
                isinstance(v, str) and v.strip() for v in row.values()):
            raise ValueError('Malformed watched vacancy: ' + str(row.get('url')))
        if row['country'] not in COUNTRIES or canonical_url(row['url']) in seen:
            raise ValueError('Duplicate or out-of-scope watched vacancy: ' + row['url'])
        seen.add(canonical_url(row['url']))
    return rows


def words(value):
    return set(re.findall(r'[a-z0-9]+', fold(plain(value))))


def day(value):
    """Date in ISO, compact or timestamp form; None when absent, ValueError when unreadable."""
    if not value:
        return None
    value = str(value).strip()
    if re.fullmatch(r'\d{8}', value):
        value = f'{value[:4]}-{value[4:6]}-{value[6:]}'
    return datetime.fromisoformat(value.replace('Z', '+00:00')).date().isoformat()


def watched_record(source, row, body, now):
    """Return the record, or None when the page itself says the vacancy ended."""
    doc = Document(body, row['url'])
    if named_vacancy_closed(doc, row['title']):
        return None
    wanted = words(row['title'])
    posts = [p for p in doc.jobposts() if wanted and wanted <= words(p.get('title'))]
    if len({json.dumps(p, sort_keys=True) for p in posts}) != 1:
        raise ValueError('Expected one JobPosting with the approved title')
    post = posts[0]
    published, deadline = (day(v) for v in jobposting_dates(post, source))
    if deadline and int(deadline[:4]) > now.year + 5:
        deadline = None
    if deadline and expired(deadline, now.isoformat()):
        return None
    if published and published > now.date().isoformat():
        raise ValueError('Publication date is in the future')
    if not deadline and (not published or published < (now - MAX_AGE).date().isoformat()):
        raise ValueError('No deadline and no publication date within 180 days')
    text = plain(post.get('description'))
    if not text:
        raise ValueError('JobPosting has no description')
    kind = post.get('employmentType') or ''
    identifier = post.get('identifier')
    identifier = identifier.get('value') if isinstance(identifier, dict) else identifier
    record = _record(source, canonical_url(row['url']), row['title'], row.get('city') or '', text,
                     row['url'], row['url'], city=row.get('city') or None, countries=[row['country']],
                     employment=' '.join(map(str, kind)) if isinstance(kind, list) else str(kind),
                     published_at=published, valid_through=deadline, language=post.get('inLanguage'),
                     work_mode='remote' if post.get('jobLocationType') == 'TELECOMMUTE' else None)
    record.update(employer=row['employer'], inventory_evidence='watched-official-page')
    if source.get('inline_application_check') is True:
        from .watched_inline import confirmed
        try:
            record['inline_form_confirmed'] = confirmed(row, doc, post, body)
        except (ValueError, TypeError, AttributeError, AssertionError, RecursionError):
            record['inline_form_confirmed'] = False
    if source.get('reviewed_application_pages') and not record.get('inline_form_confirmed'):
        from .watched_linked import observed, INVALID
        try:
            record['_observed_target'] = observed(source, row, doc, post, body)
        except INVALID:
            pass
    if row.get('notice_title'):
        record.update(title=row['notice_title'], notice_only=True)
    if isinstance(identifier, (str, int)) and str(identifier).strip():
        record['posting_identifier'] = str(identifier).strip()
    if levels := education_fields(post):
        record['education_levels'] = levels
    return record


def without_excerpts(value):
    """Drop every quoted sentence and keep the classified facts."""
    if isinstance(value, dict):
        return {k: None if k in EXCERPT_KEYS[1:] else without_excerpts(v)
                for k, v in value.items() if k != 'evidence'}
    return [without_excerpts(v) for v in value] if isinstance(value, list) else value


def as_notice(job):
    """Publish a notice-only vacancy without any text of the posting."""
    job = without_excerpts(job)
    requirements = job.get('language_requirements')
    if requirements:
        requirements['unnamed_language_evidence'] = []
    # Workplace languages must carry their quoted evidence, so a notice has none.
    job.update(workplace_languages=[], language_confidence='unspecified', enrollment=None, notice_only=True)
    return job


def collect_records(source, client, rows=None, now=None):
    if not isinstance(client, BudgetClient):
        raise ValueError('Watched vacancies require a BudgetClient')
    if source.get('access_review') != 'allowed':
        raise ValueError('Watched vacancies require reviewed access')
    rows = load_watchlist() if rows is None else rows
    now = now or datetime.now(timezone.utc)
    records, ended, unread = [], [], []
    resume = None
    start = next((i for i, row in enumerate(rows) if row['url']==source.get('resume_watch')),0)
    rows = rows[start:] + rows[:start]
    previous_scope = getattr(client, 'redirect_scope_allowed', None)
    preserve = client.preserve_request_url
    client.preserve_request_url = True
    # A moved vacancy needs a new review; only robots.txt may redirect.
    client.redirect_scope_allowed = lambda target: urlsplit(target).path == '/robots.txt'
    try:
        for row in rows:
            try:
                body, status, final = client.request(row['url'], accept='text/html')
                if status != 200 or final != row['url'] or client.response_challenge:
                    raise ValueError('Unexpected vacancy page response')
                record = watched_record(source, row, body, now)
                if record:
                    records.append(record)
                else:
                    ended.append(row['url'])
            except HTTPError as exc:
                if exc.code in (404, 410):
                    ended.append(row['url'])
                else:
                    unread.append(dict(url=row['url'], error=f'HTTP {exc.code}'))
            except CollectionBudgetExceeded as exc:
                resume = resume or row['url']
                unread.append(dict(url=row['url'], error=str(exc)))
            except (OSError, ValueError, TypeError) as exc:
                unread.append(dict(url=row['url'], error=str(exc)[:180]))
        if source.get('reviewed_application_pages'):
            from .watched_linked import verify_remaining
            verify_remaining(records, client)
    finally:
        client.redirect_scope_allowed = previous_scope
        client.preserve_request_url = preserve
    if unread and len(unread) == len(rows):
        raise ValueError('No watched vacancy page could be read')
    return Inventory(records, dict(
        status='partial' if unread else 'ok', complete=not unread, closure_complete=not unread,
        allowed_hosts=sorted({urlsplit(row['url']).hostname for row in rows}),
        feed_records=len(rows), resume_watch=resume, ended_vacancies=ended, unread_vacancies=unread))
