"""Minimal observations from payloads the collector has already downloaded.

One extractor per feed turns a raw row into the versioned observation below.
Descriptions, contacts, tax identifiers and URL parameters are read in memory
only to derive signals and are never part of the result.
"""
from __future__ import annotations

import re
from datetime import date
from functools import lru_cache
from urllib.parse import urlsplit

from collector.ats_channel_discovery import safe_url
from collector.classify import (CATEGORIES, advertisement_language, classify_role, explicitly_admits_enrolled_students,
                                fold, placement_signal, plain, student_eligibility_for_country)
from collector.enterprise_identity import board_hint
from scripts.discovery_registry import PRIVATE, ats_identity, scrub

SCHEMA = 'discovery-observation/1'
FIELDS = ('ns', 'vid', 'cycle', 'observed_on', 'countries', 'place', 'employer', 'site', 'channels', 'title',
          'hr', 'internship', 'joint', 'eligibility', 'language', 'published_on')
ELIGIBILITY = ('excluded', 'confirmed', 'not_stated', 'unknown')
NS = re.compile(r'^[a-z][a-z0-9-]{1,30}$')
VID = re.compile(r'^[A-Za-z0-9_.:=+/-]{1,120}$')
CHANNEL = re.compile(r'^[a-z0-9-]{2,40}:[A-Za-z0-9._/-]{1,160}$')
DAY = re.compile(r'^\d{4}-\d{2}-\d{2}$')
OWNER = re.compile(r'(?i)[\s,(]+(?:inhaber(?:in)?|inh\.|owner|titolare|eigenaar)\b.*$')
LINK = re.compile(r'https?://[^\s<>"\')\]]{4,400}')
UNDISCLOSED = re.compile(r'(?i)^(?:employer not disclosed.*|non renseign\w*|siehe beschreibung|not specified|n/?a|anonym\w*|-+)?$')


def clean_employer(name):
    """Company name without contacts or the proprietor's personal name."""
    value = scrub(OWNER.sub('', plain(name or ''))).strip(' ,;-')[:160]
    return None if UNDISCLOSED.match(value) else value


def clean_site(value):
    """scheme://host/path of a declared website; no credentials, port, query or fragment."""
    if not isinstance(value, str) or len(value) > 2000:
        return None
    raw = value.strip()
    if re.match(r'(?i)^www\.[a-z0-9-]+\.', raw):
        raw = 'http://' + raw
    https = safe_url(re.sub(r'(?i)^http:', 'https:', raw))
    if not https or '.' not in https.hostname:
        return None
    host = https.hostname.lower().strip('.')
    if not re.fullmatch(r'(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,24}', host):
        return None  # IP addresses and malformed names are not employer domains
    path = https.path if len(https.path) <= 120 and not PRIVATE.search(https.path) and '@' not in https.path else '/'
    scheme = 'http' if raw.lower().startswith('http:') else 'https'
    return '%s://%s%s' % (scheme, host, path.rstrip('/') or '/')


@lru_cache(maxsize=50000)
def channel_of(url):
    """``provider:tenant`` for a recognised ATS URL, else None. Pattern only, never fetched."""
    if not isinstance(url, str) or len(url) > 2000:
        return None
    url = re.sub(r'(?i)^http:', 'https:', url.strip())
    parsed = safe_url(url)
    if not parsed:
        return None
    host = parsed.hostname.lower()
    if host == 'jobs.ashbyhq.com':
        tenant = parsed.path.strip('/').split('/')[0].lower()
        return 'ashby:' + tenant if re.fullmatch(r'[a-z0-9._-]+', tenant) else None
    ident = ats_identity(url)
    if ident and ident['adapter'] not in ('own-site', 'access-review', 'unsupported-provider'):
        ns = ident['ns']
    elif re.fullmatch(r'[a-z0-9-]+\.teamtailor\.com', host) and host.split('.')[0] not in ('www', 'app'):
        ns = 'teamtailor:' + host.split('.')[0]
    elif re.fullmatch(r'[a-z0-9-]+\.career\.softgarden\.de', host):
        ns = 'softgarden:' + host.split('.')[0]
    elif host in ('jobs.smartrecruiters.com', 'careers.smartrecruiters.com') and parsed.path.strip('/'):
        ns = 'smartrecruiters:' + parsed.path.strip('/').split('/')[0].lower()
    else:
        ns = board_hint(url)
    return ns if ns and CHANNEL.match(ns) else None


def text_channels(text):
    """ATS tenants linked inside the advertisement; other links are discarded."""
    found = set()
    for match in LINK.findall(text or ''):
        channel = channel_of(match.rstrip('.,;:!?'))
        if channel:
            found.add(channel)
    return sorted(found)[:5]


def signals(title, text, employment, countries):
    t, body, kind = (fold(plain(x or '')) for x in (title, text, employment))
    role = classify_role(title or '', text or '', employment or '')
    verdicts = [student_eligibility_for_country(c, title or '', text or '', employment or '') for c in countries] or [None]
    if 'excluded' in verdicts:
        eligibility = 'excluded'
    elif 'confirmed' in verdicts or explicitly_admits_enrolled_students(text or ''):
        eligibility = 'confirmed'
    else:
        eligibility = 'not_stated' if 'not_stated' in verdicts else 'unknown'
    return dict(hr=any(re.search(p, t) for _, p in CATEGORIES.values()) or bool(role),
                internship=bool(placement_signal(t, body, kind)),
                joint=bool(role and role.get('internship_type') == 'internship'), eligibility=eligibility)


