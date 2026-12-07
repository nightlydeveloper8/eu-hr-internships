# Pilota agenzie PL, CZ, SK, HU, RO e BG — 7 dicembre 2026

Riapertura limitata alla preparazione. Su 12 siti nazionali esaminati, **0 ammessi, 3 esclusi e 9 incerti**. Due delle esclusioni, Grafton CZ e SK, erano già nel registro della discovery e sono state riconfermate. Il [registro di attivazione](staging/agenzie-est-activation-20261207.json) ha quindi una lista di fonti vuota.

## Verifica di accesso e formato

Data comune per robots, termini e formato: **2026-12-07**, ora Europe/Amsterdam. Le verifiche dirette sono state fatte con `PeoplePlacementBot/1.0`, almeno 2 s dalla risposta precedente sullo stesso sito, massimo 4 tentativi per sito, redirect inclusi. Le decisioni robots seguono RFC 9309 e §4 di [AGENTS.md](../AGENTS.md). Sono stati confrontati i percorsi pubblici, senza seguire i link di candidatura o accedere alle aree riservate. I rinvii delle sitemap Manpower avrebbero superato il tetto di GET e sono rimasti non seguiti.

| Agenzia | Robots e formato | Termini e decisione | GET HTTP, byte, s |
|---|---|---|---:|
| Antal PL | [Robots](https://antal.pl/robots.txt) 200: dichiara `/sitemap.xml`, vieta `/szukaj?q=`. Formato degli annunci non verificato. | **Incerto.** [Regulamin](https://antal.pl/regulamin), sezione «WARUNKI KORZYSTANIA», nell'indice web vieta usi illeciti e contenuti falsi. La lettura diretta ha dato 403 con challenge. Accesso interrotto. | 2, 3.183, 0,334 |
| Gi Group PL | [Robots](https://pl.gigroup.com/robots.txt) 200, nessuna sitemap dichiarata. [Elenco pubblico](https://pl.gigroup.com/oferty-pracy/) con link HTML `/szczegoly-oferty-pracy/` e ID numerici. JobPosting non presente nell'elenco, dettaglio non letto. | **Incerto** per il sito pubblico. Il [Regulamin](https://pl.gigroup.com/regulamin/) collegato dalla bacheca definisce `pl.mygigroup.com` come portale (§1.1). §8.1 vieta estrazione e riuso e §8.2 limita l'uso personale. Il portale MyGiGroup resta escluso. Da chiarire l'applicabilità alle schede pubbliche con gli stessi ID. | 3, 493.806, 1,096 |
| Gi Group CZ | [Robots](https://cz.gigroup.com/robots.txt) 200, nessuna sitemap dichiarata. [Elenco pubblico](https://cz.gigroup.com/nabidky-prace/) con link HTML `/podrobnosti-nabidky-zamestnani/`. Nessun JobPosting nell'elenco. | **Incerto.** Il footer rimanda all'[informativa locale](https://cz.gigroup.com/ochrana-osobnich-udaju/), che identifica il titolare del trattamento. Termini della bacheca e markup dei dettagli da verificare. La clausola Grafton CZ riguarda il suo dominio. | 4, 564.091, 2,591 |
| Gi Group RO | [Robots](https://ro.gigroup.com/robots.txt) 200, nessuna sitemap dichiarata. [Elenco pubblico](https://ro.gigroup.com/oferta-noastra-de-locuri-de-munca/) con link HTML `/job-detail/`. Nessun JobPosting nell'elenco. | **Incerto.** L'[informativa collegata](https://ro.gigroup.com/confidentialitate-candidati/) descrive il trattamento dei dati dei candidati. Termini della bacheca e markup dei dettagli da verificare. | 4, 578.640, 0,994 |
| Grafton CZ | [Robots](https://www.grafton.cz/robots.txt) 200, dichiara `/grafton_cz/sitemap.xml`. Sitemap non letta dopo la verifica dei termini. | **Escluso, già registrato.** [Termini §4.3](https://www.grafton.cz/cs/vseobecne-podminky): «Automatizovaný sběr informací z Webové stránky je zakázán». Il §4.2 limita anche il download e la copia. | 2, 15.447, 0,671 |
| Grafton SK | [Robots](https://www.grafton.sk/robots.txt) 200, dichiara `/grafton_sk/sitemap.xml`. Sitemap non letta dopo la verifica dei termini. | **Escluso, già registrato.** [Termini §4.3](https://www.grafton.sk/sk/podmienky): «Automatizovaný zber informácií z Webovej stránky je zakázaný». Il §4.2 limita anche il download e la copia. | 2, 15.245, 0,761 |
| Manpower BG | [Robots](https://www.manpower.bg/robots.txt) 200. La sitemap dichiarata `/sitemap.xml` rimanda a `/bg/sitemap.xml` (301). In [home](https://www.manpower.bg/bg) c'è l'elenco HTML e un link «Стажант Подбор на Персонал» a Sofia. | **Incerto.** L'[informativa del footer](https://www.manpower.bg/bg/pravila-za-poveritelnost) riguarda i dati personali e l'accesso ai servizi. Termini della bacheca, sitemap di destinazione e dettaglio JobPosting da verificare. | 4, 42.040, 0,666 |
| Manpower HU | [Robots](https://www.manpower.hu/robots.txt) 200. La sitemap dichiarata `/sitemap.xml` rimanda a `/hu/sitemap.xml` (301). Link a dettagli HTML osservati in [home](https://www.manpower.hu/hu), senza JobPosting in quella pagina. | **Incerto.** L'[informativa del footer](https://www.manpower.hu/hu/adatkezeles) copre i dati dei visitatori e le tecnologie di tracciamento. Termini della bacheca, sitemap di destinazione e dettagli da verificare. | 4, 53.791, 0,839 |
| Manpower PL | [Robots](https://www.manpower.pl/robots.txt) 200, dichiara `/sitemap.xml`. Sitemap e dettagli non letti dopo la verifica dei termini. | **Escluso.** Il [regolamento del servizio §3.7](https://www.manpower.pl/pl/regulamin-serwisu) riserva l'accesso «wyłącznie na własny użytek osobisty» (solo uso personale). Il §4 comprende le offerte pubbliche. La decisione riguarda questo sito e il servizio Experis PL coperto dallo stesso regolamento. | 2, 531.459, 1,578 |
| Randstad HU | [Robots](https://www.randstad.hu/robots.txt) 200, esclude `/*/apply/`. [Indice XML](https://www.randstad.hu/sitemaps/sitemap.xml) 200, elenca le sitemap dei dettagli `hu` ed `en`, con feed interni ed esterni. | **Incerto.** L'[avviso del footer](https://www.randstad.hu/adatvedelmi-nyilatkozat/) è un'informativa per candidati, partner e visitatori. Termini del sito pubblico e JobPosting nei dettagli da verificare. | 4, 61.404, 0,638 |
| Randstad RO | [Robots](https://www.randstad.ro/robots.txt) 200, esclude `/*/aplica/` e altri percorsi di candidatura. [Indice XML](https://www.randstad.ro/sitemaps/sitemap.xml) 200, elenca le sitemap dei dettagli `ro` ed `en`, interne ed esterne. | **Incerto.** Il link [«termeni și condiții»](https://www.randstad.ro/privacy-notice-and-terms-and-conditions/) presenta un avviso sul trattamento dei dati per la selezione. Termini del sito pubblico e JobPosting nei dettagli da verificare. | 4, 42.709, 0,587 |
| Randstad SK | [Robots](https://www.randstad.sk/robots.txt) indisponibile: certificato TLS senza corrispondenza per l'host. | **Incerto.** Tentativo interrotto prima di HTTP. URL dei termini e formato non verificati, senza trasferire le condizioni di altri siti Randstad. | 0, 0, 0,117 TLS |

Totale: **35 GET HTTP su 36 tentativi, 2.401.815 byte ricevuti, 10,872 s** di durata cumulata delle richieste (TLS incluso, pause escluse). La ricerca nell'indice web è servita a trovare le pagine legali. Le cifre si riferiscono ai GET diretti con lo user agent del progetto. La prova è locale e non ha avviato la raccolta di produzione.

Le esclusioni già documentate per Adecco, Michael Page PL, Hays/Tessero, Manpower RO, Morgan McKinley e Randstad CZ restano applicabili. Vedi i [dossier del 2 dicembre](agenzie-be-multipaese-2026-12-02.md), [del 3 dicembre](agenzie-nord-est-2026-12-03.md) e [la prima verifica Grafton](staging/paesi-piccoli-20261125.md).

## Idoneità, riferimento e replay

Randstad PL (`held-randstad-pl-jobposting`) è il riferimento attivo. Usa `employer-sitemap`, triage dallo slug e dettagli pubblici JobPosting. Nello snapshot di main ha 11 stage HR con evidenza **Current listing**. Il modello è da verificare sui dettagli Randstad HU e RO prima di proporre una fonte. Per qualsiasi futuro ammesso servono fonte con `enabled: false` e datore con `collection_activation_hold: true`.

| Paese | Idoneità da applicare in un futuro replay |
|---|---|
| PL | `praktyki studenckie` e `staż` per studenti inclusi. Esclusi `staż z urzędu pracy` e offerte con rinvio obbligatorio dall'ufficio di collocamento. |
| CZ | `stáž` e `odborná praxe` inclusi. `brigáda` esclusa. |
| HU | `gyakornok` incluso. `hallgatói jogviszony` conferma iscrizione. `diákmunka` escluso. |
| RO | `stagiu de practică` incluso. `ucenicie` esclusa. |
| SK e BG | Stage HR con sede e ruolo documentati. Applicare §5 e verificare sul testo dell'annuncio l'idoneità e le eventuali restrizioni rivolte a laureati o disoccupati. |

I 13 casi diagnostici offline PL/CZ/HU/RO hanno riprodotto le regole correnti per le formulazioni testate, compreso `not_stated` per stage generici. Un controllo aggiuntivo ha mostrato che il filtro PL esistente riconosce `Staż z urzędu pracy w HR`, ma lascia `Staż HR z urzędu pracy` e `Staż HR dla studentów` a `not_stated`. Verificare le varianti prima di preparare una nuova fonte PL.

Non c'erano fonti ammesse per un replay live. Lo stage bulgaro è un indizio dalla home, senza prova di idoneità, disponibilità o candidatura. La simulazione offline di finalizzazione senza fonti nuove, ancorata all'ora dello snapshot di main, ha conservato **1.435 → 1.435 ID, zero persi**. Due provisioning consecutivi hanno confermato **390 fonti attive**. Conteggi di stage nel catalogo prima e dopo la simulazione, secondo i livelli dell'interfaccia:

| Paese | Current listing | Candidatura diretta verificata | Servizio pubblico | Lead | Nuovi stage verificati dal pilota |
|---|---:|---:|---:|---:|---:|
| PL | 17 → 17 | 0 → 0 | 0 → 0 | 8 → 8 | 0 |
| CZ | 1 → 1 | 0 → 0 | 0 → 0 | 1 → 1 | 0 |
| SK | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 | 0 |
| HU | 7 → 7 | 0 → 0 | 0 → 0 | 1 → 1 | 0 |
| RO | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 | 0 |
| BG | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 | 0 |

Lo zero delle nuove verifiche descrive l'esito del lotto. Per un eventuale seguito, chiarire i termini pubblici di Randstad HU/RO e Manpower BG prima di usare le sitemap dei dettagli e riprodurre il caso bulgaro. Il confronto con la [diagnosi CEE](cee-diagnosi-2026-12.md) usa il catalogo di main aggiornato al 7 dicembre, quindi può dare conteggi di partenza diversi.
