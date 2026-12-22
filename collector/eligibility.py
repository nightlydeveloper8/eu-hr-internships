"""One student-eligibility assessment for every adapter.

The national rules in ``classify.py`` stay the only source of exclusions. This
module runs them for every classified record, reads explicit enrolment
statements clause by clause and returns the evidence it used. Enforcement is
separate: only the routes that already dropped records before this module may
drop them (``enforced_scope``). Everything else is observed and published.

An internship title is never evidence of enrolment.
"""
import re

from .classify import (LOCAL_STUDENT_RULES, fold, italian_student_eligibility, plain,
                       student_eligibility_for_country)

VERSION = 1
EXCERPT = 180
DETAIL_ADAPTERS = ('sf-rmk', 'sitemap-jobposting', 'workday', 'traffit', 'softgarden', 'homerun', 'teamtailor',
                   'watched-vacancy')

# Real postings glue bullets to the previous word ("Vorteil- Begeisterung").
# "hbo- of wo-opleiding" and "HBO- opleiding" are not bullets.
CLAUSE = re.compile(r'(?<=[.!?;])\s+|(?<=[^\W\d_][.!?:])(?=[A-ZÀ-Ý][a-zà-ÿ])|\s*[•·▪●✓✔🔑]\s*|\s+[-–]\s+(?=[^\W\d_])'
                    r'|(?<=[a-zà-ÿ:.)])-\s+(?=(?!HBO|WO\b|MBO)[A-ZÀ-Ý])|\*\*')

GAP = r'(?:[^.!?;]{0,%d}?)'
# A word that makes "enrolled" or "ingeschreven" about studies, not about a
# job board, a trade register or a protected-category list.
STUDY = (r'(?:\bstud(?:y|ies|ie|i|ium|ien|iengang\w*|ent\w*|erend\w*|ierend\w*)\b|\bopleiding\w*|onderwijs\w*|\bschool\w*|\bhogeschool\w*|universi\w*|hochschul\w*|'
         r'\bhbo\b|\bmbo\b|\bwo\b|bachelor\w*|master(?!\s*data)\w*|\bdegree\w*|\bcourse\b|\bcollege\b|\bprogram(?:me|ma)?\b|education\w*|'
         r'\becole\w*|formation|cursus|\blicence\b|facolta|laurea\w*|corso|\bgrado\b|\bgrau\b|internship|\bstage\w*|praktik\w*|placement)')
NOT_STUDY = re.compile(
    r'categori[ae] protett[ae]|\bl\.? ?68\b|collocamento|binnen \d+ minu\w+ ben je ingeschreven|'
    r'ingeschreven (?:bij|als|in) (?:ons|onze|het uitzendbureau|uitzendkracht|werkzoekende|de kvk|het (?:handels|big)\S*register)|'
    r'(?:schrijf je|ingeschreven) (?:nu )?(?:voor|op) (?:onze|de) (?:nieuwsbrief|job ?alert)|'
    r'enrol(?:l)?ed (?:in|into) (?:our|the|a) (?:[\w-]+ ){0,3}(?:benefit\w*|insurance|pension|health|plan|payroll)|'
    r'volg(?:t|en)? (?:je |jij )?(?:een |onze |ons |het |de )?(?:interne?|eigen|uitgebreide?|onze)\s+(?:[\w-]+ )?(?:opleiding\w*|training\w*|programma\w*)|'
    r'(?:opleiding|training|cursus)\w* (?:die je )?bij ons\b|'
    r'volgt? (?:je |jij )?(?:de |het |alle )?(?:ontwikkeling|trends|nieuws|voortgang|actualiteit|kandida|proces)')
# HR interns often recruit or support other students: that is the job, not a requirement.
DUTY = re.compile(r'\b(?:begeleid\w*|onderhoud\w*|regel\w*|opstellen|opgesteld|verwerk\w*|beheer\w*|coordin\w*|organi[sz]\w*|support\w*|assist\w*|help\w*|manag(?:e|es|ing|ement of)|track\w*|onboarding|handl\w*|'
                  r'prepar(?:e|es|ing|ation)|recruit(?:ing|ment)? (?:of )?|events?|contact (?:met|with|mit|avec)|(?:relations?|relationships?|rapporti|collaboration|partnerships?) (?:with|avec|con)|betreu\w*|unterstutz\w*|durchfuhr\w*|'
                  r'gestion|gerer|gerez|redaction|redig\w*|suivi|suivrez|mise en place|elabor\w*|gestione|gestire|supporto|supportare|redazione|predisposizione|gestionar|tramit\w*|apoyo)\b[^.!?;]{0,90}$')
