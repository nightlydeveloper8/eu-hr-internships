import hashlib
import html
import re
import unicodedata
from html.parser import HTMLParser
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode, quote

COUNTRIES = dict(AT='Austria', BE='Belgium', BG='Bulgaria', HR='Croatia', CY='Cyprus', CZ='Czechia', DK='Denmark', EE='Estonia', FI='Finland', FR='France', DE='Germany', GR='Greece', HU='Hungary', IE='Ireland', IT='Italy', LV='Latvia', LT='Lithuania', LU='Luxembourg', MT='Malta', NL='Netherlands', PL='Poland', PT='Portugal', RO='Romania', SK='Slovakia', SI='Slovenia', ES='Spain', SE='Sweden')
EU27 = dict(COUNTRIES)
NON_EU = dict(CH='Switzerland', GB='United Kingdom', NO='Norway')
COUNTRIES.update(NON_EU)
LANGUAGES = dict(ca='Catalan', en='English', nl='Dutch', fr='French', de='German', es='Spanish', it='Italian', pt='Portuguese', pl='Polish', sv='Swedish', da='Danish', no='Norwegian', nb='Norwegian Bokmål', nn='Norwegian Nynorsk', fi='Finnish', el='Greek', cs='Czech', ro='Romanian', hu='Hungarian', bg='Bulgarian', hr='Croatian', sk='Slovak', sl='Slovenian', et='Estonian', lv='Latvian', lt='Lithuanian', mt='Maltese', ga='Irish', uk='Ukrainian')
CATEGORIES = {
 'talent-acquisition': ('Talent acquisition & recruitment', r'talent acquisition|recruit(?:ment|ing|er)?|recrutement|recrutamento|reclutamiento|reclutamento|werving|rekrut|rekryter|personalgewinnung|(?:talent|candidate) sourc(?:ing|er)'),
 'people-operations': ('People operations & culture', r'people (?:operations|ops|and culture|& culture|& organisation|& organization|process)|personalkultur'),
 'learning-development': ('Learning & development', r'learning (?:and|&) development|learning and organisational development|apprentissage et developpement|formation et developpement|\bl&d\b|people development|talent development|personalentwicklung|formation rh|formazione del personale'),
 'employer-branding': ('Employer branding', r'employer brand|marque employeur|arbeidsmarktcommunicatie'),
 'people-analytics': ('HR & people analytics', r'(?:hr|people|workforce|personal) (?:analytics|data|analysis|controlling)|hr controlling'),
 'compensation-benefits': ('Compensation & benefits', r'compensation|\bbenefits\b|total rewards?|remuneration|payroll|\bpaie\b|salaris|loonadministratie'),
 'employee-relations': ('Employee & labour relations', r'employee relations|labou?r relations|industrial relations|relazioni (?:industriali|sindacali)|relations sociales|arbeidsverhoudingen|mitbestimmung'),
 'employee-experience': ('Employee experience & engagement', r'(?:employee|people) (?:experience|engagement)|mitarbeiterbindung'),
 'organizational-development': ('Organizational development', r'organi[sz]ational development|organi[sz]ation development|organisationsentwicklung'),
 'hr-administration': ('HR administration', r'hr admin|personnel admin|administration du personnel|personaladministration|personeelsadministratie|amministrazione del personale'),
 'diversity-inclusion': ('Diversity, equity & inclusion', r'diversity,? equity (?:and|&) inclusion|diversity (?:and|&) inclusion|\bd&i\b'),
 'hr-generalist': ('Human resources & generalist', r'\bhr(?:bp|m)?\b|human resources|ressources humaines|risorse umane|recursos humanos|personalwesen|human resource|personalsach|personeelszaken|menselijke hulpbronnen|\brh\b|people (?:&|and) talent|people partner(?:ing)?|people intern|insan kaynak|ανθρωπιν|ανθρώπιν|resurse umane|zasobow ludzkich|zasoby ludzkie|ljudsk|lidsk|emberi eroforras|personalo|personali|henkilosto')
}
PLACEMENT_TITLE = r'\bintern\b|\binternship|\bstag(?:e|es|iair|iaire|ista|io)\b|praktik|placement|tirocin|estagi|practicas|stagiu|meewerkstage|afstudeer'
STUDENT_PLACEMENT = r'curricular|currently (?:enrolled|pursuing|studying)|enrolled (?:in|at|as)|still (?:a )?student|during your stud|as part of your (?:studies|degree|programme|program)|ingeschreven|studerende|nel corso degli studi|iscritt[oaie] (?:a|al|ad|presso)|convention de stage|pflichtpraktikum|learning agreement|stageovereenkomst|internship agreement|university placement|placement year|sandwich year|in het kader van je (?:studie|opleiding)|im rahmen (?:deines|ihres) studiums'
STUDENT_JOB = r'werk[ -]?stud(?:ent|ierende)\w*|working.students?|student(?:ische)? (?:assistant|hilfskraft|aushilfe|job)|studentisch(?:e(?:[:*_-]r)?|er|en|em|es)[ -]+(?:mitarbeiter(?:[:*_-]?in(?:nen)?)?|hilfskraft|hilfskrafte)|studentenjob|studentermedhj(?:æ|ae)lper\w*'
INTERNSHIP = r'\binteirneacht\b|\b(?:meewerk|afstudeer)stage\b|\b(?:intern(?:ship|ships|s)?|sommerinternship)\b|\btrainee(?:ship)?\b|\bstag(?:e|es|iair|iaire|iaires|eplaats|ista|io)\b|\bpraktik(?:ant|antin|um|a|plads|plats)?\b|praktikant(?:en|er|s|as|ai|e)?\b|praktikum\b|\bwerkstudent\b|working.student|student (?:placement|assistant)|\bpraktijkstage\b|\bpraktyk(?:i|a|ant(?:ka|ki|ow)?)?\b|\bbeca(?:rio|ria)?\b|\btirocin(?:io|ante|anti|i)\b|\bestagi(?:o|os|ari[oa]s?)\b|\bstagi(?:u|ar|ara|ari)\b|\bstazist(?:a|ka|i|ky)\b|\bstaz\b(?!\s+pracy\b)|\bodborna praxe\b|\bstrucna praksa\b|\bstudentska praksa\b|\ben practicas\b|\bgyakornok|\bπρακτικ|\bстаж|\bpripravnik|\bprakse\b|\bpraktika\b|\bharjoittel|harjoittelij'
# These terms can also mean work experience or ordinary summer employment.
NORWEGIAN_STUDENT_PLACEMENT = r'\b(?:(?:som (?:en )?del av|inngar (?:som (?:en )?del av|i)) (?:studiet|utdanning\w*)|gir studiepoeng)\b'
CONTEXTUAL_NORWEGIAN_PLACEMENT = r'\b(?:praksisplass|sommerjobb)\b|^praksis\b|\bhr[- ]praksis\b'
# Placement nouns are distinct from Polish 'staz pracy' (work experience).
POLISH_PLACEMENT = r'\bstaz(?:ysta|ystka|ysci|ystki)\b|(?:^|[|:–—-]\s*)(?:(?:p[łl]atny|letni|wakacyjny|studencki)\s+)?staz\b(?!\s+pracy\b)'

