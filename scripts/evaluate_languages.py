"""Report the manually labelled language sample and the fixed catalog snapshot.

Stored before/after requirement predictions were made on the retrieved text. Raw
job descriptions are not retained; ad-language replay uses masked stopwords.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from collector.classify import advertisement_language
from collector.public_sources import eures_language

LOCAL = {'AT':{'de'}, 'BE':{'nl','fr','de'}, 'CH':{'de','fr','it'}, 'CZ':{'cs'},
         'DE':{'de'}, 'DK':{'da'}, 'ES':{'es','ca'}, 'FI':{'fi','sv'}, 'FR':{'fr'},
         'GB':{'en'}, 'HU':{'hu'}, 'IT':{'it'}, 'LT':{'lt'}, 'LU':{'fr','de'},
         'NL':{'nl'}, 'NO':{'no','nb','nn'}, 'PL':{'pl'}, 'PT':{'pt'}, 'SE':{'sv'}}


def kind(code, country):
    if not code: return 'unknown'
    if code == 'en': return 'english'
    if code in ('bilingual', 'multilingual'): return code
    return 'local' if code in LOCAL.get(country, set()) else 'other'


def measure(rows, side):
    out = Counter()
    for row in rows:
        prediction = row[side]
        ad = prediction['advertisement_language']
        codes = ad.get('codes') or ([ad['code']] if ad.get('code') else [])
        out['ad_classified'] += bool(codes)
        out['ad_correct'] += codes == row['advertisement_languages']
        out['ad_confirmed'] += ad.get('confidence') == 'confirmed'
        truth = {(code, req['level']) for req in row['requirements'] for code in req['codes']}
        predicted = {(lang['code'], lang['requirement']) for lang in prediction['workplace_languages']}
        truth_codes, predicted_codes = {c for c, _ in truth}, {c for c, _ in predicted}
        out['language_gold'] += len(truth_codes)
        out['language_predicted'] += len(predicted_codes)
        out['language_correct'] += len(truth_codes & predicted_codes)
        concrete = {(code, level) for code, level in predicted if level in ('required', 'preferred')}
        out['level_gold'] += len(truth)
        out['level_predicted'] += len(concrete)
        out['level_correct'] += len(truth & concrete)
        out['level_ambiguous'] += sum(level == 'required-or-working' for _, level in predicted)
        positive = row['english_alone_documented']
        detected = prediction['english_sufficiency'] == 'documented'
        out['sufficiency_manual'] += positive
        out['sufficiency_detected'] += detected
        out['sufficiency_true_positive'] += positive and detected
    return dict(out)


def main():
    data = json.loads((ROOT / 'data/language-evaluation.json').read_text())
    rows = data['open_listings']
    replay_mismatches = []
    for row in rows:
        body = row['body_tokens']
        hint = (eures_language(row['source_metadata'], row['title'], body)
                if row['source_type'] == 'eures-search' else row['source_metadata'])
        result = advertisement_language(body, hint, page_hint=row.get('page_metadata'))
        if result != row['after']['advertisement_language']:
            replay_mismatches.append(row['id'])
    jobs = [j for j in json.loads((ROOT / 'data/catalog.json').read_text())['jobs'] if j['status'] == 'open']
    mixes = defaultdict(lambda: defaultdict(Counter))
    for row in rows:
        for side in ('before', 'after'):
            ad = row[side]['advertisement_language']
            mixes[row['country']][side][kind(ad.get('code'), row['country'])] += 1
    snapshot = defaultdict(Counter)
    for job in jobs:
        for country in set(job['countries']):
            snapshot[country][kind((job.get('advertisement_language') or {}).get('code'), country)] += 1
    result = {'sample_size':len(rows), 'sample_by_country':dict(Counter(r['country'] for r in rows)),
              'before':measure(rows, 'before'), 'after':measure(rows, 'after'),
              'ad_replay_mismatches':replay_mismatches,
              'sample_by_country_and_kind':mixes, 'snapshot_by_country_and_kind':snapshot}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if replay_mismatches: raise SystemExit(1)


if __name__ == '__main__':
    main()