CANDIDATE = re.compile(r"\b(?:you are|you're|you must|must be|candidates?|applicants?|currently|je volgt|jij|je bent|du bist|du studierst|vous etes|bewerbungsunterlagen|application documents|lebenslauf|curriculum|\bcv\b)\b")

# Each cue is an explicit statement about current enrolment. ``must`` cues state
# a requirement; ``may`` cues show that enrolled students are admitted.
MUST = re.compile('|'.join((
    # Dutch
    r'\b(?:je|jij|u) (?:volgt|studeert)\b' + GAP % 110 + r'(?:opleiding\w*|\bstud(?:ie|eert)\b|\bhbo\b|\bwo\b|\bmbo\b|bachelor\w*|master\w*|onderwijs)',
    # A question or an opening, not "with the other trainees you follow our course".
    r'(?:^\W*|(?<=bij voorkeur )|(?<=momenteel ))volg (?:je|jij)\b' + GAP % 90 + r'(?:opleiding\w*|\bstudie\b|\bhbo\b|\bwo\b|\bmbo\b)',
    r'\bvolg (?:je|jij)\b' + GAP % 90 + r'(?:opleiding\w*|\bstudie\b|\bhbo\b|\bwo\b|\bmbo\b)(?=[^.!;]*\?)',
    r'\b(?:je|jij) bent (?:[\w-]+ ){0,2}student\b', r'\bjaar van (?:je|jouw) (?:[\w-]+ )?[\w-]*(?:opleiding|studie)\b', r'\bingeschreven\b', r'\bstageovereenkomst\b', r'\b(?:tweede|derde|vierde|laatste)jaars\b',
    # English
    r'\b(?:currently|still|you are|student) enrol(?:l)?ed\b', r'\benrol(?:l)?ed in or (?:have )?(?:recently|just) (?:completed|graduated)\b', r'\benrol(?:l)?ed\b', r'\b(?:you are|must be) an? (?:[\w-]+ ){0,2}student\b', r'\b(?:proof|certificate|confirmation) of (?:\w+ )?enrol(?:l)?ment\b', r'\bmaintain enrol(?:l)?ment\b',
    r'\b(?:currently |presently |actively )?(?:pursuing|studying|working towards?)\b' + GAP % 70 + r'(?:\bdegree\w*|bachelor\w*|master(?!\s*data)\w*|\bdiploma\b|universit\w*|\bb\.?sc\b|\bm\.?sc\b)',
    r'\b(?:learning|internship|tripartite) agreement\b' + GAP % 50 + r'(?:universit\w*|school|college|institution)',
    r'\bsandwich (?:year|placement|degree|course)\b', r'\b(?:you are|are|be) (?:a |an )?(?:current |currently a )?(?:\w+ ){0,2}student (?:at|in|of)\b',
    # German
    r'\bimmatrikul\w*', r'\beingeschrieben\w*\b', r'\b(?:du|sie) studier(?:st|en)\b', r'\bstudierst du\b',
    r'\b(?:du|sie) (?:absolvierst|absolvieren|befindest|befinden|bist|sind)\b' + GAP % 70 + r'\bstudium\b(?! abgeschlossen)',
    r'\b(?:laufendes|aktuelles|begonnenes) (?:[\w-]+ ){0,2}studium\b', r'\bstudienbescheinigung\b',
    # French
    r'\bvous etes inscrit', r'\b(?:vous etes|tu es) (?:actuellement )?etudiant', r'\b(?:vous|tu) (?:preparez|prepares|suivez|suis|etes en|es en)\b' + GAP % 40 + r'(?:\becole|universit\w*|\bmaster\w*|\blicence\b|\bbac ?\+ ?\d|\bformation\b|\bcursus\b|\bdiplome\b)', r'\bconventions? de stages?\b', r'\bstages? conventionnes?\b', r'\bcursus de formation\b', r"\ben cours d['’ ]?(?:e )?(?:etudes|formation)\b",
    r'\b(?:actuellement|etudiant\w*) (?:en|inscrit\w*|a)\b' + GAP % 40 + r'(?:ecole|universit\w*|master\w*|licence|bac ?\+ ?\d|formation|cursus)',
    # Italian, Spanish, Catalan, Polish
    r'\biscritt[oaie]\b' + GAP % 45 + r'(?:universi\w*|corso|corsi|laurea\w*|facolta|studi\b|master)', r'\biscrizione universitaria\b',
    r'\bconvenzione (?:universitaria|con (?:l[\'’ ])?(?:universita|ateneo))\b',
    r'\bmatriculad\w*\b' + GAP % 45 + r'(?:universi\w*|grado|grau|master\w*|estudi\w*|curso)', r'\b(?:cursando|cursant)\b' + GAP % 35 + r'(?:grado|grau|estudi\w*|master\w*|ultimo)',
    r'\b(?:convenio|conveni)\b' + GAP % 45 + r'(?:universi\w*|practi\w*|cooperacion)', r'\bstatus student\w*', r'\baktualnie studiuj\w*',
)))
MAY = re.compile('|'.join((
    r'\b(?:hbo|wo|mbo)[ -]?student\b', r'\bvoor (?:hbo|wo|mbo)[ -]?studenten\b', r'\b(?:op zoek naar|zoeken) (?:[\w-]+ ){0,3}student\w*\b', r'\b(?:meewerkstage|afstudeerstage|afstudeertraject)\b', r'\bpflicht-?praktik\w*', r'\bpraktikum im rahmen (?:deines|ihres|eines|des) studiums\b',
    r'\b(?:richtet sich|praktikum|geeignet)\b' + GAP % 40 + r'\b(?:an|fur) studierende\w*', r'\bals studierende\w*',
    r'\b(?:open (?:only )?to|aimed at|designed for|suitable for|looking for|only consider\w*|as an?)\b' + GAP % 40 + r'\bstudents?\b',
    r'\b(?:mandatory|compulsory|curricular) internship\b', r'\b(?:stage|tirocin\w+) (?:e )?curric[uo]lar[ei]\b', r'\blaureand[oaie]\b',
    r'\bstudent[ei] (?:iscritt\w*|universitari\w*)\b', r'\bpracticas curriculares\b', r'\bestudiant\w* (?:de|universitari\w*|matriculad\w*|o recien)\b',
    r'\bpraktyki studenckie\b', r'\bstudent\w* (?:[\w-]+ ){0,2}(?:roku|kierunk\w*)\b', r'\bstages? de fin d[\'’ ]etudes\b', r'\bcesure\b',
)))
NEGATED = re.compile(r"(?:\b(?:no need to (?:be )?|not (?:need to |have to |required to )?(?:be )?(?:currently )?|without (?:an? )?|nicht |ohne |keine?r?s? |geen |niet |zonder |sans |pas (?:de |d['’])?|senza |sin |bez )(?:an? |een |eine[rnms]? |currently |gultige |necesidad de )?)$")
# A negated cue inside a refusal ("if you are not enrolled, we cannot ...") is a requirement.
REFUSAL = re.compile(r'cannot|can not|unfortunately|unable|leider|helaas|nicht moglich|malheureusement|purtroppo')
# "Pflichtpraktikum ist nicht möglich": only voluntary internships.
UNAVAILABLE = re.compile(r'^ nicht\b|^[^,;]{0,30}\b(?:nicht|not|niet|pas|non|no) (?:moglich|possible|mogelijk|accepted|angeboten|possibile|posible)')
PREFER = r'(?:bij voorkeur|preferably|ideally|idealerweise|vorzugsweise|wunschenswert|de preference|idealement|preferibilmente|preferentemente|preferiblemente|nice to have|mile widzian\w*)'
PREFERRED_BEFORE = re.compile(PREFER + r'\b[^,;]{0,60}$')
PREFERRED_AFTER = re.compile(r'^[^,(;]{0,80}?\b(?:is|ist|are|ware|would be|e|est|sont)? ?(?:an? |een )?(?:plus\b|pre\b|advantage|von vorteil|wunschenswert|preferred|gradit\w*|un atout)')
ALTERNATIVE = re.compile(r'\boder (?:[\w-]+ )?abgeschlossen\w*|\b(?:or|oder|of|ou|o|lub|alternativ\w*)\b[^.;]{0,60}?(?:recent\w* (?:graduat\w*|complet\w*)|relevant experience|el[ie]gible for|absolvent\w*|gap[ -]?year|'
                         r'jeunes? diplome\w*|neo-?laureat\w*|laureat\w*|recien titulad\w*|afgestudeerd\w*|just graduated)|\blaureat\w* o laureand\w*')