CITY_COUNTRIES = {
 'NL': 'amsterdam|rotterdam|utrecht|eindhoven|hoofddorp|oegstgeest|amersfoort|wageningen|haarlem|zaandam|leiden|den haag|hilversum|breda|delft|nijmegen|groningen|tilburg|enschede|apeldoorn|arnhem|den bosch',
 'DE':'berlin|munich|munchen|hamburg|frankfurt|cologne|koln|dusseldorf|stuttgart|leipzig|karlsruhe|walldorf|heidelberg', 'FR':'paris|rueil.malmaison|neuilly|nanterre|saint.ouen|saint.denis|lyon|marseille|bordeaux|lille|toulouse|nantes|boulogne|issy|clichy',
 'BE':'brussels|bruxelles|brussel|antwerp|antwerpen|ghent|gent|leuven|vorst', 'PT':'lisbon|lisboa|porto|braga', 'ES':'madrid|barcelona|valencia|malaga|sevilla', 'IT':'milan|milano|roma|rome|torino|turin|bologna',
 'PL':'warsaw|warszawa|krakow|kraków|wroclaw|wrocław|poznan|poznán|gdansk|gdańsk', 'AT':'vienna|wien|salzburg|graz|linz', 'IE':'dublin|cork|galway', 'SE':'stockholm|gothenburg|goteborg|malmo', 'DK':'copenhagen|kobenhavn|aarhus', 'FI':'helsinki|espoo|tampere', 'GR':'athens|thessaloniki', 'HU':'budapest', 'CZ':'prague|praha|brno', 'RO':'bucharest|bucuresti|cluj', 'BG':'sofia|varna', 'HR':'zagreb|split', 'CY':'limassol|nicosia', 'EE':'tallinn|tartu', 'LV':'riga', 'LT':'vilnius|kaunas', 'LU':'luxembourg', 'MT':'valletta|sliema|st julian', 'SK':'bratislava|kosice', 'SI':'ljubljana|maribor',
 'NO':'oslo|trondheim|stavanger|tromsø',
 'CH':'zurich|zürich|geneva|geneve|genève|genf|basel|lausanne|bern|lugano|zug|winterthur|st. gallen', 'GB':'london|manchester|edinburgh|birmingham|glasgow|bristol|leeds|cardiff|belfast'
}

def plain(value):
    value = html.unescape(html.unescape(str(value or '')))
    value = re.sub(r'</(?:p|li|div|h\d)>|<br\s*/?>', '. ', value, flags=re.I)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', value)).strip()

def fold(value):
    return ''.join(c for c in unicodedata.normalize('NFKD', value.lower()) if not unicodedata.combining(c))

def canonical_url(url):
    p = urlsplit(url)
    if p.scheme != 'https' or not p.hostname or p.username or p.password or p.port not in (None,443):
        raise ValueError('Only public HTTPS job URLs are allowed')
    if p.hostname in ('localhost','127.0.0.1','::1') or re.match(r'^\d+\.\d+\.\d+\.\d+$',p.hostname):
        raise ValueError('IP addresses are not job hosts')
    query = [(k,v) for k,v in parse_qsl(p.query) if not k.startswith('utm_') and k not in ('trid','oga','gh_src','lever-source','lever-origin')]
    return urlunsplit(('https',p.netloc.lower(),quote(p.path.rstrip('/'),safe="/%:@!$&'()*+,;=-._~"),urlencode(query),''))

def country_codes(location, explicit=None):
    iso3 = dict(zip('AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE CHE GBR NOR'.split(),COUNTRIES))
    if explicit:
        explicit={'norge':'NO','noreg':'NO','danmark':'DK','nederland':'NL','deutschland':'DE','osterreich':'AT','schweiz':'CH','suisse':'CH','svizzera':'CH','uk':'GB','great britain':'GB','england':'GB','scotland':'GB','wales':'GB'}.get(fold(explicit),explicit)
        explicit = iso3.get(explicit.upper(),next((c for c,n in COUNTRIES.items() if fold(n)==fold(explicit)),explicit))
    if explicit and explicit.upper() in COUNTRIES:
        return [explicit.upper()]
    if explicit and explicit.upper() not in ('','EU','EUROPE'):
        return []
    value = fold(location)
    codes = [c for c,n in COUNTRIES.items() if re.search(r'\b'+re.escape(fold(n))+r'\b',value)]
    if codes: return codes
    if re.search(r'\bdeutschland(?:weit)?\b',value):return ['DE']
    if re.search(r'\bnederland\b',value):return ['NL']
    if re.search(r'\b(?:norge|noreg)\b',value):return ['NO']
    if re.search(r'\bdanmark\b',value):return ['DK']
    if re.search(r'\b(?:schweiz|suisse|svizzera)\b',value):return ['CH']
    if re.search(r'\b(?:uk|england|scotland|wales|northern ireland|great britain)\b',value):return ['GB']
    # Reject known out-of-scope locations before city matching (e.g. Paris, Texas; London, Ontario).
    if re.search(r'united states|\busa\b|canada|ontario|india|australia|singapore|brazil|toronto|san francisco|new york|\btexas\b',value): return []
    return [c for c, cities in CITY_COUNTRIES.items() if re.search(r'\b(?:'+fold(cities)+r')\b',value)]

def _vocabulary():
    import json
    from pathlib import Path
    path = Path(__file__).resolve().parents[1] / 'data' / 'hr-vocabulary.json'
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else {'categories': {}}


def vocabulary_pattern(terms):
    """Compile natural-language terms into one folded, whole-word regex."""
    parts = []
    for term in terms:
        value = fold(str(term).strip())
        if not value:
            continue
        prefix = value.endswith('*')
        value = value.rstrip('*')
        # '&' is required where written ("d&i" must never match "di"); other
        # separators (space, hyphen, slash) are interchangeable.
        segments = [[re.escape(w) for w in re.split(r'[\s\-/]+', seg) if w] for seg in value.split('&')]
        if not all(segments):
            continue
        joined = r'\s*&\s*'.join(r'[\s\-/]+'.join(words) for words in segments)
        parts.append(r'(?<!\w)' + joined + (r'' if prefix else r'(?!\w)'))
    return re.compile('|'.join(parts)) if parts else None


