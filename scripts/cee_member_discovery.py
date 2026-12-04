"""Inventory public CEE member lists, employer career links and held registry entries.

Run as python3 -m scripts.cee_member_discovery. Keep the same dated session for
the audit, acquisition and export so every attempted GET counts once.
"""
import argparse
from collections import Counter, defaultdict
from datetime import date
from html.parser import HTMLParser
from http.client import HTTPException
import csv
import fcntl
import hashlib
import json
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from collector.adapters import AGENT
from collector.robots_access import CHALLENGE as ROBOTS_CHALLENGE, robots_response
from collector.company_registry import company_key, company_name_index, validate_registry
from collector.eu_directory_discovery import canonical_host, safe_https_url
from collector.pipeline import ROOT, read, write
from collector.sitemap_jobposting import robots_allows, robots_policy
from collector.weekly_discovery import EXCLUDED
from collector.workday import excluded_hosts


TOTAL_LIMIT = 400
LIST_LIMIT = 30
MEMBER_LIMIT = 3
BODY_LIMIT = 3_000_000
COLUMNS = ('paese', 'associazione', 'membro', 'dominio', 'careers_url', 'ats',
           'cluster_workday', 'gia_presente', 'stato', 'motivo', 'citta', 'paese_membro',
           'nome_da', 'id_in_hold')
EXCLUSIONS = EXCLUDED | excluded_hosts() | {
    'pg.com', 'pgcareers.com', 'maersk.com', 'fidelity.com', 'fidelityinternational.com',
    'logitech.com', 'bat.com', 'hays.hu', 'hays.pl', 'hays.sk', 'hays.bg',
    'pracuj.pl', 'nofluffjobs.com', 'justjoin.it', 'rocketjobs.pl', 'olx.pl', 'jobs.cz', 'prace.cz', 'expats.cz', 'profesia.sk', 'profesia.cz', 'profesia.hu',
    'ejobs.ro', 'bestjobs.eu', 'bestjobs.ro', 'jobs.bg', 'cv.lt', 'cv.lv', 'cv.ee',
    'profession.hu', 'cvonline.lt', 'cvonline.lv', 'cvonline.ee', 'cvbankas.lt',
}
GROUP_NAMES = re.compile(
    r"^(?:adecco|hays|tessero|l-oreal|loreal|procter(?:-|$)|p-g(?:-|$)|maersk|"
    r"fidelity|logitech|bat(?:-|$)|british-american-tobacco|morgan-mckinley|morganmckinley)"
    r"(?:.*)$")
WORKDAY = re.compile(r'(?:^|\.)(wd\d+)\.(?:myworkdayjobs|myworkdaysite|workday)\.com$')
ATS_HOSTS = {
    'workday': ('myworkdayjobs.com', 'myworkdaysite.com', 'workday.com'),
    'successfactors': ('successfactors.com', 'successfactors.eu', 'sapsf.com', 'jobs2web.com'),
    'greenhouse': ('greenhouse.io', 'greenhouse.com'),
    'lever': ('lever.co',), 'teamtailor': ('teamtailor.com',),
    'recruitee': ('recruitee.com',), 'personio': ('jobs.personio.de', 'jobs.personio.com'),
    'smartrecruiters': ('smartrecruiters.com',), 'ashby': ('ashbyhq.com',),
    'taleo': ('taleo.net',), 'teamio': ('teamio.eu', 'teamio.com'),
    'erecruiter': ('erecruiter.pl', 'erecruiter.net'),
    'traffit': ('traffit.com',), 'icims': ('icims.com',), 'phenom': ('phenompeople.com',),
}
ATS_MARKUP = {
    'successfactors': r'\b(?:jobs2web|sap\s+successfactors|rmkint|sap-rmk)\b',
    'teamtailor': r'\bteamtailor-(?:cdn|production|career)|data-teamtailor',
    'personio': r'personio\.jobs|data-personio',
    'workday': r'window\.workday\b|\bworkday-cxs\b',
}
CAREER = re.compile(
    r'\b(?:careers?|jobs?|work with us|join us|karier[ay]|cariere|karrier|karjäär|'
    r'karjera|karijera|kariera|pracuj z nami|volná místa|práce u nás)\b', re.I)
CAREER_LABEL = re.compile(
    r'^(?:careers?(?: (?:at|with) .+| (?:opportunities|website|portal|areas))?|'
    r'jobs?(?: (?:at|with) .+| (?:openings|opportunities|vacancies|portal|search))?)$', re.I)
POLICY_LINK = re.compile(
    r'terms.of.(?:use|service)|terms.and.conditions|^terms$|legal(?:.notice|.information)?$|'
    r'regulamin|warunki.korzystania|podmínky.užití|termeni.*condi|'
    r'felhasználási.feltételek|общи.условия|naudojimo.sąlygos|'
    r'lietošanas.noteikumi|kasutustingimused|privacy.(?:policy|notice)|cookie.policy|'
    r'polityka.prywatności', re.I)
