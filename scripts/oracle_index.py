"""Group indexed Oracle URLs offline. No fetching, publication or board changes."""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from collector.ats_channel_discovery import safe_url
from collector.enterprise_identity import identity


def posting(raw):
    if not isinstance(raw, str) or len(raw) > 4096:
        return None
    board = identity("oracle", raw)
    if not board:
        return None
    url = safe_url(raw)
    match = re.fullmatch(
        r"/hcmui/candidateexperience/(?:[a-z]{2}(?:[-_][a-z]{2})?/)?sites/"
        r"[a-z0-9_.-]+/job/([0-9]{1,20})/?", url.path.lower())
    if match:
        return url.hostname, match[1]


def group(urls, jobs):
    known = {posting(job.get(field)) for job in jobs for field in ("url", "apply_url")}
    counts = defaultdict(int)
    for url in urls:
        key = posting(url)
        if key:
            counts[key] += 1
    return [dict(host=host, job_id=number, hits=count, catalog_match=(host, number) in known)
            for (host, number), count in sorted(counts.items())]


if __name__ == "__main__":
    catalog = Path(__file__).resolve().parents[1] / "data/catalog.json"
    jobs = json.loads(catalog.read_text(encoding="utf-8"))["jobs"]
    print(json.dumps(group((line.strip() for line in sys.stdin), jobs), indent=2))