def _compile_vocabulary(data):
    by_language = lambda block: [t for terms in (block or {}).values() if isinstance(terms, list) for t in terms]
    strong, contextual = {}, {}
    for key, entry in data.get('categories', {}).items():
        strong[key] = vocabulary_pattern(by_language(entry.get('strong')))
        contextual[key] = vocabulary_pattern(by_language(entry.get('contextual')))
    generalist = by_language(data.get('categories', {}).get('hr-generalist', {}).get('strong'))
    context = vocabulary_pattern(generalist + by_language({k: v for k, v in data.get('hr_context', {}).items() if k != 'note'}))
    veto = vocabulary_pattern(data.get('non_hr_domain', {}).get('terms', []))
    return strong, contextual, context, veto


VOCABULARY = _vocabulary()
VOCAB_STRONG, VOCAB_CONTEXTUAL, HR_CONTEXT, NON_HR_DOMAIN = _compile_vocabulary(VOCABULARY)
APPLICATION_SENTENCE = r'\b(?:cv|curriculum|resume|candidat\w*|apply|application|bewerb\w*|postul\w*|sollicit\w*|inviare|send|envoy\w*|enviar|stuur)\b'


def vocabulary_categories(title, text):
    """Categories from data/hr-vocabulary.json. Inputs are already folded."""
    cats = [k for k, pattern in VOCAB_STRONG.items() if pattern and pattern.search(title)]
    if NON_HR_DOMAIN and NON_HR_DOMAIN.search(title):
        return cats
    sentences = None
    for key, pattern in VOCAB_CONTEXTUAL.items():
        if key in cats or not pattern or not pattern.search(title) or not HR_CONTEXT:
            continue
        if HR_CONTEXT.search(pattern.sub(' ', title)):
            cats.append(key)
            continue
        if sentences is None:
            sentences = [s for s in re.split(r'(?<=[.!?;:])\s+|\n', text) if not re.search(APPLICATION_SENTENCE, s)]
        if any(pattern.search(s) and HR_CONTEXT.search(s) for s in sentences):
            cats.append(key)
    return cats



def excluded_german_title(title):
    # German staffing titles can put a gender marker before "intern" (in-house).
    # Match the entire role, preserving explicit internship or study variants.
    if re.fullmatch(
            r'personal(?:disponent|sachbearbeiter|referent)(?:in)?\s*'
            r'(?:\([mwdxf](?:\s*[/|]\s*[mwdxf]){1,3}\)\s*)?intern'
            r'(?:\s*\(personal(?:sachbearbeiter|disponent|referent)(?:/in)?\))?',
            fold(plain(title))):
        return True
    return bool(re.search(
        r'\b(?:werk[ -]?stud(?:ent|ierende)\w*|freiwilligendienst\w*|bundesfreiwilligendienst|'
        r'freiwilliges soziales jahr|freiwilliges okologisches jahr|volontariat\w*|fsj|bfd)\b',
        fold(plain(title)),
    ))


# Explicit alternatives in titles can advertise multiple contract types.
TITLE_ALTERNATIVE = re.compile(r'\s*[/|+]\s*|\s+(?:or|ou|oder|of|oppure|o|lub|sau|eller|tai|nebo|albo|vagy|ili|ali|alebo|voi|або|или|η)\s+')
EXCLUDED_CONTRACT = re.compile(
    r'\b(?:alternance|alternant\w*|apprentissage|apprenti\w*|apprentice\w*|ausbildung|'
    r'leerwerk\w*|bbl|contrato de formacion|formacion dual|apprendistat\w*|'
    r'cdi|cdd|unbefristet\w*|festanstellung|vast dienstverband|'
    r'permanent(?: contract| employment| position)?|fixed[- ]term(?: contract)?|'
    r'contrato indefinido|contrat permanent|tempo indeterminato|sem termo|'
    r'umowa o prace|trainee(?:ship)?|graduate (?:program\w*|scheme))\b'
)
PLACEMENT_ALTERNATIVE = re.compile(INTERNSHIP + '|' + PLACEMENT_TITLE + '|' + POLISH_PLACEMENT + r'|\b(?:practicas|practiques)\b')


def excluded_placement_title(title):
    title=fold(plain(title)).replace('ł','l')
    if re.search(r'\b(?:'+STUDENT_JOB+r')\b',title):
        return True
    # German internship descriptions can name apprenticeship recruiting as a specialty.
    title=re.sub(r'\b(?:schwerpunkt ausbildung|ausbildung mit schwerpunkt)\b',' ',title)
    marker='\x00'
    parts=TITLE_ALTERNATIVE.split(EXCLUDED_CONTRACT.sub(marker,title))
    placements={index for index,part in enumerate(parts) if PLACEMENT_ALTERNATIVE.search(part)}
    return any(marker in part and placements-{index} for index,part in enumerate(parts))


def placement_signal(title, text, employment):
    """Return whether folded posting fields describe an internship or placement."""
    title_and_employment = title + ' ' + employment
    return bool(
        re.search(INTERNSHIP, re.sub(STUDENT_JOB, ' ', title_and_employment))
        or re.search(r'^practicas\b', title)
        or re.search(r'^practicas\b', employment)
        or re.search(POLISH_PLACEMENT, title)
        or re.search(POLISH_PLACEMENT, employment)
        or ((re.search(CONTEXTUAL_NORWEGIAN_PLACEMENT, title) or employment == 'praksis')
            and re.search(STUDENT_PLACEMENT + '|' + NORWEGIAN_STUDENT_PLACEMENT, text))
    )


