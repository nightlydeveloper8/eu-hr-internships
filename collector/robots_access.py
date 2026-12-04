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