CHALLENGE = re.compile(
    r'cf-chl-|/cdn-cgi/challenge-platform|<title[^>]*>\s*(?:just a moment|attention required|'
    r'access denied|verify you are human|captcha|log in|sign in)\b|'
    r'<input\b[^>]*\btype=["\']password["\']', re.I)
VOID_TAGS = set('area base br col embed hr img input link meta param source track wbr'.split())


class Blocked(ValueError):
    """An access constraint stopped the inventory."""


class BudgetExhausted(Blocked):
    """The run or member has no GET allowance left."""


class Excluded(Blocked):
    """The target matches a recorded policy exclusion."""

    def __init__(self, reason, url=''):
        super().__init__(reason)
        self.url = url


def suffix(host, domain):
    return bool(host and (host == domain or host.endswith('.' + domain)))


def ats(url, html=''):
    host = canonical_host(url)
    cluster = WORKDAY.search(host or '')
    if suffix(host, 'oraclecloud.com') and '/hcmui/candidateexperience/' in urlsplit(url).path.lower():
        return 'oracle-hcm', ''
    for provider, domains in ATS_HOSTS.items():
        if any(suffix(host, domain) for domain in domains):
            return provider, cluster[1] if cluster else ''
    for value in re.findall(
            r'<(?:iframe|script)\b[^>]*?\bsrc=["\']((?:https?:)?//[A-Za-z0-9.-]+[^"\']*)', html, re.I):
        provider, cluster = ats(urljoin(url, value))
        if provider != 'altro':
            return provider, cluster
    for provider, pattern in ATS_MARKUP.items():
        if re.search(pattern, html, re.I):
            return provider, ''
    return 'altro', ''


def exclusion(url):
    host = canonical_host(url)
    provider, cluster = ats(url)
    if cluster == 'wd3':
        return 'Workday wd3 in hold'
    if provider in ('smartrecruiters', 'ashby'):
        return f'{provider}: accesso escluso dalla policy robots'
    if (any(suffix(host, domain) for domain in EXCLUSIONS)
            or re.search(r'(?:^|\.)(?:hays|tesserogroup)\.[a-z.]+$', host or '')):
        return f'{host}: host escluso dalla policy'
    return ''


class Node:
    def __init__(self, tag, attrs):
        self.tag = tag
        self.attrs = dict(attrs)
        self.parts = []

    def nodes(self):
        for part in self.parts:
            if isinstance(part, Node):
                yield part
                yield from part.nodes()

    def text(self):
        if self.tag in ('script', 'style', 'template'):
            return ''
        return ' '.join(' '.join(part.text() if isinstance(part, Node) else part
                                 for part in self.parts).split())


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.root = Node('', [])
        self.stack = [self.root]
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs)
        self.stack[-1].parts.append(node)
        if tag not in VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].parts.append(Node(tag, attrs))

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        self.stack[-1].parts.append(data)

    def links(self, base):
        for node in self.root.nodes():
            if node.tag == 'a' and (href := node.attrs.get('href')):
                url = https_link(base, href)
                if url:
                    label = node.text() or node.attrs.get('aria-label') or node.attrs.get('title') or ''
                    yield url, label