def classify_role(title, text='', employment=''):
    lia_marker = bool(re.search(r'\bLIA\b', plain(title)))
    title, text, employment = map(fold,(plain(title),plain(text),plain(employment)))
    if excluded_german_title(title) or excluded_placement_title(title):return None
    extra = vocabulary_categories(title, text)
    cats = [k for k,(_,p) in CATEGORIES.items() if re.search(p,title) or k in extra]
    if re.search(r'(?:software|sales|account executive|business development|marketing) (?:engineer|developer|intern|trainee|manager).{0,30}(?:hr|human resources)|(?:hr|human resources) (?:software|saas) (?:engineer|developer|sales)',title): return None
    if (not cats and VOCAB_CONTEXTUAL['people-operations'].search(title)
            and not NON_HR_DOMAIN.search(title)
            and re.search(r'\b(?:hr-projekte|hr-teilprojekte|personalstammdaten|employee records)\b', text)):
        cats = ['people-operations']
    # A French talent scout can also work in entertainment or sales.
    if (not cats and re.search(r'\bchasseu(?:r|se) de talents?\b', title)
            and not re.search(r'\b(?:sales|commercial|vente)\b', title)
            and re.search(r'\brecrutement\b', text)
            and re.search(r'\b(?:sourcing|viviers? de talents?)\b', text)
            and re.search(r'\b(?:rh|ressources humaines)\b', text)):
        cats = ['talent-acquisition']
    if ('organisationsentwicklung' in title and 'evaluation' in title
            and 'beteiligung' in title
            and not re.search(r'\b(?:personalentwicklung|fuhrungskrafteentwicklung|hr|human resources)\b', title + ' ' + text)):
        return None
    if not cats and re.fullmatch(r'praktikum (?:im bereich )?personal', title):cats=['hr-generalist']
    if not cats and re.search(r'people (?:&|and) events',title) and re.search(r'personalbetreuung|personalentwicklung|human resources|hr administration',text):cats=['hr-generalist']
    # A People & Organisation internship is HR only when the description
    # actually establishes an HR function, not from generic organisation work.
    if re.search(r'people (?:&|and) organi[sz]ation',title) and not re.search(r'\b(?:human resources|recruitment|personnel|payroll|hr service(?:desk)?)\b',text):
        return None
    if re.search(r'benefits|compensation|reward',title) and not re.search(r'hr|human resources|employee|payroll|compensation (?:&|and) benefits|total rewards|remuneration',title+' '+text):
        cats=[c for c in cats if c!='compensation-benefits']
    if re.search(r'talent (?:community|pool|network)|open application|general (?:internship|student) programme|internship opportunities|internships (?:at|within)',title):return None
    # Graduate employment is distinct from a university placement.
    if re.search(r'graduate (?:program|programme|scheme)|management trainee',title) and not re.search(r'\binternship\b|\bplacement\b',title):return None
    # Department metadata alone cannot turn a sustainability/software role into HR.
    if not cats: return None
    # Dutch 'intern' can mean an in-house permanent employee. Require actual
    # student/placement evidence when the surrounding text is Dutch.
    if re.search(r'\bintern\b',title) and re.search(r'\b(?:jij|jouw|werkervaring|salarisverwerking|medewerkers)\b',text):
        if not re.search(r'\bstag(?:e|iair|iaire|iairs|iaires)|\binternship|\bstudent|\bmeewerk|\bafstudeer|\binschrev',title+' '+text):return None
    # German and Scandinavian 'intern' means internal ("Personalsachbearbeiter
    # intern (m/w/d)", "intern rekrytering"). When it is the only placement word
    # in such a title, require explicit student/placement evidence.
    if (re.search(r'\bintern\b',title) and not re.search(r'\binternship|\bstag(?:e|iair|iaire)\b|praktik|tirocin|placement|harjoittel|gyakornok|praktyk',title)
            and re.search(r'(?:bearbeiter|referent|mitarbeiter|assistent|spezialist|berater|koordinator)(?:in)?(?:/in)? intern\b|\bintern (?:rekrytering|kommunikation|revision|service|kontroll)|\btill intern\b|\bfor intern\b',title)
            and not re.search(r'praktik|studium|studierende|\bstudent|internship|hochschul|universit|hogskol|studerande',text)):
        return None
    if not placement_signal(title, text, employment) and not lia_marker: return None
    # Traineeships are usually graduate jobs, out of scope (owner decision 18/11/2026).
    # A trainee title counts only when the text documents a student placement.
    if re.search(r'trainee',title) and not re.search(PLACEMENT_TITLE,title) and not re.search(STUDENT_PLACEMENT,fold(plain(text))):return None
    kind = 'internship'
    return {'categories':cats,'category':cats[0], 'internship_type':kind,'internship_confidence':'confirmed'}


def classify_jks_role(title, text='', employment=''):
    """Resolve JKS branch-only internship titles only with explicit HR duties."""
    result = classify_role(title, text, employment)
    if result:
        return result
    normalized = fold(plain(title))
    description = fold(plain(text))
    if (re.fullmatch(r'praktikant til jks [a-zæøå -]+', normalized)
            and re.search(r'\b(?:hr|rekruttering)\b', description)):
        return classify_role(title + ' HR', text, employment)
    return None


def italian_student_eligibility(title, text=''):
    """Classify Italian student eligibility after identifying an HR internship."""
    title, text = (fold(plain(value)) for value in (title,text))
    posting=title+'. '+text
    restricted_audience = r'(?:neo[ -]?laureat\w*|disoccupat\w*|inoccupat\w*|percettor\w* di (?:sostegn\w*|sussid\w*|naspi)|recent graduates|unemployed applicants)'
    if re.search(r'\bextra[ -]?curricul\w*\b|\bextra[ -]?curricol\w*\b',posting):
        return 'excluded'
    if re.search(r'\b(?:graduate (?:program\w*|scheme)|programma graduate)\b|'+STUDENT_JOB,title):
        return 'excluded'
    if re.search(r'\b(?:riservat\w*|esclusivament[ea]|solo|unicamente|reserved for|only open to)\b[^.!?]{0,55}\b'+restricted_audience,posting):
        return 'excluded'
    if re.search(r'\bper\s+(?:i\s+|le\s+)?'+restricted_audience+r'\b',title):
        return 'excluded'
    if re.search(r'\bnon (?:si accettano student[ei]|(?:e )?apert[oa] (?:agli|a) student[ei])\b',posting):
        return 'excluded'
    if re.search(r'\b(?:richiest\w*|obbligatori\w*|requisit\w*)\b[^.!?]{0,35}\b(?:stato di disoccupazione|iscrizione al programma gol|naspi)\b',posting):
        return 'excluded'
    if explicitly_admits_enrolled_students(posting) or re.search(
        r'\b(?:curricular[ei]|curricolar[ei]|curricular internship|laureand[oaie]|'
        r'student[ei] (?:iscritt[oaie]|universitari[oaie])|'
        r'iscrizione universitaria|convenzione (?:universitaria|con (?:l[’\x27])?universita|'
        r'con (?:l[’\x27])?ateneo))\b',posting
    ):
        return 'confirmed'
    return 'not_stated'


