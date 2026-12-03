# Audit dei Lead · 3 dicembre 2026

Il catalogo di `main` al commit `090046c42f380103f90ae54c7cb7d0fff8daa0c9`, pubblicato il 3 dicembre alle 10:02:39 CET, contiene **381 Lead visibili**, **617 stage aperti e verificati** e **1.395 ID univoci**. I 617 comprendono 256 Current listing, 35 Direct application verified e 326 Public employment service. Dei 477 record con stato archiviato `unverified`, 83 sono URL storici esterni in quarantena di titolarità e 13 sono esclusi per idoneità studentesca. I 394 rimanenti al netto della sola quarantena sono il valore comparabile con [l’audit precedente](lead-conversion-audit-2026-11-21.md). Altri 301 record sono chiusi. La base della PR, `40a53da`, contiene lo stesso catalogo, gli stessi registri e gli stessi rapporti di raccolta.

Il conteggio usa i filtri di visibilità e i livelli di prova v2 di [src/logic.js](../src/logic.js) all’ora del catalogo. Ogni paese rappresenta i suoi annunci, inclusi quelli condivisi fra più paesi. Il totale usa gli ID univoci. Il campione comprende 25 Lead di nove fonti già attive e riviste, con **36 GET, 4.111.626 byte e 243,16 s** nei due passaggi. Sono stati dimostrati **zero avanzamenti live**. Le soglie di prova, gli stati delle fonti e il catalogo pubblicato restano quelli di partenza.

## Perché restano Lead

Tutti i 381 Lead hanno un motivo registrato in `verification.reason`. Le deduzioni sotto riguardano il punto del codice raggiunto o la causa sottostante. Per esempio, `Current vacancy evidence incomplete` non distingue da solo l’assenza di un JobPosting dall’assenza di una CTA same-ID. Il rapporto fonte in [data/coverage.json](../data/coverage.json) aggiunge contesto. Tra i Lead visibili, 346 ricadono su fonti con ultimo esito parziale, 31 con esito OK e 4 su una fonte fallita. Questi quattro sono già inclusi nella causa `V1`; il fallimento della fonte e il motivo del record hanno tempi distinti.

| Codice | Motivo e prova disponibile | Lead visibili | Senza la sola quarantena |
|---|---|---:|---:|
| A1 | Entrata di candidatura specifica non trovata. Dal ramo finale di `verification.py` si deduce che il dettaglio ha superato i controlli preliminari di identità e chiusura al momento della lettura. La stringa non indica da sola se mancasse una CTA, il relativo host fosse fuori scope o il form richiedesse JavaScript. | 171 | 172 |
| F1 | Verifica scaduta. Tutti i 47 timestamp visibili della categoria risultano effettivamente più vecchi di 48 ore. | 47 | 53 |
| V2 | Gi Group IT, corsia lenta limita la verifica al dettaglio. Si deduce che le condizioni per registrare il Current listing non sono state soddisfatte. Il motivo storico non specifica quale condizione mancasse. | 34 | 34 |
| R1 | `robots.txt unavailable: 403` su Amazon. Nessun dettaglio verificabile a partire da quella lettura robots. | 32 | 32 |
| A2 | Nessun identificatore compatibile tra CTA e vacancy. | 20 | 21 |
| V1 | Prova di annuncio corrente incompleta nel ramo sitemap. Quattro Danone ricadono su una fonte con ultimo esito fallito per timeout. | 17 | 17 |
| V3 | Titolo o identità del dettaglio non riconosciuti. | 14 | 14 |
| P1 | EURES senza scadenza con data assente o più vecchia di 180 giorni. | 13 | 14 |
| R2 | HTTP 429 durante la raccolta. | 7 | 7 |
| A3 | La pagina di candidatura non identifica o non conserva la stessa vacancy, oppure termina con un redirect non verificato. | 8 | 8 |
| B1 | Budget di tempo esaurito. Il punto preciso della verifica nei record storici è ignoto. | 6 | 9 |
| A4 | Form iniziale con invio disabilitato. | 2 | 2 |
| R3 | Percorso apply vietato da robots. Il ruolo del percorso è dedotto dal verificatore Avature per IKEA e dall’URL `/talentcommunity/apply/` per Scania e CRIF. CRIF è escluso per idoneità. | 2 | 3 |
| E1 | Errore di parsing storico DAF del 6 novembre. La correzione del join è già nella PR #19. [Diagnosi precedente](career-scope-diagnosis-2026-11-15.md) | 2 | 2 |
| O1 | Metodo di candidatura storico presente con `link_status=review-required`. Lo stato indica che la verifica va ripetuta o rivista. | 2 | 2 |
| F2 | Prova precedente alla policy v2. | 1 | 1 |
| F3 | Assenza da due inventari completi. | 1 | 1 |
| H1 | HTTP 404. La fase esatta è dedotta dal flusso del verificatore solo se il percorso è documentato. | 1 | 1 |
| H2 | Disconnessione remota senza risposta. Fase esatta non attestata dal record storico. | 1 | 1 |
| **Totale** | | **381** | **394** |

