"""Narrow identity checks for observed links. Never construct application URLs."""
import re
from urllib.parse import urlsplit

from .applications import ApplicantForms
from .classify import fold, plain


def jid_link(vacancy, target, identifiers):
    """A public job number can route a read, never prove the internal UUID."""
    if len(identifiers) != 1 or not re.fullmatch(
            r'[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}', next(iter(identifiers)), re.I):
        return False
    source, dest = urlsplit(vacancy), urlsplit(target)
    if (source.scheme != 'https' or dest.scheme != 'https' or source.netloc != dest.netloc
            or source.query or source.fragment or dest.fragment):
        return False
    match = re.fullmatch(r'/(?:global/en/)?job/[^/]+-jid-([1-9][0-9]{3,9})/?', source.path)
    if not match:
        return False
    number = match[1]
    return ((dest.path.rstrip('/') == '/apply' and dest.query in ('jid=' + number, 'jobId=' + number))
            or (not dest.query and dest.path.rstrip('/') == '/apply/' + number))


def identity_fields(form):
    return [f for f in form['fields'] if (f.get('name') or '').lower() in
            ('jobid', 'job_id', 'requisitionid', 'requisition_id', 'job', 'vacancyid')]


def consistent_form(body, identifiers):
    forms = ApplicantForms(body, strict=True).forms
    if len(forms) != 1 or not forms[0]['submit']:
        return False
    fields = identity_fields(forms[0])
    return not fields or (len(fields) == 1 and fields[0].get('value') in identifiers)


def named_form(body, doc, title, identifiers):
    """Require the form itself to repeat both the role and a trusted job ID."""
    if len(identifiers) != 1 or doc.jobposts():
        return False
    if any(fold(plain(h)) not in ('apply', 'application', 'postuler', 'solliciteer', 'solliciteren')
           for h in doc.h1):
        return False
    forms = ApplicantForms(body, strict=True).forms
    if len(forms) != 1 or not forms[0]['submit']:
        return False
    form = forms[0]
    if not title or fold(plain(form['attrs'].get('aria-label') or '')) != fold(plain(title)):
        return False
    fields = identity_fields(form)
    if len(fields) != 1 or fields[0].get('type') != 'hidden':
        return False
    identifier = next(iter(identifiers))
    if not re.fullmatch(r'[a-zA-Z0-9_-]{5,64}', identifier) or fields[0].get('value') != identifier:
        return False
    dest = urlsplit(doc.url)
    return (dest.query in ('job=' + identifier, 'jobId=' + identifier, 'requisitionId=' + identifier)
            or (not dest.query and dest.path.rstrip('/').split('/')[-1] == identifier))