LOCAL_STUDENT_RULES = {
    'HU': (r"\b(?:diakmunka)\b", r"\b(?:hallgatoi jogviszony)\b"),
    'FI': (r"\b(?:oppisopimus\w*|kesatyo\w*)\b", r"\b(?:opintoihin kuuluva|opiskelet (?:yliopistossa|ammattikorkeakoulussa))\b"),
    'SE': (r"\b(?:studentmedarbetare\w*|extrajobb\w*|larling\w*)\b", r"\b(?:studerar vid|inskriven vid)\b"),
    'CZ': (r"\b(?:brigad\w*)\b", r"\b(?:student\w* (?:vysoke skoly|univerzity)|v ramci studia)\b"),
    'RO': (r"\b(?:ucenici\w*|ucenicie)\b", r"\b(?:student\w* inscris\w*|practica universitara)\b"),
    'NO': (r"\b(?:trainee\w*|graduate (?:program\w*|scheme)|nyutdannede)\b",
           NORWEGIAN_STUDENT_PLACEMENT),
    'ES': (
        r"\b(?:contrato (?:formativo (?:para (?:la )?obtencion de )?|en )practicas\b.{0,95}\b(?:titulad\w*|graduad\w*|licenciad\w*)|(?:reservad\w*|exclusivament\w*)\b.{0,55}\b(?:titulad\w*|graduad\w*)|practicas para (?:recien )?(?:graduad\w*|titulad\w*))\b",
        r"\b(?:(?:si )?eres estudiant\w*|estudiant\w* o recien titulad\w*|estudiant\w* (?:matriculad\w*|inscrit\w*)|matriculad\w* en|matricula (?:vigente|activa)|convenio (?:de (?:practicas|cooperacion educativa)|con (?:una |tu |la )?universidad)|conveni (?:de practiques|amb (?:la |una )?universitat)|cursant (?:un |una )?(?:grau|estudis|master)|cursando (?:actualmente |un )?(?:estudios|grado|master))\b",
    ),
    'BE': (r"\b(?:job[ -]?etudiant|studentenjob|jobstudent|flexi[ -]?job)\b",
           r"\b(?:stage curriculaire|convention de stage|student\w* inscrit\w*|etudiant\w* inscrit\w*|ingeschreven (?:aan|bij|in) (?:een |de )?(?:hogeschool|universiteit|opleiding)|je volgt (?:een |de )?opleiding)\b"),
    'FR': (r"\b(?:alternance|apprentissage|alternant\w*|stage alterne|contrat de professionnalisation)\b",
           r"\b(?:convention de stage|etudiant\w* inscrit\w*|en cours d'etudes)\b"),
    'NL': (r"\b(?:werkstudent\w*|studentenbijbaan|bijbaan|traineeship)\b",
           r"\b(?:meewerkstage|afstudeerstage|stageovereenkomst|ingeschreven|studerende|je volgt (?:een |de )?opleiding)\b"),
    'DE': (r"\b(?:werkstudent\w*|trainee(?:programm|ship)?|ausbildung|auszubildende\w*)\b",
           r"\b(?:pflichtpraktikum|freiwillig\w* praktikum|immatrikuliert\w*|eingeschrieben\w*)\b"),
    'PL': (r"\b(?:staz z urzedu pracy|staz (?:dla bezrobotnych|z pup)|oferta dla bezrobotnych z urzedu pracy|skierowanie z urzedu pracy|status osoby bezrobotnej)\b",
           r"\b(?:praktyki studenckie|staz dla student\w*|status student\w*|aktualnie studiuj\w*)\b"),
}


def student_eligibility_for_country(country, title, text='', employment=''):
    """Apply the explicitly reviewed student rule for a single workplace country."""
    if country=='DE' and excluded_german_title(title):
        return 'excluded'
    if country == 'IT':
        return italian_student_eligibility(title, text)
    if country not in LOCAL_STUDENT_RULES:
        return None
    # Polish ł is a letter, not a combining accent. Normalise it only here.
    title_and_type=fold(plain(title)+' '+plain(employment)).replace('ł','l')
    if country == 'DE':
        # In an HR internship, coordinated HR functions describe the work.
        # Keep employmentType intact because it can specify an apprenticeship.
        normalized_title = fold(plain(title))
        if re.search(r'\b(?:pflicht)?praktikum\b', normalized_title):
            normalized_title = re.sub(
                r'\b(personalentwicklung\s*,|(?:technische\s+)?weiterbildung\s+(?:und|&))'
                r'\s*ausbildung(?=\s*(?:[,(&]|und\b|$))',
                r'\1', normalized_title)
        title_and_type = normalized_title + ' ' + fold(plain(employment))
    description=fold(plain(text)).replace('ł','l')
    excluded, confirmed=LOCAL_STUDENT_RULES[country]
    restriction_scope=title_and_type+'. '+description if country in ('ES','PL') else title_and_type
    if re.search(excluded,restriction_scope):
        return 'excluded'
    if country == 'FR' and re.search(r'\bstage (?:alterne|en alternance)\b', description):
        return 'excluded'
    if explicitly_admits_enrolled_students(description) or re.search(confirmed,title_and_type+'. '+description):
        return 'confirmed'
    return 'not_stated'


def classify_spanish_agency_role(title, text='', employment=''):
    """Normalise reviewed Catalan vacancy terminology before using the HR classifier."""
    aliases={'becari':'becario','becaria':'becaria','practiques':'practicas','seleccio':'seleccion',
             'recursos humans':'recursos humanos'}
    pattern=r'\b(?:'+'|'.join(aliases)+r')\b'
    normalise=lambda value: re.sub(pattern, lambda match:aliases[match[0]], fold(plain(value)))
    title=normalise(title)
    if re.search(r'^practicas\b|\b(?:de|en) practicas\b',title) and not re.search(r'\bbuenas practicas\b',title):
        employment=normalise(employment)+' en practicas'
    description=normalise(text)
    if re.search(r'^beca\s+seleccion\b',title) and re.search(
            r'\b(?:procesos de seleccion|seleccion y evaluacion de talento|seleccion de personal)\b',description):
        title += ' seleccion de personal'
    return classify_role(title,description,employment)