def https_link(base, href):
    # Many older directories still publish http:// links. Only HTTPS is probed.
    if not href:
        return ''
    if href.startswith('http://'):
        href = 'https://' + href[7:]
    try:
        url = urljoin(base, href).split('#', 1)[0]
    except ValueError:
        return ''
    return url if safe_https_url(url) else ''


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class Session:
    def __init__(self, directory, request_limit=TOTAL_LIMIT, offline=False):
        self.directory = directory
        directory.mkdir(parents=True, exist_ok=True)
        self.path = directory / 'requests.json'
        self.log = read(self.path, [])
        self.cached = {event['url']: event for event in self.log}
        self.limit = request_limit
        self.offline = offline
        self.country_limit = None
        self.opener = build_opener(NoRedirect())
        self.rules = {}
        self.robots_status = {}
        self.closed_hosts = {}
        self.last = 0.
        self.host_last = {}

    def scope(self, source, phase, limit, member=''):
        return Scope(self, source, phase, limit, member)

    def raw(self, url, scope, delay=2., refresh=False):
        reason = exclusion(url)
        if reason:
            raise Excluded(reason, url)
        host = urlsplit(url).hostname
        if host in self.closed_hosts:
            raise Blocked(self.closed_hosts[host])
        if not refresh and url in self.cached:
            event = self.cached[url]
            return event, self.body(event)
        scope.check()
        if self.offline:
            raise Blocked('URL non acquisito nella sessione offline')
        wait = max(self.last + 0.5, self.host_last.get(host, 0.) + delay) - time.monotonic()
        if wait > 120:
            raise Blocked('Crawl-delay superiore al tempo disponibile per il singolo GET')
        if wait > 0:
            time.sleep(wait)
        event = dict(country=scope.country, phase=scope.phase, member=scope.member,
                     url=url, status=0, bytes=0, seconds=0., error='GET interrotto')
        self.log.append(event)
        self.cached[url] = event
        write(self.path, self.log)
        started = time.monotonic()
        payload = b''
        try:
            request = Request(url, headers={'User-Agent': AGENT, 'Accept-Encoding': 'identity'})
            try:
                response = self.opener.open(request, timeout=9)
            except HTTPError as error:
                response = error
            with response:
                event.update(status=response.code, location=response.headers.get('Location'),
                             challenge=response.headers.get('CF-Mitigated'),
                             retry_after=response.headers.get('Retry-After'),
                             content_type=response.headers.get('Content-Type', ''),
                             charset=response.headers.get_content_charset() or 'utf-8')
                payload = response.read(BODY_LIMIT + 1)
            event.pop('error')
        except (URLError, OSError, ValueError, HTTPException) as error:
            event['error'] = f'GET non riuscito: {error}'
        finally:
            self.host_last[host] = self.last = time.monotonic()
            event.update(bytes=len(payload), seconds=round(self.last - started, 3))
            if payload:
                event['body'] = hashlib.sha256(payload).hexdigest()
                (self.directory / event['body']).write_bytes(payload)
            write(self.path, self.log)
        return event, self.body(event)

    def body(self, event):
        if not event.get('body'):
            return ''
        payload = (self.directory / event['body']).read_bytes()
        try:
            return payload.decode(event['charset'], 'replace')
        except LookupError:
            return payload.decode('utf-8', 'replace')

    def check_robots(self, url, scope):
        host = urlsplit(url).hostname
        if host in self.closed_hosts:
            raise Blocked(self.closed_hosts[host])
        if host not in self.rules:
            robots_url = f'https://{host}/robots.txt'
            response, body = self.raw(robots_url, scope)
            seen = {robots_url}
            while (response['status'] in (301, 302, 303, 307, 308) and response.get('location')
                   and not response.get('challenge') and not ROBOTS_CHALLENGE.search(body)):
                target = https_link(robots_url, response['location'])
                if not target or target in seen or len(seen) > 5:
                    break
                seen.add(target)
                robots_url = target
                response, body = self.raw(robots_url, scope)
            decision = robots_response(response['status'], body, bool(response.get('challenge')))
            if response.get('error') or response.get('bytes', 0) > BODY_LIMIT or decision == 'stop':
                reason = response_problem(response, body) or 'risposta robots non leggibile'
                self.closed_hosts[host] = 'robots.txt non leggibile: ' + reason
                raise Blocked(self.closed_hosts[host])
            if decision == 'allow':
                rules, delay, body = [], 0, ''
            else:
                rules, _, delay = robots_policy(body)
            self.rules[host] = (rules, delay, body, robots_url)
            self.robots_status[host] = response['status']
        rules, delay, body, _ = self.rules[host]
        if not robots_allows(rules, url):
            raise Blocked('Percorso vietato da robots.txt')
        return delay, body

    def page(self, url, scope, *, redirect_as_evidence=False, forbidden=()):
        origin = urlsplit(url).hostname
        seen = {url}
        while True:
            if url.rstrip('/') in forbidden:
                raise Blocked('Redirect verso elenco prima della revisione dei termini')
            reason = exclusion(url)
            if reason:
                raise Excluded(reason, url)
            delay, _ = self.check_robots(url, scope)
            response, body = self.raw(url, scope, delay)
            if response['status'] in (301, 302, 303, 307, 308) and response.get('location'):
                target = https_link(url, response['location'])
                if not target or target == url:
                    raise Blocked('Redirect non valido')
                if reason := exclusion(target):
                    raise Excluded(reason, target)
                if urlsplit(target).hostname != origin:
                    if redirect_as_evidence:
                        return target, ''
                    raise Blocked('Redirect verso un host diverso da quello configurato')
                if target in seen:
                    raise Blocked('Ciclo di redirect')
                seen.add(target)
                url = target
                continue
            if reason := response_problem(response, body):
                if response['status'] in (401, 403, 429) or CHALLENGE.search(body):
                    self.closed_hosts[origin] = reason
                raise Blocked(reason)
            if 'html' not in response['content_type'].lower():
                raise Blocked('Formato diverso da HTML pubblico')
            return url, body


class Scope:
    def __init__(self, session, country, phase, limit, member):
        self.session = session
        self.country = country
        self.phase = phase
        self.limit = limit
        self.member = member

    def check(self):
        events = self.session.log
        if len(events) >= self.session.limit:
            raise BudgetExhausted('Budget totale di GET esaurito')
        if (self.phase == 'datore' and self.session.country_limit is not None
                and sum(e['country'] == self.country and e['phase'] == 'datore' for e in events)
                >= self.session.country_limit):
            raise BudgetExhausted('Quota GET per paese esaurita')
        if sum((e['country'], e['phase'], e['member']) ==
               (self.country, self.phase, self.member) for e in events) >= self.limit:
            raise BudgetExhausted(f'Budget di {self.limit} GET esaurito')


def response_problem(event, body):
    if event.get('error'):
        return event['error']
    if event.get('challenge') or CHALLENGE.search(body):
        return 'Challenge Cloudflare/CAPTCHA o login'
    if event['status'] != 200:
        return f"HTTP {event['status']}"
    if event['bytes'] > BODY_LIMIT:
        return 'Limite di byte della risposta superato'
    return ''


