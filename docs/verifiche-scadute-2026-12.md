# Verifiche scadute dei Lead · 3 dicembre 2026

Il [catalogo di main `a24bcf3`](https://github.com/nightlydeveloper8/eu-hr-internships/commit/a24bcf32a23bc708040aee5bc57d0b3f0c9bc717), aggiornato il 3 dicembre alle 23:24:27 CET, conserva gli stessi **47 ID F1** dell’[audit dei Lead](audit-lead-2026-12.md). Le ultime prove riuscite superano tutte le 48 ore. Nessuno dei 47 ID compare fra i record esportabili negli ultimi shard o snapshot delle relative fonti. I rapporti disponibili descrivono letture, errori e risultati esportati. La presenza di ciascun URL nell’inventario grezzo resta ignota dove il rapporto è aggregato.

## Cause per ID

| Sigla | Causa | F1 | Evidenza e limite |
|---|---|---:|---|
| R | Dettaglio con 410 ripetuto, ancora Lead | 9 | Randstad IT 5 e Grupo RAS 4. Il report associa più risposte 410 a ciascuno dei nove URL richiesti. La raccolta tratta il 410 come errore di pagina e conserva il record storico. La coda ordinaria aggiunge anche URL storici. I report non conservano la catena dei redirect o la presenza dello stesso codice in sitemap. |
| H | Dettaglio irraggiungibile | 4 | EIB, Van Wijnen, WEBO e Synergie: 404 sullo stesso URL nei rapporti recenti. Il 404 da solo lascia indeterminata la disponibilità. |
| F | Fonte fallita nell’ultimo ciclo | 4 | Bosch 3 con 404 su robots e Schaeffler 1 con timeout. Nei due cicli ordinari precedenti Bosch era OK e Schaeffler parziale, già senza nuova prova per questi ID. Il fallimento recente impedisce il recupero ma non spiega da solo la data iniziale della scadenza. |
| B | Ritardo e budget nella corsia lenta | 2 | Gi Group ha 34 candidati, 14 rinviati dal limite di rotazione e 8 dettagli tentati. Timeout e attesa obbligatoria di 120 s esauriscono il budget. Il rapporto non attesta la posizione o il GET di questi due ID, quindi l’attribuzione al budget è plausibile. |
| I | Fuori dai risultati dell’inventario corrente | 12 | Fonti OK, 0 output con lo stesso ID. Puig ha zero candidati dalla sitemap letta. BSH, L’Oréal e i feed possono avere esclusioni o URL alternativi. I report non permettono di provare l’assenza del singolo ID dall’inventario grezzo né la chiusura. |
| E | EURES, lookup registrato senza nuova prova pubblicabile | 4 | Tre lookup aggiornati nello snapshot serale e uno in quello mattutino. Nessun ID compare tra le chiusure confermate o le vacancy esportate. Il timestamp del lookup misura la lettura, mentre titolo, geografia, deduplica e prova corrente determinano l’esportazione. Il report non attribuisce il passaggio mancante a ciascun ID. |
| O | Altro o indeterminato | 12 | Fonti parziali senza dettaglio per ID, salvo il redirect Mercedes del campione precedente. Possibili assenza, triage, parsing o blocco prima dell’ID. Il campione precedente non ha seguito il redirect. |
| | **Totale** | **47** | Nessun caso attribuibile con certezza all’ordine di verifica. |

Randstad e Grupo RAS avevano 240/180 s e 80/65 richieste disponibili per fonte. Nell’ultima raccolta le due fonti hanno usato 8 e 7 GET e meno di 26 s ciascuna. Aggiungere budget o anticipare gli stessi nove URL farebbe rileggere dettagli già raggiunti. Gi Group, invece, ordina prima i candidati nuovi o modificati e poi i controlli in scadenza. Il budget di questa corsia è un limite effettivo, ma mancano le posizioni dei due ID in coda. EURES ha toccato il limite di 270 richieste dopo 239 lookup riusciti e ha fermato la ricerca `stagiair hr`. I quattro ID hanno già un lookup recente e non si può attribuire la loro vecchia prova a quel limite. [Snapshot ordinario](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/47215246166) · [Snapshot Gi Group](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/47042262373) · [Snapshot EURES](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/47171345999).

## Ultime raccolte per fonte

Orari CET, dal più recente. L’adattatore è quello dell’ultimo report e la corsia deriva dal registro e dall’assegnazione effettiva degli shard. Le parentesi riportano gli errori documentati a livello di fonte o pagina. L’ultima colonna è il riepilogo per datore e può includere altre fonti. Per esempio Bosch ha una fonte fallita e un datore parziale. Gi Group può essere `not-attempted` nel riepilogo mentre il suo snapshot separato è disponibile. EURES è un servizio pubblico e non ha una riga datore. Zero 429 registrati in questi tre snapshot per le fonti F1. Nessun F1 appartiene alla corsia Workday.

Le osservazioni sono state unite per `source_id` dai report di [a24bcf3](https://github.com/nightlydeveloper8/eu-hr-internships/blob/a24bcf3/data/coverage.json), [dc7f2f1](https://github.com/nightlydeveloper8/eu-hr-internships/blob/dc7f2f1/data/coverage.json), [a7b77ef](https://github.com/nightlydeveloper8/eu-hr-internships/blob/a7b77ef/data/coverage.json) e dagli snapshot conservati del 1–2 dicembre. Il [tentativo intermedio](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/47195525136) ha fallito lo shard 7 e il publish. La tabella usa gli ultimi tre timestamp distinti importati per ciascuna fonte. [Riepilogo datori del 3 dicembre](https://github.com/nightlydeveloper8/eu-hr-internships/blob/a24bcf3/data/employer-collection.json).

| Fonte | Adattatore | Corsia/shard | Esiti con timestamp | Ultime richieste / s | Riepilogo datore |
|---|---|---|---|---:|---|
| `auto-as-watson-benelux` | `employer-index` | ordinaria/5 | 03/12 23:17:48 partial · 03/12 09:58:29 partial · 03/12 09:43:34 partial | 6 / 13.17 | partial |
| `auto-berenschot` | `universal-employer` | ordinaria/9 | 03/12 23:17:37 partial (404) · 03/12 09:58:29 partial (404) · 03/12 09:43:20 partial (404) | 33 / 32.55 | partial |
| `auto-european-investment-bank` | `universal-employer` | ordinaria/8 | 03/12 23:17:33 partial (404) · 03/12 09:58:44 partial (404) · 03/12 09:43:25 partial (404) | 45 / 104.72 | discovery-incomplete |
| `auto-fotofabriek` | `employer-index` | ordinaria/14 | 03/12 23:19:37 partial · 03/12 09:57:53 partial · 03/12 09:43:54 partial | 47 / 63.37 | partial |
| `auto-van-wijnen` | `universal-employer` | ordinaria/11 | 03/12 23:17:59 partial (404) · 03/12 09:58:31 partial (404) · 03/12 09:44:11 partial (404) | 32 / 101.15 | discovery-incomplete |
| `auto-webo` | `employer-index` | ordinaria/14 | 03/12 23:19:37 partial (404) · 03/12 09:57:53 partial (404) · 03/12 09:43:54 partial (404) | 64 / 83.45 | discovery-incomplete |
| `employer-unilever` | `employer-sitemap` | ordinaria/3 | 03/12 23:17:48 partial · 03/12 09:58:38 partial · 03/12 09:43:54 partial | 18 / 45.23 | partial |
| `held-gi-group-it-jobposting` | `employer-sitemap` | slow-hosts/0 | 03/12 06:23:52 partial (budget, timeout) · 02/12 06:18:58 partial (budget) · 01/12 06:15:49 partial (budget) | 10 / 1901.71 | not-attempted |
| `held-grupo-ras-es-jobposting` | `employer-sitemap` | ordinaria/0 | 03/12 23:20:55 partial (410) · 03/12 09:58:33 partial (410) · 03/12 09:43:25 partial (410) | 7 / 16.86 | discovery-incomplete |
| `held-randstad-it-jobposting` | `employer-sitemap` | ordinaria/13 | 03/12 23:18:46 partial (410) · 03/12 09:58:24 partial (410) · 03/12 09:43:29 partial (410) | 8 / 25.72 | discovery-incomplete |
| `held-sf-rmk-bmw-group` | `sf-rmk` | ordinaria/9 | 03/12 23:17:37 partial · 03/12 09:58:29 partial · 03/12 09:43:20 partial | 24 / 94.32 | partial |
| `held-sf-rmk-schaeffler-rmk` | `sf-rmk` | ordinaria/8 | 03/12 23:17:33 failed (timeout) · 03/12 09:58:44 partial · 03/12 09:43:25 partial | 1 / 12.4 | blocked-or-failed |
| `held-sitemap-jobposting-jobdetails-nestle-com` | `sitemap-jobposting` | ordinaria/10 | 03/12 23:17:55 partial · 03/12 09:58:01 partial · 03/12 09:44:00 partial | 7 / 18.74 | — |
| `held-sitemap-jobposting-jobs-mercedes-benz-com` | `sitemap-jobposting` | ordinaria/8 | 03/12 23:17:33 partial · 03/12 09:58:44 partial · 03/12 09:43:25 partial | 18 / 39.27 | — |
| `held-sitemap-jobposting-jobs-puig-com` | `sitemap-jobposting` | ordinaria/14 | 03/12 23:19:37 ok · 03/12 09:57:53 ok · 03/12 09:43:54 ok | 2 / 2.82 | — |
| `held-synergie-it-jobposting` | `employer-sitemap` | ordinaria/9 | 03/12 23:17:37 partial (404) · 03/12 09:58:29 partial (404) · 03/12 09:43:20 partial (404) | 5 / 11.2 | discovery-incomplete |
| `index-bsh-es` | `employer-index` | ordinaria/11 | 03/12 23:17:59 ok · 03/12 09:58:31 ok · 03/12 09:44:11 ok | 5 / 61.36 | collected |
| `personio-reformer-club-de` | `personio-xml` | ordinaria/2 | 03/12 23:17:12 ok · 03/12 09:57:56 ok · 03/12 09:43:48 ok | 2 / 1.52 | collected |
| `personio-wilken-software-group-de` | `personio-xml` | ordinaria/10 | 03/12 23:17:55 ok · 03/12 09:58:01 ok · 03/12 09:44:00 ok | 2 / 0.93 | collected |
| `public-eu-eures` | `eures-search` | EURES/0 | 03/12 19:13:54 partial (budget) · 03/12 07:38:12 partial (budget) · 02/12 19:05:32 partial (budget) | 270 / 2693.8 | — |
| `recruitee-batch-abrio` | `recruitee` | ordinaria/14 | 03/12 23:19:37 ok · 03/12 09:57:53 ok · 03/12 09:43:54 ok | 2 / 1.84 | collected |
| `recruitee-ibexa` | `recruitee` | ordinaria/15 | 03/12 23:17:28 ok · 03/12 09:57:55 ok · 03/12 09:43:53 ok | 2 / 0.71 | collected |
| `recruitee-skytree` | `recruitee` | ordinaria/4 | 03/12 23:17:09 ok · 03/12 09:58:34 ok · 03/12 09:43:30 ok | 2 / 1.56 | collected |
| `recruitee-werkenbijyouvia-nl` | `recruitee` | ordinaria/15 | 03/12 23:17:28 ok · 03/12 09:57:55 ok · 03/12 09:43:53 ok | 2 / 0.75 | collected |
| `sitemap-careers-accor-com` | `sitemap-jobposting` | ordinaria/10 | 03/12 23:17:55 partial · 03/12 09:58:01 partial · 03/12 09:44:00 partial | 20 / 82.86 | partial |
| `sitemap-careers-loreal-com` | `sitemap-jobposting` | ordinaria/1 | 03/12 23:17:16 ok · 03/12 09:57:54 ok · 03/12 09:43:33 ok | 12 / 23.34 | collected |
| `sitemap-careers-thalesgroup-com` | `sitemap-jobposting` | ordinaria/9 | 03/12 23:17:37 partial · 03/12 09:58:29 partial · 03/12 09:43:20 partial | 16 / 33.01 | partial |
| `sitemap-jobs-bosch-de` | `sitemap-jobposting` | ordinaria/6 | 03/12 23:18:44 failed (404) · 03/12 09:57:57 ok · 03/12 09:43:26 ok | 1 / 0.87 | partial |

## Ultima verifica riuscita per F1

Tutti i timestamp sono del 2026 e in CET. Fonte, adattatore, shard ed esiti si collegano tramite la stessa chiave nella tabella precedente. Il timestamp nella colonna «Ultima prova» proviene da `last_verified_at`.

| ID | Fonte | Ultima prova | Evidenza più vicina al record |
|---|---|---|---|
| `0cdd8941475649f216a5` | `held-gi-group-it-jobposting` | 29/11 05:07:46 | B · sorgente in rotazione, pausa oltre il budget; GET dell’ID non attestato |
| `52dbf5d49f940e6e5d4c` | `held-gi-group-it-jobposting` | 29/11 05:07:46 | B · sorgente in rotazione, pausa oltre il budget; GET dell’ID non attestato |
| `4d06b54036ce2fb15225` | `public-eu-eures` | 24/11 12:52:57 | E · lookup 03/12 19:17:55; ID assente dallo snapshot pubblicabile |
| `51e881107e130df681d9` | `public-eu-eures` | 18/11 11:18:06 | E · lookup 03/12 19:32:45; ID assente dallo snapshot pubblicabile |
| `95b2b90ad0a8d3366d81` | `public-eu-eures` | 24/11 21:17:28 | E · lookup 03/12 08:17:53; ID assente dallo snapshot pubblicabile |
| `ccc66b01d9e9b309fc37` | `public-eu-eures` | 24/11 12:52:57 | E · lookup 03/12 19:18:15; ID assente dallo snapshot pubblicabile |
| `bd5c329fb49327b5dfd6` | `held-sf-rmk-schaeffler-rmk` | 30/11 08:47:35 | F · timeout della fonte |
| `0294da9661d60402d251` | `sitemap-jobs-bosch-de` | 27/11 09:01:54 | F · 404 su robots |
| `c0c3925427c51baedd4a` | `sitemap-jobs-bosch-de` | 01/12 09:35:51 | F · 404 su robots |
| `cda8be00ab611586d01e` | `sitemap-jobs-bosch-de` | 27/11 09:01:54 | F · 404 su robots |
| `acc0b258596f48f6b947` | `auto-european-investment-bank` | 07/11 08:04:33 | H · 404 associato all’URL richiesto; anche il 02/12 |
| `500f8d8096a400206ea1` | `auto-van-wijnen` | 25/11 08:35:22 | H · 404 associato all’URL richiesto; anche il 02/12 |
| `538388e73bc1c0592ab5` | `auto-webo` | 16/11 12:29:31 | H · 404 associato all’URL richiesto; anche il 02/12 |
| `bf50cab07c369ab2b6bf` | `held-synergie-it-jobposting` | 25/11 18:09:30 | H · 404 associato all’URL richiesto; anche il 02/12 |
| `130ec464492cfa3cdfe6` | `held-sitemap-jobposting-jobs-puig-com` | 01/12 09:36:01 | I · lettura OK; nessun record pubblicabile con questo ID |
| `8ffac4254d72988264f1` | `index-bsh-es` | 27/11 09:02:40 | I · lettura OK; nessun record pubblicabile con questo ID |
| `b5bf87ca2d924c2abca2` | `personio-reformer-club-de` | 26/11 10:05:08 | I · lettura OK; nessun record pubblicabile con questo ID |
| `a8ab14b032975e0aeeca` | `personio-wilken-software-group-de` | 26/11 14:07:44 | I · lettura OK; nessun record pubblicabile con questo ID |
| `e0b448635ca5f2fe1986` | `recruitee-batch-abrio` | 27/11 08:32:13 | I · lettura OK; nessun record pubblicabile con questo ID |
| `a89755d13bd5d25fbc08` | `recruitee-ibexa` | 01/12 09:36:12 | I · lettura OK; nessun record pubblicabile con questo ID |
| `d509c978c696c4ee6d83` | `recruitee-skytree` | 19/11 08:34:13 | I · lettura OK; nessun record pubblicabile con questo ID |
| `981390eb686cddbdbbbd` | `recruitee-werkenbijyouvia-nl` | 30/11 17:10:01 | I · lettura OK; nessun record pubblicabile con questo ID |
| `1cc8002a42523a9b253c` | `sitemap-careers-loreal-com` | 01/12 09:35:51 | I · lettura OK; nessun record pubblicabile con questo ID |
| `7afeb2b794b13da33547` | `sitemap-careers-loreal-com` | 27/11 09:02:14 | I · lettura OK; nessun record pubblicabile con questo ID |
| `8d95ec2a4cab4d383743` | `sitemap-careers-loreal-com` | 30/11 08:47:53 | I · lettura OK; nessun record pubblicabile con questo ID |
| `f61088c4ef3de49da111` | `sitemap-careers-loreal-com` | 28/11 08:25:28 | I · lettura OK; nessun record pubblicabile con questo ID |
| `7878c54c7ee681ba8f6c` | `auto-as-watson-benelux` | 18/11 21:43:54 | O · ID assente dallo shard; fase precisa non registrata |
| `68bbbe8c4218385f7c9d` | `auto-berenschot` | 27/11 09:02:22 | O · ID assente dallo shard; fase precisa non registrata |
| `0aa70507b5a3cbedd17b` | `auto-fotofabriek` | 20/11 08:29:51 | O · ID assente dallo shard; fase precisa non registrata |
| `12e4d5cc93dc6e0323bb` | `employer-unilever` | 29/11 22:15:33 | O · ID assente dallo shard; fase precisa non registrata |
| `479a280b5fbdb394c2b0` | `held-sf-rmk-bmw-group` | 01/12 09:36:21 | O · ID assente dallo shard; fase precisa non registrata |
| `980859af20ea9838e5fd` | `held-sf-rmk-bmw-group` | 25/11 08:34:42 | O · ID assente dallo shard; fase precisa non registrata |
| `b387fb11c6f2a711abc8` | `held-sf-rmk-bmw-group` | 30/11 08:48:03 | O · ID assente dallo shard; fase precisa non registrata |
| `707a15dae2dc4bb3a516` | `held-sitemap-jobposting-jobdetails-nestle-com` | 27/11 09:02:12 | O · ID assente dallo shard; fase precisa non registrata |
| `77f6d1b729a0f8ff0b0b` | `held-sitemap-jobposting-jobdetails-nestle-com` | 30/11 08:48:00 | O · ID assente dallo shard; fase precisa non registrata |
| `e990e6abe9ed3675081e` | `held-sitemap-jobposting-jobs-mercedes-benz-com` | 26/11 14:07:46 | O · redirect nel campione dell’audit; ID assente dallo shard |
| `dcb835c378d165c60c93` | `sitemap-careers-accor-com` | 30/11 08:48:00 | O · ID assente dallo shard; fase precisa non registrata |
| `efb97f2166e7b9828d0c` | `sitemap-careers-thalesgroup-com` | 26/11 14:07:54 | O · ID assente dallo shard; fase precisa non registrata |
| `0801cec5aa16301e9826` | `held-grupo-ras-es-jobposting` | 01/12 09:36:27 | R · 410 associato all’URL richiesto; anche il 02/12 |
| `187433c8c879d25a3e43` | `held-grupo-ras-es-jobposting` | 01/12 09:36:27 | R · 410 associato all’URL richiesto; anche il 02/12 |
| `390cf1271a4e38dadb9d` | `held-grupo-ras-es-jobposting` | 01/12 09:36:27 | R · 410 associato all’URL richiesto; anche il 02/12 |
| `da6153438f4ec2a25597` | `held-grupo-ras-es-jobposting` | 01/12 09:36:27 | R · 410 associato all’URL richiesto; anche il 02/12 |
| `132e2eae282bcb54ea65` | `held-randstad-it-jobposting` | 25/11 23:07:50 | R · 410 associato all’URL richiesto; anche il 02/12 |
| `67698d460b1fa8ef9c2f` | `held-randstad-it-jobposting` | 27/11 08:32:16 | R · 410 associato all’URL richiesto; anche il 02/12 |
| `6f6a9d97e0bbfd7879de` | `held-randstad-it-jobposting` | 30/11 08:47:33 | R · 410 associato all’URL richiesto; anche il 02/12 |
| `b92723e01a88f2ca008c` | `held-randstad-it-jobposting` | 25/11 18:09:51 | R · 410 associato all’URL richiesto; anche il 02/12 |
| `d010533d39ce60f814a4` | `held-randstad-it-jobposting` | 24/11 10:40:04 | R · 410 associato all’URL richiesto; anche il 02/12 |

## Correzione del ritiro ripetuto

Nella raccolta ordinaria di Randstad IT e Grupo RAS si riutilizzano sitemap e GET già previsti. Per un ID del catalogo con prova storica, l’intero perimetro di sitemap già configurato deve essere stato letto con successo e il codice vacancy deve risultare assente anche sotto slug alternativi. Si aggiunge un riscontro solo quando il GET della vacancy restituisce 410 sulla stessa URL canonica. La chiusura richiede almeno tre riscontri su date UTC distinte in almeno 48 ore. Una ricomparsa in sitemap, una nuova osservazione del record o un tentativo con esito diverso interrompe la serie. Tempo esaurito, timeout, 404, 429, redirect verso una vacancy diversa o inventario non letto non costituiscono un riscontro. Il nuovo percorso conserva ID, data dell’ultima verifica riuscita e storico. Le assenze ordinarie continuano a usare i propri contatori.

Il conteggio parte dalle prossime raccolte. I report storici attestano il 410, ma non tracciano l’assenza dello stesso codice dalle sitemap grezze. Un 410 su una vacancy ancora presente in sitemap mantiene quindi il Lead. Nessun cambio a soglia v2, criteri di prova, timeout, limiti richieste, configurazione delle fonti o workflow.

## Replay e costo

Replay senza rete sulla baseline `a24bcf3`. Tre cicli con date distinte, il primo e l’ultimo a 48 ore esatte. I nove URL storici sono assenti dai sitemap sintetici con altri annunci presenti, i nove dettagli rispondono 410 sulla stessa URL, e robots consente le letture. Stesso input su main e sulla correzione, esposizione misurata all’ora del catalogo. La fixture di regressione copre anche il codice presente in sitemap sotto uno slug diverso, errore di inventario, dettaglio 404/429, redirect e nuova osservazione. L’esito in produzione dipende dalle prossime osservazioni.

| Metrica | Main | Correzione |
|---|---:|---:|
| F1 visibili | 47 | 38 |
| Lead visibili totali | 382 | 373 |
| Stage aperti | 616 | 616 |
| Current listing | 259 | 259 |
| Direct application verified | 35 | 35 |
| Public employment service | 322 | 322 |
| ID univoci | 1.399 | 1.399 |
| GET simulati nei tre cicli | 42 | 42 |
| Byte letti dalla fixture | 1.212 | 1.212 |
| Tempo a parete del replay locale | 0,875 s | 0,757–0,878 s |

**Zero ID persi, zero aggiunti.** Nove chiusure nella fixture, cinque IT e quattro ES. Le misure usano le funzioni del frontend. Il totale usa gli ID univoci, i record con più paesi contano in ciascun paese. I valori singoli sono identici prima e dopo.

| Paese | Stage aperti | Current listing | Direct application verified | F1 |
|---|---:|---:|---:|---:|
| AT | 6 | 2 | 0 | 0 |
| BE | 27 | 1 | 3 | 2 |
| BG | 0 | 0 | 0 | 0 |
| CH | 19 | 0 | 1 | 0 |
| CY | 0 | 0 | 0 | 0 |
| CZ | 1 | 1 | 0 | 0 |
| DE | 96 | 76 | 4 | 12 |
| DK | 7 | 7 | 0 | 0 |
| EE | 0 | 0 | 0 | 0 |
| ES | 30 | 27 | 1 | 5 → 1 |
| FI | 0 | 0 | 0 | 0 |
| FR | 70 | 23 | 5 | 5 |
| GB | 2 | 1 | 1 | 1 |
| GR | 0 | 0 | 0 | 0 |
| HR | 0 | 0 | 0 | 0 |
| HU | 6 | 6 | 0 | 0 |
| IE | 0 | 0 | 0 | 0 |
| IT | 101 | 75 | 0 | 10 → 5 |
| LT | 1 | 1 | 0 | 0 |
| LU | 2 | 2 | 0 | 1 |
| LV | 0 | 0 | 0 | 0 |
| MT | 0 | 0 | 0 | 0 |
| NL | 226 | 22 | 18 | 11 |
| NO | 0 | 0 | 0 | 0 |
| PL | 14 | 14 | 0 | 0 |
| PT | 3 | 1 | 2 | 0 |
| RO | 0 | 0 | 0 | 0 |
| SE | 5 | 0 | 0 | 0 |
| SI | 0 | 0 | 0 | 0 |
| SK | 0 | 0 | 0 | 0 |

**Stima di `collect.yml`: circa 11 minuti nel profilo più recente e circa 20 minuti usando il massimo dei 20 run riusciti consultati, sotto 35 minuti.** Il run più recente ha impiegato 10m35s, con shard più lungo di 7m59s. Il massimo osservato è 19m43s. Gli artefatti dell’ultimo run contano 7.957 richieste client ordinarie su 383 fonti, con 15 GET sulle due fonti corrette. Il contatore generale comprende metodi diversi e non disaggrega i redirect interni. La correzione aggiunge **0 GET per ciclo** e sole operazioni locali. Entrambe le versioni hanno completato il replay in meno di un secondo. Dopo le chiusure gli URL possono uscire dalla coda dei noti, quindi il traffico può anche diminuire. Slow-hosts ed EURES sono eseguiti in parallelo e il publish importa snapshot già conclusi. Nessun replay live aggiuntivo. [Ultimo run](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/47215246166) · [Massimo nel campione](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/45958748583).

## Controlli §7

- 692 test Python 3.12 e 61 test Node superati. Valutazione su 217 esempi senza errori.
- Copertura, build, validazione catalogo e metrica paese riuscite. Anteprima HTTP locale con homepage 200 e catalogo byte per byte uguale alla baseline.
- Due provision identici, 1.964 datori e 400 collector attivi. Registri idempotenti e file rigenerati esclusi dalla modifica.
- `collector.pipeline --sources auto-fotofabriek` passato con fixture sintetica di dettaglio e form, 4 GET simulati e 1.822 byte. Il test del ritiro usa il percorso `process_source` e la finalizzazione usati da `collect.yml`, su copie temporanee.
- Prossimo riscontro dopo revisione e via libera del maintainer: attendere tre osservazioni ammissibili, confrontare F1, prove correnti, ID e durata del workflow sulle raccolte pianificate.