RESTRICTED = re.compile(r'\b(?:graduates only|must not be (?:currently )?(?:enrolled|an? (?:\w+ )?student)|only (?:open )?(?:to|for) (?:recent )?graduates|(?:alleen|uitsluitend) (?:voor )?(?:pas )?afgestudeerden|nur (?:fur )?absolvent\w*|ausschliesslich (?:fur |an )?absolvent\w*|'
                        r'reserve aux (?:jeunes )?diplomes|not (?:open|available) (?:to|for) (?:current |enrolled )?students|keine studierenden|niet (?:geschikt|bedoeld) voor (?:studenten|stagiairs))\b')

UNIVERSITY = re.compile(r"\bhbo\b|\bhbo(?=-)|\bhogeschool\w*|\bhogere opleiding\b|\buniversi\w*|hochschul\w*|\bbachelor\w*|\bmaster(?:['’]?s|stud\w*|opleiding|-?program\w*)?\b(?! data)|\bdegree\b|"
                        r'\bundergraduate\b|\b3rd level education\b|\bthird[- ]level education\b|studiengang\w*|\bstudium\b|\bstudier(?:st|ende\w*)\b|\bimmatrikul\w*|\blaure[ao]\w*|\blaureand\w*|\bgrado\b|'
                        r'\bassociate degree\b|\bhes\b|\bbac ?\+ ?[2-5]|\blicence\b|\b(?:business|grande) (?:school|ecole)\b|\becole de commerce\b|\bb\.?sc\b|\bm\.?sc\b|\bwo[- ](?:opleiding|studie|student|niveau)')
