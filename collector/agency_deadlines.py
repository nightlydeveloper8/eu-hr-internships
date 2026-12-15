"""Passive date diagnostics for already reviewed agency sitemap details.

No raw values, text, HTML, new URLs, HTTP requests or proof decisions.
"""
import re
from datetime import datetime

MAX_ROWS = 100


def enabled(source):
    return (source.get('adapter') == 'employer-sitemap'
            and source.get('staffing_agency')
            and (source.get('italian_agency_slug_triage')
                 or source.get('agency_slug_country')))


def field_state(post, name):
    if name not in post:
        return 'absent'
    value = post[name]
    if value is None:
        return 'null'
    if not isinstance(value, str):
        return 'non-string'
    return 'present' if value.strip() else 'empty'


def date_shape(value):
    if not isinstance(value, str) or not value.strip():
        return 'none'
    value = value.strip()
    if re.fullmatch(r'\d{2}/\d{2}/\d{4}', value):
        return 'day-first-slash'
    if re.match(r'^\d{4}/\d{2}/\d{2}', value):
        return 'year-first-slash'
    if re.match(r'^\d{4}-\d{2}-\d{2}', value):
        return 'iso-like'
    return 'other'


def date_diagnostic(post, field, normalized, stamp):
    raw_state = field_state(post, field)
    result = dict(raw=raw_state, shape=date_shape(post.get(field)),
                  normalized='missing', timezone='not-applicable')
    if not normalized:
        if raw_state == 'present':
            result['normalized'] = 'discarded'
        return result
    if not isinstance(normalized, str):
        result['normalized'] = 'non-string'
        return result
    try:
        # Match the existing expiry parser's accepted year-first slash dates.
        value = normalized.strip()
        if field == 'validThrough':
            value = re.sub(r'^(\d{4})/(\d{2})/(\d{2})', r'\1-\2-\3', value)
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
        result['timezone'] = ('date-only' if len(value) == 10 else
                              'explicit-offset' if parsed.tzinfo is not None
                              else 'naive')
        if field == 'validThrough':
            from .verification import expired
            result['normalized'] = 'expired' if expired(normalized, stamp) else 'not-expired'
        else:
            result['normalized'] = 'parsed'
    except (ValueError, TypeError, OverflowError):
        result['normalized'] = 'unparseable'
    return result


def observe(record, doc, matching_posts, dates, identifiers, stamp):
    expected = str(record.get('posting_identifier') or '').strip()
    identity = ('missing' if not expected or not identifiers else
                'matched' if identifiers == {expected} else 'different-or-ambiguous')
    all_posts = doc.jobposts()
    evidence = dict(
        inventory_current=record.get('agency_sitemap_current'),
        jobposting_count=len(all_posts), matching_jobposting_count=len(matching_posts),
        structured_identity=identity,
        other_jobposting_deadline=any(
            field_state(post, 'validThrough') == 'present'
            for post in all_posts if post not in matching_posts),
        meta_deadline_hint=any(
            re.sub(r'[^a-z]', '', key.lower()).endswith(
                ('validthrough', 'expirationdate', 'expirydate', 'applicationdeadline',
                 'dateexpires', 'expires'))
            for key in doc.meta),
    )
    if len(matching_posts) == 1 and len(dates) == 1:
        post = matching_posts[0]
        published, deadline = dates[0]
        evidence.update(
            publication=date_diagnostic(post, 'datePosted', published, stamp),
            deadline=date_diagnostic(post, 'validThrough', deadline, stamp),
            enrichment_deadline_agrees=record.get('valid_through') == deadline,
            enrichment_publication_agrees=record.get('published_at') == published,
        )
    return evidence


def append_event(telemetry, catalog_id, observation, verification, application):
    if len(telemetry['rows']) >= MAX_ROWS:
        telemetry['omitted'] += 1
        return
    row = dict(observation.get('agency_deadline_diagnostics',
                               {'observation': 'not-reached'}))
    row.update(catalog_id=catalog_id, verification_state=verification['state'],
               current_listing=bool(observation.get('current_listing')),
               direct_application=bool(application))
    telemetry['rows'].append(row)