## Resa potenziale e costo marginale per raccolta

Le stime sono condizionali e riferite ai Lead visibili. I massimi sono limiti di inventario, non previsioni estrapolate dal campione. Una lettura robots aggiuntiva costa al più 1 GET per host nuovo nella sessione, dove il perimetro e i termini lo consentano. I costi storici coprono l’intero ciclo di una fonte e includono annunci estranei ai Lead.

| Causa | Correzione specifica e resa | GET marginali a ciclo | Rischio |
|---|---|---|---|
| A1, A2, A3, A4 | Riusare il dettaglio già controllato per i verificatori configurati. Un Lead esistente nel perimetro interessato, Fotofabriek, avanza nella fixture con budget stretto. Altri 76 dei 171 A1 sono fuori dal blocco Adecco Group e andrebbero verificati per singolo host. Un’eventuale regola per una CTA richiede identificatore e form del medesimo annuncio. Da 0 a 1 per la correzione adottata sullo snapshot, zero live. Nessuna resa dimostrata per gli altri casi. | −1 GET per dettaglio già letto se il verificatore ne avrebbe eseguiti due. Una futura verifica CTA richiederebbe fino a 1 GET per candidato sul percorso ammesso, esclusi eventuali redirect autorizzati. | Basso per il riuso. Medio per una nuova regola di identità o form, rinviata. |
| F1, F2, B1 | Usare prima le letture già previste per verifiche scadute e annunciate nell’inventario, conservando i checkpoint. 0–39 ex verificati candidati a Current o Direct: 47 meno 4 EURES e 4 L’Oréal. Dei gruppi inclusi, 1 Randstad porta titolo e scadenza ma manca il riscontro live dell’inventario; 4 Grupo RAS hanno dato 410. I 4 EURES potrebbero arrivare solo al proprio livello. La prova legacy e i 6 budget aggiungono al massimo 7 candidati separati, senza resa dimostrata. | Priorità entro il budget, +0 GET. Recheck mirato di tutti i 39: fino a +39 dettagli e fino a +39 GET di candidatura dove consentiti. | Basso riordino entro budget, medio se riduce la copertura di pagine nuove. Non adottato senza misura di rotazione. |
| V1 | Su 17, i 4 Danone rispondono 404 nel campione. Dei rimanenti 13, 6 mostrano titolo e JobPosting ma mancano il form e il percorso apply same-host osservato. Riutilizzare i segnali esistenti solo se l’inventario fresco e l’identità soddisfano la regola di fonte. 0 dimostrati, fino a 13 candidati da verificare. | +0 se il dettaglio è già letto; altrimenti fino a +13 dettagli, più le sitemap autorizzate se mancano. | Medio se si generalizzano segnali editoriali. Nessun cambio di prova. |
| V2 | Tenere il limite di Gi Group e ricontrollare solo un’eventuale scadenza pubblicata nel dettaglio same-ID già letto. 0/1 nel campione. Fino a 34 candidati condizionali alla comparsa di una prova attuale. | +0 con i dettagli già previsti. Un dettaglio ulteriore impiega almeno 120 s di pausa sullo stesso host. | Basso entro il ciclo esistente. Estendere l’inventario ha costo alto. |
| R1, R2, R3 | Nessuna promozione con robots illeggibile, 429 o divieto sul percorso verificato. Rileggere solo secondo policy e calendario esistenti. 0 recuperabili per le regole adottate. | +0. Amazon ha già consumato 95 GET del ciclo di fonte, 1.728.017 byte e 59,27 s. | Alto per ulteriori richieste a un host bloccato. |
| P1 | Aspettare aggiornamento dell’annuncio o scadenza nel flusso ufficiale. 0–13 possibili solo al livello Public employment service. | +0 nel flusso ordinario. | Basso lasciando le soglie invariate. |
| V3, O1, E1 | Verificare identità, titolo o scope con i riferimenti già pubblicati. 0–18 in presenza di prova; nessun esito diretto nel campione. Per i due DAF il fix storico è già integrato. | Fino a +18 dettagli, più gli eventuali percorsi di candidatura same-ID ammessi. | Medio, soprattutto per archivio duplicato, redirect, ownership o annunci di altri datori. |
| F3, H1, H2 | Ripetere solo i controlli ordinari o mantenere il Lead in attesa di prova di chiusura. 0–3 se ricompare una vacancy ufficiale attiva. | +0 in inventario, fino a +3 dettagli per diagnosi mirata ammessa. | Basso mantenendo l’iter delle chiusure. |

