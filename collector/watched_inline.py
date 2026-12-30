"""Read-only proof on the already fetched vacancy. Never follow or submit actions."""
import re
from urllib.parse import urljoin, urlsplit

from .application_identity import identity_fields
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


def confirmed(row, doc, post, body):
    if row.get('notice_title') or len(list(doc.jobposts())) != 1:
        return False
    url = row['url']
    parsed = urlsplit(url)
    if parsed.scheme != 'https' or parsed.query or parsed.fragment or parsed.username:
        return False
    title = fold(plain(row['title']))
    if [fold(plain(h)) for h in doc.h1] != [title] or fold(plain(post['title'])) != title:
        return False
    if any(urljoin(url, link) != url for link in doc.canonical_links):
        return False
    if post.get('url', url) != url:
        return False
    value = post.get('identifier')
    ident = str(value.get('value') if isinstance(value, dict) else value)
    if not re.fullmatch(r'[0-9]{4,18}', ident) or parsed.path.rstrip('/').split('/')[-1] != ident:
        return False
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
    if urljoin(url, attrs['action']) not in (url, url.rstrip('/') + '/apply'):
        return False
    ids = identity_fields(form)
    if len(ids) != 1 or ids[0].get('value') != ident or ids[0].get('type') != 'hidden':
        return False
    fields = {(f.get('type','text'), (f.get('name') or '').lower()) for f in form['fields']}
    return (('email','email') in fields and bool(fields & {('text','name'), ('text','first_name')})
            and bool(fields & {('file','cv'), ('file','resume'), ('file','documents.cv')}))
