# Danimarca e Norvegia — diagnosi del 29 novembre 2026

## Perimetro e catalogo

La fotografia di partenza è [main, commit `5ef3d98`](https://github.com/nightlydeveloper8/eu-hr-internships/commit/5ef3d98d0a1548089e6f0c23f8c16b1566801666), con catalogo e coverage delle 20:45 CET. DK ha **6 stage HR correnti** secondo la policy v2, tutti in danese e tutti attribuiti a JKS. Ci sono anche 2 record chiusi, 0 lead e 0 candidature dirette verificate. Le sei verifiche aperte risalgono alle 08:24 CET del 29 novembre. NO ha 0 record e manca anche dai metadati paese del catalogo. Il campione e il catalogo descrivono la raccolta disponibile. La disponibilità complessiva nei due mercati è **non dimostrato**.

| Punto di controllo | DK su main | NO su main e recupero |
| --- | --- | --- |
| Configurazione, codici e normalizzazione | `DK`, `DNK`, Danimarca selezionabile | Manca in `collector/classify.py`. Aggiunti `NO`, `NOR`, Norway, Norge/Noreg e città non ambigue nel perimetro, fuori da `EU27`. |
| Mappa e geografia | Geometria interattiva, livelli NUTS già presenti | Geometria di contesto, priva di selezione. Aggiunto il paese in `scripts/generate_eu_map.mjs`, rigenerato `src/eu-map.js`. Aggiornati `scripts/import_geography.py` e `data/geography.json` con 26 unità ufficiali, tra cui 7 di livello 2. [GISCO NUTS 2024](https://gisco-services.ec.europa.eu/distribution/v2/nuts/csv/NUTS_AT_2024.csv) |
| Filtri, build e conteggi | Paese preso dal catalogo, `da` classificato come lingua locale | Aggiunte le etichette `no`, `nb`, `nn` e il riconoscimento norvegese in `collector/classify.py`. `src/logic.js` e `scripts/country_metric.py` contano le tre etichette come locali. `src/app.js` popola già i filtri dai metadati. `scripts/build.py` aggiunge i metadati mancanti alla sola copia in `dist/` quando il catalogo del bot precede l’aggiunta di NO. Il file sorgente del bot resta byte-identico. `src/index.html` aggiorna la descrizione accessibile della mappa. |
| EURES | Incluso in `target_countries`; coppie in danese e inglese | Assente dal registro EURES People Placement e dal perimetro del classificatore geografico. Il portale EURES accetta `locationCodes: ["NO"]` e restituisce annunci con sede NO. Aggiunto NO alla lista dichiarata della fonte EURES esistente in `data/sources.json`; `collector/public_sources.py` legge anche le coppie norvegesi e `collector/pipeline.py` applica le esclusioni di idoneità a NO. [EURES, Norvegia](https://eures.europa.eu/living-and-working/living-and-working-conditions-europe/living-and-working-conditions-norway_en) |
| Ricerca UE27 e fonti attive | Inclusa nella ricerca UE27 | Il piano UE27 mantiene il suo perimetro. Il registro passa da 386 a 386 fonti abilitate; l’unica modifica a una fonte è la copertura dichiarata di EURES. La ricerca ordinaria EURES è paneuropea e già priva di filtro paese. |

## EURES in staging

Campione live del 29 novembre, chiuso alle 21:39 CET. È stato usato l’endpoint di ricerca ufficiale EURES già rivisto nel progetto. Per riprodurre il campione, impostare `locationCodes` a `["DK"]` o `["NO"]`, usare pagine da 50 e `BEST_MATCH` come in `eures_criteria`. In entrambi i paesi è stato letto il filtro `positionOfferingCodes: ["internship"]`. Per la ricerca titolo è stata inviata una coppia per volta come keyword `TITLE`, con combinazioni inglesi per entrambi i paesi e danesi per DK ricavate dal vocabolario di main. Le liste sono deduplicate e rispettano le esclusioni di `eures_pair_queries`. `NO` non aveva coppie locali in configurazione. Prima e seconda pagina al massimo, con arresto su pagina corta. Ogni riga restituita conteneva il paese richiesto. [Revisione EURES](fonti-pubbliche.md)

L’estensione ripete lo stesso protocollo per `praktikplads` con i tre termini HR danesi, e per `praksis`, `sommerinternship` e `sommerjobb` con `hr` e `rekruttering` in NO; in NO testa inoltre `praktikant hr`, `praktikant rekruttering` e `internship rekruttering`. Sono 59 richieste di ricerca in sola lettura e 1 GET robots, 12.414.240 byte letti, 601,42 s, con almeno 10 s di intervallo. Dal campione non si può derivare il totale EURES per paese o per tutte le lingue: **non dimostrato**. Sette query NO basate su `intern` hanno ancora 50 righe alla seconda pagina. Il filtro nativo `internship` ha restituito 0 righe per DK e 0 per NO.

| Paese e campione | Query / pagine | Righe / ID unici | HR ammessi | Scarti non stage | Scarti non HR |
| --- | ---: | ---: | ---: | ---: | ---: |
| DK, vocabolario di main | 21 / 21 | 160 / 53 | 0 | 51 | 2 |
| DK, incluse le coppie aggiunte | 24 / 24 | 165 / 53 | 0 | 51 | 2 |
| NO, vocabolario di main | 15 / 22 | 837 / 189 | 0 | 177 | 12 |
| NO, incluse le coppie locali in prova | 24 / 35 | 1.249 / 277 | 0 | 264 | 13 |

Il conteggio deduplica per ID EURES e assegna uno scarto per ID. Il gruppo «non stage» raccoglie titoli e tipi d’impiego senza un segnale di placement o con un’esclusione esplicita. Il gruppo «non HR» comprende i record che superano il controllo lessicale di placement e vengono poi respinti dal classificatore HR. Il segnale lessicale può essere ambiguo, per esempio `intern` può significare interno in norvegese.

| Paese | Titolo scartato | Motivo |
| --- | --- | --- |
| DK | [HR and Recruitment Specialist](https://europa.eu/eures/portal/jv-se/jv-details/NjJiNWM0YjItODY3MS00MTU2LWI3MDEtNzIyOWFhYTkyMDVmIDc?lang=en) | Non stage: assunzione come specialista HR. |
| DK | [Project Assistant at NTU International A/S](https://europa.eu/eures/portal/jv-se/jv-details/NDYxYjEyNGUtNDI3Mi00YmNjLWE4MGEtZjEzNWI1NTFmOWYyIDc?lang=en) | Non stage: assunzione come assistente di progetto. |
| DK | [International B2B Marketing Manager](https://europa.eu/eures/portal/jv-se/jv-details/NzE4YjQ4NjMtMzI5Yy00YjRhLTg5ZmEtZTYzNWEwZDQwODQxIDc?lang=en) | Non stage: assunzione come responsabile marketing. |
| DK | [Laborant praktikant 2027 - VBM Laboratoriet Ishøj](https://europa.eu/eures/portal/jv-se/jv-details/ZDA4MGNjZjgtZTJhMy00MzIyLWE4MTMtYzM2NmI1NjFhOWI1IDc?lang=en) | Non HR: stage di laboratorio. |
| DK | [Bruxelles kalder – bliv praktikant hos Folketingets repræsentant ved EU](https://europa.eu/eures/portal/jv-se/jv-details/MjRkZjk5YzYtMGQxMS00Yzc1LWJjMGEtZDZjN2FjNDk2MDU2IDc?lang=en) | Non HR: stage presso la rappresentanza parlamentare. |
| NO | [HR-rådgiver -- HR-systemer, compliance og internasjonal arbeidskraft](https://europa.eu/eures/portal/jv-se/jv-details/YzNkODE0ODYtNjA1NC00YTcwLTkzZDQtN2FmZmE0MjQ2ZmQ2IDI2MQ?lang=en) | Non stage: assunzione come consulente HR. |
| NO | [Seniorkonsulent innen lønn HR](https://europa.eu/eures/portal/jv-se/jv-details/MGU4MWM0YTEtMGJlNy00MDRjLWIzNmQtYzViM2ZmZDAwODM4IDI2MQ?lang=en) | Non stage: assunzione per payroll senior. |
| NO | [Rådgiver innen HR/personal](https://europa.eu/eures/portal/jv-se/jv-details/MjY3MDE4YjQtZDY3OS00OTI4LTk3ZGUtYWE3YTljM2RlNTkyIDI2MQ?lang=en) | Non stage: assunzione come consulente HR. |
| NO | [Intern rørlegger](https://europa.eu/eures/portal/jv-se/jv-details/NDA5ZmI4ZDktYzE1ZS00OTMwLWFlMDUtMzE3YWY0ZTY2MjkyIDI2MQ?lang=en) | Non HR: idraulico interno; `intern` attiva solo la regola lessicale. |
| NO | [Product Designer Intern, Summer 2027](https://europa.eu/eures/portal/jv-se/jv-details/MjJmMDJlZjUtNzEzYy00ZGM1LWEzZDUtZjZhM2NhODIyOWZhIDI2MQ?lang=en) | Non HR: product design. |

## Vocabolario e prove d’uso

| Paese e termini | Riscontro e modifica |
| --- | --- |
| DK · `praktik`, `praktikant`, `HR-praktikant` | `praktik` e `praktikant` erano già cercati e classificati; `HR-praktikant` era già riconosciuto dalla combinazione di segnali HR e stage. Il trattino è presente nell’annuncio Johnson Controls. [Johnson Controls](https://jobs.johnsoncontrols.com/job/WD30285398), [JKS](https://www.jks.dk/jobs/praktikanter-til-hr-og-rekrutteringsopgaver-soeges-til-jks-i-hele-danmark-159170) |
| DK · `praktikplads` | Era riconosciuto dal classificatore e assente dalle query. Aggiunte tre coppie danesi con `hr`, `rekruttering` e `personale`. [GoTutor](https://gotutor.dk/stillinger/praktik/hr), [Johnson Controls](https://jobs.johnsoncontrols.com/job/WD30285398) |
| DK · `studentermedhjælper` | La regola precedente comprendeva la grafia ASCII `studentermedhjaelper` e poteva lasciar passare un titolo misto con `æ` e la parola `praktikant`. Esclusi i due spellings e le desinenze come lavoro studentesco. Niels Brock descrive un ruolo HR part-time da 8–15 ore la settimana. [Niels Brock](https://www.nielsbrock.dk/om-niels-brock/ledige-stillinger/studentermedhjaelper-til-hr-opgaver-646/) |
| NO · `praktikant`, `internship`, `praksis` / `praksisplass` | I primi due erano già riconosciuti dal classificatore e mancava una lista norvegese. Aggiunto `praksis` alle query, con classificazione subordinata a una prova esplicita di placement nel testo. TCS Oslo usa `Intern` nel titolo inglese e la scheda usa `Praksis` come tipo di impiego. Il bando GoTutor in norvegese usa `praksisplass` e richiede crediti; la sede di quel bando è Copenhagen. [TCS, scheda Jobs.no](https://jobs.no/stillinger/human-resources-intern-67o0au), [GoTutor](https://gotutor.no/hr-internship) |
| NO · `sommerinternship`, `sommerjobb` | Entrambi erano assenti dalle query. Il primo è un segnale esplicito di stage; la vacancy del Comune di Oslo riguarda gli immobili e rimane esclusa per ambito. `Sommerjobb` è una pista di ricerca: diventa placement solo con prova esplicita nel testo. HAMNØY usa `sommerjobb` nel testo del bando da `sommerpraktikant` con mansioni di selezione. Sopra Steria offre un controesempio di consulenza. [NAV, annuncio del Comune di Oslo](https://arbeidsplassen.nav.no/sommerjobb), [HAMNØY](https://hamnoy.no/stilling/hamnoy-sommerpraktikant-26/), [Sopra Steria](https://careers.soprasteria.com/job/sommerjobb-forretningsradgivning-2027-in-oslo-norway-jid-9392) |
| NO · `trainee` e programmi graduate | `trainee` era già escluso dalle query EURES. Il filtro di idoneità per NO esclude inoltre titoli o tipi d’impiego trainee, graduate programme e `nyutdannede`. Per Equinor, People and Organisation è una disciplina riservata al graduate programme. [EURES, Norvegia](https://eures.europa.eu/living-and-working/living-and-working-conditions-europe/living-and-working-conditions-norway_en), [Equinor](https://www.equinor.com/careers/strategy-and-management) |

Gli annunci fuori da EURES sono prove di terminologia. Per ciascuno, l’attuale possibilità di candidarsi con policy v2 resta **non dimostrato**. Il testo inglese è contato come lingua dell’annuncio; il requisito di lavoro segue le prove testuali. La scheda TCS, per esempio, richiede inglese e norvegese.

## Registro dei datori

Incrocio tra `data/companies.json`, `data/sources.json` e `data/coverage.json` su `5ef3d98`. Per la riuscita recente si conta almeno una fonte con stato `ok` e `checked_at` nelle 48 ore prima della fotografia. Una lettura parziale con record va riportata a parte. Il registro conta 1.928 datori e non ha un campo sede legale. In `workplaces` risultano 0 datori con luogo di lavoro dimostrato in DK e 0 in NO; in `target_countries` 5 datori DK e 0 NO. Il conteggio completo per **sede legale** è **non dimostrato** per entrambi i paesi.

- **DK, sedi confermate fuori dal registro.** Dei cinque datori con DK come target, Danish Crown ha sede a Randers e un ATS pubblico SAP SuccessFactors RMK con esito `ok`, 1 record e paese osservato PL. LEGO ha sede a Billund e un `universal-employer` parziale, con 0 record; quindi è dimostrato almeno 1 datore del registro con sede DK e fonte riuscita, e nessun inventory danese recente per questi due datori. [Danish Crown](https://www.danishcrown.com/global/job-and-career/about-danish-crown/), [LEGO](https://www.lego.com/en-us/careers/billund-denmark)
- **DK, canali con riscontro locale.** Gli ATS pubblici Greenhouse di DEPT e HelloFresh hanno avuto esito `ok`, con 204 e 355 record complessivi nei rispettivi paesi osservati, fra cui DK. JDE Peet’s ha un `universal-employer` parziale con 4 record e nessun paese osservato. JKS ha una fonte `employer-sitemap` fuori da `companies.json`. L’ultima lettura nel coverage risultava `ok` con 0 record ispezionati; il catalogo conserva le 6 verifiche precedenti ancora fresche.
- **NO.** Il registro non indica datori con NO come target o luogo di lavoro. Una copertura operativa da parte di datori con sede in NO è **non dimostrato**.

## Fonti nazionali e condizioni d’accesso

| Fonte | Robots e termini verificati il 29 novembre | Esito |
| --- | --- | --- |
| Jobnet (DK) | `www.jobnet.dk/robots.txt` reindirizza a `jobnet.dk`; lì il percorso restituisce 307 alla login e termina su una pagina di errore MitID. STAR richiede una richiesta al servizio, un accordo firmato prima del test e un test accettato prima della produzione. Il costo dell’eventuale accesso è **non dimostrato**. [robots Jobnet](https://jobnet.dk/robots.txt), [procedura STAR](https://star.dk/da/digital-service/saadan-arbejder-vi-med-it-i-styrelsen/oversigt-over-digitale-platforme-for-eksterne-brugere/styrelsen-for-arbejdsmarked-og-rekrutterings-webservices-og-wiki/webservice-til-import-og-eksport-af-jobannoncer) | Accesso automatizzato senza accordo o login **non dimostrato**. Escluso dalla raccolta. |
| NAV/Arbeidsplassen (NO), sito | Il robots pubblico risponde 200 e consente i percorsi al gruppo generico. I termini vietano la copia automatica o sistematica senza consenso scritto. [robots Arbeidsplassen](https://arbeidsplassen.nav.no/robots.txt), [termini del sito](https://arbeidsplassen.nav.no/vilkar-og-retningslinjer) | Sito escluso dalla raccolta. |
| NAV, Job Vacancy Feed (NO) | Il feed attuale è gratuito e richiede JWT Bearer; il token pubblico da esperimento ruota. Il robots sull’host API risponde 404. I termini del feed impongono per la ripubblicazione aggiornamento e rimozione immediati; una raccolta giornaliera da sola non li soddisfa. Il vecchio `public-feed` è stato dismesso nel 2025. [robots del feed](https://pam-stilling-feed.nav.no/robots.txt), [API e token](https://navikt.github.io/pam-stilling-feed/), [termini del feed](https://arbeidsplassen.nav.no/vilkar-api), [dismissione](https://github.com/navikt/pam-public-feed) | API gratuita senza account per gli esperimenti documentati, con token obbligatorio. Esclusa secondo le regole di accesso e ripubblicazione del progetto. |
| Jobindex (DK) | Il robots risponde 200. Il gruppo generico esclude `/api/`, `/cgi/` e la paginazione `/jobsoegning*page=`. Un divieto contrattuale generale pubblicato è **non dimostrato**. [robots Jobindex](https://www.jobindex.dk/robots.txt) | Escluso dalla diagnosi automatizzata e dall’integrazione. |
| FINN (NO) | I termini generali, §6, vietano robot e copia sistematica senza consenso scritto. [Termini FINN](https://www.finn.no/vilkar/brukervilkar-finn) | Escluso dalla raccolta. |

## Cause, interventi e costo

| Paese | Causa principale | Prova | Intervento | Costo in richieste |
| --- | --- | --- | --- | --- |
| DK | La raccolta offre soltanto annunci locali JKS; resa EURES inglese e danese nulla nel campione. Una lacuna di vocabolario esiste per `praktikplads` ma il suo effetto sulla resa è **non dimostrato**. | 6 aperti in danese, 0 in inglese; 53 ID EURES unici e 0 ammessi anche con le nuove coppie. | Aggiungere `praktikplads` e correggere la grafia Unicode nell’esclusione dei lavori studenteschi. Nel prossimo ciclo autorizzato verificare la resa in inglese sui canali esistenti. | 24 ricerche misurate nello staging; al massimo 9 letture logiche per le 3 coppie DK nuove, se tutte raggiungono il limite di 3 pagine. |
| NO | Perimetro People Placement assente prima della PR, insieme alla mancanza di copertura del registro dimostrata. EURES indicizza offerte NO, ma il campione ha resa HR nulla. | Codice NO, mappa interattiva, metadati lingua e target EURES mancanti su main. 277 ID EURES unici con l’estensione, 0 ammessi. | Aggiungere perimetro, supporto norvegese e coppie locali con regole per distinguere placement, impiego estivo e trainee. | 35 ricerche misurate nello staging; al massimo 21 letture logiche per 7 coppie NO nuove, se arrivano tutte a 3 pagine. |

Aggiungere codici, geometria, lingue e condizioni del classificatore costa 0 richieste di raccolta a regime. Le 10 coppie nuove sono costruite entro il budget EURES esistente di 270 richieste per finestra; 30 è il tetto teorico di pagine per le sole coppie, mentre il numero effettivamente visitato è **non dimostrato**. La stagionalità come causa nazionale è **non dimostrato**. Equinor documenta un intervallo di candidatura autunnale per il proprio programma estivo 2027, che non basta a generalizzare a tutti i datori. [Calendario Equinor](https://www.equinor.com/no/karriere/ofte-stilte-sporsmal)

## Risultati del replay

Il controllo carica i 1.321 ID pubblicati come base, passa i record osservati agli stessi `process_source` e `finalize` della raccolta in un inventario parziale e scrive le quattro simulazioni in `.staging/dk-no/`. Sono stati eseguiti pre e post modifica, sia sulle query di main sia su quelle ampliate. Tutte le simulazioni hanno **1.321 → 1.321 ID unici, 0 persi, 0 nuovi e 0 duplicati**. Nessun titolo nuovo `studentermedhjælper`, `Werkstudent`, `trainee` o `graduate` da elencare.

| Paese | Correnti v2 | Annunci correnti in inglese / lingua locale | Candidature dirette verificate | Lead | Titoli nuovi |
| --- | ---: | ---: | ---: | ---: | --- |
| DK | 6 → 6 | 0 / 6 → 0 / 6 | 0 → 0 | 0 → 0 | Nessuno |
| NO | 0 → 0 | 0 / 0 → 0 / 0 | 0 → 0 | 0 → 0 | Nessuno |

Le prove di staging descrivono il campione e l’assenza di aggiunte osservate. Al primo ciclo dopo un eventuale merge autorizzato, un artefatto EURES con fingerprint della vecchia lista paesi può essere scartato fino alla produzione del primo snapshot compatibile. Il catalogo storico viene mantenuto e il ciclo ordinario continua a far valere le scadenze della policy v2.

La build è stata verificata in Chromium a 375, 768 e 1.440 px con selezione da tastiera, filtro paese e assenza di overflow. Una fixture sintetica ha verificato che il pannello NO conti separatamente inglese, bokmål e nynorsk, e che i filtri mostrino l’annuncio atteso. I test delle lingue verificano anche i testi senza indizi sufficienti e la separazione tra lingua dell’annuncio e requisiti di lavoro. Controlli locali in copia isolata con Python 3.12.12 e Node 22.23.5: 654 unittest, 59 test Node, 177 esempi di classificazione a zero errori, `company_coverage.py` e build riusciti. I due passaggi di provisioning hanno prodotto gli stessi hash di partenza per aziende e fonti.

## Riesame danese del 30 novembre 2026

Base `a9eb838`, fotografia catalogo del 30 novembre. I due CSV contengono 14 righe DK distinte e 6 NO; il denominatore sottostante comprende tutte le 14 righe DK, anche PriceShape, ILVA e il vecchio Hjørring. Corrispondenza per URL esatto, soltanto record `open`: una vacancy diversa nella stessa città non sostituisce l’ID del campione. I CSV attestano un controllo manuale del 29 novembre, non la disponibilità attuale. Le singole righe e i risultati del confronto sono in [danimarca-campione-20261130.json](staging/danimarca-campione-20261130.json).

| Campione DK | Prima | Dopo replay parziale |
| --- | ---: | ---: |
| URL del campione negli stage aperti | 4 / 14 | 5 / 14 |
| Stage DK aperti | 6 | 7 |
| Annunci aperti in inglese | 0 | 0 |
| Inglese sufficiente documentato | 0 | 0 |
| Candidature dirette verificate / lead | 0 / 0 | 0 / 0 |
| ID complessivi / ID persi | 1.321 | 1.322 / 0 |

Il replay applica `process_source` e `finalize` al solo Fredericia letto live e alla sitemap esistente, come inventario parziale senza chiusure per assenza. La verifica del listing non prova la candidatura diretta. Le tre fonti nuove restano disabilitate e con hold, non vengono attivate nella simulazione. Non rappresenta un ciclo completo né una stima del mercato.

| Fonte | Diagnosi e prova |
| --- | --- |
| JKS | La sitemap contiene `160824` Fredericia. Il filtro sul titolo non leggeva lo slug senza HR e il classificatore richiedeva HR nel titolo anche quando il testo lo prova. Il triage e la classificazione speciali sono limitati alla fonte JKS e richiedono un ruolo HR nella descrizione; esempi positivi e negativi sono nel set di valutazione. Su Frederikshavn `160539` il filtro originale passa, ma la sitemap attuale non lo elenca e il GET reindirizza a posizione scaduta; la causa al 29 novembre è **non dimostrato**. La fonte usa sitemap, non la paginazione della lista. Il vecchio Hjørring `155081` rimane escluso intenzionalmente per sovrapposizione con `160962`, e non conta come match esatto. |
| Maersk | [robots](https://maersk.wd3.myworkdayjobs.com/robots.txt) espone la sitemap `Maersk_Careers`; il 30 novembre `R199126` non compare nella sitemap completa letta. Lo [snapshot pubblico indicizzato](https://maersk.wd3.myworkdayjobs.com/en-US/Maersk_Careers/job/Talent-Acquisition-Intern---Early-Careers-_R199126) è storico e non prova disponibilità. Fonte Workday in hold; reperimento attuale della vacancy e termini del datore **non dimostrato**. |
| Johnson Controls | La sitemap `JCI` dichiarata nel [robots Workday](https://jci.wd5.myworkdayjobs.com/robots.txt) contiene `WD30285398`, associato alla sede Hoejbjerg; questo riscontro non dimostra da solo il modulo di candidatura. La fonte è in hold con accesso incerto: i [termini Johnson Controls §5](https://www.johnsoncontrols.com/legal/terms) vietano robot e accesso automatico ai siti aziendali; l’applicabilità al tenant Workday deve essere risolta prima della raccolta. |
| Randstad DK | Italia, Paesi Bassi e Polonia usano `employer-sitemap` con JobPosting; compatibilità della sitemap DK **non dimostrato**. Il [robots DK](https://www.randstad.dk/robots.txt) consente percorsi generici con esclusioni puntuali per ricerche e candidature; il dettaglio `14269` restituisce 410. I [termini globali §3.2–3.3](https://www.randstad.com/terms-and-conditions/) limitano uso e ricerche automatizzate, ma l’applicabilità al dominio danese è **non dimostrato**. Nessuna fonte preparata. |
| Relesys | Teamtailor è già supportato da `employer-sitemap` e dal controllo del listing pubblicato. [robots](https://career.relesys.ai/robots.txt) consente sitemap e offerte pubbliche; la fonte è disabilitata e in hold. Il 30 novembre la sitemap non contiene `8359245`, e il dettaglio restituisce HTTP 410: staging del campione come opportunità corrente **non dimostrato**. I termini applicabili richiedono review. |
| NAKED | La [pagina ufficiale](https://nakedcph.com/pages/career) usa Shopify e pubblica il ruolo HR nel corpo HTML; nessun `JobPosting` rilevato. Nessuna fonte preparata. |
| The Hub | **Escluso** per raccolta/ripubblicazione senza consenso: [robots](https://thehub.io/robots.txt) consente i percorsi generici salvo `/startups/joblistwidget/`, ma [termini §7](https://thehub.io/terms/) limitano visione e stampa all’uso personale non commerciale e vietano altre copie o riproduzioni senza consenso scritto. |
| JobTeaser | **Incerto**: [robots](https://www.jobteaser.com/robots.txt) consente `/*/job-search/*` ma vieta query string e altri percorsi; il [preambolo dei termini 11/2026](https://d1guu6n8gz71j.cloudfront.net/system/legal_files/383/original.pdf?1794566157=) vieta download automatico della totalità o parte quantitativamente sostanziale, senza definire qui la soglia applicabile. |

Lo staging mirato registrato ha eseguito 15 chiamate GET iniziali e almeno 16 GET inclusa una redirezione, letto 6.115.116 byte e impiegato 11,958 secondi nelle richieste, escluse le pause; i corpi delle risposte di errore non sono stati letti. Le precedenti esplorazioni non sono incluse: il costo complessivo della ricerca è **non dimostrato**. I file live restano in `.staging/`.