def level(obs):
    """4 HR internship for enrolled students, 3 HR internship, 2 any internship, 1 HR title, 0 none."""
    if obs['eligibility'] == 'excluded':
        return 0
    if obs['joint']:
        return 4 if obs['eligibility'] == 'confirmed' else 3
    return 2 if obs['internship'] else 1 if obs['hr'] else 0


def normalise(raw):
    """Whitelist and validate one observation; raise ValueError(reason) otherwise."""
    if not isinstance(raw, dict):
        raise ValueError('not-an-object')
    if raw.get('schema') not in (None, SCHEMA):
        raise ValueError('unsupported-schema')
    out = {k: raw.get(k) for k in FIELDS}
    if not isinstance(out['ns'], str) or not NS.match(out['ns']):
        raise ValueError('invalid-namespace')
    out['vid'] = str(out['vid'] or '').strip()
    if not VID.match(out['vid']):
        raise ValueError('invalid-vacancy-id')
    if not isinstance(out['cycle'], str) or not VID.match(out['cycle']):
        raise ValueError('invalid-cycle')
    for key in ('observed_on', 'published_on'):
        value = out[key]
        if value is None and key == 'published_on':
            continue
        try:
            if not isinstance(value, str) or not DAY.match(value):
                raise ValueError
            date.fromisoformat(value)
        except ValueError:
            if key == 'observed_on':
                raise ValueError('invalid-observed-on') from None
            out[key] = None
    countries = out['countries'] if isinstance(out['countries'], list) else []
    out['countries'] = sorted({c for c in countries if isinstance(c, str) and re.fullmatch(r'[A-Z]{2}', c)})
    out['employer'] = clean_employer(out['employer']) if isinstance(out['employer'], str) else None
    out['title'] = scrub(plain(out['title']))[:160] if isinstance(out['title'], str) else None
    out['place'] = scrub(plain(out['place']))[:120] if isinstance(out['place'], str) and out['place'] else None
    out['site'] = clean_site(out['site'])
    channels = out['channels'] if isinstance(out['channels'], list) else []
    out['channels'] = sorted({c for c in channels if isinstance(c, str) and CHANNEL.match(c)})[:5]
    for key in ('hr', 'internship', 'joint'):
        out[key] = out[key] is True
    out['eligibility'] = out['eligibility'] if out['eligibility'] in ELIGIBILITY else 'unknown'
    out['language'] = out['language'] if isinstance(out['language'], str) and re.fullmatch(r'[a-z]{2}', out['language']) else None
    return out


def _observation(record, *, ns, cycle, observed_on, site=None, application=None):
    text, title = record.get('text') or '', record.get('title') or ''
    channels = set(text_channels(text))
    channels.update(c for c in (channel_of(site), channel_of(application)) if c)
    language = record.get('language')
    if not language:
        reading = advertisement_language(text or title)
        language = reading.get('code')
    return normalise(dict(
        ns=ns, vid=record['external_id'], cycle=cycle, observed_on=observed_on, countries=record.get('countries'),
        place=record.get('city'), employer=record.get('employer'), site=site, channels=sorted(channels), title=title,
        language=language, published_on=(record.get('published_at') or '')[:10] or None,
        **signals(title, text, record.get('employment'), record.get('countries') or [])))


def eures(payload, *, stage, cycle, observed_on, source=None):
    """EURES search row or vacancy detail, before eures_record/eures_detail_summary drop the website."""
    from collector.public_sources import eures_detail_summary, eures_record
    source = source or {'id': 'public-eu-eures'}
    employer, row = payload.get('employer'), payload
    if stage == 'detail':
        profiles = payload.get('jvProfiles') or {}
        profile = profiles.get(payload.get('preferredLanguage')) or next(iter(profiles.values()), {})
        employer, row = profile.get('employer'), eures_detail_summary(payload, str(payload.get('id') or ''))
    record = eures_record(source, row)
    if not record:
        return None
    site = clean_site(employer.get('website')) if isinstance(employer, dict) else None
    return _observation(record, ns='eures', cycle=cycle, observed_on=observed_on, site=site)


def jobtech(payload, *, stage='search', cycle, observed_on, source=None):
    from collector.public_sources import jobtech_record
    source = source or {'id': 'public-se-jobtech', 'allowed_hosts': ['arbetsformedlingen.se']}
    record = jobtech_record(source, payload)
    if not record:
        return None
    employer = payload.get('employer') or {}
    return _observation(record, ns='jobtech', cycle=cycle, observed_on=observed_on, site=clean_site(employer.get('url')),
                        application=record.get('external_application_url'))


def catalog(job, *, cycle, observed_on):
    """A published catalog record. It is already a classified HR internship and has no website."""
    if job.get('internship_type') != 'internship':
        return None
    feed = {'eures-search': 'eures', 'jobtech-search': 'jobtech'}.get(job.get('source_type'))
    eligibility = job.get('student_eligibility')
    return normalise(dict(
        ns=feed or 'catalog', vid=job['external_id'] if feed else job['id'], cycle=cycle, observed_on=observed_on,
        countries=job.get('countries'), place=job.get('city'), employer=job.get('employer'), site=None, channels=[],
        title=job.get('title'), hr=True, internship=True, joint=True, eligibility=eligibility or 'unknown',
        language=(job.get('advertisement_language') or {}).get('code'), published_on=(job.get('published_at') or '')[:10] or None))


EXTRACTORS = {'eures-search': eures, 'jobtech-search': jobtech}


def host_of(site):
    return urlsplit(site).hostname if site else None