def robots_evidence(body, url):
    rules, _, _ = robots_policy(body)
    cited = []
    for number, line in enumerate(body.splitlines(), 1):
        field, _, value = line.split('#', 1)[0].partition(':')
        token = (field.strip().lower(), value.strip())
        if token in rules or (token[0] == 'user-agent' and token[1].lower() in ('*', AGENT.split('/')[0].lower())):
            cited.append(f'L{number} {line.strip()}')
    return dict(url=urljoin(url, '/robots.txt'), percorso=urlsplit(url).path or '/',
                consentito=robots_allows(rules, url), righe=cited)


def audit_list(source, session):
    url = source['url']
    scope = session.scope(source['country'], 'elenco', LIST_LIMIT)
    review = source.get('terms_review', {})
    result = dict(paese=source['country'], associazione=source['association'], url=url,
                  note=source['notes'], termini=review.get('evidence', []),
                  fonti_termini=review.get('references', []), documenti=[])
    if source.get('unavailable'):
        return dict(result, blocco=source['unavailable'])
    try:
        try:
            _, body = session.check_robots(url, scope)
        except Blocked:
            host = urlsplit(url).hostname
            if host in session.rules:
                result['robots'] = robots_evidence(session.rules[host][2], url)
            raise
        result['robots'] = robots_evidence(body, url)
        result['robots']['risposta_url'] = session.rules[urlsplit(url).hostname][3]
        result['robots']['http_status'] = session.robots_status[urlsplit(url).hostname]
        if review.get('decision') == 'deny':
            raise Blocked('I termini del sito vietano estrazione o riuso')
        base, html = session.page(source['audit_url'], scope, forbidden={url.rstrip('/')})
        terms = list(dict.fromkeys([*source.get('terms_urls', []), *(
            link for link, label in Page(html).links(base) if POLICY_LINK.search(label))]))
        for link in terms:
            if urlsplit(link).hostname != urlsplit(url).hostname:
                result['documenti'].append(dict(url=link, errore='Termini collegati su un host diverso'))
                continue
            try:
                final, html = session.page(link, scope, forbidden={url.rstrip('/')})
                result['documenti'].append(dict(url=final, testo=Page(html).root.text()))
            except Blocked as error:
                result['documenti'].append(dict(url=link, errore=str(error)))
        if review.get('decision') != 'allow':
            raise Blocked('Revisione dei termini mancante')
        if sorted(terms) != sorted(review.get('urls', [])):
            raise Blocked('I link ai termini sono cambiati dopo la revisione')
        if any('errore' in doc for doc in result['documenti']):
            raise Blocked('Documenti applicabili sui termini non leggibili')
        fingerprints = {doc['url']: hashlib.sha256(doc['testo'].encode()).hexdigest()
                        for doc in result['documenti']}
        if fingerprints != review.get('fingerprints', {}):
            raise Blocked('I documenti legali sono cambiati dopo la revisione')
    except Blocked as error:
        result['blocco'] = str(error)
    return result



def selected(root, selector):
    """Match one simple tag/class/id selector at each level of a descendant path."""
    nodes = [root]
    for part in selector.split():
        match = re.fullmatch(r'([\w-]+)?(?:([.#])([\w-]+))?', part)
        if not match:
            raise ValueError(f'Selettore non supportato: {part}')
        tag, kind, value = match.groups()
        nodes = [
            node for parent in nodes for node in parent.nodes()
            if (not tag or tag == node.tag)
            and (not kind or (node.attrs.get('id') == value if kind == '#'
                             else value in (node.attrs.get('class') or '').split()))
        ]
    return nodes


def first_value(node, selector):
    if not selector:
        return ''
    path, _, attr = selector.partition('@')
    for found in selected(node, path) if path else [node]:
        value = found.attrs.get(attr) if attr else found.text()
        if value and value.strip():
            return ' '.join(value.split())
    return ''


def inferred_name(logo, website):
    if logo:
        filename = unquote(urlsplit(logo).path.rsplit('/', 1)[-1]).rsplit('.', 1)[0]
        filename = re.sub(r'(?:^logo[-_ ]+|[-_ ](?:logo|scaled|rgb|vector|webuse)[-_ ].*$)', '', filename, flags=re.I)
        filename = re.sub(r'[-_ ](?:logo|scaled|rgb)$|[-_]\d{3,}x\d{3,}.*$', '', filename, flags=re.I)
        name = ' '.join(re.split(r'[-_]+', filename)).strip()
        key = re.sub(r'[^a-z0-9]', '', company_key(name))
        host = domain_key(website)
        brand = re.sub(r'[^a-z0-9]', '', host.split('.')[0]) if host else ''
        if (len(key) >= 3 and brand and (key == brand or key.startswith(brand) and len(brand) >= 4)
                and not re.search(r'logo|tagline|workmark|image|thumbnail|png|jpg|svg|pantone', name, re.I)):
            return name, 'nome del file logo nel markup'
    if website:
        return canonical_host(website), 'dominio del link nel markup'
    return '', ''


