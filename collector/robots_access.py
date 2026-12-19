"""Shared access classification for robots.txt HTTP responses."""
import re

CHALLENGE = re.compile(
    r'cf-chl-|/cdn-cgi/challenge-platform|<title[^>]*>\s*(?:just a moment|attention required|'
    r'access denied|verify you are human|captcha|log in|sign in)\b|'
    r'<input\b[^>]*\btype=["\']password["\']|security verification|anubis', re.I)


def robots_response(status, body='', challenge=False):
    """Return 'parse', 'allow' or 'stop'; challenges always take precedence."""
    if challenge or CHALLENGE.search(body):
        return 'stop'
    if 400 <= status < 500 and status not in (401, 403, 429):
        return 'allow'
    return 'parse' if status == 200 else 'stop'

# RFC 9309 decision layer. It is always combined with the previous parser at
# call sites: stricter legacy decisions, scope and HTTP handling remain intact.
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

_UNRESERVED = frozenset('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~')
_HEX = frozenset('0123456789abcdefABCDEF')


def _normalize(value):
    """Normalize RFC comparison octets while preserving encoded reserved bytes."""
    out = []
    i = 0
    while i < len(value):
        ch = value[i]
        if ch == '%' and i + 2 < len(value) and all(c in _HEX for c in value[i + 1:i + 3]):
            n = int(value[i + 1:i + 3], 16)
            decoded = chr(n)
            out.append(decoded if decoded in _UNRESERVED else '%%%02X' % n)
            i += 3
        elif ord(ch) > 127:
            out.extend('%%%02X' % n for n in ch.encode('utf-8'))
            i += 1
        else:
            out.append(ch)
            i += 1
    return ''.join(out)


def _target(url):
    parts = urlsplit(url)
    path = parts.path or '/'
    if parts.query:
        path += '?' + parts.query
    return _normalize(path.replace('*', '%2A').replace('$', '%24'))


def _matches(pattern, target):
    # Normalized %XX encodes one octet, not three. Wildcard matches octets.
    pattern = _normalize(pattern)
    end = pattern.endswith('$')
    if end:
        pattern = pattern[:-1]
    segments = pattern.split('*')
    if not target.startswith(segments[0]):
        return None
    position = len(segments[0])
    for index, segment in enumerate(segments[1:], 1):
        if end and index == len(segments) - 1:
            if not target.endswith(segment) or len(target) - len(segment) < position:
                return None
            position = len(target)
        elif segment:
            found = target.find(segment, position)
            if found < 0:
                return None
            position = found + len(segment)
    if end and len(segments) == 1 and position != len(target):
        return None
    literals = ''.join(segments)
    return len(re.sub(r'%[0-9A-F]{2}', 'x', literals))


class RFCPolicy:
    """Parse groups independently of unknown records; evaluate a product token."""
    def __init__(self, text):
        self.groups = []
        self.invalid_encoding = '\ufffd' in text
        agents, rules = [], []
        seen_rule = False
        for raw in text.lstrip('\ufeff').splitlines():
            line = raw.partition('#')[0].strip()
            if not line:
                continue
            key, sep, value = line.partition(':')
            key, value = key.strip().lower(), value.strip()
            if not sep:
                # Ambiguous malformed disallow is closed, not treated as consent.
                if agents and re.match(r'^disallow\b', line, re.I):
                    rules.append(('invalid', ''))
                    seen_rule = True
                continue
            if key == 'user-agent':
                if seen_rule:
                    self.groups.append((agents, rules))
                    agents, rules, seen_rule = [], [], False
                if value:
                    agents.append(value.casefold())
            elif key == 'crawl-delay' and agents:
                if re.fullmatch(r'\d+(?:\.\d+)?', value):
                    rules.append(('crawl-delay', value))
            elif key in ('allow', 'disallow') and agents:
                seen_rule = True
                if value:
                    if (any(ord(c) <= 32 or ord(c) == 127 for c in value)
                            or re.search(r'%(?![0-9a-fA-F]{2})', value)
                            or not value.startswith(('/', '*'))):
                        if key == 'disallow':
                            rules.append(('invalid', ''))
                    else:
                        rules.append((key, value))
            # Unrecognised records, including sitemap and crawl-delay, do not
            # terminate a group (RFC 9309 section 2.2.4).
        if agents:
            self.groups.append((agents, rules))

    def _selected(self, useragent):
        token = useragent.split('/', 1)[0].strip().casefold()
        specific = [rules for agents, rules in self.groups if token in agents]
        return specific if specific else [rules for agents, rules in self.groups if '*' in agents]

    def crawl_delay(self, useragent):
        delays = [float(value) for rules in self._selected(useragent)
                  for kind, value in rules if kind == 'crawl-delay' and len(value) < 20]
        return max(delays, default=0)

    def can_fetch(self, useragent, url):
        if self.invalid_encoding or re.search(r'%(?![0-9a-fA-F]{2})', url):
            return False
        groups = self._selected(useragent)
        parsed = urlsplit(url)
        if parsed.path == '/robots.txt' and not parsed.query:
            return True
        target = _target(url)
        matches = []
        for rules in groups:
            for kind, pattern in rules:
                if kind == 'invalid':
                    return False
                if kind == 'crawl-delay':
                    continue
                length = _matches(pattern, target)
                if length is not None:
                    matches.append((length, kind == 'allow'))
        if not matches:
            return True
        best = max(length for length, _ in matches)
        # Deny ties conservatively, even where RFC recommends Allow.
        return all(allow for length, allow in matches if length == best)


class ConservativeRobotFileParser:
    """Keep every legacy denial and add RFC-aware denials, without network I/O."""
    def __init__(self):
        self.legacy = RobotFileParser()
        self.policy = RFCPolicy('')

    def parse(self, lines):
        lines = list(lines)
        self.legacy.parse(lines)
        self.policy = RFCPolicy('\n'.join(lines))

    def can_fetch(self, useragent, url):
        return self.legacy.can_fetch(useragent, url) and self.policy.can_fetch(useragent, url)

    def crawl_delay(self, useragent):
        return max(self.legacy.crawl_delay(useragent) or 0, self.policy.crawl_delay(useragent)) or None

    def site_maps(self):
        """Expose declarations only. The caller still checks hosts and access."""
        return self.legacy.site_maps()
