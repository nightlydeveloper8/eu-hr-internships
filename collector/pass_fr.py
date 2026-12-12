"""Staging only. Official PASS internship RSS and same-host evidence, never a publication."""
import hashlib
import re
import xml.etree.ElementTree as ET

from .classify import classify_role, fold, plain, stable_id

BASE = 'https://www.pass.fonction-publique.gouv.fr'
FEED = BASE + '/flux/offres_stages'
SOURCE = 'public-fr-pass'
DC = '{http://purl.org/dc/elements/1.1/}'


def candidates(body, *, include_unclassified=False):
    # PASS embeds raw HTML with non-XML entities. Discard it before parsing XML.
    if len(body) >= 20_000_000 or re.search(br'<!DOCTYPE|<!ENTITY', body, re.I):
        raise ValueError('Unsafe or oversized RSS')
    clean = re.sub(br'<description>.*?</description>', b'', body, flags=re.S)
    root = ET.fromstring(clean)
    items = root.findall('./channel/item')
    if root.tag != 'rss' or not items or len(items) != body.count(b'<item>'):
        raise ValueError('Unexpected RSS envelope')
    rows, ids, urls = [], set(), set()
    raw = re.finditer(br'<item>.*?</item>', body, re.S)
    for item, block in zip(items, raw, strict=True):
        ref = item.findtext(DC + 'identifier', '').strip()
        url = item.findtext('link', '').strip()
        title = plain(item.findtext('title'))
        if (item.find('source') is None or item.find('source').get('url') != FEED
                or not re.fullmatch(r'[AS]-\d{4}-\d+', ref)
                or not re.fullmatch(re.escape(BASE) + r'/offre/[a-z0-9-]+', url)
                or not title or ref in ids or url in urls):
            raise ValueError('Untrusted or duplicate internship identity')
        ids.add(ref)
        urls.add(url)
        if not ref.startswith('S-') or (not include_unclassified and not classify_role('Stage – ' + title)):
            continue
        rows.append(dict(id=stable_id(SOURCE, ref), ref=ref, title=title, url=url,
                         digest=hashlib.sha256(block[0]).hexdigest()))
    return len(items), rows


def inspect_detail(row, html):
    def field(name):
        match = re.search(r'field--name-field-' + name + r'\s[^>]*>(.*?)</(?:li|section)>', html, re.S)
        return plain(match[1]).rstrip('. ') if match else ''

    country = re.search(r'field--name-field-pays\s[^>]*>\s*FRANCE\s*</p>', html)
    identity = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S)
    if (not country or not identity or fold(plain(identity[1])) != fold(row['title'])
            or not field('numero-d-offre').endswith(' ' + row['ref'])
            or not field('type-de-contrat').endswith(' Stage')
            or 'Ressources humaines' not in field('domaine-d-activite')
            or not re.search(r'Niveau [5-8]\b', field('niveau-de-diplome-prepare'))
            or re.search(r'offre (?:pourvue|expirée|clôturée)|candidatures closes', plain(html), re.I)):
        return 'review'
    return 'matched-detail'  # Never equivalent to a verified application.