def parse_members(source, url, html):
    layout = source['markup']
    page = Page(html)
    labels = {link: label for link, label in page.links(url) if label}
    rows = {}
    for card in selected(page.root, layout['cards']):
        if href := first_value(card, layout.get('website')):
            website = https_link(url, href)
        else:
            website = ''
        profile = website if website and canonical_host(website) == canonical_host(url) else ''
        if profile:
            website = ''
        if (website or profile) in layout.get('ignore_urls', []):
            continue
        name = next((value for selector in layout['names']
                     if (value := first_value(card, selector))), '')
        basis = 'testo o attributo del markup'
        if not name and profile:
            name = labels.get(profile, '')
        if not name and layout.get('logo'):
            if reviewed := layout.get('name_overrides', {}).get(domain_key(website)):
                name, basis = reviewed, 'nome rivisto dal link o dal titolo del sito ufficiale'
            else:
                name, basis = inferred_name(first_value(card, layout['logo']), website)
        if not name or len(name) > 160 or not company_key(name):
            continue
        city = first_value(card, layout.get('city'))
        country = first_value(card, layout.get('country'))
        key = (company_key(name), canonical_host(website) or '', city, country)
        rows.setdefault(key, dict(name=name, website=website, profile=profile, city=city, country=country,
                                 name_basis=basis))
    return list(rows.values())


LEGAL_SUFFIX = re.compile(
    r'(?:-sp-z-o-o|-spolka-z-ograniczona-odpowiedzialnoscia|-s-r-o|-sro|-a-s|-s-a|-sa|'
    r'-s-r-l|-srl|-s-c-s|-kft|-zrt|-nyrt|-gmbh|-u-ab|-uab|-sia|-ltd|-limited|-inc|-llc)$')


def identity_key(name):
    key = company_key(name)
    return LEGAL_SUFFIX.sub('', key)


def domain_key(url):
    host = canonical_host(url)
    if not host or ats(url)[0] != 'altro':
        return host
    parts = host.split('.')
    size = 3 if len(parts[-1]) == 2 and parts[-2] in ('co', 'com', 'net', 'org') else 2
    return '.'.join(parts[-size:])


class Employers:
    def __init__(self, companies):
        self.by_id = {company['id']: company for company in companies}
        self.by_name = defaultdict(set)
        self.by_domain = defaultdict(set)
        for key, records in company_name_index(companies).items():
            self.by_name[key].update(company['id'] for company in records)
        for company in companies:
            self.add(company)

    def add(self, company):
        cid = company['id']
        self.by_id[cid] = company
        for name in (company['name'], *company.get('aliases', [])):
            key = identity_key(name)
            self.by_name[key].add(cid)
            if key.endswith('-group') and len(key[:-6]) >= 4:
                self.by_name[key[:-6]].add(cid)
        for field in ('website_url', 'career_url'):
            if host := domain_key(company.get(field)):
                self.by_domain[host].add(cid)

    def match(self, name, website):
        names = self.by_name[company_key(name)] or self.by_name[identity_key(name)]
        domains = self.by_domain[domain_key(website)]
        identities = names & domains if names and domains else names | domains
        if len(identities) == 1:
            return self.by_id[next(iter(identities))]
        if names or domains:
            raise Blocked('Identità ambigua nel registro: ' + ', '.join(sorted(names | domains)))
        return None


def home_url(website):
    return 'https://' + urlsplit(website).hostname + '/'


def careers_link(base, html):
    links = []
    for url, label in Page(html).links(base):
        if url == base or re.search(r'/login|/sign-in|/apply(?:/|$)|/job/|/vacancy/', urlsplit(url).path, re.I):
            continue
        if CAREER.fullmatch(label) or CAREER_LABEL.fullmatch(label):
            links.append(url)
    return next((url for url in links if not exclusion(url)), links[0] if links else '')


def resolved_careers(website, scope, session, country):
    if ats(website)[0] != 'altro':
        raise Blocked('Il link in elenco è su un ATS, manca il dominio ufficiale del datore')
    base = home_url(website)
    final, html = session.page(base, scope, redirect_as_evidence=True)
    if not html and domain_key(final) == domain_key(base):
        final, html = session.page(final, scope)
    if not html and not CAREER.search(urlsplit(final).path) and ats(final)[0] == 'altro':
        raise Blocked('La home rimanda a un host non attestato')
    if not html or CAREER.search(urlsplit(final).path):
        return final, html, 'Redirect pubblico della home verso la pagina careers'
    if linked := careers_link(final, html):
        if exclusion(linked) or urlsplit(linked).hostname != urlsplit(final).hostname:
            return linked, '', 'Link careers nella home ufficiale'
        try:
            target, markup = session.page(linked, scope, redirect_as_evidence=True)
        except BudgetExhausted:
            return linked, '', 'Link careers nella home ufficiale; pagina non letta entro il budget'
        except Blocked as error:
            if str(error) == 'HTTP 404':
                return '', '', 'Il link careers nella home risponde HTTP 404'
            raise
        return target, markup, 'Link careers nella home ufficiale, percorso controllato'
    path = {'PL': 'kariera', 'CZ': 'kariera', 'SK': 'kariera', 'RO': 'cariere', 'HU': 'karrier',
            'LT': 'karjera', 'LV': 'karjera', 'EE': 'karjaar'}.get(country, 'careers')
    for route in dict.fromkeys(('careers', path, 'praca', 'careers/poland', 'jobs', 'kariery') if country == 'PL' else ('careers', path, 'jobs', 'kariery')):
        guessed = urljoin(final, '/' + route)
        try:
            target, markup = session.page(guessed, scope, redirect_as_evidence=True)
        except BudgetExhausted as error:
            if str(error) == f'Budget di {scope.limit} GET esaurito':
                break
            raise
        except Blocked as error:
            if str(error) == 'HTTP 404':
                continue
            raise
        if not markup and (CAREER.search(urlsplit(target).path) or ats(target)[0] != 'altro'):
            return target, '', 'Redirect pubblico da un percorso careers del datore'
        if target != final and any(CAREER.search(node.text())
                                   for node in Page(markup).root.nodes()
                                   if node.tag in ('title', 'h1')):
            return target, markup, 'Percorso careers con titolo o intestazione coerente'
    return '', '', f'Nessun link careers o percorso pubblico riconoscibile nei {scope.limit} GET'