# Folding would merge Dutch "WO" with German "wo" and "AD" with English "ad".
UNIVERSITY_RAW = re.compile(r'\bWO\b|\bAD\b|\bhbo[ /-]+(?:of |en |en/of )?wo\b|\bhbo\s?\(AD\)')
VOCATIONAL = re.compile(r'\bv?mbo\b|\bmbo(?=[-\d])|\bmbo\d\b|\bsecondary school\b|\bberufsschul\w*|\bschulpraktikum\b')
AT_LEAST = re.compile(r'\b(?:minimaal|minimum|minstens|ten minste|at least|vanaf)\b[^,;]{0,25}mbo')
CONTACT = re.compile(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+|https?://\S+|www\.\S+|(?<![\w/])\+?\d[\d\s().-]{7,}\d(?![\w/])')
CONTACT_PERSON = re.compile(r'\b(?:contact(?:persoon|person| )|ansprechpartner\w*|neem contact|t\.a\.v\.|frau |herr |dhr\.|mevr\.|mw\.)', re.I)


def clauses(text):
    return [part.strip(' -–') for part in CLAUSE.split(plain(text)) if part and part.strip(' -–')]


def study_level(text):
    """University, vocational or both, only when the words are there."""
    folded = fold(text).replace('‑', '-')
    university = bool(UNIVERSITY.search(folded) or UNIVERSITY_RAW.search(text))
    vocational = bool(VOCATIONAL.search(folded))
    if vocational and not university:
        return 'unspecified' if AT_LEAST.search(folded) else 'vocational_only'
    return 'university_and_vocational' if vocational else 'university' if university else 'unspecified'


def excerpt(clause, start=0, end=0):
    """A short quotation around the cue, without contact details or named contacts."""
    if len(clause) > EXCERPT:
        left = max(0, min(start, len(clause) - EXCERPT) if end > EXCERPT else 0)
        left = clause.rfind(' ', 0, left) + 1 if left else 0
        clause = clause[left:left + EXCERPT].rsplit(' ', 1)[0]
    # Embedded page state ("\\u0026quot;") is not a readable quotation.
    if CONTACT_PERSON.search(clause) or re.search(r'\\u00|\bdata-\w+|[{}]', clause):
        return None
    return re.sub(r'\s+', ' ', CONTACT.sub(' ', clause)).strip() or None


def read_statement(clause):
    """Return (state, match, clause) for the explicit statement in one clause."""
    folded = fold(clause).replace('‑', '-')
    if RESTRICTED.search(folded):
        return 'excluded', RESTRICTED.search(folded)
    if NOT_STUDY.search(folded):
        return None, None
    for state, pattern in (('required', MUST), ('admitted', MAY)):
        for match in pattern.finditer(folded):
            word = match.group(0)
            around = folded[max(0, match.start() - 110):match.end() + 130]
            if re.fullmatch(r'enrol(?:l)?ed|ingeschreven|eingeschrieben\w*', word):
                rest = around.replace(word, ' ')
                if not re.search(STUDY, rest):
                    continue
            before = folded[:match.start()]
            if DUTY.search(before) and not CANDIDATE.search(folded[max(0, match.start() - 60):match.end() + 5]):
                return 'duty', match
            if UNAVAILABLE.search(folded[match.end():]):
                return 'negated', match
            if NEGATED.search(folded[max(0, match.start() - 40):match.start()]):
                if not REFUSAL.search(folded):
                    return 'negated', match
            elif PREFERRED_BEFORE.search(folded[:match.start()]) or PREFERRED_AFTER.search(folded[match.end():]):
                return 'preferred', match
            elif state == 'required':
                other = ALTERNATIVE.search(folded)
                # "pursuing a degree or experienced, and enrolled" still requires enrolment.
                if other and not MUST.search(folded, other.end()):
                    return 'admitted', match
            return state, match
    return None, None


def national(country, title, text, employment=''):
    if country == 'DE':
        # Recruiting apprentices is a specialization within the internship.
        title = re.sub(r'\b(?:Schwerpunkt Ausbildung|Recruiting Auszubildende)\b', 'Recruiting', title, flags=re.I)
    return student_eligibility_for_country(country, title, text, employment)


def assess(title, text, countries, employment='', education=None):
    """Assess one posting. Pure function: no I/O, input never modified or stored.

    state: required, admitted, preferred, not_stated, conflicting or excluded.
    level: university, university_and_vocational, vocational_only or unspecified.
    """
    parts = clauses(text)
    statements = []
    unrelated = []
    for source, part in [('title', plain(title))] + [('text', part) for part in parts]:
        state, match = read_statement(part)
        if state:
            statements.append((state, source, part, match))
            if state in ('negated', 'preferred', 'duty'):
                unrelated.append(part)
        elif NOT_STUDY.search(fold(part)) or re.search(r'\benrol(?:l)?ed\b|\bingeschreven\b|\beingeschrieben', fold(part)):
            unrelated.append(part)
    # National rules look for single words. Take out the clauses where the word
    # is demonstrably about something else, and only for confirmation.
    relevant = '. '.join(part for part in parts if part not in unrelated) if unrelated else text
    verdicts = {}
    for country in countries:
        verdict = national(country, title, text, employment)
        if verdict == 'confirmed' and unrelated:
            verdict = national(country, title, relevant, employment)
        verdicts[country] = verdict
    states = [s[0] for s in statements]
    positive = [s for s in statements if s[0] in ('required', 'admitted')]
    positive.sort(key=lambda s: (s[0] != 'required', study_level(s[2]) == 'unspecified', s[1] == 'title'))
    chosen = positive[0] if positive else next((s for s in statements if s[0] in ('excluded', 'preferred')), None)
    rule = 'statement' if chosen else None
    excluded = [c for c, v in verdicts.items() if v == 'excluded']
    if excluded and len(excluded) == len(countries):
        state, rule = 'excluded', 'national'
    elif positive and ('excluded' in states or 'negated' in states or excluded):
        state = 'conflicting'
    elif positive:
        state = positive[0][0]
    elif 'excluded' in states:
        state = 'excluded'
    elif excluded:
        state, rule = 'conflicting', 'national'
    elif verdicts and set(verdicts.values()) == {'confirmed'}:
        state, rule = 'admitted', 'national'
        if not chosen:
            country = next(iter(verdicts))
            chosen = next((('admitted', source, part, None) for source, part in [('title', plain(title))] + [('text', p) for p in parts if p not in unrelated]
                           if national(country, '', part) == 'confirmed'), None)
    elif 'preferred' in states:
        state = 'preferred'
    else:
        state, rule = 'not_stated', None
    level = 'unspecified'
    named = {study_level(s[2]) for s in positive} - {'unspecified'}
    for value, basis in [(s[2], 'text') for s in positive] + ([(chosen[2], 'text')] if chosen and state in ('required', 'admitted', 'preferred') else []) + [(title, 'title')] + [(v, 'structured') for v in education or ()]:
        if level == 'unspecified':
            level = study_level(value)
            found = basis
    if len(named) > 1:
        level = 'university_and_vocational'
    result = dict(version=VERSION, state=state, level=level)
    if level != 'unspecified':
        result['level_basis'] = found
    if rule:
        result['rule'] = rule
    if chosen and state != 'not_stated' and not (state == 'excluded' and chosen[0] != 'excluded'):
        match = chosen[3]
        quote = excerpt(chosen[2], match.start() if match else 0, match.end() if match else 0)
        if quote:
            result['evidence'] = quote
        result['evidence_in'] = chosen[1]
    if not any(c == 'IT' or c in LOCAL_STUDENT_RULES for c in countries):
        result['national_rule'] = False
    return result


def published_value(assessment):
    """Project taxonomy. Vocational-only enrolment is not university eligibility."""
    if assessment['state'] in ('required', 'admitted') and assessment['level'] != 'vocational_only':
        return 'confirmed'
    # Not enforced here: the reason stays visible in the assessment.
    return None if assessment['state'] == 'excluded' else 'not_stated'


def enforced_scope(countries, record, role, source):
    """Exclusions already authorised before the shared assessment, unchanged.

    Returns the remaining countries, the report counter when none remain, and
    whether a cached text is too weak to hide an already published record.
    A new adapter or country never starts dropping records from here.
    """
    title, text, employment = record['title'], record['text'], record.get('employment', '')
    if source['adapter'] in DETAIL_ADAPTERS:
        from .sf_rmk import student_scope
        remaining, _ = student_scope(countries, record, role)
        return remaining, None if remaining else 'student-eligibility-excluded', False
    if countries == ['IT']:
        if italian_student_eligibility(title, text) == 'excluded':
            return [], 'italian-student-eligibility-excluded', True
    elif 'NO' in countries:
        if student_eligibility_for_country('NO', title, text, employment) == 'excluded':
            remaining = [c for c in countries if c != 'NO']
            return remaining, None if remaining else 'student-eligibility-excluded', False
    elif len(countries) == 1 and (source.get('agency_slug_country') == countries[0]
                                  or (countries[0] == 'FR' and source['adapter'] == 'employer-sitemap')):
        if student_eligibility_for_country(countries[0], title, text, employment) == 'excluded':
            return [], 'student-eligibility-excluded', True
    return countries, None, False


def education_fields(posting):
    """Study levels a JobPosting declares next to its description."""
    values = posting.get('educationRequirements')
    values = values if isinstance(values, list) else [values]
    out = []
    for value in values:
        if isinstance(value, dict):
            value = value.get('credentialCategory') or value.get('name')
        if isinstance(value, str) and 0 < len(value.strip()) <= 120:
            out.append(plain(value))
    return out[:6]


def validate_requirement(value):
    """The public record holds a verdict and a short quotation, never a description."""
    assert value['version'] == VERSION
    assert value['state'] in ('required', 'admitted', 'preferred', 'not_stated', 'conflicting', 'excluded')
    assert value['level'] in ('university', 'university_and_vocational', 'vocational_only', 'unspecified')
    assert len(value.get('evidence') or '') <= EXCERPT and not CONTACT.search(value.get('evidence') or '')


def summary(jobs):
    """Aggregate counters for the run report."""
    from collections import Counter
    rows = [j['student_requirement'] for j in jobs if j.get('student_requirement')]
    return dict(assessed=len(rows), states=dict(sorted(Counter(r['state'] for r in rows).items())),
                levels=dict(sorted(Counter(r['level'] for r in rows).items())),
                exclusions_observed_only=sum(r['state'] == 'excluded' for r in rows))
