# Inventario dei datori GBS dell’Europa centro-orientale

Ricognizione del 4 dicembre 2026 a partire da `main` `6a5882f`. Gli elenchi istituzionali servono a trovare datori per la scoperta settimanale. L’appartenenza a un’associazione e la presenza di una pagina careers non attestano stage aperti, sede dello stage, idoneità studentesca o inglese come lingua di lavoro.

## Accesso agli elenchi

Ogni percorso è stato controllato prima di leggerne l’HTML. Le righe di robots sono numerate a partire dalla prima riga della risposta. Le pagine legali indicizzate sono state consultate separatamente e non sono state usate per recuperare elenchi bloccati.

| Paese e fonte | Robots e percorso esaminato | Termini e risultato |
|---|---|---|
| PL · ABSL Polska | `/pl/membership/members`. [Robots](https://absl.pl/robots.txt) HTTP 302 sullo stesso host verso [`/en/robots.txt`](https://absl.pl/en/robots.txt), HTTP 404. | Bloccato prima dell’elenco. Nessuna clausola sulla raccolta automatizzata trovata nell’informativa indicizzata. [Privacy ABSL](https://absl.pl/storage/app/media/ABSL%20Polityka%20Prywatno%C5%9Bci%20ABSL%202020.pdf) |
| CZ · ABSL Czech Republic | `/our-members/` consentito. L3 `User-agent: *`, L4 `Disallow:` vuoto. [Robots](https://absl.cz/robots.txt) | Nessuna clausola su scraping o riuso trovata nella pagina legale e nei link della home. Letti fondatori, ordinari e supporting. [Privacy Policy](https://absl.cz/privacy-policy/) |
| RO · ABSL Romania | `/members/` consentito. L1 `User-agent: *`, L2 `Disallow: /wpfd_file/` non corrisponde. [Robots](https://www.absl.ro/robots.txt) | Cloudflare JavaScript Detections sulla pagina informativa. Nessuna clausola trovata prima di interrompere l’audit. Elenco non richiesto. [Become a member](https://www.absl.ro/become-a-member/) |
| BG · AIBEST | `/full-members` consentito. L1 `User-Agent: *`, per esempio L5 `Disallow: /header` e L7 `Disallow: /footer`. Nessun divieto della serie corrisponde a `/full-members`. [Robots](https://aibest.org/robots.txt) | Nessuna clausola su scraping o riuso trovata nei link di Services e nella Cookie policy. Letti i Full Members. [Services](https://aibest.org/services), [Cookie policy](https://aibest.org/cookie-policy) |
| HU · ABSL Hungary (HOA) | `/absl-hungary-members/` consentito. L3 `User-agent: *`, L4 `Disallow:` vuoto. [Robots](https://absl.hu/robots.txt) | Nessuna clausola su scraping o riuso trovata nei link legali di Join us. Letti i membri ordinari. [Join us](https://absl.hu/become-a-member/) |
| LT · Invest Lithuania | `/gbs-and-ict-sector-overview-2026/` consentito. L1 `User-agent: *`, L2, L4 e L5 escludono `/wp-admin/`, `/?attachment_id=` e `/dev/`. [Robots](https://investlithuania.com/robots.txt) | Il §9 dell’informativa richiede un permesso scritto per copia, riproduzione e collegamenti al materiale dei siti dell’ente. Rilevato anche Cloudflare JavaScript Detections sulla home. Elenco non richiesto. [Privacy notice](https://investlithuania.com/privacy-policy/) |
| SK · Business Service Center Forum | Il robots AmCham ha risposto 404. Il sito ufficiale del forum consente `/members/` e i profili. L1 `User-agent: *`, L2 `Disallow: /wp-admin/`. [Robots BSCF](https://www.bscf.eu/robots.txt), [robots AmCham](https://amcham.sk/robots.txt) | Nessuna clausola specifica su scraping o riuso di dati fattuali trovata nella pagina legale. Il footer reca la riserva generale dei diritti. Letti i membri e un campione di profili. [Privacy policy](https://www.bscf.eu/privacy-policy/) |
| LV · ABSL Latvia | `/biedri/` consentito. L6 `User-agent: *`, L7 `Crawl-delay: 10`, nessun divieto per il percorso. [Robots](https://www.absl-latvia.lv/robots.txt) | Nessuna clausola su scraping o riuso trovata nei link della pagina Membership. La lista è un’unica immagine senza nomi testuali nel markup. [Membership](https://www.absl-latvia.lv/biedri-1) |
| EE · Invest in Estonia | `/business-opportunities/business-services/case-studies/` consentito. L1 `User-agent: *`, L2 `Disallow: /wp-admin/`. [Robots](https://investinestonia.com/robots.txt) | I termini limitano la riproduzione al perimetro dell’avviso di copyright. Rilevato anche Cloudflare JavaScript Detections sulla home. Casi aziendali non richiesti. [Terms & Conditions](https://investinestonia.com/terms-and-conditions/) |

- Nel markup ceco 70 delle 97 voci erano prive di sito del datore. Per le griglie BG e HU, quando mancava un nome testuale si è usato il nome del file logo o il dominio pubblicato nel markup, indicati in `nome_da`. Una voce HU rimandava a un sito individuale ed è stata omessa. Nessun logo è stato scaricato.
- Per SK il markup esponeva 43 riquadri, 41 con un’identità testuale riconoscibile. Per i datori nuovi, dove il budget lo consentiva, il profilo poteva fornire sito e località esplicita. Per LV l’immagine non è stata scaricata. SI e HR restano fuori dalle sorgenti di questa ricognizione.
- Per i datori già censiti il registro è stato interrogato per nome, alias e dominio. Le careers già registrate sono segnali di inventario. Per i nuovi si sono usati al massimo tre GET per la risoluzione sul sito del datore, incluso robots. I collegamenti esterni espliciti del sito ufficiale sono stati registrati senza visitarli. Nessun motore di ricerca è stato usato per i datori.

## Risultati misurati

**251 voci** in quattro elenchi con nomi leggibili, **61 righe candidate**, **56 host** in coda e **40 nuovi datori** in hold. Costo complessivo registrato **357 GET su 400**, **37 223 688 byte** e **276,39 s** nelle richieste. La fase di inventario ha richiesto 715,34 s a orologio, incluse le pause. I GET coprono le fasi dello script, inclusi robots, redirect e risposte fallite.

| Paese | Membri letti | Già presenti | Nuovi con careers | ATS delle righe candidate | Esclusi | Datori bloccati | Careers non trovata | GET elenco + datori | Byte | Secondi HTTP |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| PL | 0 | 0 | 0 | — | 0 | 0 | 0 | 2 + 0 | 22 335 | 1,05 |
| CZ | 97 | 6 | 4 | altro 9 | 2 | 11 | 75 | 4 + 46 | 5 475 385 | 38,42 |
| RO | 0 | 0 | 0 | — | 0 | 0 | 0 | 2 + 0 | 158 576 | 0,79 |
| BG | 56 | 7 | 15 | altro 19, successfactors 2, workday 1 | 0 | 34 | 0 | 4 + 102 | 12 865 224 | 100,59 |
| HU | 57 | 5 | 16 | altro 20, oracle-hcm 1 | 1 | 35 | 0 | 3 + 102 | 10 717 786 | 78,81 |
| LT | 0 | 0 | 0 | — | 0 | 0 | 0 | 2 + 0 | 193 866 | 0,61 |
| SK | 41 | 8 | 6 | altro 9 | 4 | 20 | 8 | 30 + 54 | 7 557 194 | 53,77 |
| LV | 0 | 0 | 0 | — | 0 | 0 | 0 | 4 + 0 | 117 775 | 1,33 |
| EE | 0 | 0 | 0 | — | 0 | 0 | 0 | 2 + 0 | 115 547 | 1,00 |

Le statistiche dei datori escludono le cinque righe di blocco a livello di elenco. Un datore nuovo che ricorre in più paesi può comparire in più righe nazionali.

| Paese | Motivi di esclusione | Motivi di blocco dei datori |
|---|---|---|
| CZ | host escluso 2 | challenge/login 1, challenge/login su robots 1, robots HTTP 301 3, robots HTTP 404 1, robots HTTP 429 1, robots illeggibile 4 |
| BG | — | HTTP 403 1, challenge/login 6, challenge/login su robots 3, errore GET 1, quota GET 6, robots HTTP 301 3, robots HTTP 302 1, robots HTTP 403 4, robots HTTP 429 1, robots HTTP 503 1, robots illeggibile 7 |
| HU | host escluso 1 | La home rimanda a un host non attestato 1, challenge/login 4, challenge/login su robots 4, errore GET 1, quota GET 12, robots HTTP 301 7, robots HTTP 302 1, robots HTTP 404 1, robots HTTP 429 1, robots illeggibile 3 |
| SK | Workday wd3 in hold 4 | challenge/login 1, challenge/login su robots 1, quota GET 12, robots HTTP 301 1, robots HTTP 403 3, robots illeggibile 2 |

Il [JSON di staging](staging/cee-member-candidates-2026-12-04.json) conserva per paese misure, motivi e riferimenti di accesso. Il [CSV](staging/cee-member-candidates-2026-12-04.csv) contiene una riga per voce estratta e una riga per ogni elenco bloccato. `gia_presente` identifica un datore nel registro iniziale. `id_in_hold` collega le voci allo stesso nuovo datore quando ricorre in più elenchi.

## Coda settimanale e verifica

Gli host con stato `candidato` alimentano `part_a` nello stesso formato dell’inventario settimanale esistente. `part_a` passa un’indicazione di piattaforma, senza creare un modello fonte con termini rivisti. I tenant Workday restano soggetti alla corsia prevista dal collector. I nuovi datori hanno `collection_activation_hold: true` e `source_ids: []`. Qualsiasi avanzamento richiede revisione dei termini e un adattatore con la prova prevista dalla discovery. Prima di attivare un nuovo datore in hold serve una modifica autorizzata. Il replay e il tetto settimanale restano a carico della discovery.

Python 3.12 ha superato 703 test, inclusi undici casi per questa ricognizione. Node ha superato 61 test e la valutazione ha classificato correttamente tutti i 217 esempi. Copertura aziendale, build, anteprima locale, validazione del catalogo e metrica paese eseguite. Le prove del collector sono su fixture. Nessun replay live di annunci.

Due comandi di provisioning hanno conservato 400 fonti attive su 2 121. Il catalogo conserva 1 406 ID, zero persi, 614 stage aperti verificati, 34 candidature dirette verificate e 384 Lead di tipo internship prima e dopo, misurati alla data del catalogo. PL 15/0/10, HU 6/0/1, CZ 1/0/1, LT 1/0/0. RO, BG, SK, LV, EE, SI e HR 0/0/0.

## Riesecuzione

```sh
python3 -m scripts.cee_member_discovery --date 2026-12-04 --session .staging/cee-2026-12-04 --audit-only
python3 -m scripts.cee_member_discovery --date 2026-12-04 --session .staging/cee-2026-12-04 --lists-only
python3 -m scripts.cee_member_discovery --date 2026-12-04 --session .staging/cee-2026-12-04 --write-companies
```

Per una nuova ricognizione usare una data e una cartella di sessione nuove. Prima di leggere un elenco aggiunto o cambiato, aggiornare la revisione dei termini e il selettore del markup in `data/cee-member-lists.json`. `--offline` usa le sole risposte della sessione, senza GET. Per rigenerare il confronto «già presente» usare `--companies` con una copia del registro di partenza. I corpi HTML e il registro delle richieste rimangono nella cartella locale ignorata da Git.

Azione richiesta al maintainer. Rivedere l’inventario, gli abbinamenti ricavati dai loghi e gli host prioritari per la revisione dei termini. La PR consegna la preparazione in hold.

## Ripresa del 4 dicembre — robots RFC 9309

Con la precisazione approvata dal maintainer il controllo segue fino a cinque redirect, anche cross-host, applicando le esclusioni prima della richiesta. HTTP 4xx diverso da 401, 403 e 429 è senza restrizioni robots; 401, 403, 429, 5xx, timeout e challenge arrestano la lettura. I termini restano invariati. Gli scanner con vincoli di host più stretti conservano tali vincoli; in particolare il preflight sitemap non amplia automaticamente lo scope dei redirect. Lo status e la decisione dei robots 4xx sono nel JSON di staging.

ABSL Polska: robots 302 sullo stesso host e 404 finale; riletti home e [informativa collegata](https://absl.pl/pl/about/privacy-policy), senza divieto esplicito individuato nel testo esaminato. La pagina [membri](https://absl.pl/pl/membership/members) dichiara che pubblica soltanto i loghi autorizzati: non è un elenco completo. I nomi sono gli attributi alt nel markup, senza scaricare loghi.

| Paese | Membri prima → dopo | Candidati prima → dopo | Nuovi in hold prima → dopo | Bloccati prima → dopo |
|---|---:|---:|---:|---:|
| PL | 0 → 290 | 0 → 49 | 0 → 26 | 0 → 196 |
| CZ | 97 → 97 | 9 → 9 | 4 → 4 | 11 → 10 |
| BG | 56 → 56 | 22 → 22 | 15 → 15 | 34 → 30 |
| HU | 57 → 57 | 21 → 24 | 16 → 20 | 35 → 25 |
| SK | 41 → 41 | 9 → 12 | 6 → 9 | 20 → 15 |

Costo della sola ripresa: **395 GET, 30,348,697 byte e 180.137 s HTTP**; il precedente inventario usava 357 GET separati. La sessione conserva le risposte locali e include robots, redirect, errori e letture ATS. La ricognizione PL ha consumato 150 GET, lasciando 172 righe ferme per quota. I riesami mirati CZ/BG/HU/SK coprono 48 righe precedentemente fermate per redirect, 404 o quota; i limiti per datore e i blocchi continuano a produrre risultati parziali.

### Segnali di fornitori per le righe «altro»

Conteggio per datore distinto tra 93 datori candidati classificati «altro»; i segnali sono desunti da link, widget o marcatori nell’HTML disponibile e possono sovrapporsi. I segnali Workday includono un link a un tenant wd3 in hold; il link al portale Jobs.cz è escluso. Nessuno dei due è stato visitato né viene ammesso alla coda. 21 datori non avevano HTML della careers leggibile; per 53 altri l’HTML non ha fornito un segnale riconoscibile.

| Fornitore o destinazione osservata | Datori | Esempio di prova sulla pagina ufficiale |
|---|---:|---|
| jobs.cz (portale escluso) | 1 | [University of New York in Prague, s.r.o.](https://www.unyp.cz/jobs-at-unyp/) |
| oracle-hcm | 2 | [EXL](https://www.exlservice.com/careers) |
| phenom | 2 | [Cisco](https://careers.cisco.com/global/en/home) |
| recruitee | 2 | [Accedia](https://accedia.com/careers/job-openings) |
| successfactors | 5 | [Colgate-Palmolive](https://jobs.colgate.com/) |
| workday | 7 | [Accenture](https://www.accenture.com/de-de/careers) |

Non è stato creato alcun adattatore. I link osservati non attestano né la disponibilità degli stage né l’autorizzazione alla raccolta dal fornitore. I nuovi datori restano in hold senza fonti; occorrono revisione dei termini e prova dell’adattatore prima di un’eventuale attivazione.

Le misure storiche e i risultati del primo inventario sopra restano conservati. La copertura territoriale e l’elenco ABSL non sono completi.

Durante la preparazione `main` è avanzato al commit dati `48bf7a1`: catalogo 1.407 ID, 611 stage aperti verificati, 35 candidature dirette e 388 lead internship alla data del catalogo. La PR non modifica il catalogo; non è una misura post-merge. Nel nuovo snapshot PL è 14/0/11, CZ 1/0/1, HU 6/0/1, BG e SK 0/0/0 (stage/candidature/lead).

Correzione offline: sette robots 403 prima classificati consentiti sono ora bloccati; le sette righe erano già bloccate per motivi successivi e ora riportano robots 403. Le careers Nokia e HEINEKEN, già censite ma con robots 403 nella verifica ATS, escono dai candidati e dalla coda. Nessuna nuova GET; 100 host restano in `part_a`.

## Ripresa ABSL Polska — limite di 600 GET

Ripresi soltanto i 172 membri PL rimasti al precedente limite: 163 esaminati e 9 ancora non esaminati al raggiungimento del budget. Le nove righe sono Volvo, Volvo Cars, Wella, WNS, Xceedance, żabka, ZF, Zimmer Biomet e Zoetis; l'ultima richiesta del budget può riguardare un tentativo non completato. La sessione locale `.staging/cee-poland-resume-20261204/requests.json` contiene le risposte e gli errori; nessun nuovo elenco è stato acquisito. L'elenco ABSL rimane parziale perché include soltanto i loghi autorizzati.

| Esito della ripresa | Righe |
|---|---:|
| Esaminate | 163 |
| Già presenti, anche se escluse | 4 |
| Nuovi datori con careers, in hold | 65 |
| Candidati con careers (nuovi e già presenti) | 68 |
| Bloccati | 70 |
| Careers non trovata | 23 |
| Esclusi | 2 |
| Ancora non esaminati | 9 |

Tra i 68 candidati della ripresa, 66 sono classificati `altro` e 2 Traffit; nessun segnale riconosciuto per Workday, SuccessFactors, Greenhouse, Lever, Teamtailor, Recruitee, Personio, Oracle HCM o Phenom. `altro` significa che l'HTML o il link esaminato non identifica uno di questi ATS: non prova che il datore non lo usi. La classificazione non equivale a verifica dei termini né a disponibilità di stage.

Dei 70 blocchi: 19 challenge/login, 10 limite per datore, 15 redirect non risolti o host non attestato, 6 DNS, 7 timeout, 7 errori TLS, 4 HTTP 403, 1 robots HTTP 202 e 1 identità ambigua. Le due esclusioni sono KION Group, già censito con Workday wd3 in hold, e un link LinkedIn escluso. I 23 senza careers sono limitati ai percorsi esplorati. `rockwell` espone nel markup un link a google.com: l'abbinamento automatico a Google è stato rimosso e la riga richiede verifica. Ingka è ricondotta all'alias Ingka Group già censito; nessun datore duplicato è stato aggiunto per KION o Ingka.

Nel complesso delle righe polacche dello staging, i candidati con ATS già presente in produzione e cluster Workday non wd3, tutti individuati nella ricognizione precedente, sono [Hitachi (wd1)](https://hitachi.wd1.myworkdayjobs.com/hitachi), [HP Inc (wd5)](https://hp.wd5.myworkdayjobs.com/ExternalCareerSite) e [Stryker (wd1)](https://stryker.wd1.myworkdayjobs.com/StrykerCareers). La ripresa non ne ha aggiunti altri. Il supporto tecnico dell'ATS non costituisce approvazione della fonte: restano da verificare termini, accessibilità corrente e requisiti della discovery; nessuna attivazione è stata autorizzata.

Misure della sola ripresa: **600 GET, 40.509.610 byte, 367,059 s HTTP e circa 17 min 42 s a orologio**, inclusa una breve interruzione per rafforzare il controllo robots dell'host careers. Massimo osservato 5 GET per datore, inclusi robots e redirect. Nessun replay live di annunci. Le 65 nuove anagrafiche hanno `collection_activation_hold: true` e `source_ids: []`; la coda `part_a` passa da 100 a 166 host. Due provisioning consecutivi sono identici e mantengono **389 fonti attive**. La suite offline della §7, la validazione catalogo e la metrica paese sono state eseguite; i file del bot prodotti dal controllo di copertura sono stati ripristinati.

Prossimo passo: rivedere le nove righe rimaste, l'identità di rockwell e i segnali ATS con un'eventuale nuova autorizzazione e un budget distinto; la presente ripresa si ferma qui.

## Rilevazione ATS nelle careers candidate — 4 dicembre 2026

Sono state esaminate tutte le 175 righe `candidato` che prima indicavano `altro`, senza motori di ricerca e senza replay. Sono state lette le careers censite e, dove consentito e possibile entro il limite, un collegamento pertinente sulla stessa origine. Robots, redirect e tentativi falliti sono compresi nel budget. Le prove sono in `prova_ats` nel [JSON di staging](staging/cee-member-candidates-2026-12-04.json); URL e snippet sono segnali, non attestazioni di disponibilità o autorizzazione alla raccolta. I corpi e il registro delle richieste sono locali in `.staging/cee-ats-detection-20261204/`.

**382 GET**, **46.044.991 byte**, **211,520 secondi HTTP**; massimo osservato 3 GET per datore, nessun accesso a wd3, host esclusi o portali nazionali. Il tempo complessivo a orologio non è stato misurato in modo affidabile attraverso le riprese. In 48 righe, relative a 42 datori distinti, è stato individuato un segnale riconoscibile; 102 righe non mostravano segnali riconoscibili, 4 mostravano JobPosting senza ATS identificabile, 15 erano bloccate, 2 avevano segnali multipli, 1 rinviava a un host esterno non visitato e 3 avevano soltanto segnali non conclusivi. Cookie iCIMS di AON, informativa iCIMS di MSA e chatbot Phenom di Mondelēz non sono stati sufficienti a classificare l'ATS. `altro` non significa assenza di ATS. Phenom indica la piattaforma della pagina osservata e non prova l'eventuale sistema sottostante.

Conteggi per datore distinto all'interno di ciascun paese; uno stesso datore può comparire in più paesi.

| Paese | ATS | Prima | Dopo |
|---|---|---:|---:|
| BG | altro | 18 | 13 |
| BG | oracle-hcm | 0 | 1 |
| BG | phenom | 0 | 1 |
| BG | recruitee | 0 | 1 |
| BG | successfactors | 2 | 3 |
| BG | workday | 1 | 2 |
| CZ | altro | 9 | 9 |
| HU | altro | 23 | 13 |
| HU | greenhouse | 0 | 1 |
| HU | oracle-hcm | 1 | 1 |
| HU | phenom | 0 | 3 |
| HU | recruitee | 0 | 1 |
| HU | successfactors | 0 | 3 |
| HU | workday | 0 | 2 |
| PL | altro | 112 | 83 |
| PL | eightfold | 0 | 1 |
| PL | erecruiter | 0 | 2 |
| PL | oracle-hcm | 0 | 2 |
| PL | phenom | 0 | 3 |
| PL | successfactors | 0 | 9 |
| PL | teamtailor | 0 | 1 |
| PL | traffit | 2 | 3 |
| PL | workday | 3 | 13 |
| SK | altro | 12 | 8 |
| SK | oracle-hcm | 0 | 1 |
| SK | workday | 0 | 3 |

Le seguenti righe sono state riclassificate verso piattaforme con un adattatore o una modalità pubblica già presente in produzione; per Workday è mostrato il cluster non wd3. La presenza di un adattatore non dimostra che il singolo percorso sia compatibile o autorizzato: SuccessFactors richiede in particolare la verifica del percorso RMK, e Phenom quella del layout. Le prove complete sono nello staging.

| Paese | Datore | Piattaforma | Prova sulla careers |
|---|---|---|---|
| PL | Accenture | workday (wd103) | [pagina](https://www.accenture.com/de-de/careers) |
| PL | Atos | successfactors | [pagina](https://jobs.atos.net/) |
| PL | baxter | workday (wd1) | [pagina](https://jobs.baxter.com/en) |
| PL | Cisco | phenom | [pagina](https://careers.cisco.com/global/en/home) |
| PL | Colgate-Palmolive | successfactors | [pagina](https://jobs.colgate.com/) |
| PL | Danish Crown | successfactors | [pagina](https://jobs.danishcrown.com/) |
| PL | FlintGroup | successfactors | [pagina](https://careers.flintgrp.com/) |
| PL | Genpact | workday (wd108) | [pagina](https://www.genpact.com/careers) |
| PL | IAG | workday (wd103) | [pagina](https://www.iairgroup.com/people-and-careers/careers/) |
| PL | JTI | successfactors | [pagina](https://jobs.jti.com/) |
| PL | Kemira | successfactors | [pagina](https://www.kemira.com/careers/) |
| PL | Leo | successfactors | [pagina](https://jobs.leo-pharma.com/) |
| PL | Metsa | workday (wd103) | [pagina](https://www.metsagroup.com/careers/) |
| PL | moderna | workday (wd1) | [pagina](https://www.modernatx.com/careers/life-at-moderna) |
| PL | onwelo | teamtailor | [pagina](https://kariera.onwelo.com/) |
| PL | orange | phenom | [pagina](https://orange.jobs/fr/fr?footerlink=true) |
| PL | Phinia | workday (wd5) | [pagina](https://www.phinia.com/careers) |
| PL | Qiagen | workday (wd502) | [pagina](https://www.qiagen.com/nl/careers) |
| PL | Roche | phenom | [pagina](https://careers.roche.com/global/en/why-join-us) |
| PL | Schaeffler | successfactors | [pagina](https://jobs.schaeffler.com/) |
| PL | Solventum | workday (wd1) | [pagina](https://www.solventum.com/en-us/home/our-company/careers/) |
| PL | Sonova Warsaw Service Center | successfactors | [pagina](https://www.sonova.com/careers/) |
| PL | Sony Pictures | workday (wd1) | [pagina](https://www.sonypicturesjobs.com/job/culver-city/lead-engineer-identity-management/22978/87651826448) |
| BG | Accedia | recruitee | [pagina](https://accedia.com/careers/job-openings) |
| BG | accenture.com | workday (wd103) | [pagina](https://www.accenture.com/de-de/careers) |
| BG | atos | successfactors | [pagina](https://jobs.atos.net/) |
| BG | Thermo Fisher Scient | phenom | [pagina](https://jobs.thermofisher.com/global/en) |
| HU | AGCO | successfactors | [pagina](https://careers.agcocorp.com/) |
| HU | Ecolab | phenom | [pagina](https://jobs.ecolab.com/global/en) |
| HU | Genpact | workday (wd108) | [pagina](https://www.genpact.com/careers) |
| HU | Grundfos | successfactors | [pagina](https://www.grundfos.com/it/about-us/careers) |
| HU | One Mobility Group | recruitee | [pagina](https://www.onemobility-group.com/careers/) |
| HU | roche | phenom | [pagina](https://careers.roche.com/global/en/why-join-us) |
| HU | spsglobal.com | greenhouse | [pagina](https://www.spsglobal.com/en/careers) |
| HU | thermofisher.com | phenom | [pagina](https://jobs.thermofisher.com/global/en) |
| HU | Trivium Packaging Colour | successfactors | [pagina](https://careers.triviumpackaging.com) |
| HU | Unisys | workday (wd5) | [pagina](https://www.unisys.com/careers/) |
| SK | Accenture | workday (wd103) | [pagina](https://www.accenture.com/de-de/careers) |
| SK | Clarios | workday (wd5) | [pagina](https://www.clarios.com/careers) |
| SK | Johnson Controls | workday (wd5) | [pagina](https://jobs.johnsoncontrols.com/) |

La coda `part_a` conserva 166 host: 42 indicazioni di piattaforma cambiate, nessun host aggiunto o rimosso. I datori già in hold rimangono in hold; nessuna fonte o configurazione attiva è stata aggiunta. Due provisioning consecutivi sono identici e mantengono 389 fonti attive. Il catalogo è invariato rispetto alla base: 1.408 ID, nessuno perso; 611 stage verificati, 35 candidature dirette e 402 lead nel conteggio dell'audit offline, alla data del catalogo. Non sono nuove misure live.

Verifiche: Python 3.12, 725 test; Node, 61 test; valutazione, 217 esempi e zero errori; copertura, build, anteprima locale HTTP 200, validazione e metrica paese. I file bot generati dalla copertura sono stati ripristinati. La prima esecuzione con Python 3.9 ha prodotto 3 fallimenti e 8 errori; la suite con il runtime 3.12 della CI è passata. Nessun replay live o attivazione. Prossimo passo: revisione dei termini e del percorso pubblico delle piattaforme individuate prima di qualunque eventuale proposta separata.