class _LanguageBodyParser(HTMLParser):
    """Capture the reviewed JKS vacancy body only for language analysis."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.matches = 0
        self.parts = []
        self.ignored = 0

    def handle_starttag(self, tag, attrs):
        classes = dict(attrs).get('class', '').split()
        if not self.depth and tag == 'div' and 'job-details__details__sections-wrapper__content' in classes:
            self.depth = 1
            self.matches += 1
        elif self.depth:
            if tag == 'div': self.depth += 1
            if tag in ('script', 'style'): self.ignored += 1
            if tag in ('p', 'li', 'br'): self.parts.append('. ')

    def handle_endtag(self, tag):
        if self.depth:
            if tag in ('script', 'style') and self.ignored: self.ignored -= 1
            if tag in ('p', 'li'): self.parts.append('. ')
            if tag == 'div': self.depth -= 1

    def handle_data(self, data):
        if self.depth and not self.ignored: self.parts.append(data)


def reviewed_jks_language_text(markup):
    parser = _LanguageBodyParser()
    parser.feed(markup)
    return plain(' '.join(parser.parts)) if parser.matches == 1 and parser.depth == 0 else ''


LANG_ALIASES = {
 'no':r'norwegian|norsk(?:a)?',
 'en':r'english|anglais(?:e)?|englisch(?:kenntnisse)?|engels(?:e)?|engelsk(?:a)?|inglese|ingles|angielski|angielska', 'nl':r'dutch|nederlands(?:e)?|neerlandais|ollandese', 'fr':r'french|francais(?:e)?|franzosisch|frans|francese', 'de':r'german|deutsch(?:e[nrs]?|kenntnisse)?|allemand|duits|tedesco|aleman', 'es':r'spanish|espanol|espagnol|spanisch|spaans', 'it':r'italian|italian[oa]|italien|italiaans', 'pt':r'portuguese|portugues|portugais', 'pl':r'polish|polski|polonais', 'sv':r'swedish|svenska', 'da':r'danish|dansk', 'fi':r'finnish|suomi', 'el':r'greek|ελληνικ', 'cs':r'czech|cestina', 'ro':r'romanian|romana', 'hu':r'hungarian|magyar', 'bg':r'bulgarian|български', 'hr':r'croatian|hrvatski', 'sk':r'slovak|slovencina', 'sl':r'slovenian|slovenscina', 'et':r'estonian|eesti', 'lv':r'latvian|latviesu', 'lt':r'lithuanian|lietuviu', 'mt':r'maltese|malti', 'ga':r'irish|gaeilge', 'uk':r'ukrainian|українськ'
}

LANGUAGE_NAMES = '|'.join(LANG_ALIASES.values())
LANGUAGE_MENTION = re.compile(r'\b(?:' + LANGUAGE_NAMES + r')\b')
GENERIC_LANGUAGE_CUE = r'required|mandatory|essential|must|requis|obligatoire|verplicht|vereist|erforderlich|krav|niveau|livello|nivel|advantage'
SPECIFIC_LANGUAGE_CUE = re.compile(
    r'arbeitssprache|arbejdssprog|arbeidssprak|arbetssprak|idioma de trabajo|langue de travail|voertaal|lingua di lavoro|'
    r'preferred|preferably|nice.to.have|a plus|von vorteil|'
    r'parl(?:ez|er)|couramment|\bfluen|proficien|command of|(?:official|corporate|company|business|main|working) language|working (?:proficiency|in)|work in|'
    r'communication(?: and \w+)? skills|communicat\w* (?:in|skills)|spea[kc]|'
    r'written and (?:verbal|spoken)|oral and written|'
    r'writ\w* strong|comfortable.{0,30}english|maitrise|courant|biling|kenntnisse|beherrschen|vloeiend|beheers|conoscenza|dominio|competencia|'
    r'communiceer\w*(?: \w+){0,2} in|\buitdrukken in\b|\bschrijf\w*(?:\s+\w+){0,5}\s+nederlands\b|\bspreek\w*|\bsprachen:|talar och skriver|\b(?:taler|tale|skrive|behersker|kommunikere|kommunisere|kommunicera)(?:\s+(?:og|at|skrive|pa|flydende))*\s+(?:dansk|engelska?|norska?|svenska?)\b|\b(?:gerne|gjerne|garna)\s+(?:dansk|engelska?|norska?|svenska?)\b|'
    r'stilsicher|\bkenntnis\w*|\bkennis van|\bin wort und schrift|\ba l.oral|\bbonnes connaissances|\b(?:bonne|une) connaissance|\b[abc][12]\b|'
    r'spreken en schrijven|taalvaardigheid|grundkenntnisse'
)
LANGUAGE_CUE = re.compile(SPECIFIC_LANGUAGE_CUE.pattern + r'|\b(?:' + GENERIC_LANGUAGE_CUE + r')\b')


def workplace_languages(text):
    evidence = []
    source_text = re.sub(r'(?<=[a-zà-ÿ])(?=Additional Information:|Qualifications:)', '. ', plain(text))
    source_text = re.sub(r'(?<=[.!?;])(?=[A-ZÀ-Þ])', ' ', source_text)
    for sentence in re.split(r'(?<=[.!?;])\s+|[\n•]', source_text):
        s = fold(sentence)
        # Application language / language classes / marketing are not workplace evidence.
        if re.search(r'(?:applications?|cv|resume|cover letter).{0,45}(?:in english|in french)|language (?:classes|courses)|(?:english|french|german).{0,15}(?:lessons|classes|courses)',s): continue
        # Spanish level requirements are workplace evidence; language courses
        # and CV language instructions are not.
        if re.search(r'\b(?:clases|cursos?)\s+(?:de\s+)?(?:ingles|frances|aleman|idiomas)\b|(?:cv|curriculum|carta de presentacion|solicitud).{0,60}\ben ingles\b',s):continue
        if not LANGUAGE_CUE.search(s):
            continue
        language_list = re.search(r'\blanguage skills:\s*([^.;&*]+)', s)
        mentions = sorted((match.start(), match.end()) for match in LANGUAGE_MENTION.finditer(s))
        for code,pattern in LANG_ALIASES.items():
            m = re.search(r'\b(?:'+pattern+r')\b',s)
            if not m: continue
            # Scope negation/optional cues to this language clause, never the next one.
            start=max(s.rfind(',',0,m.start()),s.rfind(' but ',0,m.start()),s.rfind(' maar ',0,m.start()))
            local = s[max(start+1,m.start()-45):m.end()+65]
            following=re.search(r',|\b(?:but|maar|mais|aber)\b',s[m.end():])
            if following:local=s[max(start+1,m.start()-45):m.end()+following.start()]
            if re.search(r'not (?:required|necessary|essential|mandatory)|(?:do not|don.t) (?:need|require)|no need to (?:speak|know)|ikke (?:et )?krav|no .{0,20}(?:required|necessary)|nicht erforderlich|niet vereist|n[\'’]est pas requis(?:e)?|pas (?:requis|necessaire)|no (?:se )?(?:requiere|exige)|no (?:es )?(?:necesario|obligatorio|requerido|imprescindible)',local): continue
            explicit_list = language_list and language_list.start(1) <= m.start() < language_list.end(1)
            if re.match(r'\s+(?:office|university|market|nationality|company|branch|passport)\b', s[m.end():]):
                continue
            if not (LANGUAGE_CUE.search(local) or explicit_list):
                continue
            # Generic eligibility words need a language or skill construction.
            optional_pair = bool(re.search(
                r'\b(?:' + pattern + r')\b\s+or\s+(?:' + LANGUAGE_NAMES + r')\s+(?:is |are )?(?:an? )?(?:advantage|plus)\b',
                local))
            if not SPECIFIC_LANGUAGE_CUE.search(local) and not explicit_list and not optional_pair:
                alias = r'(?:' + pattern + r')'
                stated = (rf'\b{alias}\b\s*(?:language|skills?|taal)?\s*(?:is |are |est |e |ist |er (?:et )?)?(?:the only )?(?:an? )?(?:{GENERIC_LANGUAGE_CUE})\b'
                          rf'|\b{alias}\b\s+(?:and|or|en|et|und|oder)\s+(?:{LANGUAGE_NAMES})\s+(?:are |is )?(?:{GENERIC_LANGUAGE_CUE})\b'
                          rf'|\b(?:{GENERIC_LANGUAGE_CUE})\s+(?:in |en |di |de )?{alias}\b'
                          rf'|\b(?:{GENERIC_LANGUAGE_CUE})\s+\w+\s+(?:in|en|di|de)\s+{alias}\b')
                if not re.search(stated, local):
                    continue
            tail = local[local.find(m.group(0))+len(m.group(0)):]
            tail = re.split(r'\b(?:additional languages|other languages|'+LANGUAGE_NAMES+r')\b|\bplus\s*:',tail,maxsplit=1)[0]
            optional = optional_pair or bool(re.search(r'plus|\bpre\b|advantage|bonus|preferred|nice.to.have|appreciated|souhait|apprecie|atout|von vorteil|deseable|valorable|preferible',tail))
            optional = optional or bool(re.match(r'preferred languages?(?: are)?\s*:',s) or re.match(r'preferred languages? are\b',s))
            optional = optional or bool(re.search(r'(?:preferred|preferably|nice.to.have|ideally|gerne|gjerne|garna)\s+(?:\w+\s+){0,2}$',s[max(start+1,m.start()-35):m.start()]))
            optional = optional or bool(re.search(r'(?:deseable|valorable|preferible)\s*:?\s*(?:\w+\s+){0,5}$',s[max(start+1,m.start()-65):m.start()]))
            alternative=any(re.fullmatch(r'\s+(?:or|and\s*/\s*or|oder|of|en\s*/\s*of|ou|oppure)\s+',s[a[1]:b[0]]) and m.start() in (a[0],b[0]) for a,b in zip(mentions,mentions[1:]))
            working=bool(re.search(r'arbeitssprache|arbejdssprog|arbeidssprak|arbetssprak|idioma de trabajo|langue de travail|voertaal|lingua di lavoro|(?:working|corporate|company|business|official|main) language|work in',local))
            if re.search(r'\b(?:required|mandatory|must|verplicht|vereist|requis)\b',s[m.end():m.end()+35]):working=False
            excerpt = sentence[max(0,m.start()-65):m.end()+85].strip()
            required_cue = bool(re.search(r'\b(?:required|must|mandatory|essential|verplicht|vereist|erforderlich|voraussetzung|notwendig|obligatoire|krav)\b', local))
            item = {'code':code, 'confidence':'confirmed','requirement':'preferred' if optional else 'alternative' if alternative else 'working' if working else 'required' if required_cue else 'required-or-working','method':'explicit-language-pattern','evidence':excerpt}
            if not any(e['code']==code and e['requirement']==item['requirement'] for e in evidence): evidence.append(item)
    return evidence

def language_summary(text, languages=None, country=None):
    languages=workplace_languages(text) if languages is None else languages
    supported=[l for l in languages if l['requirement'] in ('required-or-working','required','working')]
    required=sorted({l['code'] for l in supported if l['requirement']!='working'})
    english=any(l['code']=='en' and l['requirement']!='preferred' for l in languages)
    source_text = plain(text)
    unnamed = [match.group(0) for match in re.finditer(
        r'bonne connaissance de deux langues officielles|gute kenntnisse zweier amtssprachen',
        source_text, re.I)]
    sufficiency=re.search(
        r'english is the only (?:required|working) language|english (?:alone )?is (?:enough|sufficient)|'
        r'no (?:other|additional) languages? (?:is |are )?required|\b(?:the )?working language is english\b|'
        r'\barbeitssprache\s*(?::|ist)?\s*englisch\b|\bvoertaal\s*(?::|is)?\s*engels\b|'
        r'\blangue de travail\s*(?::|est)?\s*(?:l[’\']?)?anglais\b|'
        r'\b(?:arbejdssproget|arbeidsspråket|arbetsspråket)\s*(?::|er|är)?\s*engelsk(?:a)?\b|'
        r'\bidioma de trabajo\s*(?::|es)?\s*ingl[eé]s\b|'
        r'\blingua di lavoro\s*(?::|è)?\s*(?:l[’\']?)?inglese\b', source_text, re.I)
    # A local-language exemption is meaningful only for a known single-language country.
    exemption_patterns = {
        'NL': r'\b(?:no dutch (?:is )?(?:required|necessary)|dutch (?:is )?not (?:required|necessary))\b',
        'DE': r'\b(?:no german (?:is )?(?:required|necessary)|german (?:is )?not (?:required|necessary)|deutschkenntnisse (?:sind )?nicht erforderlich)\b',
        'FR': r'\b(?:no french (?:is )?(?:required|necessary)|french (?:is )?not (?:required|necessary)|la connaissance du fran[çc]ais n[’\']est pas requise)\b',
        'DK': r'\b(?:no danish (?:is )?(?:required|necessary)|danish (?:is )?not (?:required|necessary)|dansk er ikke et krav)\b',
        'SE': r'\b(?:no swedish (?:is )?(?:required|necessary)|swedish (?:is )?not (?:required|necessary))\b',
        'NO': r'\b(?:no norwegian (?:is )?(?:required|necessary)|norwegian (?:is )?not (?:required|necessary))\b',
    }
    if not sufficiency and country in exemption_patterns:
        sufficiency = re.search(exemption_patterns[country], source_text, re.I)
    english_required=any(l['code']=='en' and l['requirement'] in ('required','required-or-working','working') for l in languages)
    only=english_required and not unnamed and not any(l['code'] != 'en' and l['requirement'] != 'preferred' for l in languages) and bool(sufficiency)
    return dict(requirements_status='explicit' if languages or unnamed else 'unknown',required_languages=required,
                unnamed_language_evidence=unnamed,
                alternative_languages=sorted({l['code'] for l in languages if l['requirement']=='alternative'}),
                english_support='documented' if english else 'unknown',english_sufficiency='documented' if only else 'unknown',english_sufficiency_evidence=source_text[sufficiency.start():sufficiency.end()] if only else None)


AD_CLUES = {code: set(words.split()) for code, words in {'en':'the and you your with will our are have','nl':'het een je jouw wij voor van zijn','fr':'les des vous votre nous pour une avec','de':'und sie wir mit fur der die das','es':'los las una para con nuestro tu como','ca':'amb les per una que nostra teva els les teves nosaltres','it':'gli della il per con che una tuo','pt':'voce uma para com nosso que dos pelo','pl':'oraz jest sie dla twoje przez','sv':'och att med som din vara','da':'og med til dig vores den bliver mulighed','no':'deg hos oss ønsker også ikke stillingen søknad','fi':'ja on olet kanssa sinulla','ro':'si pentru este echipa care','hu':'es hogy vagy egy','cs':'se pro na nas'}.items()}


def language_codes(hint):
    values = hint if isinstance(hint, (list, tuple)) else [hint]
    normalized = [value.strip().lower().replace('_', '-').split('-')[0]
                  for value in values if isinstance(value, str)]
    return sorted(set(normalized) & LANGUAGES.keys())


def ad_text_language(words):
    distinct = set(words)
    scores = sorted(((len(distinct & clues), code) for code, clues in AD_CLUES.items()), reverse=True)
    best, code = scores[0]
    return code if best >= 3 and best > scores[1][0] else None


def advertisement_language(text, hint=None, *, page_hint=None):
    metadata = language_codes(hint)
    page_metadata = language_codes(page_hint)
    words = re.findall(r'\b\w+\b', fold(plain(text)))
    # Disjoint blocks avoid double-counting a short foreign title or boilerplate.
    blocks = [words[start:start + 50] for start in range(0, len(words), 50)]
    counts = {}
    for block in blocks:
        code = ad_text_language(block) if len(block) >= 25 else None
        if code:
            counts[code] = counts.get(code, 0) + 1
    substantial = sorted(code for code, count in counts.items()
                         if count >= 2 and count * 4 >= len(blocks))
    if len(metadata) >= 2 or len(substantial) >= 2:
        return {'code': 'bilingual' if max(len(metadata), len(substantial)) == 2 else 'multilingual',
                'codes': metadata if len(metadata) >= 2 else substantial,
                'confidence': 'confirmed' if len(metadata) >= 2 else 'uncertain',
                'method': 'source metadata' if len(metadata) >= 2 else 'multiple body languages'}
    if metadata:
        return {'code': metadata[0], 'confidence': 'confirmed', 'method': 'source metadata'}
    ranked = sorted(counts, key=counts.get, reverse=True)
    reading = ranked[0] if ranked and (len(ranked) == 1 or counts[ranked[0]] > counts[ranked[1]]) else ad_text_language(words)
    if len(page_metadata) == 1 and (not substantial or page_metadata == substantial):
        return {'code': page_metadata[0], 'confidence': 'confirmed', 'method': 'HTML lang'}
    if reading:
        return {'code': reading, 'confidence': 'uncertain', 'method': 'deterministic body heuristic'}
    return {'code': None, 'confidence': 'unspecified', 'method': 'insufficient evidence'}


def extract_metadata(text, work_mode=None):
    text = plain(text)
    duration = None
    for sentence in re.split(r'(?<=[.!?])\s+',text):
        if re.search(r'holiday|vacation|annual leave|time off|paid leave|conges|vakantie|urlaub',sentence,re.I): continue
        if not re.search(r'intern|duration|placement|trainee|available|availability|stag|praktik|durée|duree|durata|duur|beschikbaar|periode|period of',sentence,re.I): continue
        for candidate in re.finditer(r'\b\d+(?:\s*[-–]\s*\d+|\s+(?:of|or)\s+\d+)?\s*(?:months?|maanden|mois|monate|meses|mesi|weeks?|weken)\b',sentence,re.I):
            # Posting age can share a sentence with the title or requirements.
            # Skip that match, while retaining later legitimate durations.
            if re.match(r'\s+(?:geleden|ago)\b',sentence[candidate.end():],re.I): continue
            duration = candidate
            break
        if duration: break
    enrollment = next((s for s in re.split(r'(?<=[.!?])\s+',text) if re.search(r'enroll|ingeschreven|inscrit|immatrikul|convention de stage|learning agreement|\bje volgt\b.{0,100}\bopleiding\b|\bvolg jij\b.{0,100}\bstudie\b|\bstudie\b.{0,100}\bvolgt\b',s,re.I)),None)
    if work_mode not in ('remote','hybrid','on-site'):
        work_mode = 'hybrid' if re.search(r'\bhybrid\b',text,re.I) else 'on-site' if re.search(r'\bon.site\b',text,re.I) else 'unspecified'
    return {'duration':duration.group(0) if duration else None,'enrollment':enrollment[:260] if enrollment else None,'work_mode':work_mode}

def explicitly_admits_enrolled_students(text):
    return bool(re.search(
        r'\b(?:currently pursuing|enrolled in|currently enrolled|current(?:ly)?(?: full-time)? students?|'
        r'laufendes (?:oder abgeschlossenes )?studium|'
        r"stage de fin d['’]études dans le cadre d['’]un cursus|"
        r'volg je een hbo- of wo-opleiding|'
        r'immatrikuliert\w*|eingeschrieben\w*|du studierst|'
        r'du absolvierst (?:aktuell |derzeit )?ein studium)\b',
        plain(text), re.I))


def also_open_to_recent_graduates(text):
    """Require an explicit alternative to current study in the same statement."""
    patterns = (
        r'\blaufendes oder abgeschlossenes studium\b',
        r'(?:currently pursuing|enrolled in)\b[^.!?]{0,100}\bor\s+recently (?:completed|graduated)',
        r'\b(?:recent graduates?|recent graduate)\s+or\s+(?:an?\s+)?students?\b',
        r'\bdu studierst\b[^.!?]{0,160}\boder hast dein studium bereits\b[^.!?]{0,55}\babgeschlossen\b',
    )
    return any(re.search(pattern, plain(text), re.I) for pattern in patterns)


def stable_id(source_id, external_id):
    return hashlib.sha256((source_id+':'+str(external_id)).encode()).hexdigest()[:20]
