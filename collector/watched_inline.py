"""Read-only proof on the already fetched vacancy. Never follow or submit actions."""
import re
from urllib.parse import urljoin, urlsplit

from .applications import ApplicantForms
from .classify import fold, plain


class InlineForms(ApplicantForms):
    """Ignore framework-specific submit links and controls in inert containers."""
    ambiguous = False

    def handle_starttag(self, tag, attrs):
        if len(dict(attrs)) != len(attrs):
            self.ambiguous = True
        if tag in ('dialog', 'template', 'noscript', 'details') or 'inert' in dict(attrs):
            attrs = attrs + [('hidden', '')]
        if tag == 'a':
            attrs = [(k, v) for k, v in attrs if k != 'class']
        if tag == 'textarea':
            attrs = attrs + [('disabled', '')]
        super().handle_starttag(tag, attrs)


ATS = (
    ('teamtailor', r'[a-z0-9-]+\.teamtailor\.com', r'/jobs/([0-9]{4,18})-[A-Za-z0-9_-]+/?', r''),
    ('softgarden', r'[a-z0-9-]+\.softgarden\.io', r'/job/([0-9]{4,18})/[^/]+/?',
     r'(?:jobDbPVId=[0-9]{1,20}(?:&l=[a-z]{2})?|l=[a-z]{2})?'),
    ('personio', r'[a-z0-9-]+\.jobs\.personio\.(?:de|com)', r'/job/([0-9]{4,18})/?',
     r'(?:language=[a-z]{2})?'),
)


def posting_url(url):
    """Return the platform and public job number. A route alone is never evidence."""
    p = urlsplit(url)
    if (p.scheme != 'https' or not p.hostname or p.netloc != p.hostname or p.fragment
            or re.search(r'%2f|%5c|%2e|%25|\\|\s', url, re.I)):
        return None
    for platform, host, path, query in ATS:
        if re.fullmatch(host, p.netloc):
            match = re.fullmatch(path, p.path)
            if match and re.fullmatch(query, p.query):
                return platform, match[1]
            return None
    if p.hostname.endswith(('.teamtailor.com', '.softgarden.io', '.personio.de', '.personio.com')):
        return None
    number = p.path.rstrip('/').split('/')[-1]
    if not p.query and re.fullmatch(r'[0-9]{4,18}', number):
        return 'generic', number
    return None


def same_page(url, candidate, children=()):
    """Allow omission of display parameters, never a different posting or tenant."""
    if not isinstance(candidate, str) or not candidate.startswith(('/', 'https://')) or '\\' in candidate:
        return False
    a, b = urlsplit(url), urlsplit(urljoin(url, candidate))
    if (not candidate or not candidate.strip() or b.scheme != 'https' or a.netloc != b.netloc
            or b.fragment or b.query not in ('', a.query)):
        return False
    path = a.path.removesuffix('/')
    return b.path.removesuffix('/') in {path + suffix for suffix in ('', *children)}


def applicant_fields(form, platform, ident):
    fields = set()
    ids = []
    for field in form['fields']:
        name = (field.get('name') or '').lower()
        if platform == 'teamtailor':
            name = re.sub(r'^job_application\[(\w+)\]$', r'\1', name)
        if name.endswith(']') and re.search(r'\[(?:job|vacancy|position|posting|requisition)(?:_?id)?\]$', name):
            return False
        if name in ('jobid', 'job_id', 'requisitionid', 'requisition_id', 'job', 'vacancyid',
                    'vacancy_id', 'position_id', 'positionid', 'posting_id', 'postingid'):
            ids.append(field)
        fields.add((field.get('type','text'), name))
    if len(ids) != 1 or ids[0].get('value') != ident or ids[0].get('type') != 'hidden':
        return False
    return (('email','email') in fields and bool(fields & {('text','name'), ('text','first_name'), ('text','firstname')})
            and bool(fields & {('file','cv'), ('file','resume'), ('file','documents.cv')}))


# PP-198: exact watched pages only. No tenant-wide activation.
PILOT = frozenset((
    'https://werkenbijzinkunie.nl/o/stage-hr-2',
    'https://werkenbijdock.nl/o/stagiaire-human-resource-management',
    'https://normecfcnl.recruitee.com/o/hbo-afstudeerstage-hr-optimalisatie-van-de-beoordelingscyclus?lang=nl',
    'https://euser.recruitee.com/o/hr-meewerk-stage-5',
    'https://jobs.sprintsandsneakers.com/o/recruitment-marketeer-stage',
    'https://vandervalkbeveren.recruitee.com/o/hr-stage',
    'https://jobs.vinci.com/fr/emploi/auvergne-rhone-alpes/charge-e-de-developpement-rh-stagiaire-f-h/1440/46286926144',
))


def enabled(source, url):
    if 'inline_application_check' in source:
        return source['inline_application_check'] is True
    return source.get('id') == 'doc-watched-vacancies' and url in PILOT


def confirmed(row, doc, post, body):
    if row.get('notice_title') or len(list(doc.jobposts())) != 1:
        return False
    url = row['url']
    route = posting_url(url)
    if not route and url in PILOT and urlsplit(url).path.startswith('/o/'):
        # A slug alone gives no posting ID. Require an explicit matching URL
        # plus an independent job ID shared by JobPosting and the applicant form.
        value = post.get('identifier')
        ident = value.get('value') if isinstance(value, dict) else value
        if (not same_page(url, post.get('url')) or not isinstance(ident, (str,int))
                or not re.fullmatch(r'[1-9][0-9]{3,17}',str(ident))):
            return False
        route = ('recruitee', str(ident))
    if not route:
        return False
    platform, number = route
    title = fold(plain(row['title']))
    if [fold(plain(h)) for h in doc.h1] != [title] or fold(plain(post['title'])) != title:
        return False
    if any(not same_page(url, link) for link in doc.canonical_links):
        return False
    if not same_page(url, post.get('url', url)):
        return False
    value = post.get('identifier')
    ident = str(value.get('value') if isinstance(value, dict) else value)
    if ident != number:
        return False
    return form_proof(url, platform, number, body)


def form_proof(url, platform, number, body):
    if re.search(rb'<base\b|\bform(?:action|method)\s*=|\sform\s*=|<[^>]*\binert\b|captcha|type\s*=\s*["\x27]?password', body, re.I):
        return False
    parser = InlineForms(body, strict=True)
    if parser.ambiguous or parser.current is not None:
        return False
    forms = parser.forms
    if len(forms) != 1 or not forms[0]['submit'] or forms[0]['disabled_submits']:
        return False
    form = forms[0]
    attrs = form['attrs']
    if (attrs.get('method') or '').lower() != 'post' or not attrs.get('action'):
        return False
    if re.search('newsletter|alert|subscribe|talent.pool|login|register', str(attrs), re.I):
        return False
    children = {'teamtailor': ('/applications',), 'personio': ('/apply','/application')}.get(platform, ('/apply',))
    if not same_page(url, attrs['action'], children):
        return False
    return applicant_fields(form, platform, number)