def result_row(source, **fields):
    row = dict.fromkeys(COLUMNS, '')
    row.update(paese=source['country'], associazione=source['association'])
    row.update(fields)
    return row


def recorded_homepage(url):
    host = canonical_host(url)
    path = urlsplit(url).path
    return (ats(url)[0] == 'altro' and not CAREER.search((host or '').split('.')[0])
            and bool(re.fullmatch(r'/?(?:(?:[a-z]{2}(?:-[a-z]{2})?)/)?(?:index\.html?|home/?)?', path, re.I)))


def resolve_member(source, member, session, employers, member_limit=MEMBER_LIMIT, check_career_robots=False):
    name, website = member['name'], member['website']
    row = result_row(source, membro=name, dominio=canonical_host(website) or '',
                     citta=member['city'], paese_membro=member['country'], nome_da=member.get('name_basis', ''))
    try:
        known = employers.match(name, website)
        if known:
            row['gia_presente'] = known['id']
            website = website or known.get('website_url') or ''
            row['dominio'] = canonical_host(website) or canonical_host(known.get('career_url')) or ''
        recorded = (known.get('career_url') or '') if known else ''
        if recorded and domain_key(recorded) == domain_key(website) and recorded_homepage(recorded):
            recorded = ''
        if reason := exclusion(recorded or website) or exclusion(website):
            if recorded:
                row['careers_url'] = recorded
                row['ats'], row['cluster_workday'] = ats(recorded)
            raise Excluded(reason, recorded or website)
        if GROUP_NAMES.fullmatch(company_key(name)):
            raise Excluded('Gruppo escluso dalla policy')
        if recorded:
            url, markup, reason = recorded, '', 'Careers già nel registro; nessun GET'
        elif known:
            return dict(row, stato='careers non trovata', motivo='Datore già censito, senza careers nel registro')
        elif not website:
            return dict(row, stato='careers non trovata', motivo='Sito ufficiale assente dal markup')
        else:
            scope = session.scope(source['country'], 'datore', member_limit, identity_key(name))
            url, markup, reason = resolved_careers(website, scope, session, source['country'])
        if not url:
            return dict(row, stato='careers non trovata', motivo=reason)
        row['careers_url'] = url
        row['ats'], row['cluster_workday'] = ats(url, markup)
        if reason_excluded := exclusion(url):
            raise Excluded(reason_excluded)
        if row['cluster_workday'] == 'wd3' or row['ats'] in ('smartrecruiters', 'ashby'):
            raise Excluded(f"{row['ats']} {row['cluster_workday']}: accesso escluso dalla policy".strip())
        if check_career_robots:
            scope = session.scope(source['country'], 'datore', member_limit, identity_key(name))
            session.check_robots(url, scope)
        return dict(row, stato='candidato', motivo=reason)
    except Excluded as error:
        if error.url and not row['careers_url']:
            provider, cluster = ats(error.url)
            if provider != 'altro' or CAREER.search(urlsplit(error.url).path):
                row.update(careers_url=error.url, ats=provider, cluster_workday=cluster)
        return dict(row, stato='escluso', motivo=str(error))
    except Blocked as error:
        return dict(row, stato='bloccato', motivo=str(error))


def hold_company(source, member, row):
    return dict(id=company_key(member['name']), name=member['name'],
                website_url=member['website'], career_url=row['careers_url'],
                evidence_url=source['url'], target_countries=[source['country']],
                workplaces=[], source_ids=[], collection_activation_hold=True)


def list_page(source, session, review):
    if 'blocco' in review:
        raise Blocked(review['blocco'])
    scope = session.scope(source['country'], 'elenco', LIST_LIMIT)
    url, html = session.page(source['url'], scope)
    review['elenco_url'] = url
    if url != source['url']:
        review['robots_elenco_finale'] = robots_evidence(session.rules[urlsplit(url).hostname][2], url)
    return url, html