**Priorità.** Il risparmio di un GET per dettaglio nei verificatori interessati è il miglior guadagno confermato senza traffico aggiuntivo. Randstad Genova è il candidato osservato più vicino a Current listing: il dettaglio riporta `validThrough=2026-12-05T23:00:00+0000`; resta da verificare la presenza nello stesso ciclo nella sitemap ufficiale, oltre ai criteri del collector. Il portal Adecco Group contiene 95 Lead A1. I termini specifici del portale limitano estrazione, riuso e linking e il precedente replay ha osservato un percorso senza un modulo dimostrato. Nessuno dei 95 è stato richiesto nel campione. Il loro ultimo ciclo visibile ha consumato 126 GET, 11.528.390 byte e 120,39 s. [Termini Adecco Group](https://careers.adeccogroup.com/en/terms-of-use) · [Replay precedente](lead-adecco-entry-2026-11-21.md)

## Correzioni e test

- Il verificatore riceve la pagina appena controllata nello stesso tentativo. Mantiene i controlli del template, dell’identità, della scadenza, del form e dell’eventuale GET della candidatura. Il test Formie controlla una sola lettura del dettaglio e respinge ID errato, titolo diverso e submit disabilitato.
- I fallimenti del verificatore generico registrano `verification.failure_stage` con `vacancy` o `application` quando la fase è nota. I casi sitemap con prova mancante sono marcati `vacancy`. I test simulano entrambi i divieti robots e confermano che i record restano Lead.
- La data JobPosting con offset ISO senza due punti viene normalizzata conservando l’istante. I test su Python 3.9 e 3.12 coprono il formato Randstad, la scadenza passata e la pubblicazione futura. Il campione dimostra il difetto su 3.9; il collector CI usa 3.12, dove il formato era già leggibile.
- `careers.loreal.com` è tra gli host esclusi della discovery e compare nella §4. Il test dimostra 0 richieste. La pagina termini ufficiale e la versione francese rispondono 200, ma contengono solo l’intestazione e un caricamento OneTrust. Il documento pubblico puntato risponde 404, quindi la clausola carriere su text/data mining e web scraping resta segnalata dal maintainer e non direttamente verificata. I termini L’Oréal UK pubblicano una clausola analoga per il proprio sito. La fonte attiva L’Oréal conta 9 aperti e 4 Lead nello snapshot e richiede una decisione separata sull’accesso ordinario. [Termini carriere EN](https://careers.loreal.com/en/terms-of-use) · [Termini carriere FR](https://careers.loreal.com/fr/terms-of-use) · [Termini UK, §10](https://www.loreal-paris.co.uk/terms-of-use)

## Campione live

Selezione per ID crescente all’interno di nove fonti già riviste, con attenzione alle cause di freschezza, prova sitemap e corsia lenta. Primo passaggio alle 22:21 CET. Secondo passaggio alle 22:24 CET con solo tre destinazioni canoniche osservate sullo stesso host. User agent People Placement, robots fresco prima dei dettagli, due worker su host distinti, pausa minima di 2 s per host e 120 s su Gi Group. Tutti i redirect diversi dalla sola barra finale sono rimasti fermi alla prima risposta. Nessuna richiesta a un form o a un host fuori dal perimetro rivisto. I byte includono i corpi HTTP di errore letti. I 243,16 s sommano i due tempi a parete, pause comprese, e i trasferimenti sommano 16,56 s. Le richieste ai termini (3 GET diretti, 110.955 byte e 0,29 s) e i due GET localhost per l’anteprima sono fuori dal campione Lead.

| Fonte | Lead scelti | GET | Byte | Tempo trasferimenti | Prime risposte e seguito |
|---|---:|---:|---:|---:|---|
| `held-gi-group-it-jobposting` | 1 | 4 | 260.595 | 3,07 s | 301; 200 sul canonico, stesso JobPosting senza scadenza |
| `held-randstad-it-jobposting` | 2 | 6 | 1.016.844 | 1,53 s | 2 × 308; sui canonici 1 × 410 e 1 × 200 con scadenza |
| `held-grupo-ras-es-jobposting` | 4 | 5 | 186.248 | 2,76 s | 4 × 410 |
| `sitemap-careers-danone-com` | 4 | 5 | 138.384 | 4,95 s | 4 × 404 |
| `held-sitemap-jobposting-jobs-mercedes-benz-com` | 3 | 4 | 171.457 | 1,09 s | 2 × 200, 1 × 302 verso altro host |
| `held-sitemap-jobposting-careers-tuigroup-com` | 4 | 5 | 2.142.847 | 0,67 s | 4 × 200, stesso JobPosting |
| `sitemap-jobs-bosch-de` | 3 | 1 | 107 | 1,16 s | robots 404, 0 GET ai dettagli |
| `held-sitemap-jobposting-jobdetails-nestle-com` | 2 | 3 | 130.765 | 0,62 s | 2 × 200 senza JSON-LD rispondente |
| `held-sf-rmk-bmw-group` | 2 | 3 | 64.379 | 0,72 s | 2 × 200 senza JSON-LD rispondente |
| **Totale** | **25** | **36** | **4.111.626** | **16,56 s** | |

<details>
<summary>ID del campione</summary>

- `held-gi-group-it-jobposting` — `09159f7a1589eac8dca1`
- `held-randstad-it-jobposting` — `132e2eae282bcb54ea65`, `35d367bfadcde28b3677`
- `held-grupo-ras-es-jobposting` — `0801cec5aa16301e9826`, `187433c8c879d25a3e43`, `390cf1271a4e38dadb9d`, `da6153438f4ec2a25597`
- `sitemap-careers-danone-com` — `0b19fc77e9e7c73b6be7`, `b9c63cd2dc3d7956a558`, `d55ddde0eb79fc977b10`, `f764a0c88b637d80e8b6`
- `held-sitemap-jobposting-jobs-mercedes-benz-com` — `54416d8e0cce1fa732b0`, `e6a8656095774d518b1c`, `e990e6abe9ed3675081e`
- `held-sitemap-jobposting-careers-tuigroup-com` — `25ea75b59a04fc7bcda3`, `6ca03739e1ed846ce1a0`, `a2c3a8a5bb2a13c15180`, `b4d6b3e51e16568fc7a7`
- `sitemap-jobs-bosch-de` — `0294da9661d60402d251`, `c0c3925427c51baedd4a`, `cda8be00ab611586d01e`
- `held-sitemap-jobposting-jobdetails-nestle-com` — `707a15dae2dc4bb3a516`, `77f6d1b729a0f8ff0b0b`
- `held-sf-rmk-bmw-group` — `479a280b5fbdb394c2b0`, `980859af20ea9838e5fd`

</details>

Sei dettagli DE di TUI e Mercedes corrispondono al titolo e al JobPosting, ma non hanno scadenza o evidenza di una candidatura verificabile nel perimetro del campione. Gi Group corrisponde al titolo e non pubblica una scadenza nel dettaglio letto. I quattro Nestlé/BMW rispondono 200 senza un JobPosting JSON-LD corrispondente; ciò non prova l’assenza di altri formati strutturati previsti dai loro adattatori. I 404/410 sono osservazioni HTTP. Il redirect Mercedes verso un percorso che indica indisponibilità non è stato seguito. Nessun elemento del campione è stato usato per chiudere un ID o promuovere un record.

## Simulazione prima e dopo

Sul catalogo versionato la simulazione senza nuove prove dà `617 → 617` aperti, `256 → 256` Current listing, `35 → 35` Direct application verified, `326 → 326` Public employment service, `381 → 381` Lead e `1.395 → 1.395` ID. Il campione live non cambia questi numeri.

Per misurare il comportamento quando la prova esiste, la stessa fixture Odoo sintetica per l’ID NL `0aa70507b5a3cbedd17b` è stata caricata con `collector.pipeline --sources auto-fotofabriek`, su copie temporanee del catalogo e della copertura. Contiene titolo, percorso, sede e modulo identificabili. Con un budget disponibile di 10, prima e dopo risultano entrambi Direct, con **5 → 4 GET simulati e 2.444 → 1.822 byte**, zero rete. Con un budget di 4, prima si esaurisce al tentativo del GET di candidatura e dopo lo stesso GET rientra nel limite grazie al riuso. Tutte le simulazioni confrontano gli insiemi degli ID, con **0 persi e 0 aggiunti**.

La tabella usa il budget di 4. Dove il valore è invariato compare una sola volta. I valori sono di fixture e illustrano un caso recuperabile quando c’è prova, non una conferma live su Fotofabriek.

| Paese | Aperti v2 | Current listing | Direct application verified | Public employment service | Lead |
|---|---:|---:|---:|---:|---:|
| **Totale univoco** | 617 → 618 | 256 | 35 → 36 | 326 | 381 → 380 |
| AT | 7 | 2 | 0 | 5 | 1 |
| BE | 29 | 1 | 3 | 25 | 6 |
| BG | 0 | 0 | 0 | 0 | 0 |
| CH | 19 | 0 | 1 | 18 | 1 |
| CY | 0 | 0 | 0 | 0 | 0 |
| CZ | 1 | 1 | 0 | 0 | 1 |
| DE | 95 | 74 | 4 | 17 | 49 |
| DK | 7 | 7 | 0 | 0 | 0 |
| EE | 0 | 0 | 0 | 0 | 0 |
| ES | 30 | 27 | 1 | 2 | 23 |
| FI | 0 | 0 | 0 | 0 | 0 |
| FR | 70 | 23 | 5 | 42 | 139 |
| GB | 1 | 0 | 1 | 0 | 8 |
| GR | 0 | 0 | 0 | 0 | 0 |
| HR | 0 | 0 | 0 | 0 | 0 |
| HU | 6 | 6 | 0 | 0 | 1 |
| IE | 0 | 0 | 0 | 0 | 2 |
| IT | 101 | 75 | 0 | 26 | 62 |
| LT | 1 | 1 | 0 | 0 | 0 |
| LU | 2 | 2 | 0 | 0 | 1 |
| LV | 0 | 0 | 0 | 0 | 0 |
| MT | 0 | 0 | 0 | 0 | 1 |
| NL | 226 → 227 | 22 | 18 → 19 | 186 | 72 → 71 |
| NO | 0 | 0 | 0 | 0 | 0 |
| PL | 14 | 14 | 0 | 0 | 10 |
| PT | 3 | 1 | 2 | 0 | 1 |
| RO | 0 | 0 | 0 | 0 | 0 |
| SE | 5 | 0 | 0 | 5 | 3 |
| SI | 0 | 0 | 0 | 0 | 0 |
| SK | 0 | 0 | 0 | 0 | 0 |

## Matrice Lead per paese, fonte e causa

Il lato visibile segue i filtri del frontend. Il conteggio per fonte usa `source_id` e l’adattatore pubblicato in `source_type`; un paese è contato una sola volta per ID. Le sigle causa corrispondono alla tabella precedente. La colonna totale è univoca per fonte. Il dettaglio si può ricostruire usando la baseline, [l’audit offline esistente](../scripts/lead_conversion_audit.py), la mappa dei motivi sopra e i filtri di [src/logic.js](../src/logic.js).

Per adattatore, ID univoci per gruppo.

| Adattatore | Lead |
|---|---:|
| `employer-sitemap` | 181 |
| `universal-employer` | 91 |
| `amazon-search` | 32 |
| `sitemap-jobposting` | 28 |
| `employer-index` | 17 |
| `eures-search` | 17 |
| `recruitee` | 5 |
| `sf-rmk` | 4 |
| `personio-xml` | 3 |
| `workday` | 2 |
| `lever` | 1 |

<details>
<summary>113 fonti, con paese e motivo</summary>

| Fonte | Adattatore | ID | Paese × causa |
|---|---|---:|---|
| `employer-adecco-group` | `employer-sitemap` | 95 | FR A1 ×95 |
| `held-gi-group-it-jobposting` | `employer-sitemap` | 36 | IT F1 ×2, IT V2 ×34 |
| `amazon-hr-internships` | `amazon-search` | 32 | CZ R1 ×1, DE R1 ×7, ES R1 ×8, GB R1 ×7, IT R1 ×6, PL R1 ×3 |
| `public-eu-eures` | `eures-search` | 17 | CH P1 ×1, DE P1 ×8, ES P1 ×4, IT F1 ×2, NL F1 ×2 |
| `employer-marriott` | `employer-sitemap` | 12 | BE A1 ×1, DE A1 ×1, ES A1 ×2, FR A1 ×1, IT A1 ×3, MT A1 ×1, NL A1 ×2, PT A1 ×1 |
| `auto-bmw-group` | `universal-employer` | 6 | DE B1 ×6 |
| `auto-lesaffre` | `universal-employer` | 6 | FR A2 ×4, FR F2 ×1, FR V3 ×1 |
| `held-randstad-it-jobposting` | `employer-sitemap` | 6 | IT A1 ×1, IT F1 ×5 |
| `auto-dassault-systemes` | `universal-employer` | 5 | FR A1 ×1, FR A3 ×4 |
| `auto-landal` | `universal-employer` | 5 | NL A2 ×1, NL R2 ×4 |
| `auto-axs-logistiek` | `universal-employer` | 4 | NL A2 ×4 |
| `auto-econvert-water-energy-b-v` | `universal-employer` | 4 | ES A1 ×1, FR A1 ×3 |
| `auto-salomon` | `universal-employer` | 4 | FR A1 ×4 |
| `employer-abb` | `employer-sitemap` | 4 | PL A1 ×4 |
| `employer-stryker` | `employer-sitemap` | 4 | ES A1 ×1, NL A1 ×2, PL A1 ×1 |
| `held-grupo-ras-es-jobposting` | `employer-sitemap` | 4 | ES F1 ×4 |
| `held-sitemap-jobposting-careers-tuigroup-com` | `sitemap-jobposting` | 4 | BE V1 ×2, DE V1 ×1, NL V1 ×1 |
| `held-sitemap-jobposting-jobs-mercedes-benz-com` | `sitemap-jobposting` | 4 | DE F1 ×1, DE V1 ×3 |
| `sitemap-careers-danone-com` | `sitemap-jobposting` | 4 | FR V1 ×3, PL V1 ×1 |
| `sitemap-careers-loreal-com` | `sitemap-jobposting` | 4 | DE F1 ×1, FR F1 ×2, GB F1 ×1 |
| `auto-center-parcs` | `employer-index` | 3 | NL A1 ×3 |
| `auto-jde-peet-s` | `universal-employer` | 3 | BE V3 ×1, FR V3 ×1, NL V3 ×1 |
| `auto-technicum` | `universal-employer` | 3 | NL A1 ×3 |
| `employer-procter-gamble` | `employer-sitemap` | 3 | IT A1 ×2, SE A1 ×1 |
| `held-sf-rmk-bmw-group` | `sf-rmk` | 3 | DE F1 ×3 |
| `sitemap-jobs-bosch-de` | `sitemap-jobposting` | 3 | DE F1 ×3 |
| `auto-bam-infra-wegen-regio-oost` | `universal-employer` | 2 | NL A1 ×2 |
| `auto-bosch` | `universal-employer` | 2 | IT V3 ×1, SE A1 ×1 |
| `auto-centraal-beheer-achmea` | `universal-employer` | 2 | NL R2 ×2 |
| `auto-centraal-justitieel-incassobureau-cjib` | `universal-employer` | 2 | NL A1 ×2 |
| `auto-daf-trucks` | `universal-employer` | 2 | NL E1 ×2 |
| `auto-hb-rts` | `employer-index` | 2 | NL A1 ×2 |
| `auto-manpower` | `universal-employer` | 2 | NL A1 ×2 |
| `auto-mtu-aero-engines` | `universal-employer` | 2 | DE A1 ×2 |
| `auto-sia` | `universal-employer` | 2 | FR V3 ×2 |
| `auto-sopra-steria` | `universal-employer` | 2 | FR A2 ×2 |
| `auto-van-wijnen` | `universal-employer` | 2 | NL F1 ×1, NL H1 ×1 |
| `auto-yobbers` | `universal-employer` | 2 | ES A2 ×1, ES A3 ×1 |
| `employer-danone` | `employer-sitemap` | 2 | FR A1 ×2 |
| `employer-marsh-mclennan` | `employer-sitemap` | 2 | IT A1 ×2 |
| `employer-societe-generale` | `employer-sitemap` | 2 | FR A1 ×2 |
| `held-ie-eli-lilly-workday` | `workday` | 2 | IE V1 ×2 |
| `held-sitemap-jobposting-about-puma-com` | `sitemap-jobposting` | 2 | DE V1 ×2 |
| `held-sitemap-jobposting-jobdetails-nestle-com` | `sitemap-jobposting` | 2 | FR F1 ×1, NL F1 ×1 |
| `auto-ab-vakwerk` | `universal-employer` | 1 | NL A2 ×1 |
| `auto-accor` | `universal-employer` | 1 | NL A2 ×1 |
| `auto-all-in-group-gmbh` | `universal-employer` | 1 | DE V3 ×1 |
| `auto-altarea` | `universal-employer` | 1 | FR V3 ×1 |
| `auto-as-watson-benelux` | `employer-index` | 1 | NL F1 ×1 |
| `auto-aspiag-service-s-r-l` | `universal-employer` | 1 | IT A1 ×1 |
| `auto-berenschot` | `universal-employer` | 1 | NL F1 ×1 |
| `auto-center-parcs` | `universal-employer` | 1 | NL A1 ×1 |
| `auto-damen` | `universal-employer` | 1 | NL V3 ×1 |
| `auto-defabrique-holding` | `employer-index` | 1 | NL A3 ×1 |
| `auto-domino-s-pizza-netherlands` | `employer-index` | 1 | NL O1 ×1 |
| `auto-elevation-group-b-v` | `universal-employer` | 1 | NL A1 ×1 |
| `auto-european-investment-bank` | `universal-employer` | 1 | LU F1 ×1 |
| `auto-fotofabriek` | `employer-index` | 1 | NL F1 ×1 |
| `auto-gemeente-leusden` | `universal-employer` | 1 | NL A1 ×1 |
| `auto-ikea-ingka-group` | `employer-index` | 1 | NL R3 ×1 |
| `auto-interlogement-93` | `universal-employer` | 1 | FR V3 ×1 |
| `auto-kenonz` | `universal-employer` | 1 | NL A3 ×1 |
| `auto-krones-ag` | `universal-employer` | 1 | DE A2 ×1 |
| `auto-l-oreal` | `universal-employer` | 1 | FR A2 ×1 |
| `auto-liebherr` | `universal-employer` | 1 | DE A2 ×1 |
| `auto-mynaric-ag` | `universal-employer` | 1 | DE A4 ×1 |
| `auto-newtone` | `universal-employer` | 1 | NL R2 ×1 |
| `auto-nncz` | `employer-index` | 1 | NL A1 ×1 |
| `auto-oosterwolde-plastic-industrie-b-v` | `universal-employer` | 1 | NL A1 ×1 |
| `auto-philip-morris-international` | `universal-employer` | 1 | AT A1 ×1 |
| `auto-philips` | `universal-employer` | 1 | NL A1 ×1 |
| `auto-randstad-groep-nederland` | `sitemap-jobposting` | 1 | NL V1 ×1 |
| `auto-randstad-groep-nederland` | `universal-employer` | 1 | NL A1 ×1 |
| `auto-randstad-italia-spa` | `universal-employer` | 1 | IT A1 ×1 |
| `auto-rituals` | `universal-employer` | 1 | NL H2 ×1 |
| `auto-royal-a-ware` | `employer-index` | 1 | NL V3 ×1 |
| `auto-sap` | `universal-employer` | 1 | HU V3 ×1 |
| `auto-scania` | `employer-index` | 1 | NL R3 ×1 |
| `auto-scoreplay` | `universal-employer` | 1 | FR A1 ×1 |
| `auto-sijperda-verhuur` | `employer-index` | 1 | NL A1 ×1 |
| `auto-smcp` | `universal-employer` | 1 | FR V3 ×1 |
| `auto-trunkrs` | `recruitee` | 1 | NL O1 ×1 |
| `auto-vandoren` | `universal-employer` | 1 | NL A1 ×1 |
| `auto-webo` | `employer-index` | 1 | NL F1 ×1 |
| `auto-zefir` | `universal-employer` | 1 | FR A1 ×1 |
| `employer-akzonobel` | `employer-sitemap` | 1 | SE A1 ×1 |
| `employer-bas-group` | `employer-index` | 1 | NL A1 ×1 |
| `employer-bd` | `employer-sitemap` | 1 | NL A1 ×1 |
| `employer-hpe` | `employer-sitemap` | 1 | PL A1 ×1 |
| `employer-ing` | `employer-sitemap` | 1 | NL A2 ×1 |
| `employer-philips` | `employer-sitemap` | 1 | NL A1 ×1 |
| `employer-roche` | `employer-sitemap` | 1 | DE A1 ×1 |
| `employer-sanofi` | `employer-sitemap` | 1 | FR A3 ×1 |
| `employer-tyche-bank` | `employer-sitemap` | 1 | IT A2 ×1 |
| `employer-unilever` | `employer-sitemap` | 1 | NL F1 ×1 |
| `held-sf-rmk-schaeffler-rmk` | `sf-rmk` | 1 | DE F1 ×1 |
| `held-sitemap-jobposting-jobs-puig-com` | `sitemap-jobposting` | 1 | FR F1 ×1 |
| `held-synergie-it-jobposting` | `employer-sitemap` | 1 | IT F1 ×1 |
| `held-youngcapital-nl-jobposting` | `employer-sitemap` | 1 | NL A2 ×1 |
| `index-bsh-es` | `employer-index` | 1 | ES F1 ×1 |
| `lever-emma-sleep` | `lever` | 1 | DE F3 ×1 |
| `personio-reformer-club-de` | `personio-xml` | 1 | DE F1 ×1 |
| `personio-wilken-software-group-de` | `personio-xml` | 1 | DE F1 ×1 |
| `personio-xml-tng-technology-consulting-gmbh` | `personio-xml` | 1 | DE A4 ×1 |
| `recruitee-batch-abrio` | `recruitee` | 1 | DE F1 ×1 |
| `recruitee-ibexa` | `recruitee` | 1 | BE F1 ×1 |
| `recruitee-skytree` | `recruitee` | 1 | NL F1 ×1 |
| `recruitee-werkenbijyouvia-nl` | `recruitee` | 1 | NL F1 ×1 |
| `sitemap-careers-accor-com` | `sitemap-jobposting` | 1 | FR F1 ×1 |
| `sitemap-careers-ing-com` | `sitemap-jobposting` | 1 | FR V1 ×1 |
| `sitemap-careers-thalesgroup-com` | `sitemap-jobposting` | 1 | BE F1 ×1 |

</details>

## Verifiche §7

- 689 test Python 3.12 e 61 test Node superati. Valutazione su 217 esempi con zero errori, copertura e build riuscite. Il catalogo è stato validato e la metrica paese ha prodotto 30 righe. Anteprima HTTP con homepage 200 e catalogo identico alla baseline.
- Provision eseguito ripetutamente, 1.964 datori e 400 collector attivi in ciascuna esecuzione, registri idempotenti. I file bot e il report generati dai controlli sono stati ripristinati.
- Raccolta mirata tramite gli argomenti CLI usati in esercizio con fixture, per rimanere entro il budget di rete. Il campione live è la sola misurazione di annunci effettuata da questo audit.
