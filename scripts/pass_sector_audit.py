"""Bounded PASS cross-check of the official HR facet against the RSS shortlist.

Diagnostic only. A sector is never evidence that a specific job is an HR role.
"""
import json
import re
import time
from urllib.parse import urlencode

from collector.pass_fr import BASE, FEED, candidates, inspect_detail
from collector.runtime import BudgetClient

MAX_PAGES = 4


def page_url(page):
    return BASE + '/recherche-offre?' + urlencode({
        'field_type_de_contrat_value[stage]': 'stage',
        'field_domaine_d_activite_target_id[]': '1103', 'page': page})


def sector_page(html):
    if (not re.search(r'<option value="1103"\s+selected="selected">Ressources humaines', html)
            or not re.search(r'name="field_type_de_contrat_value\[stage\]"[^>]*checked="checked"', html)
            or re.search(r'name="field_type_de_contrat_value\[apprentissage\]"[^>]*checked="checked"', html)):
        raise ValueError('PASS did not apply the requested filters')
    count = re.search(r'Nombre de résultat\(s\)\s*:\s*(\d+)', html)
    if not count:
        raise ValueError('Missing total')
    urls = {BASE + path for path in re.findall(r'href="(/offre/[a-z0-9-]+)"', html)}
    return int(count[1]), urls


def audit(get):
    body = get(FEED)
    total, shortlisted = candidates(body)
    shortlist = {r['url'] for r in shortlisted}
    # Reuse the same envelope and identity checks for the unfiltered staging inventory.
    _, inventory = candidates(body, include_unclassified=True)
    by_url = {r['url']: r for r in inventory}
    sector = set()
    expected = None
    for page in range(MAX_PAGES):
        count, urls = sector_page(get(page_url(page)).decode('utf-8'))
        if expected is not None and count != expected:
            raise ValueError('Changing result count')
        expected = count
        if sector.intersection(urls):
            raise ValueError('Repeated page or unstable pagination')
        sector.update(urls)
        if len(sector) >= expected:
            break
    if len(sector) != expected or not sector.issubset(by_url):
        raise ValueError('Incomplete facet or inconsistent RSS snapshot')
    missing = [by_url[url] for url in sorted(sector - shortlist)]
    observations = []
    for row in missing[:6]:
        detail = get(row['url']).decode('utf-8')
        observations.append(dict(ref=row['ref'], title=row['title'], url=row['url'],
                                 detail=inspect_detail(row, detail), status='manual-review'))
    return dict(inventory=total, shortlisted=len(shortlist), sector=len(sector),
                shared=len(sector & shortlist), title_only=len(shortlist - sector),
                sector_only=len(missing), deferred=len(missing)-len(observations),
                observations=observations)


def main():
    client = BudgetClient(seconds=160, max_requests=12, delay=3)
    client.redirect_scope_allowed = lambda _: False

    def get(url):
        if not client.permitted(url):
            raise ValueError('Robots refusal')
        body, status, final = client.request(url, timeout=25)
        if status != 200 or final != url or getattr(client, 'response_challenge', False):
            raise ValueError('Unexpected response')
        return body

    start = time.monotonic()
    report = audit(get)
    report.update(requests=client.requests, bytes=client.bytes, seconds=round(time.monotonic()-start, 3))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
