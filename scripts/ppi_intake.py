"""Offline routing for PPI leads. No HTTP, permissions or registry writes."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
TENANT = re.compile(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.recruitee\.com')


def hostname(url):
    try:
        u = urlsplit(url or '')
        if u.scheme == 'https' and u.netloc == u.hostname:
            return u.hostname
    except (ValueError, TypeError, AttributeError):
        pass
    return ''


def registry(sources, companies):
    """Match exact hosts as a precaution, never as proof of employer identity."""
    held = {c['id'] for c in companies if c.get('collection_activation_hold')}
    blocked = {sid for c in companies if c['id'] in held for sid in c.get('source_ids', [])}
    result = {}
    levels = ['unknown', 'registered', 'enabled', 'held']

    def mark(host, state):
        if host and levels.index(state) > levels.index(result.get(host, 'unknown')):
            result[host] = state

    for company in companies:
        for field in ('career_url', 'website_url'):
            mark(hostname(company.get(field)), 'held' if company['id'] in held else 'registered')
    for source in sources:
        hold = (source.get('collection_activation_hold') or source['id'] in blocked
                or source.get('company_id') in held)
        state = 'held' if hold else 'enabled' if source.get('enabled') is True else 'registered'
        for host in source.get('allowed_hosts', []):
            mark(host.lower(), state)
        for field in ('career_url', 'feed_url', 'url', 'sitemap_url'):
            mark(hostname(source.get(field)), state)
    return result


def index(folder):
    return registry(*(json.loads((folder / name).read_text())
                      for name in ('sources.json', 'companies.json')))


def route(url, hosts):
    host = hostname(url)
    if not host:
        return 'invalid'
    if host in hosts:
        return hosts[host]
    if TENANT.fullmatch(host) and re.fullmatch(r'/o/[a-zA-Z0-9_-]+(?:/c/new)?/?', urlsplit(url).path):
        return 'recruitee'
    return 'manual'


def drafts(rows, hosts):
    proposals = {}
    for row in rows:
        url = row['official_vacancy_signal']
        if route(url, hosts) != 'recruitee':
            continue
        host = hostname(url)
        if (row.get('pilot_authorized') is not False or row.get('access_review') != 'unreviewed'
                or row.get('ats_signal') != 'Recruitee'
                or row.get('inventory_signal') != 'https://' + host + '/sitemap.xml'
                or not re.fullmatch('https://' + re.escape(host) + '/o/[a-zA-Z0-9_-]+', url)
                or row.get('form_signal') != url + '/c/new'):
            raise ValueError('Invalid PPI evidence')
        source = dict(id='ppi-' + host.split('.')[0], employer=row['employer'],
                      adapter='recruitee', enabled=False, allowed_hosts=[host],
                      feed_url='https://' + host + '/api/feeds/offers.xml',
                      feed_format='recruitee-public-xml', application_check='recruitee-linked',
                      require_enrolled_students=True, access_review='unreviewed',
                      permission_basis='', review_notes='', reviewed_on=None,
                      ownership_scope='reviewed-hosts', ownership_evidence_url='',
                      ownership_review_notes='', ownership_reviewed_on=None)
        if host in proposals and proposals[host]['source'] != source:
            raise ValueError('Conflicting employer names')
        proposals[host] = dict(pilot_authorized=False, max_requests=12, max_seconds=180,
                               max_bytes=5000000, source=source)
    return dict(reviewed_on=None, candidates=list(proposals.values()))


if __name__ == '__main__':
    rows = json.loads((ROOT / 'docs/staging/ppi-pp110-candidates.json').read_text())['candidates']
    print(json.dumps(drafts(rows, index(ROOT / 'data')), ensure_ascii=False, indent=2))
