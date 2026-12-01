# Workday — revisione del 1° dicembre 2026

## Verdetto di accesso

L’adattatore usa solo GET su sitemap dichiarate in `robots.txt` e pagine pubbliche di dettaglio con `JobPosting`, previa revisione del singolo tenant. I sei robots restituiscono 200, senza crawl delay dichiarato e senza una regola che vieti `/wday/cxs/`. L’assenza di un divieto robots non dimostra l’autorizzazione per l’endpoint JSON. Per quel percorso l’accesso resta **non dimostrato**. La sitemap Fidelity è dichiarata su un’altra origine, fuori dallo scope approvato. Le altre cinque sitemap indicate sotto sono sulla stessa origine e consentite dal relativo robots. Il gate resta chiuso per i tenant con revisione incerta.

Gli [Online Terms of Service Workday](https://www.workday.com/en-us/legal/site-terms.html) definiscono «Sites» nel preambolo, includendo `workday.com`, le pagine associate o che richiamano i termini, la Community e le Workday APIs. Il §2 vieta estrazione con robot, applicazioni senza consenso scritto e inosservanza di robots. I [Supplemental Terms §4 — Workday API Terms](https://www.workday.com/en-us/legal/site-terms.html) richiedono un accordo separato per le API offerte sui Sites. Che il percorso interno CXS sia un’API autorizzata per uso esterno è **non dimostrato**. L’[End User Agreement](https://www.workday.com/en-us/legal/end-user-agreement.html) §4.3 vieta automazione e scraping per il «Website», definito come `scoutrfp.com` e sottodomini. La [documentazione Career Sites](https://doc.workday.com/workday-education/en-us/course-manuals/recruiting-for-administrators/career-sites.html) distingue i siti esterni per candidati e descrive le inserzioni pubbliche.

| Tenant | Sitemap dichiarata esaminata | Verdetto per il tenant |
|---|---|---|
| [Lilly](https://lilly.wd115.myworkdayjobs.com/robots.txt) | `/CMP/siteMap.xml` | I [termini Lilly USA §§1, 2 e 4](https://www.lilly.com/terms-of-use) limitano l’uso e la riproduzione dei contenuti del sito definito al loro interno. Applicabilità al board CMP **non dimostrata**. |
| [Fidelity](https://fmr.wd1.myworkdayjobs.com/robots.txt) | `wd1.myworkdaysite.com/recruiting/fmr/FidelityCareers/siteMap.xml` | I [termini Fidelity Careers §§1 e 7](https://jobs.fidelity.com/media/5knbhrn3/fidelity-careers-sites-terms-of-use24944153.pdf) vietano crawl ed estrazione automatica dei Careers Sites. Applicabilità ai due host Workday **non dimostrata**. |
| [Logitech](https://logitech.wd5.myworkdayjobs.com/robots.txt) | `/Logitech/siteMap.xml` | I [termini Logitech, Your Use of the Website](https://www.logitech.com/en-gb/tos/terms) vietano l’automazione del sito e dei suoi servizi salvo consenso o indicizzazione. Applicabilità al board **non dimostrata**. |
| [Maersk](https://maersk.wd3.myworkdayjobs.com/robots.txt) | `/Maersk_Careers/siteMap.xml` | I [Digital Services User Terms §§1, 3.3(d), 3.5](https://terms.maersk.com/digital-services) restringono l’estrazione dai servizi digitali, incluso lo scraping. Applicabilità al board **non dimostrata**. |
| [Ferring](https://ferring.wd3.myworkdayjobs.com/robots.txt) | `/Ferring/siteMap.xml` | Il [processo di candidatura Ferring USA](https://ferringusa.com/join-us/your-application/application-process/) rimanda ai termini durante la candidatura. Termini applicabili alla lettura automatica del board globale **non dimostrati**. |
| [Airbus](https://ag.wd3.myworkdayjobs.com/robots.txt) | `/Airbus/siteMap.xml` | I [termini ACH, Intellectual Property](https://www.ach.airbus.com/en/terms-of-use) restringono l’estrazione dal sito ACH. L’[informativa recruiting Airbus](https://www.airbus.com/en/careers/candidate-privacy-statement) riguarda il trattamento dei dati dei candidati. Termini applicabili alla lettura automatica del board **non dimostrati**. |

## Replay e misure dei sei tenant

GET effettivi del 1° dicembre sulla prima colonna di link, un tentativo per host, con user agent identificato. Byte del corpo, secondi per richiesta senza code o attese di scansione. I sei corpi sono registrati in `tests/fixtures/workday-2026-12/robots.json`. Nessun GET di sitemap, dettagli o candidatura è stato effettuato per questo replay operativo. Con `enabled: false`, `collection_activation_hold: true` e `access_review: uncertain`, il replay della pipeline si arresta per tutti i tenant prima della raccolta. Lo stato del registro è quello di `main`; le configurazioni dei tenant mancanti sono state simulate in memoria.

| Tenant | GET robots | Byte robots | Secondi robots | Stage HR europei aperti |
|---|---:|---:|---:|---|
| Lilly | 1 | 267 | 0,474 | non dimostrato |
| Fidelity | 1 | 167 | 0,437 | non dimostrato |
| Logitech | 1 | 126 | 0,666 | non dimostrato |
| Maersk | 1 | 791 | 0,175 | non dimostrato |
| Ferring | 1 | 123 | 0,345 | non dimostrato |
| Airbus | 1 | 144 | 0,164 | non dimostrato |
| Totale | 6 | 1.618 | 2,261 | non dimostrato |

Il replay offline usa anche la cattura Maersk del 30 novembre (`Maersk_Careers/siteMap.xml`, 1.182 URL, 1.681.856 byte, SHA-256 `b16fdb5cfbd7c8fb4230439dac077b706e5c225b446fdac2d87240c53dcaabc8`). Il filtro ha selezionato zero URL in quella cattura. Il repository conserva un estratto di sette `<loc>` con il relativo test, mentre [la ricognizione danese](staging/danimarca-campione-20261130.json) documenta la cattura storica. L’assenza di annunci attuali, il recall del filtro, i tempi di una raccolta completa e le candidature v2 su tutti i tenant sono **non dimostrati**. La [cattura storica Airbus](staging/held-career-lots-20261124.json) riporta un risultato HR in FR con prova incompleta. Le prove positive di modulo v2 e le prove negative di redirect, login, robots e ID discordante usano pagine sintetiche.

### Comportamento e limiti del lettore

Il lettore percorre le pagine di un indice XML nello stesso board e limita la scoperta a 12 richieste, con tetto di 262 GET complessivi e gli eventuali limiti inferiori della fonte. Il client riusa lo user agent `PeoplePlacementBot`, il pacing minimo di 2 s, il crawl delay e il cooldown Workday su 429. Il filtro del titolo estratto dal percorso usa `search.hr_terms` e `search.placement_terms` del vocabolario comune, insieme ai segnali esistenti. Titoli generici come “Early Careers Program Intern” possono saltare il filtro se il percorso è privo di termini HR. Le assenze nella sitemap filtrata restano escluse dalle chiusure automatiche.

Il dettaglio richiede un `JobPosting` univoco. ID, paese e città provengono dal percorso della vacancy e dagli indirizzi strutturati. Il token del posting resta identico tra lingue dello stesso board. Per la prova v2, una CTA osservata conduce allo stesso board e allo stesso ID. L’unico GET al percorso di candidatura è soggetto a robots e budget e il modulo deve essere visibile e abilitato, con il titolo identificato. La prova non avanza per una pagina di login o un redirect. Vengono usati solo GET senza credenziali, compilazione o invio.

### Simulazione prima e dopo

Baseline di `main` `ccf4973`, catalogo del `2026-12-01T08:40:58.430290Z`. Conteggio a quell’ora di stage aperti e verificati v2 entro 48 ore. **1.343 → 1.343 ID, zero persi** rimettendo nel catalogo i sei replay in hold. Nessun record della baseline ha un URL sui sei tenant. Il confronto misura la conservazione con gate chiuso. L’effetto di un replay live su questi tenant è **non dimostrato**.

| Paesi | Aperti prima → dopo |
|---|---|
| AT, BE, CZ, DK | AT 2→2 · BE 5→5 · CZ 1→1 · DK 7→7 |
| FR, DE, HU, IT, LT, LU | FR 30→30 · DE 80→80 · HU 5→5 · IT 71→71 · LT 1→1 · LU 2→2 |
| NL, PL, PT, ES, CH, GB | NL 39→39 · PL 12→12 · PT 2→2 · ES 30→30 · CH 1→1 · GB 2→2 |
| BG, CY, EE, FI, GR, HR, IE, LV, MT, NO, RO, SE, SI, SK | 0→0 in ciascun paese |

## Candidati alla migrazione dal registro

Passaggio statico su tutti i 1.808 `universal-employer` del commit base. L’inventario Workday Common Crawl dei tre crawl documentati nel [rapporto ATS](ats-enterprise-2026-11.md) ha selezionato 25 fonti per corrispondenza esatta con datore o dominio. Le pagine ufficiali e le destinazioni dei link sono state consultate nell’indice anche a partire dalle evidenze del repository. Zero GET diretti per datore nella ricerca delle migrazioni. Copertura dei redirect e dei link sugli altri domini **non dimostrata**.

| ID fonte | Stato nel registro | Segnale Workday nella `career_url` |
|---|---|---|
| `auto-damen-shiprepair-harlingen` | Attiva | URL diretto `damen.wd3.myworkdayjobs.com/Damen_Careers` |
| `auto-huhtamaki` | Attiva | URL diretto `huhtamaki.wd103.myworkdayjobs.com/External` |
| `auto-vermilion-energy` | Disabilitata | URL diretto `vermilionenergy.wd5.myworkdayjobs.com/VEI_EXTERNAL` |
| `auto-damen` | Attiva | Link al board `Damen_Careers` sulla [pagina registrata](https://www.damen.com/companies/naval/career) |
| `auto-airbus-defence-and-space-gmbh` | Disabilitata | Link al board `Airbus` sulla [pagina registrata](https://www.airbus.com/en/careers) |
| `auto-air-liquide` | Disabilitata | Link al board `AirLiquideExternalCareer` sulla [pagina registrata](https://www.airliquide.com/fr) |
| `auto-arianegroup-gmbh` | Disabilitata | Link al board `EXTERNALALL` sulla [pagina registrata](https://www.ariane.group/de/karriere/) |
| `auto-essity-italy` | Disabilitata | Link al board `Job_opportunities` nella [pagina olandese registrata](https://www.essity.nl/werken-bij-essity-in-nederland/vacatures/?country=NLD). Va confermato lo scope del datore. |

Altri quattro collegamenti portano a funzioni per i candidati. Il board pubblico nei percorsi registrati resta **non dimostrato** per [Accenture](https://www.accenture.com/de-de/careers) (`auto-accenture-dienstleistungen-gmbh`, attiva), [Infobip](https://www.infobip.com/careers) (`auto-infobip`, disabilitata), [Vanderlande](https://careers.vanderlande.com) (`auto-vanderlande-industries`, disabilitata) e [Miele](https://career.miele.nl/) (`auto-miele-nederland-b-v`, disabilitata).

Per gli otto candidati il tetto di discovery è 16 GET sui percorsi registrati (robots e pagina, acquisendo `Location` senza seguire il redirect, oppure href). Nella raccolta settimanale futura, robots e sitemap costano fino a due GET di preflight per board e il replay può usare fino a 12 GET per fonte secondo AGENTS.md. Byte, durata in produzione, risparmio rispetto al crawler generico e numero degli altri candidati sono **non dimostrati**. I due record Damen convergono sul board di gruppo e richiedono controllo dello scope e deduplica delle letture. Nessuna migrazione o attivazione in questa PR.

## Proposta per il maintainer

- Tenere tutti e sei in hold. Verificare per primi Airbus e Lilly dopo aver risolto lo scope dei termini: Airbus ha un precedente FR e Lilly ha uno slug HR in IE nella [ricognizione separata](https://github.com/nightlydeveloper8/eu-hr-internships/pull/164). Promuovere a candidati all’attivazione solo dopo replay live con evidenza di stage europeo, verifica di budget e revisione del maintainer. Logitech richiede particolare attenzione allo storico 429. Fidelity richiede una decisione esplicita sul secondo host della sitemap e robots per quel percorso.
- Dopo che l’adattatore è in produzione, estendere `weekly_discovery` per riconoscere board Workday da URL, redirect o href di prima parte. Deduplicare il preflight per tenant e board, verificare accesso, proprietà e scope della fonte, poi mantenere ID, alias e stato di attivazione nel replay prima/dopo. Applicare i tetti settimanali 40/20, il budget di 12 GET per replay e le soglie e il rientro già previsti. Lasciare in hold i percorsi incerti e quelli che richiedono un’origine aggiuntiva.