def fill_profile_website(source, member, session):
    label = source['markup'].get('profile_website_label')
    if not member['profile'] or not label:
        return
    scope = session.scope(source['country'], 'elenco', LIST_LIMIT)
    try:
        url, html = session.page(member['profile'], scope)
    except Blocked as error:
        member['profile_error'] = str(error)
        return
    page = Page(html)
    for target, text in page.links(url):
        if text.casefold() == label.casefold() and canonical_host(target) != canonical_host(url):
            member['website'] = target
            break
    country = source['markup'].get('profile_country')
    for card in selected(page.root, 'div.elementor-image-box-wrapper'):
        if first_value(card, 'h3').casefold() == 'address':
            anchor = first_value(card, 'a@href').removeprefix('#')
            if re.fullmatch(r'[\w-]+', anchor):
                location = first_value(page.root, '#' + anchor)
                if re.search(r'\bSlovakia\b', location, re.I) and country:
                    member['country'] = country
                if match := re.search(r'\b\d{3}\s?\d{2}\s+([A-ZÁČĎÉÍĽŇÓŠŤÚÝŽ][\w -]+?)(?:,|\s+Slovakia|$)', location):
                    member['city'] = match[1]
            break


def inventory_members(sources, session, companies):
    table, reviews, new, platforms = [], [], [], {}
    employers = Employers(companies)
    held = {}
    budgets_path = session.directory / 'country-probe-limits.json'
    budgets = read(budgets_path, {})
    remaining = sum(s.get('terms_review', {}).get('decision') == 'allow' for s in sources)
    for source in sources:
        review = audit_list(source, session)
        review['documenti'] = [{k: v for k, v in doc.items() if k != 'testo'}
                               for doc in review['documenti']]
        reviews.append(review)
        country = source['country']
        session.country_limit = None
        if source.get('terms_review', {}).get('decision') == 'allow':
            if country not in budgets:
                used = sum(e['country'] == country and e['phase'] == 'datore' for e in session.log)
                budgets[country] = used + (session.limit - len(session.log)) // remaining
                write(budgets_path, budgets)
            session.country_limit = budgets[country]
            remaining -= 1
        try:
            url, html = list_page(source, session, review)
            members = parse_members(source, url, html)
            if not members:
                raise Blocked(source.get('empty_reason') or 'Nessun membro riconoscibile nel markup pubblico configurato')
        except Blocked as error:
            review['blocco'] = str(error)
            table.append(result_row(source, stato='bloccato', motivo=str(error)))
            print(source['country'], 'bloccato:', str(error), flush=True)
            continue
        for member in members:
            if not member['website'] and member['profile'] and not GROUP_NAMES.fullmatch(company_key(member['name'])):
                try:
                    known = employers.match(member['name'], '')
                except Blocked:
                    known = None
                if not known:
                    fill_profile_website(source, member, session)
            row = resolve_member(source, member, session, employers)
            if member.get('profile_error') and row['stato'] == 'careers non trovata':
                row.update(stato='bloccato', motivo='Profilo membro: ' + member['profile_error'])
            if row['gia_presente'] in held:
                row['id_in_hold'], row['gia_presente'] = row['gia_presente'], ''
                if row['stato'] == 'candidato' and country not in held[row['id_in_hold']]['target_countries']:
                    held[row['id_in_hold']]['target_countries'].append(country)
            if row['stato'] == 'candidato' and not (row['gia_presente'] or row['id_in_hold']):
                company = hold_company(source, member, row)
                if company['id'] in employers.by_id:
                    row.update(stato='bloccato', motivo='Collisione ID datore richiede revisione')
                else:
                    new.append(company)
                    held[company['id']] = company
                    row['id_in_hold'] = company['id']
                    employers.add(company)
            if row['stato'] == 'candidato':
                host = urlsplit(row['careers_url']).hostname
                hint = None if row['ats'] == 'altro' else row['ats']
                if host not in platforms or platforms[host] == hint:
                    platforms[host] = hint
                else:
                    platforms[host] = None
            table.append(row)
        print(source['country'], len(members), 'membri esaminati', flush=True)
    return table, reviews, new, platforms


def metrics(events):
    return dict(get=len(events), byte=sum(event['bytes'] for event in events),
                secondi_http=round(sum(event['seconds'] for event in events), 3))


def report(sources, table, reviews, new, platforms, session):
    country_stats = {}
    for country in (source['country'] for source in sources):
        rows = [row for row in table if row['paese'] == country and row['membro']]
        events = [event for event in session.log if event['country'] == country]
        country_stats[country] = dict(
            membri=len(rows), gia_presenti=sum(bool(row['gia_presente']) for row in rows),
            nuovi_con_careers=len({row['id_in_hold'] for row in rows
                                  if row['stato'] == 'candidato' and row['id_in_hold']}),
            ats=dict(Counter(row['ats'] for row in rows if row['stato'] == 'candidato')),
            stati=dict(Counter(row['stato'] for row in rows)),
            motivi=dict(Counter(row['motivo'] for row in rows if row['stato'] in ('escluso', 'bloccato'))),
            elenco=metrics([event for event in events if event['phase'] == 'elenco']),
            datori=metrics([event for event in events if event['phase'] == 'datore']))
    return dict(candidati=table, part_a=dict(sorted(platforms.items())), fonti=reviews,
                statistiche=country_stats, costo=metrics(session.log),
                datori_in_hold=[company['id'] for company in new])


