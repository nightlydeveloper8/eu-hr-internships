"""Offline board identity only. Never fetch a target or change access scope."""
import re
from urllib.parse import parse_qs

from .ats_channel_discovery import safe_url

DOMAINS = {
    "workday": ("myworkdayjobs.com", "myworkdaysite.com"),
    "successfactors": ("successfactors.eu", "successfactors.com", "jobs2web.com"),
    "oracle": ("oraclecloud.com",),
    "taleo": ("taleo.net",),
    "avature": ("avature.net",),
    "cornerstone": ("csod.com",),
    "icims": ("icims.com",),
    "phenom": ("phenompeople.com", "phenom.com"),
}
TOKEN = re.compile(r"^[a-z0-9][a-z0-9_.-]{0,99}$")
LOCALE = re.compile(r"[a-z]{2}[-_][a-z]{2}")
RESERVED = {"api", "www", "home", "health", "search", "static", "assets", "login",
            "job", "robots.txt", "sitemap.xml", "favicon.ico", "apply", "cxs"}


def identity(provider, raw):
    url = safe_url(raw)
    if not url or not any(url.hostname.endswith("." + domain) for domain in DOMAINS[provider]):
        return None
    host = url.hostname
    path = [part.lower() for part in url.path.split("/") if part]
    route = "/".join(path)
    if host.split(".")[0] in {"api", "support", "community", "static", "cdn", "www"}:
        return None
    if provider == "workday":
        if host == "wd3.myworkdayjobs.com" or host.endswith(".wd3.myworkdayjobs.com"):
            return None  # Cluster held after systematic robots.txt 429 from GitHub runners.
        if host.endswith(".myworkdaysite.com"):
            if len(path) >= 3 and path[0] == "recruiting" and all(TOKEN.fullmatch(p) for p in path[1:3]):
                return host + "/" + "/".join(path[:3])
            return None
        if not path or not re.search(r"\.wd\d+\.myworkdayjobs\.com$", host):
            return None
        if LOCALE.fullmatch(path[0]):
            path = path[1:]
        if path and TOKEN.fullmatch(path[0]) and path[0] not in RESERVED:
            if len(path) == 1 or path[1] in {"job", "jobs"}:
                return host + "/" + path[0]
        return None
    if provider == "successfactors":
        if host.endswith(".jobs2web.com") and path and path[0] in {"job", "career", "careers", "talentcommunity"}:
            return host
        if path and path[0] in {"career", "careers"} and len(url.query) < 4096:
            company = parse_qs(url.query.lower()).get("company", [])
            if len(company) == 1 and TOKEN.fullmatch(company[0]):
                return f"{host}/{path[0]}/{company[0]}"
        return None
    match = re.match({
        "oracle": r"hcmui/candidateexperience/(?:[^/]+/)?sites/([^/]+)(?:/|$)",
        "taleo": r"careersection/([a-z0-9_-]+)(?:/?$|/(?:jobsearch|jobdetail|moresearch|joblist)\.ftl(?:/|$))",
        "avature": r"(?:[a-z]{2}(?:[-_][a-z]{2})?/)?(?:careers|career|jobs|externalcareers)(?:/|$)",
        "cornerstone": r"ux/ats/careersite/([0-9]+)(?:/|$)|ats/careersite/",
        "icims": r"(?:jobs|careerportal)(?:/|$)",
        "phenom": r"(?:global/|[a-z]{2}/)?(?:[a-z]{2}/)?(?:job|search-results|career)(?:/|$)",
    }[provider], route)
    if not match:
        return None
    site = match[1] if match.lastindex else None
    if site and (not TOKEN.fullmatch(site) or site in RESERVED):
        return None
    return host + ("/" + site if site else "")


def board_hint(raw):
    if not isinstance(raw, str) or len(raw) > 4096:
        return None
    url = safe_url(raw)
    if not url:
        return None
    for provider, domains in DOMAINS.items():
        if url.hostname.endswith(tuple('.' + domain for domain in domains)):
            key = identity(provider, raw)
            if key:
                return provider + ':' + key
    return None
