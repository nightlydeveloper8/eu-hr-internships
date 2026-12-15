"""Observe public-feed responses while an authorised collection reads them.

``TapClient`` forwards every call unchanged and looks at the response already
in memory. It adds no request, changes no argument or return value, and any
failure of the observer is counted and swallowed. Nothing in collector/ is
modified: without this wrapper the collection behaves exactly as before.
"""
from __future__ import annotations

import re
from collections import Counter
from contextlib import contextmanager

from . import observe

EURES_SEARCH = re.compile(r'^https://europa\.eu/eures/api/jv-searchengine/public/jv-search/search$')
EURES_DETAIL = re.compile(r'^https://europa\.eu/eures/api/jv-searchengine/public/jv/id/')
JOBTECH_SEARCH = re.compile(r'^https://jobsearch\.api\.jobtechdev\.se/search\?')
JOBTECH_AD = re.compile(r'^https://jobsearch\.api\.jobtechdev\.se/ad/')


class Sink:
    """Collect minimal observations in memory. Rows below ``min_level`` are only counted."""

    def __init__(self, cycle, observed_on, min_level=1):
        self.cycle, self.observed_on, self.min_level = cycle, observed_on, min_level
        self.rows, self.stats, self.ids = {}, Counter(), set()

    def see(self, extractor, payload, stage, source):
        self.stats['payload_rows'] += 1
        try:
            # Overlapping queries return the same row many times: classify it once per cycle.
            key = (getattr(extractor, '__name__', ''), stage, str(payload['id'])) if payload.get('id') else None
            if key and key in self.ids:
                self.stats['repeated_rows'] += 1
                return
            self.ids.add(key)
            obs = extractor(payload, stage=stage, cycle=self.cycle, observed_on=self.observed_on, source=source)
        except Exception:
            self.stats['unreadable_rows'] += 1
            return
        if not obs:
            self.stats['rows_without_record'] += 1
        elif observe.level(obs) < self.min_level:
            self.stats['below_minimum_level'] += 1
        else:
            # A search row and its detail can differ: both versions are useful.
            self.rows[(obs['ns'], obs['vid'], stage)] = obs

    def observations(self):
        return [self.rows[k] for k in sorted(self.rows)]


class TapClient:
    def __init__(self, client, sink, source):
        self.__dict__.update(_client=client, _sink=sink, _source=source)

    def __getattr__(self, name):
        return getattr(self._client, name)

    def __setattr__(self, name, value):
        setattr(self._client, name, value)

    def _observe(self, url, data):
        try:
            if EURES_SEARCH.match(url):
                for row in data.get('jvs') or []:
                    self._sink.see(observe.eures, row, 'search', self._source)
            elif EURES_DETAIL.match(url):
                self._sink.see(observe.eures, data, 'detail', self._source)
            elif JOBTECH_SEARCH.match(url):
                for row in data.get('hits') or []:
                    self._sink.see(observe.jobtech, row, 'search', self._source)
            elif JOBTECH_AD.match(url):
                self._sink.see(observe.jobtech, data, 'detail', self._source)
        except Exception:
            self._sink.stats['observer_errors'] += 1

    def post_json(self, url, *args, **kwargs):
        data = self._client.post_json(url, *args, **kwargs)
        self._observe(url, data)
        return data

    def json(self, url, *args, **kwargs):
        data = self._client.json(url, *args, **kwargs)
        self._observe(url, data)
        return data


@contextmanager
def installed(sink):
    """Wrap the client of reviewed public feeds only, for the duration of the block."""
    from collector import public_sources
    original = public_sources.collect_public

    def collect_public(source, client):
        return original(source, TapClient(client, sink, source) if source['adapter'] in observe.EXTRACTORS else client)
    public_sources.collect_public = collect_public
    try:
        yield sink
    finally:
        public_sources.collect_public = original