def resume_poland(session, companies, source, output):
    """Resume only quota-stopped Polish rows, checkpointing after each employer."""
    result = read(output.with_suffix('.json'), {})
    rows = result['candidati']
    employers = Employers(companies)
    selected = [i for i, row in enumerate(rows) if row['paese'] == 'PL' and
                (row['motivo'] in ('Budget totale di GET esaurito', 'Quota GET per paese esaurita',
                                    'Budget di 3 GET esaurito', 'quota GET') or not row['stato'])]
    new = []
    examined = 0
    for index in selected:
        old = rows[index]
        if len(session.log) >= session.limit:
            break
        member = dict(name=old['membro'], website='https://' + old['dominio'] + '/' if old['dominio'] else '',
                      city=old['citta'], country=old['paese_membro'], name_basis=old['nome_da'])
        row = resolve_member(source, member, session, employers, member_limit=5, check_career_robots=True)
        if row['motivo'] == 'Budget totale di GET esaurito':
            break
        if row['stato'] == 'candidato' and not row['gia_presente']:
            company = hold_company(source, member, row)
            if company['id'] in employers.by_id:
                row.update(stato='bloccato', motivo='Collisione ID datore richiede revisione')
            else:
                companies.append(company)
                new.append(company)
                employers.add(company)
                row['id_in_hold'] = company['id']
        rows[index] = row
        examined += 1
        if row['stato'] == 'candidato':
            host = urlsplit(row['careers_url']).hostname
            hint = None if row['ats'] == 'altro' else row['ats']
            if host not in result['part_a']:
                result['part_a'][host] = hint
            elif result['part_a'][host] != hint:
                result['part_a'][host] = None
        result['datori_in_hold'] = list(dict.fromkeys(result['datori_in_hold'] + [c['id'] for c in new]))
        result['ripresa_polonia'] = dict(esaminate=examined, selezionate=len(selected),
                                          ancora_non_esaminate=len(selected)-examined,
                                          costo=metrics(session.log))
        write(output.with_suffix('.json'), result)
        write(ROOT / 'data/companies.json', companies)
        with output.with_suffix('.csv').open('w', encoding='utf-8', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        print(f"PL {examined}/{len(selected)} GET {len(session.log)}", flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--date', type=date.fromisoformat, required=True)
    parser.add_argument('--session', type=Path, required=True)
    parser.add_argument('--config', type=Path, default=ROOT / 'data/cee-member-lists.json')
    parser.add_argument('--companies', type=Path, default=ROOT / 'data/companies.json')
    parser.add_argument('--resume-poland', action='store_true')
    parser.add_argument('--offline', action='store_true', help='Use only recorded responses')
    parser.add_argument('--audit-only', action='store_true')
    parser.add_argument('--lists-only', action='store_true')
    parser.add_argument('--write-companies', action='store_true')
    args = parser.parse_args()
    args.session.mkdir(parents=True, exist_ok=True)
    with (args.session / 'lock').open('w') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.error('Sessione già in uso')
        session = Session(args.session, request_limit=600 if args.resume_poland else TOTAL_LIMIT, offline=args.offline)
        sources = read(args.config, [])
        if len({s['country'] for s in sources}) != len(sources) or not sources:
            parser.error('Serve una sola sorgente per paese e almeno una sorgente')
        if args.audit_only or args.lists_only:
            reviews = []
            for source in sources:
                review = audit_list(source, session)
                if args.lists_only:
                    try:
                        list_page(source, session, review)
                    except Blocked as error:
                        review['blocco'] = str(error)
                reviews.append(review)
                print(review['paese'], review.get('blocco') or 'audit completato', flush=True)
            write(args.session / 'audit.json', reviews)
            return
        companies = read(args.companies, [])
        if args.resume_poland:
            if args.companies != ROOT / 'data/companies.json':
                parser.error('La ripresa richiede il registro standard')
            output = ROOT / 'docs/staging' / f'cee-member-candidates-{args.date}'
            resume_poland(session, companies, next(s for s in sources if s['country'] == 'PL'), output)
            validate_registry(companies, read(ROOT / 'data/geography.json', {}), read(ROOT / 'data/sources.json', []))
            return
        table, reviews, new, platforms = inventory_members(sources, session, companies)
        validate_registry(companies + new, read(ROOT / 'data/geography.json', {}),
                          read(ROOT / 'data/sources.json', []))
        output = ROOT / 'docs/staging' / f'cee-member-candidates-{args.date}'
        result = report(sources, table, reviews, new, platforms, session)
        write(output.with_suffix('.json'), result)
        with output.with_suffix('.csv').open('w', encoding='utf-8', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator='\n')
            writer.writeheader()
            writer.writerows(table)
        if args.write_companies and new:
            write(args.companies, companies + new)
        print(result['costo'], len(new), 'nuovi datori in hold')


if __name__ == '__main__':
    main()
