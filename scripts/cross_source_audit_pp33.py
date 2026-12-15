"""Offline candidate audit; never modifies or merges catalog records."""
import argparse
from collections import Counter, defaultdict
from difflib import SequenceMatcher
import json
from urllib.parse import urlsplit

from collector.classify import canonical_url
from collector.public_sources import employer_key, title_key

PUBLIC = {'eures-search', 'jobtech-search'}
ANONYMOUS = {'', 'unknown', 'not disclosed', 'confidential', 'undisclosed', 'onbekend', 'anonyme', 'anonymous'}


def clean_url(value):
    if not value:
        return None
    try:
        value = canonical_url(value)
        parsed = urlsplit(value)
        if parsed.scheme not in ('http', 'https') or not parsed.hostname:
            return None
        # A homepage or a generic contact/apply path is not a vacancy identity.
        if len([x for x in parsed.path.split('/') if x]) < 2 or parsed.path.rstrip('/').lower().endswith(('/login', '/apply', '/application')):
            return None
        return value
    except (ValueError, TypeError):
        return None


def one_way_exact_url(public, employer):
    official = clean_url(employer.get('url'))
    link = clean_url(public.get('external_application_url'))
    return bool(official and link and official == link)


def match_title(a, b):
    x, y = title_key(a), title_key(b)
    if not x or not y:
        return False
    xwords, ywords = set(x.split()), set(y.split())
    return xwords <= ywords or ywords <= xwords or SequenceMatcher(None, x, y).ratio() >= .88


def pair(a, b):
    """Classify a lead only: title/name never qualify as an established identity."""
    if a.get('source_id') == b.get('source_id'):
        return None
    is_cross_public = (a.get('source_type') in PUBLIC) != (b.get('source_type') in PUBLIC)
    public, employer = (a, b) if a.get('source_type') in PUBLIC else (b, a)
    country_a, country_b = set(a.get('countries') or []), set(b.get('countries') or [])
    same_name = employer_key(a.get('employer'))
    if not same_name or same_name in ANONYMOUS or same_name != employer_key(b.get('employer')):
        return None
    if not country_a.intersection(country_b) or not match_title(a.get('title'), b.get('title')):
        return None
    # Date/location differences and original requisition IDs are reported for
    # review, never interpreted as an automatic cross-system ID match.
    return {'public_id': public['id'], 'direct_id': employer['id'],
            'classification': 'exact-url-candidate' if is_cross_public and one_way_exact_url(public, employer) else 'possible',
            'public_source': public.get('source_id'), 'direct_source': employer.get('source_id'),
            'employer': public.get('employer'), 'public_title': public.get('title'),
            'direct_title': employer.get('title'), 'public_city': public.get('city'),
            'direct_city': employer.get('city'), 'public_published': public.get('published_at'),
            'direct_published': employer.get('published_at'),
            'public_external_id': public.get('external_id'), 'direct_posting_id': employer.get('source_posting_id'),
            'public_status': public.get('status'), 'direct_status': employer.get('status')}


def audit(jobs):
    groups = defaultdict(list)
    for row in jobs:
        key = employer_key(row.get('employer'))
        if key and key not in ANONYMOUS:
            groups[key].append(row)
    candidates = []
    for members in groups.values():
        for i, first in enumerate(members):
            for second in members[i + 1:]:
                match = pair(first, second)
                if match:
                    candidates.append(match)
    counts = Counter((x['classification'], x['public_status'], x['direct_status']) for x in candidates)
    return {'catalog_records': len(jobs), 'candidate_pairs': len(candidates),
            'status_counts': [{'classification': c, 'public_status': p, 'direct_status': d, 'pairs': n}
                              for (c,p,d), n in sorted(counts.items())],
            'pairs': sorted(candidates, key=lambda x:(x['public_id'], x['direct_id']))}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--catalog', default='data/catalog.json')
    args = ap.parse_args()
    with open(args.catalog, encoding='utf-8') as f:
        result = audit(json.load(f)['jobs'])
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
