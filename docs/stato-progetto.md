# Stato di ripresa — People Placement

## 2027-01-01 — Offerte proposte da PPI

Aggiunte a `data/watched-vacancies.json`: OCA Global, Lucardi, JPD Personeelsdiensten, Munckhof, VDK Groep, HR Flux, One Works, Eurecat, Carla.
Ogni pagina letta da PPI: robots.txt favorevole, annuncio attivo, stage HR. Nessuna attivazione.
2 gennaio 2027 · Rimossi dal solo monitoraggio Rechtbank Noord-Nederland e Ctac, terminate in nove raccolte consecutive. Lista 73 → 80, tetto invariato di 170 richieste. Verificare le nove nuove offerte nella prossima raccolta ordinaria.

## 2026-12-31 — PP-196 · Verifica passiva dei moduli da sitemap

Estesa la verifica a employer-sitemap e sitemap-jobposting sulle risposte ordinarie. Richiesti controllo corrente policy v2, identità concorde e modulo utilizzabile. Una pagina separata conta soltanto se già letta nello stesso ciclo. Nessuna nuova richiesta.
Base 2b31072, 176 + 52 offerte senza prova diretta, 90 con idoneità esplicita. 591 aperte, 23 dirette, 451 lead e 1.888 ID invariati nei dati di partenza.
Sette test mirati superati, inclusa produzione di shard simulati. Risultati live da misurare dopo autorizzazione del merge con sitemap_forms_confirmed e confronto del catalogo.

## 29 dicembre 2026 — Segnali di candidatura PP-164/165/172/173
Base 81a01be, 277 annunci aziendali senza prova diretta, 116 con idoneità confermata. Osservazione passiva degli URL esatti già in catalogo durante i GET ordinari. Solo ID e categorie nel report, nessuna modifica della verifica o dei permessi.
Test offline su moduli e link ATS. Nessun accesso live. Dopo eventuale integrazione misurare copertura e costi delle osservazioni prima di autorizzare verifiche ulteriori.

## 2026-12-31 — PP-190 · Sette proposte PPI

Sette pagine per il monitoraggio, da 66 a 73 senza rimozioni. Controlli PPI sulle offerte HR con percorso universitario indicato. Per Lucardi e Rexel ignorare le scadenze anomale del 9999 e 2126, usare le date di pubblicazione del 23 e 28 dicembre 2026.
Il test richiede 156 richieste su 170 disponibili. Nessuna prova di modulo diretto. Prima del merge applicare il filtro delle scadenze anomale al raccoglitore.

## 2026-12-31 — PP-188/189/191/192 · Controlli candidature PPI
Verifica facoltativa dei moduli incorporati senza GET aggiuntivi. I moduli su pagina separata richiedono un link osservato identico a quello approvato, sullo stesso host, e prove concordi di titolo e ID. Dopo gli annunci, al massimo tre tentativi entro il budget residuo. Nessun invio o nuovo host.
Le scadenze oltre cinque anni di calendario vengono ignorate e serve una data di pubblicazione recente. 14 test mirati superati. Nessuna nuova prova live. Registro e catalogo invariati.
Prima del rollout verificare le pagine consentite. Al 31 dicembre, 22 URL compatibili su 317 offerte da esaminare. Nessuna attivazione.

## 2026-12-30 — PP-183–185 · Selezione offerte PPI ([#266](https://github.com/nightlydeveloper8/eu-hr-internships/pull/266))

Su 63 proposte, aggiunte 39 pagine di stage HR compatibili con studi universitari alle 27 già monitorate. Escluse 24 per livello non dimostrato (15), testo insufficiente (3), profilo misto (3) o condizioni non lette (3).
Nessun nuovo limite o workflow. 66 pagine richiedono una soglia minima di 142 richieste nel test del registro, entro le 170 previste. Nove test mirati e 69 Node superati. I 19 test Python non superati in locale falliscono anche sulla base 81a01be.
PR b6ffddf, [validazione](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/52726274911). Aggiornato e riletto feedback privato v2 con 2.287 URL.
Attendere la raccolta ordinaria per la verifica delle pagine. La candidatura diretta richiede una prova distinta.

## 29 dicembre 2026 — PP-145–152, blocco Zurich e audit offline
Run 52337474194, test Zurich fallito dopo attivazione W53. Replay ancorato al registro. Diagnosi fase sitemap e recupero limitato agli incidenti EURES dopo due snapshot sani. Discovery riusa la settimana aperta più recente.
Main 5eeb927 del 28, dati 27/12. 560 open, 24 URL candidatura verificati registrati. 129 aziende parziali, 93 con NL tra i paesi candidati. 1.594 fonti disabilitate per cicli vuoti, sei con record storici.
scripts/placement_audit.py su sette file PPI del 20–29 dicembre, 156 URL NL distinti, 22 in catalogo, tre solo monitorati, 131 senza corrispondenza URL. Nessuna prova live o modifica al catalogo.
Dopo integrazione verificare publish e deploy, 27 record Bosch e 44 Gi Group, poi i 13 URL SmartRecruiters. Nessun ampliamento autorizzato.

## 2026-12-23 — Offerte proposte da PPI

Aggiunte a `data/watched-vacancies.json`: Groupe LR Technologies, Gruppo Peppe, mute-labs, Verisure, Verisure, Sprints & Sneakers, Coca-Cola Europacific Partners, Verisure, Verisure.
Ogni pagina letta da PPI: robots.txt favorevole, annuncio attivo, stage HR. Nessuna attivazione.
HEMA tolta al merge: la sera del 23 dicembre la pagina risponde «Niet gevonden». Merge autorizzato dal maintainer il 23 dicembre 2026.

## 22 dicembre 2026 — Offerte singole approvate da PPI

Nuovo adattatore `watched-vacancy`: legge solo gli indirizzi ufficiali elencati in `data/watched-vacancies.json`, senza scoperta di nuove pagine.
Prova dal vivo: 18 offerte su 18 leggibili e riconosciute, 35 richieste, 4,6 MB, 50 secondi. Simulazione sul catalogo reale: +18 aperte, 0 ID persi, nessun altro annuncio modificato.
Verifiche: 1.121 test Python, 68 JavaScript, valutazione, copertura, build e provision superati. Lufthansa entra come sola segnalazione (`notice_title`): titolo nostro, dati essenziali e link, nessuna frase dell’annuncio. Esclusa Rituals (già in catalogo).
Limiti: evidenza di annuncio attivo, non di candidatura funzionante; per 12 siti non risultano condizioni d'uso collegate alla pagina.
Merge e attivazione di `doc-watched-vacancies` autorizzati dal maintainer il 23 dicembre 2026. Prossimo passo: controllare la prima raccolta.

## 19 dicembre 2026 — PP-85, lettura delle sitemap nel crawler universale
Il rapporto delle 12:07 UTC mostra 172 fonti con errore site_maps, tra cui Berenschot.
Il parser conservativo espone le dichiarazioni del parser standard. Restano i controlli su host e accesso.
Due regressioni riprodotte offline e corrette. Superati 1.112 test Python, 68 Node, valutazione, copertura, build e provisioning isolato.
Nessuna modifica al catalogo o alle attivazioni. Dopo eventuale integrazione misurare errori, richieste, byte e candidature valide.

## 15 dicembre 2026 — Motore offline di discovery delle fonti (PP-31)
Pipeline da vacancy EURES/JobTech già ricevute a coda di revisione privata: identità, esclusioni bloccanti, priorità spiegata, riapertura solo con nuove prove. [Architettura](source-discovery-engine.md).
Storia reale: 136 datori nominati in quattro settimane, 132 entità, 11 da rivedere. In Germania 10 domini nuovi legati a stage HR noti, contro 349 totali.
Le 13 fonti nate dai datori EURES hanno dato 9 stage, tutti già su EURES: migliora la prova, non la quantità. Il punteggio non batte il caso. [Benchmark](source-discovery-benchmark-2026-12-15.md).
Nessuna richiesta, fonte attivata o modifica a `collector/**` e `data/**`. 100.000 osservazioni sintetiche: 4,9 s import, 8,6 s coda.
Limiti: domini reali non conservati finora; artefatti pubblici, quindi persistenza automatica solo cifrata e da autorizzare. Quattro stage contati due volte fra EURES e datore.
Prossimo passo: integrare #245, poi decidere su chiave pubblica e osservatore in `eures.yml`.

## 15 dicembre 2026 — Registro persistente di discovery (PP-24)

Nuovo `scripts/discovery_registry.py` (solo libreria standard, nessuna rete) e dati in `discovery-registry/`, fuori da `data/`, `src/`, `collector/**` e dal build Cloudflare.
Riusa `canonical_url`, `identify_channel`, `company_key`-style e il gate PP-16 `admit`: importa CSV/JSON con profilo, deduplica, classifica in 6 classi, accoda le identità incerte.
L'import non concede mai autorizzazioni: `authorize` richiede revisione esplicita e `export-pp16` rilegge il gate.
Registro vuoto: nessun dato reale importato né catalogo toccato. Da fare: primo import dei CSV PP-13 e delle sessioni precedenti dopo la revisione.

## 15 dicembre 2026 — Pre-verifica documentale PP-30

Predisposti workflow manuale a input nullo, allowlist di sei host e lettura di robots/documenti legali espliciti; inventari e sitemap non vengono richiesti.
Gate: main, maintainer e variabile PP_ACCESS_REVIEW; lista interamente unreviewed, quindi nessuna raccolta avviata.
Limiti: 24 GET, 3 MB, 120 s globali; redirect confinati e soli estratti conservati. access_review resta not-set.
18 test offline superati; preview della lista: 0 GET, 0 byte. CI diary iniziale corretta trasferendo questa voce dal diario al frammento.
Prossimo passo: revisione maintainer di percorsi legali e approvazione esplicita prima di qualsiasi esecuzione.

## 15 dicembre 2026 — Funnel anonimo di discovery EURES
Misurati livelli dopo normalizzazione, per paese e per search/detail, senza nuove richieste.
La metrica primaria conta website nuovi con stage HR non esplicitamente esclusi; non prova apertura o candidature.
Solo aggregati, impronte in memoria; nessun dominio, identificativo o payload esportato.
Replay offline e test; ricerca e dettaglio possono sovrapporsi, assenza dal catalogo non dimostrata.
Prossimo passo: verificare i conteggi nel primo ciclo ordinario dopo integrazione autorizzata.

## 14 dicembre 2026 — Verifica tecnica delle fonti candidate
Punto d'ingresso in staging che riusa process_source(staging=True), robots, host ammessi e verifica policy v2; elenco revisionato vuoto, workflow spento senza PP_CANDIDATE_VERIFICATION.
Limiti per fonte 12 GET, 180 s, 5 MB; ogni lettura dello script è troncata al budget residuo più un byte e respinta; collector invariato.
Riconciliazione con identity_keys del collector: match certo, probabile duplicato per datore e titolo, non riconciliato; nessuna esclusività dimostrata.
Il riepilogo Actions riporta tutti gli indicatori, separando aperti, candidature v2, lead e non riconciliati.
13 test offline su ammissione, robots, 403, redirect, feed incompleto, duplicati e budget di byte; nessuna richiesta live.
Prossimo passo: revisione dei domini annuncio/inventario softgarden prima di inserire i tenant.

## 14 dicembre 2026 — Confronto incrementale degli inventari pubblici
PASS e NL in staging: snapshot e cache distinti; assenze non equivalgono a chiusure.
Rapporto offline: 21 slot, errori e duplicati distinti; rinnovi separati da tentativi inconcludenti.
Simulazione sintetica di sette giorni; nessun incremento live né ID perso.
Archivi: 20 PASS e due NL; idoneità, duplicati e candidature restano in parte sconosciuti.
Riuso dei metadati PASS non accertato; nessuna pubblicazione o attivazione.
Pilota PP-07: finestra UTC di sette giorni con arresto automatico, 8 test su date, configurazioni, retry e avvii manuali.
Prossimo passo: merge, poi impostare PP_INVENTORY_PILOT_START e PP_INVENTORY_STAGING=enabled.

## 14 dicembre 2026 — Telemetria passiva EURES
Conteggi aggregati per stadio e paese prima della riduzione, solo negli artefatti interni degli shard.
Nessuna richiesta aggiuntiva; nessun dominio, identificativo, payload o dato personale esportato.
Replay offline: catalogo e richieste invariati; errore telemetria non interrompe la raccolta.
Cinque cicli sintetici: circa 126 ms aggiuntivi per ciclo, misura locale non produttiva.
I percorsi dei campi sono espliciti; varianti non osservate e alias di dominio restano limiti.
Prossimo passo: revisione e lettura dei conteggi nel primo ciclo autorizzato dopo integrazione.

## 14 dicembre 2026 — Priorità dopo sostituzione di fonte

Preparato il passaggio della priorità degli URL storici sullo stesso host ammesso alle sitemap sostitutive: otto record candidati, nessun rinnovo dimostrato.
La priorità non trasferisce prove, non allarga host e non visita URL assenti dall'inventario; SAP su SmartRecruiters resta escluso.
[Metodo e limiti](migrazione-priorita-2026-12-14.md). Bosch: inventario alternativo e continuità ID non dimostrati.
Prossimo passo: misurare i dettagli realmente riconfermati e gli eventuali rinvii dopo integrazione autorizzata.

## 14 dicembre 2026 — Confronto offline dei rinnovi distribuiti
Stress test su 116 ID storici e corsia lenta sintetica: picco ordinario 111→106 GET, senza scadenze osservate nel modello; risultati non predittivi.
Lo scheduler reale parte giornalmente: la simulazione a sei ore assume esecuzioni supplementari e non dimostra sicurezza né riduzione dei costi in produzione.
Nessuna modifica alla raccolta o attivazione. [Metodo e limiti](rinnovi-distribuiti-stress-2026-12-14.md).
Prossimo passo: ottenere code per ciclo, costi marginali e frequenza reale prima di decidere sulla strategia.

## 14 dicembre 2026 — Esito dei rinnovi e monitoraggio
Nel run riuscito 49232653196, 115 dei 116 ID scaduti sono tornati aperti, uno chiuso per scadenza. Il catalogo passa da 519 a 628 aperti, 30 candidature dirette e 1.593 ID invariati.
Bosch ancora 404 nella raccolta, robots non leggibile dal controllo esterno. Il monitor prevede un recupero, ma il suo funzionamento automatico non è dimostrato per il mancato avvio segnalato.
[Misure](esito-rinnovi-2026-12-14.md). Verificare continuità delle raccolte e recupero Bosch quando il percorso tornerà accessibile.

## 14 dicembre 2026 — Rinnovi dopo una pubblicazione fallita
Ricostruita la perdita di freschezza di 116 ID fra 3358cb4 e 38bba36. Nella raccolta fallita 115 annunci presenti dopo riconciliazione, uno Synergie 404. Gli otto gruppi di raccolta successivi hanno ripristinato la cache della raccolta fallita.
Il replay sulla coda delle 17:58 passa da 0 a 115 rinnovi dovuti per i dettagli saltati. Nessuna promozione senza nuove prove, nessun aumento dei limiti. Canale lento invariato.
[Prove e costi](rinnovi-agenzie-2026-12-14.md). Dopo integrazione misurare conferme reali sugli stessi ID, richieste e nuove scoperte rinviate.

## 14 dicembre 2026 — Identità di annuncio e candidatura
Su 44 ID iniziali, tre Accor riconfermati dalla sitemap prima della modifica, uno Yobbers passato a budget esaurito, 40 ancora irrisolti. Due nuovi casi sintetici superati, nessun nuovo recupero live dimostrato.
Il codice confronta il numero pubblico e l’identificativo strutturato separatamente e verifica titolo e identificativo del modulo. Nessun nuovo host attivato.
[Prove](identita-posizioni-2026-12-14.md). Misurare i recuperi diretti sugli stessi ID. Priorità separata alle 116 verifiche scadute nel passaggio da 3358cb4 a 38bba36.

## 14 dicembre 2026 — Percorsi di candidatura non riconosciuti
127 URL su 37 host. Su otto pagine archiviate, cinque senza comando riconosciuto, due con pulsante ma senza link verificabile, una con rimando interno. Nessuna nuova candidatura live accertata.
Controllo aggiuntivo per link locali e icone, solo sullo stesso percorso e con titolo e modulo verificati. Quattro casi sintetici positivi su quattro, prima zero.
[Prove e limiti](percorsi-candidatura-2026-12-14.md). Misurare gli esiti per fonte e ID dopo integrazione, separando pulsanti dinamici e assenza di controlli riconosciuti.

## 13 dicembre 2026 — Recupero delle verifiche scadute
381 lead classificati, 110 scaduti. Dal 10 dicembre 2 delle 92 scadute sono tornate aperte su Gi Group, 2 chiuse. Sono recuperi precedenti alla modifica.
Proposta una precedenza per una sola scheda scaduta già dovuta in coda piena, dopo i rinnovi. Dieci candidati RMK solo per revisione. Nessun nuovo recupero live dimostrato.
[Metodo e prove](recupero-scadute-2026-12-13.md). Misurare recuperi e scoperte rinviate per ID. Nessuna attivazione.

## 13 dicembre 2026 — Indici web in sei mercati poco coperti
[Prova](search-index-2026-12-13.md) su 25 ricerche e 94 risultati. Tre occorrenze Oracle corrispondono a un solo ID Honeywell a Bucarest assente dal catalogo. Zero nuove candidature dimostrate.
Raggruppamento offline senza richieste aggiuntive in produzione. Verificare prima le condizioni di accesso del tenant, poi inventario e modulo per lo stesso ID.

## 13 dicembre 2026 — Rinnovi EURES e verifica di inventari nazionali
Su 20 snapshot, 148 → 195 controlli su prove fra 36 e 48 ore nei primi 313 posti cumulati delle code simulate. Nessun recupero live attribuito alla modifica.
EURES, 12 paesi, 461 righe, 56 ID pertinenti. L'unico ID sconosciuto è una ripubblicazione confermata. Proposta una seconda variante locale in 15 paesi senza aumentare le richieste.
In staging riconfermate due offerte NL, cinque schede FR da esaminare. Nessuna nuova fonte attivata. Catalogo di partenza 53853c9, 623 correnti, 30 dirette e 381 lead.
[Prove e costi](recupero-eures-2026-12-13.md). Confrontare i prossimi esiti di ricerca con i rinnovi effettivi e verificare la candidatura PASS. #231 separata.

## 13 dicembre 2026 — Pubblicazione 53853c9, priorità e cambio URL in Polonia
Integrate #228–230 in 381db44, validazione e raccolta riuscite. Catalogo del sito verificato, 623 correnti, 30 dirette, 381 lead, 1.593 ID. Dieci verifiche PL scadute.
Prova live su Randstad PL con cache ricostruita, quattro rinnovi su dieci, sei timeout, 17 GET. Simulazione locale 627 correnti, nessuna nuova diretta.
Classifica offline, tre confronti storici e 283 URL in tre sitemap. Due stage già noti. Riepilogo Common Crawl disponibile, inventario originale non recuperato.
[Prove e costi](indice-stage-2026-12-13.md). Verificare i sei timeout PL nel prossimo ciclo dopo integrazione e reperire un export autorizzato delle chiavi.

## 13 dicembre 2026 — Bacheche ATS dagli annunci dei servizi pubblici
Prova JobTech su 224 ID svedesi e 138 nomi di datore. 34 chiavi di bacheca, una associata per titolo a uno stage HR già presente (Laholm). Zero nuovi stage e zero candidature dirette dimostrate.
La modifica riutilizza le risposte già lette. Nessuna ricerca aggiuntiva in produzione. Incrocio offline provato con 50.000 chiavi sintetiche.
[Metodo e costi](ats-scale-2026-12-13.md). Verificare l'identità delle bacheche ricorrenti con titoli HR prima di valutare qualsiasi estensione. Nessuna attivazione.

## 13 dicembre 2026 — Recupero dei gruppi e scoperta ATS
Il [ciclo](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/49128840506) dopo d9b20c5 si è fermato per un errore APT e poi per gli identificativi dei tentativi. Pubblico invariato a 639 correnti, 29 dirette.
Simulazione con copie dei 16 gruppi e identità stabile per run e commit, senza corsie separate. 637 correnti, 30 dirette, 368 lead. Dieci rinnovi PL, modulo Mynaric, zero ID persi.
Quattro bacheche storiche aggiuntive, zero attivazioni. Dei 51 scaduti su fonti parziali, 12 con errore 404/410 sullo stesso URL.
[Costi e prove](recupero-gruppi-2026-12-13.md). Verificare installazione e pubblicazione dopo integrazione, poi misurare le nuove bacheche osservate.

## 13 dicembre 2026 — Rinnovi e filtro PASS
Integrate #224–227 in d9b20c5. Sito con catalogo identico a 31dee41 al controllo, 639 correnti, 29 dirette, 370 lead. Verificare [raccolta](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/49128840506).
Su 101 verifiche scadute, 28 dipendono da fonti fallite, 51 da parziali e 22 da fonti con ultimo esito positivo. Bosch ancora indisponibile.
PASS in staging da 20 a 23 candidati, nessuna nuova candidatura provata. Cinque indizi ATS storici aggiuntivi, nessuna attivazione.
[Costi e prove](rinnovi-2026-12-13.md). Confrontare gli ID Randstad PL e Mynaric dopo il ciclo e riesaminare le 22 assenze.

## 13 dicembre 2026 — Rinnovo delle verifiche Gi Group Italia
Su 31dee41, 60 lead Adecco Group FR (restrizioni in [audit](audit-lead-2026-12.md)) e 37 Gi Group IT, 36 senza scadenza registrata. Nessuna nuova richiesta alle fonti.
Corsia lenta a lotto pieno, fino a 5 dei 15 dettagli riservati a verifiche già positive dopo 20 ore, solo se ancora in sitemap. Restano almeno 10 posti in ordine ordinario.
Simulazione con i 39 URL Gi Group non chiusi, tutti ipotizzati presenti, checked_at del catalogo al posto della cache e lastmod invariato. Il 13/12 alle 03:17 UTC il rinnovo passa da posizione 29 a 1, alle 18 da zero a due nei primi 15.
Catalogo invariato, 639 correnti, 29 dirette, 370 da verificare. Zero recuperi dimostrati. Test offline e build, nessuna attivazione.
Confrontare il prossimo artefatto slow-hosts con il catalogo per misurare rinnovi effettivi e nuovi annunci differiti.

## 13 dicembre 2026 — Segnali di inventario e verifica Mynaric
La simulazione su 30 snapshot segnala il cambio polacco circa 23 ore prima della scadenza delle dieci verifiche. La correzione è nella PR #225.
Dieci bacheche candidate nell'ultimo confronto. Due controllate, una candidatura diretta recuperata con lo stesso ID tedesco, nessuna aggiunta per Berenschot.
Replay a pari orologio da 623 a 624 correnti, da 29 a 30 dirette, da 346 a 345 lead, tutti i 1.593 ID conservati. Nessun nuovo datore attivato.
[Prove, costi e limiti](inventory-signals-2026-12-13.md). Dopo integrazione verificare Mynaric e il rapporto nel ciclo ordinario.

## 13 dicembre 2026 — Ripristino Randstad Polonia e quattro candidature dirette in staging
Nuovi URL UUID nelle due sitemap. Dieci ID numerici confermati nelle schede, dieci correnti recuperati nel replay e nessun nuovo ID PL.
Quattro nuove fonti disabilitate con hold. Kickmaker, IMAP, Nunatak e O My Bag hanno un modulo v2 ciascuna.
A parità di orologio 623 → 633 correnti con la sola riparazione, 637 e 33 dirette simulando anche le quattro fonti. Zero ID persi.
[Misure e limiti](ats-polonia-2026-12-13.md). Dopo integrazione verificare il prossimo ciclo PL e decidere separatamente sul rollout ATS.

## 12 dicembre 2026 — Quanti annunci sono presenti insieme?
Integrate #221, #222 e #223 in 773c7fa. Validazione GitHub riuscita. Il sito al controllo espone ancora il catalogo bfca18b con 638 correnti e 29 dirette.
Su 20 snapshot, picco di 669 ID simultanei e 1.091 distinti nel periodo. Dieci paesi senza correnti nel campione.
Nuova coda offline con quattro canali in hold, zero attivazioni. Bosch 404 e due pulsanti Synergie senza prova sufficiente. Nessun nuovo ID pubblicato da questa analisi.
[Misure per 30 paesi, costi e metodo](finestra-mercato-2026-12-12.md). Prossimo passo misurare la sovrapposizione delle fonti francesi su un campione di datori ufficiali.

## 12 dicembre 2026 — Simulazione di ammissione NL e resa delle agenzie
Con le stesse quattro GET del pilota NL, il catalogo temporaneo passa da 637 a 639 correnti, NL da 214 a 216. Dirette ferme a 29, zero ID persi.
Nessuna pubblicazione. Staging disattivato. I due stage sono quelli già individuati nella PR #222.
164 correnti dalle agenzie, 17 nuovi ID dal 6 dicembre e zero dirette. Nessuna conferma ufficiale per lo stage Jeff & Jill.
[Prove e costi](canali-promozione-2026-12-12.md). 145 uscite, 119 chiusi dal sistema e 26 non verificati. Controllare i 25 casi di freschezza a partire da BMW.

## 12 dicembre 2026 — Inventari pubblici NL e FR in staging
Produzione bfca18b verificata sul sito, 638 correnti, 29 dirette. Il solo ID nuovo è un ruolo interno DE, escluso nel replay con tutti gli ID conservati.
Due stage HBO NL correnti in staging su 1.243 voci. Tutti i 92 riferimenti del portale parallelo già coperti dalla prima sitemap.
Flusso NL e PASS a sola lettura proposto, disattivato. Nessun nuovo record pubblicato.
[Prove, limiti e costi](inventari-pubblici-2026-12-12.md). Lanbide e Karriere.NRW sospesi, nessun accesso alternativo.
Prossimo passo autorizzare separatamente il monitoraggio di staging e misurare la resa incrementale per sette giorni.

## 12 dicembre 2026 — Integrazione e verifica della resa nazionale
Integrate #211, #217, #218, #219 e #220 in 47f48c3. CI di validazione riuscita. Nessuna attivazione PASS.
[Prove di staging](resa-inventari-2026-12-12.md). EURES, 12 ricerche in sei paesi, 377 righe prima della deduplicazione e zero URL nuovi fra i candidati.
PASS, 24 schede nella categoria, 19 comuni al filtro sui titoli. Due dei cinque casi aggiuntivi meritano verifica.
Nessuna nuova diretta dimostrata. Requisiti rilevati, scadenze incerte. Prossimo passo confrontare feed indipendenti.

## 11 dicembre 2026 — Diagnosi della copertura e prima prova IE, RO, SK
In produzione il 10/12: 650 stage correnti, 30 candidature dirette, 313 annunci da servizi pubblici. Nove paesi UE e la Norvegia a zero; 4 dei 141 nuovi ID correnti dal 3/12 nei 16 paesi con al massimo tre stage. [Run](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/48663751313).
Copertura effettiva: 121/2.115 datori letti con esito completo. EURES ha 308 stage correnti e zero nel gruppo con al massimo tre. [Issue #126](https://github.com/nightlydeveloper8/eu-hr-internships/issues/126).
Primo [campione IE/RO/SK](staging/ie-ro-sk-vacancy-pilot-2026-12-11.md): 12 casi, tre match esatti al catalogo (due lead Lilly e un annuncio corrente SAP), zero nuovi stage verificati, zero nuove candidature dirette.
Lilly wd115 attiva con esito parziale. SAP ha una CTA SmartRecruiters fuori scope della fonte. Lactalis ha un annuncio recente su Hipo con login. Lenovo Benefits 83398 emerso da un rinvio alla vacancy ufficiale; sito non leggibile nel controllo.
Confronto offline sul catalogo pubblicato e lettura pubblica puntuale. Costo HTTP del collector non misurato; zero cicli lanciati. PR documentale, catalogo e fonti esclusi dal diff.
Prossimo passo: verifica mirata dei due ID Lilly sul runner autorizzato, poi controllo del percorso ufficiale Lactalis e dell’inventario Avature Lenovo.
Confronto successivo a pari richieste durante la stessa finestra. Misurare nuovi stage, v2 dirette, tempo di intercettazione, byte e secondi. Obiettivo: +5 correnti in almeno due paesi, di cui almeno 2 con candidatura diretta.

## 8 dicembre 2026 — Est Europa, punto B: Romania da ABSL
Elenchi verificati: ABSL Romania (70 soci, usato), AIBEST BG (pagina soci non raggiungibile), AmCham BSCF SK (solo loghi), Invest Lithuania (9 nomi). Romania: ~55 soci assenti dal registro, 38 censiti (114 GET): 5 SuccessFactors, 2 Workday, 1 Phenom, 1 softgarden, 1 iCIMS, 15 siti propri, 13 robots o challenge. Replay Worldline, Wipro, OpenText: 0 stage HR.
Nessuna fonte aggiunta. [Dossier](est-europa-punto-b-2026-12-08.md). Prossimo passo: ripetere il replay a febbraio.

## 12 dicembre 2026 — PASS Francia e prova di scala
Autorizzati ricerca ad alto volume nei 30 paesi, adattatori in staging e revisione architetturale. Merge e rollout esclusi.
PASS live, 749 record, 20 titoli HR, 19 schede coerenti, 1 in revisione, nessuna candidatura diretta confermata.
Ripetizione senza variazioni in 2 GET. Prototipo con 20.000 e 60.000 record sintetici, ID e conteggi conservati.
[Esiti, accesso e costi](pass-inventari-2026-12.md). Catalogo invariato. Nessuna attivazione o pianificazione.
Prossimo passo verificare idoneità e scadenze, confrontare inventari multi-datore nazionali a pari costo.

## 12 dicembre 2026 — Crescita netta e rotazione nazionale EURES
Dal 6 all'11 dicembre 585→648 correnti, 141 nuovi ID ancora correnti, due nuove dirette fra questi, zero ID persi.
EURES 321→312 malgrado 88 nuovi ID. Aggiunto il confronto per fonte e paese con scripts/catalog_growth.mjs.
Replay saturo con storico reale e pagine sintetiche. 160 prime pagine e 30 pagine globali conservate, 0→29 ricerche nazionali a pari budget.
Nessuna nuova fonte, nessuna prova live di incremento. [Strategia e limiti](scala-2026-12.md).
Dopo revisione confrontare resa netta e freschezza a pari costo. Nuovi piloti nazionali richiedono riapertura esplicita.

## 12 dicembre 2026 — Recupero delle riverifiche EURES oltre 36 ore
Issue #155, snapshot bf23d49. Un aperto NL oltre soglia, ID 5360b2b972d92a36cf1a.
In ricerca, dopo le prime pagine, fino a cinque dettagli scaduti in ordine di anzianità entro il budget esistente.
Replay con pagine simulate sature e coda del catalogo. 160/160 prime pagine, POST 299→298, dettagli 0→1, più robots.
Nessuna lettura live EURES, nessun nuovo stage confermato, catalogo e attivazioni invariati.
Dopo integrazione verificare esiti dei dettagli, pagine rinviate, produttività e arretrati nel primo ciclo utile.

## 9 dicembre 2026 — Alternative ai canali Workday wd3
Verificati 25 datori: ING, Philips, Roche e Sanofi già coperti; Michelin fuori registro.
Signify e Circle K LV preparati in hold: replay 6 GET, 517.042 byte, 9,24 s; uno stage HR NL, zero osservati in LV.
Signify ha una precedente fonte sullo stesso host in hold; Roche e Sanofi richiedono chiarimento sulla portata dei termini corporate.
Nessuna attivazione; ID catalogo conservati. Inventario e limiti in [staging](staging/wd3-alternative-sites-2026-12-09.json).
Verifiche: Python 3.12, Node 22, evaluate, coverage, build, validate e provisioning idempotente.
Prossimo passo: autorizzare integrazione; attivazione separata e revisione dei casi incerti.

## 9 dicembre 2026 — Ricerca a ritroso nei paesi a zero
Rimi LT e Tet LV in hold: replay 5 GET, 522.135 byte, 6,54 s; uno stage HR LT aperto, zero osservati in LV.
HR: stage Total Rewards Infobip documentato, candidatura su wd3 in hold; EE: stage curriculare Rocket Nova dal portale universitario, nessun feed offerte ufficiale.
GR: Cosmos senza JobPosting sulla scheda campione; CY: Human Asset usa Recruit CRM non supportato, stato ufficiale incerto.
Nessun datore con due stage HR qualificati dimostrato; GamingCenter esclusa per termini, paese della vacancy non attestato.
Verifiche: Python 3.12, Node 22, evaluate, coverage, build, validate e provisioning idempotente; ID persi zero.
Prossimo passo: autorizzare integrazione; attivazione separata e copertura ancora non esaustiva.

## 9 dicembre 2026 — Ricerca a ritroso, secondo giro (RO, SK, BG)
Tracciati dagli annunci reali: ING Hubs Slovakia (pubblica su `careers.ing.com`, coperto dalla fonte ING attiva; stage HR del 2025 chiusi), Lenovo Bratislava (stage Talent Acquisition ricorrenti su Avature, sitemap senza schede: serve un adattatore), Celestica Oradea (SuccessFactors RMK con microdati incompleti: parser da adattare; nessuno stage HR europeo oggi), Trendyol Bucarest (Lever, 30 annunci, 0 HR oggi). Nuova fonte in hold `held-lever-trendyol`.
Lettura: in RO, SK e BG gli stage HR restano aperti poche settimane e i risultati degli aggregatori sono per lo più chiusi; il valore sta nel seguire i datori che ne pubblicano ripetutamente.

## 9 dicembre 2026 — Attivazione di ING
Su autorizzazione del maintainer: attiva `held-employer-ing` (careers.ing.com); tolto l'hold dal datore. La fonte Workday `held-workday-ing` resta in hold (wd3). Replay: 6 stage HR aperti (DE 2, LU 2, FR 1, PL 1).

## 9 dicembre 2026 — Vocabolario polacco «zarządzanie talentami» e fonte ING
Ricerca a ritroso da annunci reali: ING pubblica stage HR su `careers.ing.com` (Radancy, sitemap pubblica, JobPosting), percorso alternativo al tenant Workday wd3 in hold. Nuova fonte in hold `held-employer-ing` (`employer-sitemap`), collegata al datore esistente. Replay: 15 GET, **6 stage HR aperti** (DE 2, LU 2, FR 1, PL 1).
Lo stage di Varsavia richiedeva le forme polacche di «gestione dei talenti» in `learning-development`; aggiunti 2 esempi positivi e 2 negativi, evaluate a zero errori. P&G e JW Marriott Bucarest, Thermo Fisher e Lufthansa Technik Sofia: annunci non più pubblicati (risultati di aggregatori vecchi), nessuna perdita nelle fonti attive.

## 9 dicembre 2026 — Attivazione di Engelhart
Su autorizzazione del maintainer: attiva `held-greenhouse-engelhart` (GB), con lo stage «People Analyst Intern (HR sandwich placement year)» a Londra verificato al replay. Tolto l'hold da fonte e datore.

## 9 dicembre 2026 — Prefiltro delle sitemap e fonte Engelhart dalla diagnosi
La diagnosi del 9/12 ha individuato perdite su annunci reali. Prefiltro (`sf_rmk.HR`, usato da `sitemap-jobposting` e `sf-rmk`): ora ammette anche talent discovery/management/development, people e human capital; la scheda resta classificata per intero. Prova su 48 fonti attive (352 GET): 20 URL in più, **1 stage HR nuovo** (SAP, Talent Discovery Internship, Bucarest, aperto e verificato), gli altri scartati in lettura (paese fuori perimetro o ruolo non HR).
Nuova fonte in hold `held-greenhouse-engelhart` (GB): replay 4 GET, «People Analyst Intern (HR sandwich placement year)», Londra, aperto e verificato. 5 test nuovi sul prefiltro (positivi e negativi).

## 8 dicembre 2026 — Est Europa, punto A: 164 datori CEE in hold
Tutti già nel censimento ATS del 7/12: 89 siti propri, 21 robots, 17 Workday (wd3), 15 su piattaforme supportate, 6 Oracle, 10 non supportate. Replay delle supportate e sonda di robots e sitemap dei siti propri (~345 GET): **zero stage HR oggi**. Aggiunte 6 fonti in hold (KBC, Trivium, LEO, Kemira su SuccessFactors; JIT su Traffit; Wargaming su Greenhouse).
Allegro (prova HR) usa SuccessFactors classico non supportato; ESET (prova HR) è su Workday wd3. [Dossier](est-europa-punto-a-2026-12-08.md). Prossimo passo: verifica wd3 il 14/12 e attivazione a febbraio con misura stagionale.

## 8 dicembre 2026 — Attivazione di Aampere, Audi Business Innovation e 2-CNNCT
Su autorizzazione del maintainer: attive `ats-hr-20261130-aampere-personio` (stage HR aperto «People & Talent Intern», DE), `ats-hr-20261130-audi-business-innovation-personio` e `held-recruitee-2-cnnct`. Tolto l'hold da fonti e datori.

## 8 dicembre 2026 — Recruitee e Personio dal censimento ATS
Adattatori `recruitee` e `personio-xml` già in produzione: nessun codice. Dei 10 datori del censimento: Intergas già attiva; nuova fonte in hold `held-recruitee-2-cnnct` (feed raggiungibile, 0 annunci oggi). Aampere (`ats-hr-20261130-aampere-personio`, in attesa di rollout) ha uno stage HR aperto, «People & Talent Intern (m/w/d)», DE.
Esclusi o fermi: FUTRUE e Ignite (robots dei rispettivi host Personio vietano `/xml`), VTG (feed XML disattivato, 404), Climeworks (termini del datore vietano robot), Audi Business Innovation, Accedia e One Mobility (feed letti, 0 stage HR; le ultime due senza prova HR). Replay: 20 GET, ~20 s.

## 8 dicembre 2026 — Attivazione di 7 fonti Phenom
Su autorizzazione del maintainer: attive ASN Bank, BCG, Kerry, LivaNova, Cisco, Ecolab e Orange (`employer-sitemap`, Orange con sitemap per lingua deduplicate). Tolto l'hold da fonti e datori; crawler `auto-*` restano disabilitati.
Replay dell'8/12: 11 stage HR aperti attesi (BCG 8, Orange 2, Ecolab 1). Prossimo passo: verifica alla raccolta successiva.

## 8 dicembre 2026 — Sitemap per lingua di Orange e verifica dei siti propri Oracle/Taleo
Orange: aggiunte le sitemap `fr/fr`, `pl/pl`, `ro/ro` dichiarate nel robots (`gb/en` elenca 797 dei 861 annunci). `employer-sitemap` ora usa `job_id_pattern`, se presente, per tenere un solo URL per annuncio tra le lingue (primo in ordine di sitemap); senza il campo nulla cambia. Replay: 17 GET, 33 s, 2 stage HR in Francia (+1 rispetto alla sola `gb/en`), nessun doppione. Kerry e LivaNova: la sitemap inglese contiene già tutti gli annunci, nessuna modifica.
Oracle/Taleo: nessuno dei siti propri (Credem, Expleo, Darling/Sonac, International Paper, onsemi, Verisk, Danske Bank, EXL, Epta) pubblica le singole offerte; Mercedes-Benz è già coperta da `held-sitemap-jobposting-jobs-mercedes-benz-com`. Nessuna fonte aggiunta. 2 test nuovi.

## 8 dicembre 2026 — Fonti Phenom dal censimento ATS (in hold)
Phenom non richiede un adattatore nuovo: `employer-sitemap` (sitemap + JSON-LD JobPosting, prefiltro sullo slug) è già in produzione sullo stesso tipo di sito (Thermo Fisher, GE Aerospace). Aggiunte in hold 7 fonti: ASN Bank, BCG, Kerry, LivaNova, Cisco, Ecolab, Orange; robots aperti sui percorsi job, sitemap dichiarate.
Replay in staging: 49 GET, 94 s, **10 stage HR aperti non presenti nel catalogo** (BCG 8 in FR/DE/PT, Ecolab 1 ES, Orange 1 FR). BCG parziale per 2 pagine senza JSON-LD. GE e Thermo restano disattivate (14 cicli vuoti); LivaNova Deutschland usa lo stesso host di LivaNova.
Taleo / Oracle Recruiting Cloud (10 datori, 9 su ORC): **incerto**, i termini Oracle vietano robot e scraping sui «Oracle Web sites» senza chiarire se valgano per i siti candidati ospitati; nessuna fonte aggiunta.

## 8 dicembre 2026 — Attivazione di 12 fonti Homerun e Teamtailor
Su autorizzazione del maintainer: attive BBENG, Fers (+Planbureau Fryslân), GH+O, Kontakt der Kontinenten, Probo, Stichting Move (Homerun) e Inovarion, Renaissance Fusion, TeamViewer, Vako Kozijntechniek, onwelo, Uniflex (Teamtailor). Tolto l'hold da fonti e datori; crawler `auto-*` restano disabilitati.
Replay dell'8/12: 0 stage HR oggi; onwelo e Uniflex senza prova HR nel censimento. Prossimo passo: misura alla raccolta successiva.

## 8 dicembre 2026 — Adattatore Teamtailor
Nuovo adattatore `teamtailor`: legge il feed pubblico `/jobs.rss` dichiarato come `rel=alternate` dalla lista lavori (100 voci per pagina, paginazione con `offset` fino alla pagina corta); 1 robots + 1 GET ogni 100 annunci, URL vincolati all'host rivisto, verifica con `pubDate` come softgarden. Robots consentono `/jobs` (Content-Signal `search=yes, ai-train=no`); i termini Teamtailor vincolano i clienti e non vietano crawling o ripubblicazione.
Fonti in hold: Inovarion, Renaissance Fusion, TeamViewer, Vako Kozijntechniek; onwelo e Uniflex migrate da `employer-sitemap` mantenendo l'ID. KNDS escluso (il link porta a KNDS UK). Replay live: 14 GET, 21 s, 384 annunci letti, 0 stage HR oggi (TeamViewer ha 2 stage non HR; Uniflex «Extrajobb inom HR» escluso).
4 test nuovi; prossimo passo: integrazione e attivazione su autorizzazione.

## 8 dicembre 2026 — Adattatore Homerun
Nuovo adattatore `homerun`: legge il JSON già incorporato nella pagina carriera pubblica (`<job-list v-bind>`), 1 robots + 1 GET per fonte, più le sole pagine vacancy che passano un triage stage/HR; URL vincolati all'host rivisto. Homerun non pubblica date: la presenza nella lista ufficiale vale come current listing (`official-homerun-active-listing-page`). Robots aperti; i termini Homerun vincolano i clienti e non vietano crawling o ripubblicazione.
Fonti in hold: BBENG, Fers (mappa anche il reparto Planbureau Fryslân), GH+O, Kontakt der Kontinenten, Probo, Stichting Move. Replay live: 12 GET, 41 s, 17 annunci letti, 0 stage HR oggi.
4 test nuovi; prossimo passo: attivazione su autorizzazione, poi Teamtailor.

## 8 dicembre 2026 — Adattatore softgarden e attivazione di 5 fonti
Nuovo adattatore `softgarden`: legge il DataFeed pubblico `/jobs.feed.json` dei siti carriera softgarden (1 robots + 1 GET per fonte); URL e ID dei job vincolati all'host rivisto (o al tenant softgarden.io dichiarato). Verifica come annuncio attivo del feed, come Traffit. Robots dei siti: consentono tutti i crawler; imprint dei siti carriera senza clausole su automazione o ripubblicazione.
Fonti: Crown (99 annunci), Siltronic (28), andrena (9), Lauterbach (2), XL2 (7). Replay live: 10 richieste, 145 annunci letti, 0 stage HR oggi (Werkstudent, duale, Schülerpraktikum esclusi). G+H e Martin non espongono il feed.
4 test nuovi. **Attivate l’8/12** su autorizzazione del maintainer (via hold da fonti e datori); i crawler generici `auto-*` restano disabilitati.

## 7 dicembre 2026 — SF-RMK: sitemap in formato RSS
L'adattatore SF-RMK legge ora anche `/sitemap.xml` servito come feed RSS dei job (rss/channel/item/link); altre radici XML restano rifiutate. Test con risposte registrate.
Fonti in hold per Tetra Pak (205 annunci), Bilfinger (783) e Tennant (70): replay live 6 richieste, inventari letti, nessuno stage HR oggi (solo stage tecnici, trainee e Schülerpraktikum, correttamente esclusi).
Prossimo passo: attivazione su autorizzazione, utile per la stagione gennaio–aprile.

## 7 dicembre 2026 — Attivate 5 fonti dal censimento ATS
Su autorizzazione del maintainer: Brückner, Dr. Oetker, IMA (SF-RMK), Intergas (Recruitee) e DELO (Workday wd103).

## 7 dicembre 2026 — Fonti su piattaforme già supportate dal censimento ATS
Dei 22 datori con prova HR su piattaforme supportate (censimento 47893990424): 5 ammessi in hold (Brückner, Dr. Oetker e IMA su SF-RMK, Intergas su Recruitee, DELO su Workday wd103).
Esclusi per termini: Pirelli, Wacker, Arthrex (riproduzione vietata) e Packsize/Sparck (ripubblicazione vietata). Ignite incerto (termini commerciali restrittivi). Sitemap RSS non supportate: Bilfinger, Tennant, Tetra Pak. Futrue: robots Disallow. VTG e 2-CNNCT: nessuna offerta.
Replay live: 2 stage HR genuini (Oetker «Stagiair HR» NL, IMA tirocinio HR formazione IT, idoneità confermata), 13 richieste; ID nuovi senza collisioni.
Prossimo passo: attivazione su autorizzazione; supporto delle sitemap RSS SF-RMK.

## 7 dicembre 2026 — Censimento ATS manuale
Il censimento della PR #201 ha attribuito l'ATS solo a 94 datori su 1.758, senza richieste ai siti. Aggiunti `scripts/ats_census.py` e il workflow manuale `ats-census.yml`: un robots.txt per host e una GET sulla pagina careers per datore, pausa di 2 s per host, nessuna pagina di vacancy. Risultato come artefatto; nessun dato pubblicato modificato.

## 7 dicembre 2026 — Attivate SEIRO e Floreal Holidays
Su autorizzazione del maintainer, dopo la PR #200 (45 incerti: 2 ammessi, 7 esclusi, 36 ancora incerti). I lotti di incerti sono sospesi in attesa del censimento ATS.

## 7 dicembre 2026 — Riesame di 45 datori con precedenti stage HR

2 fonti ammesse in hold e disabilitate, 7 esclusioni, 36 incerti. 202 GET e 23.044.657 byte. Sei host con formati osservati senza lettore.
Replay offline su Floreal Holidays (BE, lead) e SEIRO (CH, current listing). Catalogo 1458 → 1460, zero ID persi. Sway Sourcing resta fuori per un ID JobTech assorbito.
Controlli §7 con Python 3.12 e ripristino dei file del bot. Le prove di candidatura diretta restano da verificare.
Prossimo passo: rivedere le fonti in hold e riprovare dal 14 dicembre i 16 casi con robots illeggibile. [Registro](staging/proven-hr-hirers-activation-20261207.json)

## 7 dicembre 2026 — Attivate 10 fonti di datori che hanno già assunto stagisti HR
Su autorizzazione del maintainer: attivate 10 delle 11 fonti della PR #199 (Amac, Denys, Diakonie Stetten, Perceptric AI, Ron Gastrobar, WVV, Bechtle, Refashion, StaffPoint FI, The Quality Group). BorgWarner resta in hold per i 429 di Workday wd5. Prossimo passo: chiarire gli 83 datori incerti.

## 7 dicembre 2026 — Datori con precedenti stage HR

Da EURES e JobTech, 103 datori senza fonte attiva dopo la riconciliazione. 11 fonti predisposte in hold e disabilitate.
Replay offline `daily collect` e `merge`, sei stage osservati (BE 1 · DE 2 · NL 2 · SE 1), catalogo 1.450 → 1.455 e zero ID persi.
Due fonti rinviate perché la deduplicazione avrebbe assorbito tre ID esistenti. Sonde 295 GET, 31.296.694 byte.
Controlli §7 riusciti, provisioning idempotente e file del bot ripristinati. [Dossier](proven-hr-hirers-2026-12.md) · [Graduatoria](staging/proven-hr-hirers-activation-20261207.json)
Prossimo passo dopo la revisione del maintainer, prove fresche prima di qualsiasi attivazione.

## 7 dicembre 2026 — replay delle fonti in hold
Zurich: abilitato il parser date RMK già esistente per i microdati osservati; fonte disabilitata e in hold.
Replay offline di una risposta Zurich: un nuovo record NL current listing, nessuna candidatura diretta e zero ID persi su 1.449; non è prova live.
Diagnosi live di 12 host in staging: 53 tentativi GET complessivi, 8.307.079 byte; nessun annuncio HR raccolto nella prova iniziale.
Restano budget, redirect fuori scope, identità o paese non dimostrati; Engie e Infineon bloccati da certificati TLS locali.
Test Python 3.12 e controlli §7: vedere la PR; nessuna fonte attivata. Riprendere dalla verifica live Zurich nel prossimo ciclo autorizzato.

## 7 dicembre 2026 — Preparazione verifica manuale wd3
Workflow solo manuale: un GET robots per tenant, 60 s tra richieste, stop al secondo 429; artefatto con esiti e tempi.
Proposta offline solo dopo 25 risposte 200, lotti fino a tre dopo IQVIA e Pfizer; nessuna modifica agli hold.
Test offline e controlli §7; nessuna verifica live, attivazione o pubblicazione effettuata.
Prossimo passo: revisione e integrazione autorizzata; Claude avvia il workflow e valuta l'artefatto.

## 7 dicembre 2026 — L'Oréal esclusa
Su decisione del maintainer, coerente con l'esclusione dalla discovery del 3/12 (restrizione su text/data mining e scraping): `sitemap-careers-loreal-com` disattivata (`excluded-terms`), datore `l-oreal` in hold, 14 record (10 aperti, 4 da verificare) chiusi con motivo dichiarato, ID conservati. Fonti attive 388 → 387.
Il pilota di segnalazioni dirette via email alle organizzazioni è stato scartato dal maintainer.

## 7 dicembre 2026 — Classificatore: «intern» come «interno» e composti finlandesi
Prima ricerca EURES completa (run 47841799465): 160/160 query, 300 richieste, 332 stage HR di cui 15 nuovi (SE 6, CH 3, FR 2, FI 2, NL 1, DE 1); Est 0. EURES è vicino alla saturazione.
Dal campione di 40 scarti e dai nuovi: «Personalsachbearbeiter intern» e «till intern rekrytering» erano impieghi ordinari accettati. Ora «intern» dopo un ruolo tedesco o in formule svedesi richiede prova di studio nel testo; riconosciuti «henkilöstö» e i composti «…harjoittelija».
Quattro esempi etichettati nuovi (238 totali, 0 errori). Gli annunci aperti con «HR Intern (m/f/d)» restano inclusi.

## 7 dicembre 2026 — Recupero TUI e diagnosi budget DE
TUI: collegamento SuccessFactors con ID concordante riconosciuto come current listing, senza verificare il modulo.
Replay locale: quattro lead riaperti (DE 1, NL 1, BE 2), 1.440 ID conservati; nessuna candidatura diretta aggiunta.
BMW 39 GET/3.779.215 byte/43,23 s; Mercedes 18/1.574.120/36,23 s; TUI prima 8/2.992.638/16,41 s, dopo 8/2.992.638/17,14 s.
Nessun budget esaurito nelle misure; BMW resta senza ID di candidatura concordante, Mercedes ha due prove incomplete.
I budget e le pause restano invariati; la disponibilità e i tempi di produzione richiedono verifica nel ciclo ordinario dopo eventuale integrazione.
Controlli §7: 765 test Python 3.12, 62 Node, valutazione senza errori, copertura, build e provisioning.
Finalizzazione offline con Python 3.12: 646 → 650 aperti, 342 → 338 lead, 452 chiusi invariati.

## 7 dicembre 2026 — Pulizia: Amazon e Tilburg University ritirate
Su decisione del maintainer: `amazon-hr-internships` disattivata (robots.txt HTTP 403, RFC 9309) e `auto-tilburg-university` disattivata (annunci di un aggregatore esterno, Nationale Vacaturebank, non vacancy dell'università). Datori in hold per evitare il provisioning automatico.
106 record «da verificare» chiusi con motivo dichiarato in un commit rivisto (32 Amazon, 74 Tilburg), ID conservati. Fonti attive 390 → 388; aperti invariati (646).

## 7 dicembre 2026 — Capacità e ripresa EURES
Ricerca e riverifica: 300 richieste e 52 minuti, pausa minima 10 s; 346/346 note entro 48 ore nel run osservato.
Watchdog: ripresa per modalità oltre 14 ore, marcatore persistente e nessun dispatch con run EURES attivo.
Conservate grafie polacca e ceca/slovacca, aggiunte query irlandese e maltese; varianti regionali non esaustive.
Controlli §7 e test offline; nessuna raccolta live aggiuntiva.
Limiti: capacità effettiva dipende da ritardi, errori e tempi HTTP; dispatch falliti richiedono intervento.
Prossimo passo: dopo integrazione osservare copertura delle query e riverifiche nei run ordinari.
Ricerca manuale 47834799385: solo 68 richieste e 24 query (lotto di 1/7), 2 ID nuovi, 1.933 scarti «not-hr-student-role». Ora una ricerca percorre tutta la rotazione fino al budget e il report conserva 40 titoli scartati per l'audit.

## 7 dicembre 2026 — Pilota agenzie PL, CZ, SK, HU, RO e BG
Esaminati 12 siti nazionali con massimo 4 tentativi ciascuno: 3 esclusi (2 già registrati), 9 incerti e nessuna fonte ammessa.
Nel [dossier](agenzie-est-2026-12.md) sono documentati termini, robots, costi e un indizio HR a Sofia. PR #193 chiusa: integrato solo il dossier.
Simulazione offline: 1.435 ID conservati, nessuna variazione dei conteggi e 390 fonti attive. Controlli §7 superati con Python 3.12 e Node.
Per un eventuale seguito, chiarire i termini pubblici di Randstad HU/RO e Manpower BG prima di un replay sui dettagli.

## 2026-12-07 — Verifica dei lead residui e prova Current listing
Adecco FR, 8 casi. Tre HTTP 404, un annuncio oltre 180 giorni senza scadenza, quattro JobPosting coerenti con segnali di alternanza esclusi dalle regole FR.
Su 58 lead Adecco, 26 già esclusi, 20 oltre 180 giorni e 12 recenti da ricontrollare. Un solo JobPosting per pagina e URL dichiarati coerenti con l’inventario. [Raccolta](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/47779224566)
Cinque fonti aggiuntive. ID Cegid diverso dal dettaglio, percorso FR e attribuzione Saur da rivedere, due redirect e una chiusura. Estensione rinviata.
Adecco 9 GET, 535.543 byte, 20,725 s. Altre fonti 10 GET, 833.412 byte, 80,326 s. Replay FR/NL, zero riaperture, zero candidature dirette, 1.435 ID conservati.
§7 superato con Python 3.12 (760 test), Node (62), valutazione senza errori, copertura, build, provisioning, validazione e metriche.
Controllo sugli aperti di main. 50 GET, 8.457.626 byte, 98,806 s. Adecco 37/37 e Marriott 8/8 restano aperti con entrambe le regole. Sui 48 dettagli, 47 restano aperti e un ABB risponde HTTP 410 con entrambe. Zero retrocessioni dovute alla PR.
Prossimo passo dopo un eventuale merge. Monitorare la raccolta ordinaria e usare prove dell’inventario per valutare eventuali estensioni.

## 7 dicembre 2026 — Controllo CI del diario
Le PR non possono modificare il diario consolidato; i frammenti aggiunti rispettano intestazione e limite di otto righe.
Il controllo opera solo sulle PR, così la consolidazione su main resta consentita.
Test mirati e verifiche §7 con Python 3.12 e Node; nessuna variazione del catalogo.
Prossimo passo: revisionare la PR e verificare il job CI dopo l'integrazione.

## 7 dicembre 2026 — monitoraggio operativo
Monitor orario per fonti fallite con record a rischio, EURES e slot mancanti; issue riutilizzate e chiuse al rientro.
Solo per collect è previsto un recupero automatico tracciato dopo 26 ore; nessuna richiesta ai siti dei datori.
Fixture Bosch, budget EURES, ritardo tollerato e idempotenza; controlli CI eseguiti in Python 3.12 e Node.
Limiti: data iniziale ricostruita dagli snapshot disponibili; artefatti EURES mancanti non provano il rientro.
Prossimo passo: revisione della PR e verifica del primo ciclo dopo eventuale integrazione.

## 6 dicembre 2026 — Lotto CEE in hold: ricognizione incompleta

20 candidati preliminari: 3 esclusi per termini, 17 incerti; nessuna attivazione.
[Dossier](cee-hold-batch1-2026-12.md).
Python 3.12: 731 test; Node: 61; valutazione senza errori; build e controlli dati superati.
Nessun replay o stima di durata: completare verifiche e misure prima di proporre il lotto.
PR #185 chiusa senza attivazioni: integrato solo il dossier; il prossimo lotto ripartirà da ATS supportati e termini chiari dopo la misura EURES dell'11/12.

## 4 dicembre 2026 — Fonti ATS CEE preparate in hold
Quattro fonti nuove disabilitate; Atos già in hold. Cinque tenant proposti, nessuna attivazione.
Replay parziale: 59 GET, 17.229.614 byte, 51,670 s HTTP; zero stage HR osservati.
Simulazione offline: 611 stage aperti e 1.408 ID invariati, zero persi; due provision a 389 fonti attive.
§7: 725 test Python 3.12, 61 Node, valutazione, copertura e build superati.
Limiti e prove nel [dossier](cee-supported-ats-2026-12.md); revisionare i casi incerti e decidere separatamente il rollout.

## 6 dicembre 2026 — eRecruiter e Traffit per i datori polacchi in hold

Cinque datori in hold identificati nel [dossier](pl-ats-erecruiter-traffit-2026-12.md). eRecruiter fermato per percorsi vietati o condizioni non verificabili.
Traffit via JSON pubblico con budget. Helprise e SOFLAB disabilitate, due replay completi con 63 pubblicazioni e zero stage HR. JIT resta in hold per inventario incompleto.
1.427 ID conservati. Python 3.12, Node, valutazione, copertura, build, validazione e provisioning superati, 390 fonti attive invariate.
Prossimo passo: revisione delle due fonti nel [registro](staging/pl-ats-activation-20261206.json) e decisione separata su un eventuale rollout.

## 2026-12-06 — Current listing per employer-sitemap
Lettura live di JobPosting sullo stesso URL rivisto e con lo stesso ID, senza chiusura e con scadenza valida o pubblicazione entro 180 giorni.
Campione Adecco e Marriott: 12 tentativi GET inclusi 2 robots.txt, 2.276.378 byte, 116 s, pause ≥2 s. Nove JobPosting con ID e data, zero validThrough. Due risposte parziali e un timeout DNS.
Replay sulle 7 risposte complete: FR 0→4 aperti, NL 0→1, PT 0→1. Candidature dirette 0→0, ID persi 0. Un annuncio FR escluso per alternanza.
Il dettaglio parziale di Arras contiene «stage alterné» ed è rimasto fuori dal replay. I 101 lead visibili residui includono i record fuori campione.
Controlli §7 con Python 3.12, Node, valutazione con zero errori, copertura, build, provisioning idempotente e validazione del catalogo.
Dopo l’eventuale merge, misurare lo stesso passaggio nel primo run ordinario delle due fonti.

## 2026-12-06 — Budget EURES separati
Due riverifiche e due ricerche al giorno, 10 s fra richieste. Rotazione persistente delle 157 coppie e ripresa quotidiana delle produttive. [Dossier](eures-search-budget-2026-12.md)
Staging con 8 query eseguite, 2 stage aperti osservati (NL e SE), 1 nuovo ID dopo deduplica, zero ID persi, 343/343 riverificati entro 48 ore e zero aperti oltre 36 ore dopo un retry.
Python 3.12 con 731 test, Node con 61, valutazione con zero errori, copertura, build e provisioning idempotente.
Prossimo passo dopo l'eventuale merge: misurare 157/157 coppie in sette giorni e monitorare la riverifica al publish.

## 6 dicembre 2026 — HP e Stryker Workday di nuovo in hold
Run Workday [47604207589](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/47604207589): 429 al primo robots IQVIA (wd1, cluster fermato) e alla sitemap HP (wd5). HP e Stryker Workday tornano in hold; Stryker resta coperto dalla sitemap careers.stryker.com. Hitachi, IQVIA e Pfizer restano attivi: un altro 429 su wd1 porta l'intero cluster in hold come wd3.
Bosch: `jobs.bosch.de` risponde 404 DEPLOYMENT_NOT_FOUND dal 3/12; 27 record restano da verificare, nuova verifica il 13/12 prima di disattivare.

## 5 dicembre 2026 — Correzione `Client.check()` nella raccolta mirata
`python -m collector.pipeline --sources` falliva sulle fonti universal-employer perché il `Client` senza budget non esponeva `check()`. Aggiunto un `check()` neutro; `BudgetClient` continua a far rispettare i limiti e il rilevamento dei client limitati resta invariato.
Test nuovi in `tests/test_client_check.py`; 727 test Python 3.12, 61 Node, valutazione, copertura, build e provisioning idempotente superati.

## 5 dicembre 2026 — Diagnosi stage Europa centro-orientale
[Diagnosi](cee-diagnosi-2026-12.md): 22 stage aperti nella regione; 7 fonti attive solo regionali, 164 datori in hold. Deficit a monte, non di classificazione.
Ipotesi geografica respinta con raccolta mirata su sei fonti (166 operazioni, 36,4 MB, 1.421 → 1.421 ID); residuo JDE NL e difetto `Client.check()` nel comando `--sources` documentati.
AGENTS.md, README e architettura allineati a Python 3.12. Prossimo passo: revisione PR #181 e attivazione a lotti.

## 5 dicembre 2026 — Seconda tranche Workday attivata
Ordine fisso dei sette tenant; Hitachi e Stryker (wd1) e HP (wd5, ultimo) attivati dal maintainer (PR #182) dopo il run 47474660756 senza 429 su wd1.
Nessuna GET live e nessun replay per questa tranche; prove precedenti e piano nello [staging](staging/workday-tranche2-activation-20261205.json).
Verifiche: 725 test Python 3.12, 61 Node, valutazione, copertura, build e due provisioning idempotenti superati.
Prossimo passo: verifica nel run notturno del 6/12, rientro in hold su 429; controllare doppioni Stryker (sitemap careers.stryker.com + Workday).

## 2026-12-04 — Rilevazione ATS nelle careers CEE
Esaminate 175 righe candidate «altro»: 48 segnali su 42 datori distinti, senza replay o attivazioni; dettagli e prove nel [dossier](cee-member-discovery-2026-12.md).
Spesa 382 GET, 46.044.991 byte e 211,520 s HTTP; massimo 3 GET per datore, wd3 ed esclusioni rispettati.
Coda invariata a 166 host, 42 indicazioni aggiornate; provisioning idempotente e 389 fonti attive.
Python 3.12: 725 test; Node: 61; valutazione, copertura, build, anteprima, validazione e metrica paese superate.
Prossimo passo: riesaminare termini, layout e accessibilità prima di proporre eventuali attivazioni separate.

## 4 dicembre 2026 — Rotazione universal-employer
[Dossier](universal-employer-rotazione-2026-12.md): 225 fonti analizzate; 92 configurate in rotazione settimanale con promozione quotidiana al primo stage HR e protezione degli annunci noti.
Replay Python 3.12: 611→611 stage aperti, 1.407→1.407 ID, zero persi; GET regolari stimate 7.955→4.573 medi. La rotazione può perdere stage comparsi tra visite.
Verifiche offline §7 e provisioning idempotente; nessuna raccolta live o attivazione. Prossimo passo: revisione, poi misurare il primo ciclo ordinario se integrato.

## 4 dicembre 2026 — Ripresa ABSL Polska, senza attivazione

[Dossier e risultati](cee-member-discovery-2026-12.md#ripresa-absl-polska--limite-di-600-get): 163/172 righe esaminate, 9 rimaste al limite, 4 già censite e 65 nuovi datori in hold. 600 GET, 40.509.610 byte, 367,059 s HTTP. Coda `part_a` 100 → 166 host; nessun replay live o attivazione. Provisioning idempotente, 389 fonti attive invariate. KION e Ingka sono ricondotti al registro; l’identità rockwell resta ambigua.
Prossimo passo: revisione della PR, delle nove righe sospese e dei termini prima di qualsiasi proposta di attivazione.

## 4 dicembre 2026 — Robots RFC e ripresa discovery CEE
Client robots aggiornato: 401/403/429, 5xx, timeout e challenge fermano; termini invariati.
[Ricognizione](cee-member-discovery-2026-12.md): 395 GET, 30.348.697 byte, 180,137 s HTTP; 33 nuovi datori in hold, 100 host in coda.
PL 0→290 membri e 0→49 candidati; CZ 9→9, BG 22→22, HU 21→24, SK 9→12 candidati.
Ricalcolo offline: sette 403 già bloccati; Nokia e HEINEKEN rimossi dalla coda, zero nuove GET.
716 test Python 3.12, 61 Node, 217 esempi, copertura, build, validazione e provisioning idempotente superati; catalogo invariato.
Prossimo passo: revisione dei match e dei termini; la ricerca PL resta parziale per quota e per i limiti dell’elenco pubblico.
Main aggiornato a `48bf7a1` durante il lavoro: catalogo esterno non modificato dalla PR; nessun controllo post-merge.

## 4 dicembre 2026 — Inventario datori GBS dell’Europa centro-orientale

[Dossier](cee-member-discovery-2026-12.md) e [inventario](staging/cee-member-candidates-2026-12-04.json). CZ 97, BG 56, HU 57 e SK 41 voci. 61 righe candidate, 56 host in coda e 40 nuovi datori in hold.
315 GET nel primo passaggio e 42 nella revisione, 37 223 688 byte e 276,39 s HTTP. PL, RO, LT ed EE fermati in preflight. LV senza nomi testuali.
§7 superata. Due provisioning identici con 400 fonti attive. Catalogo invariato, 1 406 ID conservati. Nessun replay live.
Prossimo passo: il maintainer rivede gli abbinamenti dai loghi e sceglie gli host per la revisione dei termini.

## 4 dicembre 2026 — Hold Workday wd3 e circuito per cluster
Il [run 47263127953](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/47263127953) mostra 429 su robots wd3; 11 fonti e datori in hold, ID conservati.
La corsia blocca il cluster al primo 429 e l'intera corsia dopo tre cluster distinti; IQVIA e Pfizer passano per primi. Discovery e candidati wd3 esclusi; tre candidati wd5 nel [dossier](workday-slow-lane-2026-12.md), non attivati.
Replay offline a parità di elaborazione: 614→614 aperti, 34→34 diretti, 384→384 lead, 1.406→1.406 ID, zero persi; non prova disponibilità live.
Verifiche §7 e test mirati; nessuna raccolta live o attivazione. Prossimo passo: revisione, poi controllo del primo ciclo ordinario; riammissione wd3 solo dopo nuova verifica.

## 3 dicembre 2026 — Chiusura dei Lead con ritiro ripetuto
[Dossier F1](verifiche-scadute-2026-12.md) sui 47 ID di `a24bcf3`. Nove dettagli Randstad IT e Grupo RAS rispondono ripetutamente 410.
La raccolta chiude solo dopo tre riscontri su giorni distinti in almeno 48 ore, con stesso URL in 410 e codice assente dalle sitemap lette.
Replay senza rete: F1 47→38, 616 aperti, 259 Current listing, 35 diretti, 1.399 ID e 0 persi. Zero GET aggiuntivi.
§7 superata con 692 test Python e 61 Node. Stima collect.yml 11–20 minuti.
Prossimo passo: revisione del maintainer e confronto dopo tre osservazioni ammissibili dei cicli programmati.

## 3 dicembre 2026 — Audit dei Lead e verifica a costo ridotto
[Dossier](audit-lead-2026-12.md) su 381 Lead visibili e 1.395 ID. Campione di 25 Lead: 36 GET, 4.111.626 byte, 243,16 s, zero promozioni live.
Riuso del dettaglio appena verificato, diagnosi della fase di errore, date ISO Randstad e careers L’Oréal escluso dalla discovery su richiesta.
Fixture a budget fisso: 617 → 618 aperti, 35 → 36 candidature dirette, 381 → 380 Lead, zero ID persi.
§7 superata con raccolta mirata su fixture. Stati delle fonti e catalogo pubblicato invariati.
Prossimo passo: verificare la presenza in sitemap del candidato Randstad e chiarire il testo dei termini carriera L’Oréal.

## 3 dicembre 2026 — Fonti pubbliche LV e NO
[Studio](open-data-lv-no-2026-12.md): CSV NVA 1.052 vacancy, 10 titoli HR, 0 stage HR osservati; 1 GET, 259.056 byte, 0,416 s.
Catalogo main 1.395 record: 0 LV e 0 NO, quindi nessuna sovrapposizione EURES osservabile; dettagli CSV non letti.
NAV richiede token e rimozione/aggiornamento immediati: nessuna registrazione o richiesta al feed.
Nessun adattatore, fonte, attivazione o modifica del catalogo; risultato limitato ai titoli e alla fotografia corrente.
Prossimo passo: revisione del dossier e decisione del maintainer sui termini NAV.

## 3 dicembre 2026 — Fonti agenzie nord ed est
[Revisione e misure](agenzie-nord-est-2026-12-03.md): tre fonti disabilitate e in hold, nessuna attivazione; Hays/Tessero, Manpower RO, Morgan McKinley e Randstad CZ esclusi dalla discovery.
Replay 16 GET, 2.985.033 byte, 28,85 s, zero stage HR osservati; StaffPoint parziale, Barona 403, Trenkwalder richiede adattatore.
Regole HU/FI/SE/CZ/RO e 217 esempi senza errori; 686 test Python 3.12, 61 Node, coverage, build, validazione e provision idempotente superati.
Prossimo passo: revisione, poi chiarire i percorsi e l'eventuale adattatore prima di proporre rollout.

## 2 dicembre 2026 — agenzie BE e verifica multilingue
[Dossier](agenzie-be-multipaese-2026-12-02.md): Randstad BE in hold; replay live 1 stage HR, idoneità non dichiarata, nessuna candidatura verificata.
Discovery esclude Adecco.com, Synergie BE, Manpower BE, Start People e Michael Page PL; clausole nel dossier.
Regola BE distingue iscrizione universitaria da registrazione come disoccupato; aggiunti esempi e test delle esclusioni.
Verifiche Python 3.12, Node, valutazione, copertura, build e idempotenza provision; nessun merge o attivazione.
Prossimo passo: revisione della PR e verifica candidatura e budget Randstad prima di proporre rollout.

## 3 dicembre 2026 — Rallentamento e arresto della corsia Workday
Il [run 47038469414](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/47038469414) registra 36 GET, 921.120 byte letti, 11m50s e 27 risposte 429 su 14 dei 15 tenant. Lilly ha recuperato dopo un 429. I 12 worker partivano insieme. Le GET del percorso ordinario erano già in coda a 20 s.
Un worker effettivo, coda unica per tutte le GET, pausa configurabile, crawl-delay e Retry-After. Il primo 429 ferma l’host e il terzo host con 429 ferma la corsia. Log per GET e riepilogo per host nell’artefatto.
Una fixture senza rete copre robots, sitemap, redirect, dettaglio e candidatura con 6 GET, 1.589 byte e 131 s simulati. Arresto dopo 3 GET, 0 byte e 40 s simulati nello scenario con tre host limitati.
Verifiche locali della §7 passate, con raccolta coperta da fixture. Catalogo identico, 1.387 ID conservati, 628 stage aperti, 36 candidature dirette verificate e 466 lead.
Primo ciclo con la correzione da verificare dopo revisione e integrazione autorizzata. Registri delle fonti e pianificazione invariati.

## 2 dicembre 2026 — Revisione SF-RMK e termini
[PR #168](https://github.com/nightlydeveloper8/eu-hr-internships/pull/168) integrata su autorizzazione del maintainer; Nestlé invariata, nessuna clausola trovata nel testo linkato dal footer.
Sei domini aggiunti alle esclusioni della scoperta su richiesta; ambito e citazioni dei testi in [dossier](sf-rmk-terms-2026-12-02.md).
I quattro robots rispondono 200 ma non dichiarano sitemap; Metso ha un divieto di riproduzione/archiviazione nel testo linkato.
Atos in hold: replay 0 candidati su 727 URL, 2 GET / 138.531 byte / 2,28 s; nessuna attivazione o modifica del catalogo.
Prossimo passo: verificare condizioni e sitemap ufficiali, quindi preparare e misurare solo fonti ammesse.

## 2 dicembre 2026 — Prima tranche Workday attiva ed esclusione BAT
Su autorizzazione del maintainer: 15 tenant Workday attivi nella corsia lenta (pausa 20 s), scelti tra quelli senza 429 nel replay: Lilly (IE), KION, Sanofi (PL), Zebra, FNZ (CZ), Airbus, Air Liquide (PT), Valeo (HU), Covestro, Adient (SK), Infobip (HR), IQVIA, Pfizer (GR), Aalto (FI), Telia (SE/FI/LT). Philips resta in hold: il datore ha già una fonte attiva.
BAT esclusa in modo permanente per divieto di scraping nei termini; `employer-bat` disattivata, `careers.bat.com` tra gli host esclusi della scoperta, l'unico annuncio aperto chiuso con motivo dichiarato (ID conservato).
Verifiche: 677 test Python, test Node, build e provisioning idempotente. Prossimo passo: controllare i 429 nei run reali per una settimana, poi la seconda tranche.

## 2 dicembre 2026 — Corsia lenta Workday
Corsia separata alle 02:47 UTC, coda unica con 10 s di pausa; stima del lotto 19m17s al giorno.
53 replay, 137 GET, 10.607.869 byte, 46 risposte 429 e 7 lead; nessuna prova di candidatura v2.
36 fonti disabilitate e in hold, 8 esclusioni registrate; prima tranche proposta di 28 fonti.
Simulazione 620→620 aperti, 451→458 lead, 1.371→1.378 ID e zero persi.
Locali verdi: 677 test Python 3.12, 61 Node, valutazione, provisioning, copertura, catalogo e build.
Prossimo passo: autorizzazione esplicita per la tranche. [Dossier e tabella](workday-slow-lane-2026-12.md).

## 2 dicembre 2026 — Replay dei tenant Workday
61 tenant distinti, 22 replay, un lead IE (Lilly R-115672), zero candidature v2 dimostrate.
Lilly disabilitata e in hold nella [PR #164](https://github.com/nightlydeveloper8/eu-hr-internships/pull/164). Replay con #165 applicata localmente.
Simulazione 624→624 aperti per paese, 1.371→1.372 ID, zero persi, stima conservativa 12m07s.
Python 3.12: 660 test sul ramo, 9 Workday sul checkout di replay. Superati Node, valutazione, catalogo, provisioning, copertura e build.
Prossimo passo: prova v2 per Lilly R-115672. [Dossier e tabella](workday-tenant-2026-12.md).

## 2 dicembre 2026 — Replay Workday Irlanda
Cinque tenant rivisti. Lilly R-115672 a Kinsale è un lead live; zero candidature v2 dimostrate.
Solo Lilly resta disabilitata e in hold. Fidelity, Regeneron e Logitech escono dalla preparazione.
Simulazione IE 0→0 aperti, 0→1 lead, 1.371→1.372 ID, zero persi, stima conservativa 12m07s.
Python 3.12: 661 test; Node: 61; valutazione, provisioning, catalogo, copertura e build riusciti.
Prossimo passo: dimostrare la candidatura per R-115672. [Dossier e misure](irlanda-ssc-2026-11.md).

## 1° dicembre 2026 — Lettore Workday per board pubblici
Adattatore sitemap e JobPosting con filtro HR, ID stabile e verifica same-ID in sola lettura. Nessuna attivazione o migrazione.
[Accesso, misure e candidati](workday-2026-12.md): sei robots HTTP 200, sei tenant in hold per accesso incerto, otto fonti generiche candidate.
Simulazione con hold: 1.343 → 1.343 ID, zero persi. Resa live e candidature v2 dei tenant non dimostrate.
Prossimo passo: chiarire i termini dei singoli board e il secondo host di Fidelity prima di un replay live.

## 30 novembre 2026 — Home con mappa in primo piano e schede ridisegnate
La home si apre sulla mappa: l'elenco degli annunci compare solo con "Browse all", un paese scelto, un filtro nell'URL o il link Internships.
I conteggi di Paesi Bassi, Belgio e Lussemburgo restano sulla mappa, impilati nel Mare del Nord con linea guida, invece del riquadro a parte.
Schede: monogramma colorato per datore, luogo con icona, riga lingua evidenziata, fatti in chip con icone, livello di prova nel piè di scheda, etichetta New entro 7 giorni.
Schede corporate sempre limitate ai metadati (#144), con pulsante verso il sito del datore.
Verifiche: 61 test Node, test Python 3.12, build; nessun overflow a 375 e 1440 px. Solo src/ e un test; nessun dato toccato.
Su richiesta del maintainer, "Most openings" diventa una striscia sotto la mappa (mobile: subito dopo la mappa).

## 30 novembre 2026 — lingue degli stage
Campione di 103 stage, inclusi tutti i 7 DK; 0 dichiarazioni di inglese sufficiente nei testi letti.
Annunci corretti 96/103 → 103/103; livelli richiesti/graditi corretti 3/4 → 11/11, con copertura 4/71 → 11/71.
Lettura JKS per le sole lingue e interfaccia senza filtro sulla sufficienza; catalogo e 1.328 ID invariati.
Verifiche locali: 660 test Python 3.12, 60 Node, 181 esempi, coverage, build e provisioning idempotente.
Limiti e [rapporto](lingue-2026-11.md): testi EURES talvolta troncati, nessun annuncio realmente bilingue dimostrato.
Prossimo: revisione della PR e, dopo eventuale merge autorizzato, controllo del primo ciclo ordinario.

## 30 novembre 2026 — riesame segnali ATS
Riesaminati 14 tenant: due fonti preparate disabilitate e in hold; sei escluse per identità o termini incerti.
[Tabella, prove v2 e accesso](staging/ats-segnali-hr-20261130.md): due form same-ID nel lotto, nessun invio.
Replay: 1.321 → 1.323 ID, zero persi; verificati 635 → 637, lead 365 → 365, dirette 43 → 45.
Nessuna attivazione; prossimo passo: revisione dei termini e budget prima di eventuale rollout autorizzato.
Decisione (maintainer, PR #161 chiusa): submit Personio disabilitato nel markup statico è atteso (form attivato da script vietati dal robots del CDN), non prova di chiusura; feed XML + form same-ID restano prova v2 sufficiente.

## 30 novembre 2026 — fonti danesi in hold
JKS: recupero Fredericia con triage e classificazione limitati alla fonte; Frederikshavn risulta scaduta.
Replay parziale DK 6→7 stage, 0→0 inglese e inglese sufficiente documentato; 1.321→1.322 ID, 0 persi.
Recall URL esatti sui 14 annunci DK dei CSV: 4→5; Maersk e Relesys non trovati nello staging corrente.
Johnson Workday presente in sitemap; termini del gruppo da chiarire. Tre fonti preparate disabilitate e in hold.
Staging mirato: 15 chiamate GET iniziali, almeno 16 GET con redirect, 6.115.116 byte letti, 11,958 s richiesta; non include esplorazione precedente.
Prossimo: rivedere i termini e verificare vacancy correnti prima di proporre qualunque attivazione.
Verifiche locali: Python 3.12 (656 test), Node (59), valutazione 181 casi, build e provisioning idempotente.

## 29 novembre 2026 — Danimarca e Norvegia
Su main `5ef3d98`, DK ha 6 stage correnti in danese presso JKS e 0 in inglese. NO mancava dal perimetro.
Il [dossier DK/NO](danimarca-norvegia-2026-11.md) documenta 60 richieste EURES in staging, 53/277 ID unici e 0 ammessi come stage HR per DK/NO.
Aggiornati perimetro NO, filtri, conteggi delle lingue e vocabolario. Replay 1.321 → 1.321 ID, zero persi e zero nuovi. Nessuna fonte attivata.
Python 3.12: 654 test. Node 22: 59 test. Valutazione 177 casi senza errori, coverage, build e provisioning idempotente.
Prossimo passo: revisione della PR. Dopo un eventuale merge autorizzato, verificare i primi risultati del ciclo ordinario e gli annunci in inglese.

## 29 novembre 2026 — Cadenza e copertura EURES

[PR #154](https://github.com/nightlydeveloper8/eu-hr-internships/pull/154) integrata con squash `8adc681` e CI verde con Python 3.12. EURES alle 16:17 e 04:17 UTC, budget 45 minuti e timeout 60.
Due dispatch EURES in [45m14s](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/46301944563) e [47m22s](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/46306253669). 353/353 ID entro 24 h e 353/353 entro 48 h, ricontrollo più vecchio 1.37 h, 0 mai ricontrollati.
[collect 8m50s](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/46310774592) ha importato il secondo snapshot. 1321 → 1321 ID, 0 persi. Aperti totali 645. Richieste EURES per giro 480 → 270 / 270. Aperti EURES 333 → 330.
Monitor a 36 ore e soglia di capacità 0,6 volte gli ID noti. Discovery a 40 sotto 20 minuti, a 20 dalla soglia. Prossimo controllo sul ciclo ordinario a 12 ore.

## 29 novembre 2026 — Corsia EURES indipendente

[PR #153](https://github.com/nightlydeveloper8/eu-hr-internships/pull/153) integrata con squash `fe78a9d` dopo CI verde con Python 3.12. Il monitor [#151](https://github.com/nightlydeveloper8/eu-hr-internships/issues/151) ha rilevato 662 → 438 stage aperti. Il campione riproducibile di 30 fra 219 ID EURES diventati unverified il 26 novembre contiene 28 annunci ancora pubblicati e 2 HTTP 404, verificati con intervalli di almeno 10 s.

EURES parte alle 04:17 UTC con budget di 480 richieste e timeout di 90 minuti. Usa fino a metà budget per i lookup dei noti dal meno recente, poi il filtro internship e le query a coppie ordinate per resa negli ultimi sette giorni. Un lookup HTTP 404 prova la chiusura. Collect può importare una volta lo snapshot completato da meno di 48 ore.

[Dispatch EURES 46242982753](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/46242982753) riuscito in 1h20m47s, con 480 richieste, 239 lookup su 381 ID noti e 64 risposte 404. [Dispatch collect 46249533121](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/46249533121) riuscito in 8m11s. Snapshot importato. Aperti EURES 98 → 333, aperti complessivi 413 → 647, ID catalogo 1266 → 1321, 0 persi. Prossimo controllo nel ciclo pianificato sulla rotazione dei lookup e sulla copertura entro 48 ore.

## 26 novembre 2026 — Gate distinti per la scoperta e le migrazioni

Le migrazioni mantengono ID, alias e stato di attivazione e non richiedono slug o current listing. Nuove fonti soggette ai gate di accesso, idoneità e prova. Tetto condiviso di 20 e stima sotto 35 minuti.
Controllo di variazione con due GET, fallback e lettura mirata fino a 12 per host modificato, replay fino a 12. Robots negato in cache, mancata lettura ritentata al massimo tre settimane.
Issue con imbuto separato, piattaforme senza adattatore in produzione e passi mancanti del replay. Prossimo controllo nel dispatch e nella raccolta successiva.

## 26 novembre 2026 — Pubblicazione e tempi della scoperta settimanale

[Run #148](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/45787800451): 2.057 host, 3.686 GET di preflight. Solo Girteka ha superato il replay. Push respinto dopo il publish concorrente, retry cancellato a 90 minuti.
La scoperta usa 16 shard, cache dei validatori e del contenuto, replay concorrenti e finalizzazione ordinata. Condivisione del gruppo con collect, rebase limitato e issue anche su errore del push.
Le 203 migrazioni restano soggette a robots, revisione della piattaforma, configurazione e prova. La durata in produzione e la conservazione degli ID si misurano al dispatch e alla raccolta successiva.

## 26 novembre 2026 — Scoperta settimanale delle fonti

La scoperta legge robots e una sitemap per host. Le configurazioni riviste passano al replay live, con tetto di 20 attivazioni settimanali, stima sotto 35 minuti e ID di fonte conservati. Il controllo sul run giornaliero riporta le aggiunte e applica il rientro.
[#147](https://github.com/nightlydeveloper8/eu-hr-internships/pull/147): tre Grafton e Michael Page PT esclusi per termini. Uniflex scaduta. La sitemap StaffPoint conteneva 707 URL e nessun percorso di dettaglio, mentre il vecchio stage del lotto 08 era già scaduto. Il nuovo triage riconosce uno slug Manpower LU nel campione archiviato; termini e stato della vacancy da verificare. Le altre sette agenzie restano a zero slug compatibili.
Il seed SF-RMK Girteka ha una scheda LT individuata in staging. Rilettura live e attivazione condizionata al dispatch.
Prossimo passo dopo CI e merge: dispatch del workflow e verifica dell’issue e della raccolta successiva.

## 25 novembre 2026 — PAESI-PICCOLI

[Registro del lotto](staging/paesi-piccoli-20261125.md). Replay live su ec2b201 con BYD e JKS, DK 0 → 6 e HU 3 → 5 aperti, 1.205 → 1.215 ID, zero persi. Stima 24m34s. Randstad PL già attivo, otto schede correnti al controllo.
Prossimo passo: verificare il primo publish e rientrare oltre 45 minuti, al timeout di uno shard o alla perdita di un ID. Restano gli host residui e l'integrazione dei candidati universitari, D rinviato.

## 25 novembre 2026 — Revisione dei termini corporate e schede essenziali
Il titolo misto Volkswagen conserva l’ID nel replay storico ed è escluso. Dieci host TLS su dieci leggibili dalla CI Python 3.12. Thyssenkrupp recupera l’XML e resta in hold per identità del datore. Erste resta in hold per XML troncato.
[Riesame e stato dei 17 host](staging/corporate-terms-revision-20261125.md). Replay 584 → 599 aperti, 18 nuovi ID, zero ID persi e nessun titolo escluso. 17 fonti attive, 21 in hold. Stima 28m38s.
Verificare il primo publish. Rientro autorizzato oltre 45 minuti, al timeout di uno shard o alla perdita di un ID.

## 24 novembre 2026 — Migrazione delle sitemap corporate già ammesse
Replay dei 17 host su 8b7f061. Attivate cinque sitemap e sostituiti i cinque collector dello stesso host. Le altre 12 fonti nuove restano in hold e i collector precedenti restano attivi.
[Rapporto di staging](staging/corporate-sitemap-migration-20261124.md): 589 → 602 aperti, due nuovi ID, zero ID persi, nessun titolo escluso. Stima conservativa 27m52s.
Verificare il primo publish e ripristinare i vecchi collector se la raccolta supera 45 minuti, uno shard va in timeout o si perde un ID.

## 24 novembre 2026 — Rollout corporate della PR #142
Il maintainer ha autorizzato Mercedes-Benz Group e TUI. Workday e 57 fonti corporate restano in hold. Kering esclusa e Richemont sospesa.
[Simulazione](staging/held-career-activation-simulation-20261124.md): 578 → 589 aperti, +9 DE e +2 HU, 13 nuovi ID, zero persi. [Coda delle 57 fonti](corporate-da-rivedere.csv) con segnali storici del censimento.
Verificare il primo publish e applicare il rientro autorizzato se la raccolta supera 45 minuti, uno shard va in timeout o si perde un ID.

## 24 novembre 2026 — raccolta indipendente per gli host lenti

Gi Group passa dalla corsia critica di collect.yml a slow-hosts.yml, con cadenza invariata di 120 s, cron alle 03:17 UTC, timeout di 60 minuti e artefatto valido per 48 ore. Il publish delle 06:17 UTC continua con o senza uno snapshot recente.
Verifiche locali su stato assente, scaduto e riusato, conservazione ID e provisioning idempotente. Baseline [35m30s](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/45387756065), 1.104 ID e 578 stage aperti.
Prossimo passo: dispatch della corsia lenta e verifica del primo publish che consuma l’artefatto, con obiettivo sotto 26 minuti.

**24 novembre 2026.** Correzioni alla raccolta sulla [baseline da 23m21s](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/45380157707). Gi Group usa solo la fonte sitemap nella corsia parallela, con 120 s fra richieste, fino a 15 dettagli e 33 minuti di budget. Il merge riclassifica i titoli misti conservando gli ID e normalizza il testo duplicato di SF-RMK. EURES conserva il tetto di 330: con i 10 s del robots.txt applicati esplicitamente, 600 e 900 richiedono rispettivamente almeno 99m50s e 149m50s per raggiungere il tetto. Il budget della fonte è 15 minuti per lasciare margine al resto dello shard. Verificare il prossimo publish e ripristinare le modifiche se il ciclo supera 45 minuti, uno shard va in timeout o si perde un ID.

**24 novembre 2026.** [Rollout #139](diario/operations/rollout-139-20261124.md), configurazione autorizzata per 16 fonti. Prossimo controllo sul primo publish, con confronto degli ID, qualità dei titoli e durata degli shard.

**24 novembre 2026.** [PR #139](https://github.com/nightlydeveloper8/eu-hr-internships/pull/139), [CORPORATE-RMK](corporate-rmk-2026-11.md). Rettificato l’accesso dei tre tenant tedeschi, dieci fonti in hold, zero ID persi, +38 offerte correnti simulate. Restano il censimento per emittente dei sette indici e le verifiche d’accesso documentate, poi FR-ATS.

**24 novembre 2026.** [PR #139](https://github.com/nightlydeveloper8/eu-hr-internships/pull/139), [AGENZIE-PL](agenzie-pl-2026-11.md) concluso. Randstad Polska in hold. Simulazione con zero ID persi, 0 → 7 stage aperti e recall 0/20 → 0/20. Ramo riallineato a main dopo #138, con registri e rollout italiani conservati.

**24 novembre 2026.** [PR #139](https://github.com/nightlydeveloper8/eu-hr-internships/pull/139), [Germania](agenzie-de-2026-11.md) verificata nei lotti AGENZIE-DE e DE-CORPORATE. DB in hold, un nuovo lead confermato, 36 → 36 stage aperti, recall 0/30 → 0/30, zero ID persi.

**24 novembre 2026.** [PR #139](https://github.com/nightlydeveloper8/eu-hr-internships/pull/139), [preflight AGENZIE-FR](agenzie-fr-2026-11.md) concluso su otto host. Lotto in hold senza fonti ammissibili. Simulazione con zero ID persi, 44 → 44 stage aperti e recall 0/30 → 0/30.

## 24 novembre 2026 — idoneità italiana e verifica delle agenzie
[Dossier e titoli](fonti-ad-alta-densita-2026-11.md) · [PR #138](https://github.com/nightlydeveloper8/eu-hr-internships/pull/138). Classificati tutti i 177 candidati, inclusi i 50 dettagli Gi Group. Idoneità studentesca e livello di prova distinti.
Replay staging 937 → 1.043 ID, zero persi. Italia 27 → 112 aperti, 85 current listing, zero dirette. Recall 0/70 → 15/70. I 27 EURES storici non sono riclassificati.
Valutazione 117 casi e zero errori, 53 test Node e build passati. Il runtime end-to-end sarà misurato al primo ciclo attivo.
Rollout autorizzato per Randstad, Synergie, Gi Group e Adecco. Manpower Italia resta esclusa. Gi Group condivide lo shard 4 e la cadenza di 120 s con il crawler esistente, con due dettagli al massimo per ciclo.
Baseline: 944 ID, 423 stage aperti in 13 paesi, 27 in Italia, 54 dirette, 29m29s. Dopo il publish verificare almeno 85 stage italiani e ripristinare l’hold delle quattro fonti in caso di durata oltre 45 minuti, timeout di shard o ID perso. [Run di riferimento](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/45348134293).

## 23 novembre 2026 — benchmark di recall HR parziale
[Rapporto](recall-benchmark-2026-11.md) e [campione](recall-gold-set-2026-11.csv): 16/220 schede attuali, 1 IT e 15 DE, tutte assenti dallo snapshot `8f15504`.
Staging: 35 GET, 7.785.625 byte, 20,069 secondi HTTP. Recall nazionale e candidature v2 non dimostrato.
937 ID preservati. Passano Node, valutazione, coverage, build, validazione e provisioning; su base intatta Python ha 3 fallimenti e 4 errori.
Prossimo passo: estendere il campione a più datori, con priorità a portali universitari e canali locali ammessi in Italia e Spagna.

## 23 novembre 2026 — scoperta tenant ATS da Common Crawl
[Dossier iniziale](ats-tenant-discovery-2026-11.md): 19.482 chiavi, 36 nel registro, 13 segnali HR da 1.032 feed. Candidature v2 e copertura europea completa non dimostrate.
[Dossier enterprise](ats-enterprise-2026-11.md): 9.574 chiavi su tre crawl; regola di accesso del maintainer aggiunta in AGENTS.md. Workday, iCIMS, Avature e Cornerstone campionati in staging sui percorsi ammessi.
Staging: 348 tenant estratti, 158 ammessi, zero segnali HR. Sottocampione JSON-LD: 123/153 pagine, zero link di candidatura espliciti. Prossimo passo: valutare recall e sensibilità del campionamento, preservando i limiti di accesso. Nessuna fonte aggiunta o attivata.

## 23 novembre 2026 — conversione EURES Amac predisposta in hold
[PR #120](https://github.com/nightlydeveloper8/eu-hr-internships/pull/120) · [Dossier dei 30 datori](eures-to-direct-2026-11.md). Prova storica same-ID Recruitee 2828451, 4 GET / 1.852.861 byte / 1,799 s.
Il replay storico mantiene 926 ID e una sola scheda Amac, con 52 → 53 candidature dirette in simulazione. Fonte disabilitata e hold aziendale mantenuto.
La raccolta successiva al commit deve confermare la conservazione di ID, stage e candidature dirette, con EURES operativo e Amac esclusa.

## 23 novembre 2026 — lingua dell’annuncio e requisiti linguistici
[Rapporto e campione](lingue-2026-11.md) di 80 annunci EURES. Il collector usa metadati e corpo; l’interfaccia distingue anche bilingue e sconosciuto.
Campione prima → dopo: precisione e copertura 80/80 → 80/80; annunci con estratti 25 → 30; coppie stage–lingua corrette 23 → 51.
Il filtro di inizio e la soglia di durata IHRM sono coperti dai test Node. Replay parziale su evidenze salvate: 126/927 schede (94/414 aperte), zero cambi di lingua. Stage aperti con estratto nominativo: 104 → 109.
Il maintainer ha accettato il replay parziale. Istantanea pre-merge dal catalogo bot `94f8144`. Prossimo passo: confrontare la prima raccolta dopo il merge con quella baseline prima di procedere con #120.

## 22 novembre 2026 — monitoraggio della raccolta di produzione

La raccolta innescata da #118 controlla ID persi, calo degli stage >15%, EURES fallito o vuoto e guasti >20% tra fonti recentemente riuscite. Il monitor pianificato segnala catalogo oltre 36 ore.
[Prima raccolta dopo #116](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/45002015989) riuscita. Baseline pubblicata in `d69c664`: 926 ID, 422 stage aperti, 52 candidature dirette, 13 paesi con stage.
Verifica prima di #118: CI Python 3.12 verde dopo #132; #124 e #123 integrate. Filtro di inizio e scheda senza data verificati sul sito pubblico a 375 e 1440 px.
Prossimo passo: verificare run e publish post-merge, integrità degli ID, variazioni di freschezza, candidature dirette, EURES e issue del monitor.

## 22 novembre 2026 — finestra di stage IHRM del secondo anno

Filtro di inizio dal 5 gennaio al 13 marzo 2027. Il filtro di durata compare da 10 stage verificati con durata esplicita.
Baseline `d69c664`: 926 ID, 422 stage aperti, 52 candidature dirette, 13 paesi con stage aperti.
Il replay ripreso da #119 è già integrato con #132. La PR non attiva collect.yml.
Prossimo passo: verificare il deploy Cloudflare e il sito pubblico a 375 e 1440 px.

## 22 novembre 2026 — diario per ramo e limite alle PR degli agenti

Frammenti di massimo otto righe, consolidati nel commit di integrazione.
Limite di cinque PR aperte create da agenti e sospensione dei nuovi piloti di ricerca.
Verifica offline del consolidatore; nessun cambiamento alla raccolta.
Prossimo passo: usare il frammento nelle PR e ridurre la coda con le decisioni del maintainer.

## 22 novembre 2026 — attivazione ATS proposta dopo verifica fresca

[#113](https://github.com/nightlydeveloper8/eu-hr-internships/pull/113) e [#115](https://github.com/nightlydeveloper8/eu-hr-internships/pull/115) integrate su autorizzazione, con le fonti ancora in hold. Su `main@5181ca8`, [proposta e misure](attivazione-ats-2026-11-22.md) confermano 14 fonti idonee, 56 GET / 10.189.498 byte / 29,616 secondi-fonte. Climeworks resta in hold per i termini. Simulazione 913 → 926 ID, zero persi, 407 → 420 stage verificati e 36 → 50 diretti. Audit delle fonti già attive senza modifiche. Prossimo passo: revisione del maintainer, poi controllare il primo ciclo e il catalogo servito in caso di merge autorizzato.

## 22 novembre 2026 — metodo Personio e nove fonti con hold

[Verifica di staging e costi](personio-static-applications-2026-11-22.md). Su `main@f606443`, otto candidature Personio con feed e modulo stesso ID e una Recruitee v2. Mercedes-Benz.io, ten23 health e Reformer Club indicano anche l’ammissione di neolaureati. Watson Farley & Williams conserva l’ID EURES; Studyflix resta a un annuncio. Nove fonti predisposte disabilitate e con hold. 38 GET, 4.210.328 byte, 20,734 secondi-fonte nel ciclo conclusivo. Simulazione 913 → 921 ID, zero persi, 407 → 415 stage verificati, 36 → 45 diretti, 365 lead invariati. Nessuna raccolta o attivazione di produzione. Prossimo passo: revisione della PR e, prima di un eventuale rollout, termini dei singoli datori e prova fresca.

## 21 novembre 2026 — revisione annunci Recruitee

[Risultati, requisiti e costi](recruitee-hr-internships-2026-11-21.md). Tre fonti NL con candidatura diretta v2 (Aquablu, Zero Motorcycles, Youvia), predisposte disabilitate e con hold. Finalizzazione temporanea 907 → 910 ID, 0 persi. Mercedes-Benz.io è un caso limite con modulo verificato e ammissione di neolaureati. Prossimo passo: revisione, decisione sul caso limite e prova fresca prima di ogni eventuale attivazione. Base `2c937f7`. Verificati 531 test Python 3.12, 35 test Node, build, catalogo e provisioning idempotente. 1.923 collector attivi prima e dopo.

## 21 novembre 2026 — inventario ATS e staging di tenant già noti

[Rapporto e inventario](inventario-ats-2026-11-21.md): individuate 68 coppie datore–tenant, 20 non registrate come ATS attivo; i paesi sono soltanto ambito di ricerca. 18 tenant esaminati o bloccati e due Lever esclusi. La scansione ha riconfermato tre vacancy già predisposte da #110; Berenschot è già nel catalogo come candidatura diretta, mentre Focus/PulluP richiede riconciliazione e Mynaric Personio ha submit disabilitato. **0 nuove candidature distinte e 0 nuove fonti preparate**. Spesi 50 GET / almeno 11.747.768 byte / 36,115 secondi cumulati, senza POST né invio; PR #110 già integrata in `841278f`.

Python 3.12: 531 test; Node: 35; classificazione, build, validazione e provisioning idempotente riusciti. Catalogo invariato: 907 ID, 0 persi. Il primo run con Python 3.9 non è riuscito; dettagli nel rapporto. Nessuna attivazione o modifica a file del bot.

**Prossimo passo:** rivedere l'identità Focus/PulluP e il conflitto fra hold aziendale e crawler universale già attivo, salvaguardando provisioning e ID; ricercare altre fonti e tenere Personio incompleto finché il modulo non è dimostrato. Esclusione dalle PR aperte verificata su descrizioni e modifiche ai registri, non su ogni file; completare prima di preparare fonti ulteriori.

## 21 novembre 2026 — sette fonti ATS, staging senza attivazione

[Verifica e costi](sette-fonti-ats-2026-11-21.md): Climeworks CH, Peripass BE e Fanatics GB ciascuna con una candidatura diretta policy v2 nello staging, studenti iscritti ammessi. Fonti disabilitate e hold sui tre datori. 12 GET / 4.830.640 byte / 7,391 secondi-fonte nel ciclo misurato. Finalizzazione temporanea 907 → 910 ID, zero persi. Nessuna variazione al catalogo di produzione. Sungrow e Entrix non superano il controllo del modulo; Social Hub ha host e date da riconciliare; Workable espone due HR ma il modulo non è dimostrato. Robots e limiti dei termini nel rapporto e review_notes. Il lettore Workable pubblico è proposto con test, senza fonte registrata. Verifica locale: 531 test Python 3.12, 35 Node, valutazione, copertura, build e validazione catalogo riusciti.

Prossimo passo: review della PR e dei termini applicabili provider/datori; solo dopo eventuale approvazione esplicita del merge e approvazioni distinte per l'attivazione. Rifare le prove se scadute prima di qualunque rilascio; non avviare raccolte complete.

## 21 novembre 2026 — fase 2, ricontrollo EURES prima della ricerca

[Diagnosi e confronto in staging](lead-eures-rechecks-2026-11-21.md) sul catalogo `a71b260`: cinque cicli al tetto di 330 richieste. La proposta anticipa al massimo cinque verifiche. Nel campione, 4 schede attive come Public employment service e 1 risposta 404. Se la PR verrà integrata, verificare recuperi e recall nel primo ciclo automatico.

Revisione del maintainer. [#107](https://github.com/nightlydeveloper8/eu-hr-internships/pull/107) integrata in `517f3a4`, [#109](https://github.com/nightlydeveloper8/eu-hr-internships/pull/109) in `b16dc7a`. Nella [#108](https://github.com/nightlydeveloper8/eu-hr-internships/pull/108), un ID discordante ora viene scartato e segnalato anche durante i ricontrolli ordinari. Il test riproduce il fallimento sul vecchio codice e conferma che la raccolta prosegue. Passati 521 test Python, 35 Node, valutazione, copertura, build, validazione catalogo e provisioning idempotente. Zero nuove letture live e zero ID persi. Verificare l’esito del primo ciclo automatico dopo il merge della #108.

## 21 novembre 2026 — fase 3, candidatura Adecco/Radancy

[Cinque posting FR in staging](lead-adecco-entry-2026-11-21.md): la CTA porta a una scheda Talentsoft con ID, i percorsi successivi osservati sono CV generico o account. 0 moduli specifici nel campione, 0 recuperi stimati. Proposta di causale circoscritta ai casi documentati, da rivedere se compare un percorso specifico.

## 21 novembre 2026 — fase 1, identificativi candidatura

[Audit dei 38 record](lead-application-id-2026-11-21.md) sul catalogo `a71b260`: 0 equivalenze dimostrate, 1 CTA storica con ID diverso, 37 casi con dati insufficienti. Test Workday esteso alla variante con suffisso; 0 recuperi stimati e 0 GET. Per valutare una regola serve la coppia vacancy/CTA con identità documentata.

## 21 novembre 2026 — diagnosi misurata dei 367 lead, senza promozioni

- **Branch dedicata:** `analysis/lead-conversion-audit-20261121`, a partire da `main@f0cfe6`. Prima del lavoro letti `AGENTS.md`, questo stato e **29 PR aperte**; in particolare evitata la sovrascrittura della diagnosi ATS in [#84](https://github.com/nightlydeveloper8/eu-hr-internships/pull/84) e degli interventi connessi.
- **Baseline verificata dal blob catalogo del 21/11 alle 07:35 UTC:** 906 ID distinti, 402 stage HR correnti (37 candidatura diretta policy v2 e 365 elenchi di servizi pubblici), 367 lead da diagnosticare. **93 record storici con URL esterno e ownership non stabilita** sono mantenuti separatamente, senza promozioni o eliminazioni.
- **Audit ripetibile:** aggiunti `scripts/lead_conversion_audit.py`, `tests/test_lead_conversion_audit.py`, [rapporto completo](lead-conversion-audit-2026-11-21.md) con **76 righe motivo × paese × famiglia ATS/adattatore**. Controllo 367/367: 176 senza modulo specifico, 57 con prova scaduta (53 EURES), 38 con ID non coincidente, 30 robots indisponibile, 14 identità vacancy mancante, 14 budget di tempo, più 38 in altre ragioni. Stessa fotografia per paese: FR 142, NL 94, IT 39, DE 36, ES 20, PL 10, altri 26. Le famiglie non confermate sono etichettate come adattatore, non come ATS certo.
- **Costo documentato del ciclo ordinario [#44879531709](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44879531709):** Adecco/Radancy 87 lead, 217 GET / 19.528.306 byte / 117,75 s per tutta la fonte; EURES 63 lead, 330 GET / 95.979.098 byte / 656,07 s per tutta la fonte; Amazon.jobs 30 lead, 92 GET / 1.657.511 byte / 88,27 s per tutta la fonte. I costi di fonte **non** sono costi marginali per lead. L'audit offline effettua **0 GET / 0 byte scaricati dai siti**; durata dell'elaborazione non strumentata.
- **Nessuna conversione live dimostrata in questa attività.** Il target **+50 non raggiunto**. I piloti [Adecco (2 posting, nessun modulo specifico)](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44736268862) e [Danone (2 CTA verso login)](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44736658503) impediscono la promozione di massa senza prove ulteriori; 53 EURES scaduti non sono candidature dirette e 30 Amazon sono bloccati da robots 403. **Non** si afferma che tutte queste vacancy siano chiuse.
- **Codice non modificato:** collector, ATS adapter, policy v2, fonti, registri, catalogo e workflow invariati. Dati del catalogo prima/dopo la sola modifica di audit: **906→906 ID, 402→402 stage verificati correnti, 37→37 candidature dirette e 367→367 lead; 0 ID rimossi**. Nessun merge, deploy, nuova fonte attiva o invio di candidatura.
- **Verifiche:** [CI sul codice audit #44925992565](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44925992565) riuscita: 518 test Python, 33 Node, evaluate, copertura e build. Il rapporto documenta i conteggi letti direttamente nel blob; la CI sulla branch riallineata alle PR #104/#105 è da controllare separatamente. La raccolta live in staging non è stata eseguita: costi nuovi, delta candidatura e nuovi form non verificati.
- **Primo passo successivo:** un pilota breve e reversibile su **due vacancy di due datori distinti** con ATS pubblico, ID stesso posting e modulo di candidatura autorizzato, misurando GET/byte/tempo prima di progettare un adapter generalizzato. Non convertire automaticamente né abilitare nuove fonti.

## 21 novembre 2026 — rifinitura UI premium dark (in produzione con PR #105, squash `eea045c`)

- Secondo giro UI sul catalogo di `a71b260`. Nella [matrice Playwright](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44916252439) Chromium 143, Firefox 144 e WebKit 26 hanno verificato la build a 375, 768 e 1440 px. Collisioni dei badge Benelux prima → dopo in ognuno dei 3 browser: **2 → 0**, **1 → 0**, **1 → 0**. Al posto dei badge in conflitto appaiono 3 pulsanti sincronizzati con selezione e conteggi della mappa. Verificati tastiera, tocco a 375 px, riduzione del movimento, nessun overflow orizzontale oltre 1 px e salvataggio della stessa chiave preferiti nella fixture.
- A parità di pertinenza il percorso diretto verificato sale da secondo a primo nella fixture con 2 risultati ugualmente pertinenti. Gli ordinamenti per data e la priorità NL mantengono i criteri preesistenti. La scheda EURES della fixture mostra EURES e una dicitura compatta sul datore non indicato. La CTA resta “View official listing”.
- Distribuzione della lingua dell’annuncio: homepage **31 inglese, 368 in lingua locale diversa dall’inglese, 3 altre** su 402. Pannello NL **19 inglese, 199 olandese, 2 altre** su 220. Gli annunci in più paesi sono contati una volta in homepage, mentre contribuiscono a ciascun pannello pertinente.
- Catalogo prima/dopo identico byte per byte (**2.306.279 byte**), **906 → 906 ID** distinti, **402 → 402 attuali**, **37 → 37 diretti**, **365 → 365** via servizio pubblico, **367 → 367 lead** e **44 → 44 chiusi** alla stessa ora fissata. Zero richieste a fonti di raccolta. I risultati della fixture verificano il comportamento dell’interfaccia.
- Caricamento homepage da build locale: 10 → 10 risposte HTTP 200 su Chromium/WebKit (**7.768.698 → 7.775.744 byte**) e 11 → 11 su Firefox, favicon inclusa (**7.769.101 → 7.776.147 byte**). Cinque asset HTML/CSS/JS modificati: **34.146 → 35.993 byte gzip**. Tempo al primo rendering osservato, mediana dei 3 viewport: chromium 349 → 346 ms, firefox 420 → 396 ms, webkit 1516 → 1481 ms. Una misurazione per viewport.
- [CI](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44916252414): 514 test Python, 35 Node, classificazione, report di copertura e build. 9 combinazioni browser/larghezza, 51 screenshot prima/dopo ([chromium](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44916252439/artifacts/14711768006) · [firefox](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44916252439/artifacts/14711698158) · [webkit](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44916252439/artifacts/14711452689)). Contrasto: zero violazioni rilevate da axe in homepage e nel pannello paese. Per i nuovi testi controllati a mano sui colori CSS, rapporto minimo **4,98:1** su fondo `#1d2938`. Screen reader, contrasto dei casi non risolti da axe e verifica live della rifinitura restano fuori da queste misure.
- **Rilascio.** Revisione e merge autorizzati dal maintainer il 21/11: PR #105 unita in `eea045c`. Ricontrollati prima del merge sulla build: 35 test Node, 47 controlli di interazione Playwright, nessun overflow a 375/768/1440 px. Difetti minori noti: su desktop il riquadro Benelux tocca la legenda di circa 3 px; nelle schede EURES senza datore indicato non compare più la riga sul modulo del datore non verificato (resta il badge "Public employment service").

## 21 novembre 2026 — audit delle 27 PR rimaste aperte (esclusa #104) e quattro branch riallineate senza merge

- Inventario completo delle **27 PR ancora aperte oltre alla #104** in [`docs/backlog-pr.md`](backlog-pr.md): **2 A**, **2 B**, **13 C**, **9 D**, **1 E** al controllo finale, con diff `main...head`, CI e indicazione degli stage **misurati** (staging vs produzione). Nessuna delle 27 è stata chiusa o fusa da questo audit. `AGENTS.md` è ora presente su `main` grazie al merge della #103 effettuato da un'altra sessione; `docs/AGENTS.md` non era presente (404).
- Base osservata [main `a71b260`](https://github.com/nightlydeveloper8/eu-hr-internships/commit/a71b260465c79515f044eb187289bc39a0d268a6), [run raccolta #44879531709](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44879531709) success, catalogo `updated_at=2026-11-21T07:35:04Z` ma `update_status=partial`: **906 ID su 906 record, 402 internship HR open, 37 candidature dirette policy v2 con prova strutturata, 365 annunci pubblici attivi senza modulo datore verificato**. Nessun confronto indipendente byte-per-byte con il sito effettuato.
- **Riallineamenti su branch dedicate:** [#102 `1adbc65`](https://github.com/nightlydeveloper8/eu-hr-internships/commit/1adbc65ad367f4afa870fcaae8228b213d0f8e4e) incorpora 10 file dati aggiornati di main, mantenendo i 23 file ATS proposti e tutte le fonti disabilitate; [CI #44914400088](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44914400088) **success** su Python, Node, build e valutazioni. [#63 `fdfc39d`](https://github.com/nightlydeveloper8/eu-hr-internships/commit/fdfc39d3fa074159450ed84e76f41e68289ec48b) conserva codice crawler e rapporto storico con [CI #44914504550](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44914504550) **success** (Python/Node/build); [#94 `635b575`](https://github.com/nightlydeveloper8/eu-hr-internships/commit/635b575b285a74df7d8365f5c339b69b2054e176) conserva script/test/report di prioritizzazione ATS con [CI #44914546177](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44914546177) **success** (Python/Node/build). Nessuna modifica alla branch main né deploy.
- **Aggiornamento concorrente:** durante l'audit è stata aperta la [PR #103](https://github.com/nightlydeveloper8/eu-hr-internships/pull/103) (nuovo `AGENTS.md`, [CI #44914792134](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44914792134) success) e aggiornata da altra sessione la [#41](https://github.com/nightlydeveloper8/eu-hr-internships/pull/41) (WZA Drenthe, HEAD `a091aef`, [CI #44914275710](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44914275710) success). La #103 è stata successivamente **fusa da un'altra sessione** su `main` al commit [`f0cfe6`](https://github.com/nightlydeveloper8/eu-hr-internships/commit/f0cfe6ead0fb6f3c1c3f6b26175f1a6a052b9d85): non figura più nelle **27 PR aperte** del backlog. La #41 è ancora aperta e il suo merge tocca `data/companies.json`, quindi potrebbe innescare la raccolta. La [#104](https://github.com/nightlydeveloper8/eu-hr-internships/pull/104) è l'output documentale di questo audit, conteggiata separatamente. Nessun branch #41/#103 modificato dall'audit.
- **Riallineamento al main dopo #103:** oltre alle tre branch originarie, [#41 `e34cc4`](https://github.com/nightlydeveloper8/eu-hr-internships/commit/e34cc4c097724e709c00aa01932cded127438fdc) ora conserva tutte le quattro note Drenthe. Riapplicato il nuovo diario `AGENTS.md`/redesign a [#63 `7c2b367`](https://github.com/nightlydeveloper8/eu-hr-internships/commit/7c2b367ee9150ebd72bfd1a7f5cab3c3092f9a5d), [#94 `8cf7880`](https://github.com/nightlydeveloper8/eu-hr-internships/commit/8cf7880cd40e557b1224716ca7b7e7f9709164b6), [#102 `d31f896`](https://github.com/nightlydeveloper8/eu-hr-internships/commit/d31f89600297c9b0ee1101d4eff370cd0e5fbfbd). Le nuove CI [#44915827940](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44915827940), [#44915696350](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44915696350), [#44915705348](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44915705348), [#44915713772](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44915713772) sono tutte **success** sui nuovi commit, con Python, Node, valutazione, coperture e build superati. Confronti su `main@f0cfe6`: **23 diverged, 4 ahead**; **11/27 unibili sulla propria base GitHub, 16/27 non unibili**. `data/sources.json` misurato: **1.977→1.980 fonti**, **1.923 abilitate invariate** (+3 disabilitate). Nessun merge verso main.
- **Risultato e limiti:** 0 nuovi stage o candidature aggiunti dalla presente attività; 0 fonti attivate, 0 richieste BudgetClient, 0 byte collector, 0 rendering aggiunto e 0 candidature inviate. Richieste/byte/tempi del traffico GitHub API non strumentati. Lo staging del 20/11 per #102 ha trovato **5 nuovi ID e 6 percorsi di candidatura** (4 JKS DK, 1 SmartWays PL, 1 conversione JobTech SE senza nuovo ID) in run separati: 18 GET / 2.400.777 B, 9 GET / 1.160.973 B, 8 GET / 416.375 B. Non sono risultati di produzione né verifiche live su data nuova. Scenario **condizionale** sul catalogo 21/11, da riconfermare: 906→911 ID, 402→407 stage aperti, 37→43 candidature dirette; non è una misura post-merge.
- **Primo prossimo passo:** revisione del [backlog delle PR](backlog-pr.md), review finale di #63 e #94 (CI già verdi) e nuova prova live in data distinta per la #102, poi richiesta di autorizzazione specifica ai singoli merge e separatamente ai rollout. Le 13 chiusure proposte in classe C restano soltanto proposte.

## 21 novembre 2026 — `AGENTS.md`: regole comuni per gli agenti AI

- Nuovo `AGENTS.md` nella radice. Raccoglie in un unico punto, letto automaticamente da Codex/ChatGPT e Claude: perimetro del progetto, autorizzazioni (niente merge, push su `main`, attivazione di fonti o chiusura di PR senza via libera), fonti ammesse, regole di dominio (solo stage HR per studenti; esclusi working student e graduate; livelli di prova policy v2 a 48 ore), regole UI, comandi di verifica, mappa del repository e formato richiesto per PR e resoconti.
- Due rischi operativi resi espliciti: un push su `main` che tocca `collector/**`, `data/sources.json` o `data/companies.json` avvia subito la raccolta di produzione; il provisioning attiva automaticamente un crawler per ogni datore senza fonte attiva, salvo `collection_activation_hold`.
- Comandi verificati su `a71b260`: 514 test `unittest`, 33 test Node, `evaluate.py`, `company_coverage.py`, `build.py`, `collector.daily provision` (idempotente). `company_coverage.py` riscrive i file `data/*-coverage.json`: documentato in `AGENTS.md`.
- Corretta la voce del 20/11 sul redesign, che risultava ancora "non in produzione".
- Solo documentazione: nessun cambiamento a codice, dati, fonti o workflow.

## 20 novembre 2026 — redesign visivo premium dark (in produzione con PR #100, squash `5ffb2d1`)

- **Ambito solo UI/UX.** Modificati `src/index.html`, `src/style.css`, `src/app.js`, `src/map.js`, `src/favicon.svg`, l'intestazione delle pagine secondarie e due helper puri in `src/logic.js` (`evidenceLevel`, `zoomViewBox`). Invariati collector, fonti, policy v2, verifiche delle candidature, catalogo, geometrie e codici paese, ID, URL dei filtri e preferiti locali (`people-placement:saved`).
- **Integra la branch `fix/application-evidence-filter-20261119`** (filtro *Application route confirmed*, mai unita a main) invece di riscriverla: la distinzione fra stage attuali (428), candidatura diretta verificata (39), annunci dei servizi pubblici (389) e lead da verificare (323) è la base della nuova UI.
- **Homepage map-first.** La mappa occupa circa il 70% della larghezza utile a 1440 px, inquadrata sui paesi interattivi; hover con un unico overlay luminoso (glow + bordo + gradiente), stati hover, selezionato e focus da tastiera distinti; tooltip con conteggi per livello di prova; badge numerici a dimensione costante con indicatore verde per le candidature dirette; area di tocco ampliata per Lussemburgo e Malta; zoom accessibile (+/−/reset) solo di visualizzazione. I paesi senza annunci sono descritti come "None observed yet", non come assenza di stage.
- **Progressive disclosure.** Ricerca + 3 filtri immediati (paese, specializzazione, lingua) e drawer "Advanced" (regione, tipo, modalità, lingua dell'annuncio, requisiti inglese, lead). `?view=advanced` apre il drawer. Statistiche di raccolta, conteggi d'archivio, salute delle fonti e metodologia sono nella finestra "About our sources / How we verify internships". Avvisi di freschezza, copertura parziale e lead restano visibili nell'area risultati.
- **Schede.** Gerarchia azienda → titolo → specializzazione/durata/modalità → badge di prova + massimo tre lingue documentate; CTA diversa per livello: "Apply on employer site" solo con candidatura verificata, "View official listing" per EURES/servizi pubblici, "Check at employer" per i lead. Dettagli ed evidenze linguistiche in un pannello espandibile.
- **Verifiche locali.** 33 test Node (2 nuovi), 514 test Python, 47 controlli Playwright su build `dist/` (conteggi mappa/filtri/risultati coerenti col catalogo `7c5ce80`, sincronizzazione mappa↔filtri↔URL, tastiera, Escape, drawer inerte, preferiti persistenti, link legacy `?unverified=true` ignorato, tap mobile senza tooltip-hover, bottom sheet, nessun overflow a 375/768/1440, reduced motion). Contrasto AA: testo più tenue 5,0:1 sulla superficie più chiara.
- **Peso e prestazioni (headless, senza GPU).** Asset frontend esclusi dati e `eu-map.js`: 25,8 → 34,3 KB gzip (+8,5 KB). Nessuna dipendenza, font esterno o tracking; CSP invariata. Costo dell'hover 32 → 36 ms ogni due frame dopo aver rimosso vignettatura e `backdrop-filter` sopra la mappa; tempo al primo rendering dei risultati 257 → 330 ms (mediana di 5).
- **Rilascio.** [PR #100](https://github.com/nightlydeveloper8/eu-hr-internships/pull/100) unita il 20/11 alle 20:31 CET in [`5ffb2d1`](https://github.com/nightlydeveloper8/eu-hr-internships/commit/5ffb2d1cc9ae8127f23347e945dda4c28acc9c8b). [CI](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44802920549) e [Cloudflare Pages](https://github.com/nightlydeveloper8/eu-hr-internships/runs/136524081014) riusciti sul redesign. La [prima raccolta automatica successiva](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44879531709) ha concluso 18/18 job e pubblicato `a71b260`, con [Cloudflare Pages riuscito](https://github.com/nightlydeveloper8/eu-hr-internships/runs/136878899562). PR #79 chiusa come assorbita.
- **Non verificato.** Browser reali Safari/Firefox e screen reader.

## 20 novembre 2026 — lotto Recruitee verificato in produzione

- Squash merge della [PR #86](https://github.com/nightlydeveloper8/eu-hr-internships/pull/86) in `12a4832`. Ampelmann, VIGO, CHR Haute Senne e ABRIO sono attivi nella raccolta ordinaria.
- Il [run automatico](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44744205480) ha completato test, 16 shard e pubblicazione. Il commit catalogo `7c5ce80` contiene 887 ID distinti rispetto ai 877 precedenti, tutti conservati. Le candidature HR dirette aperte passano da 33 a 39, con Paesi Bassi 18 → 22, Belgio 3 → 4 e Germania 3 → 4.
- Le sei candidature del lotto sono aperte e verificate con policy v2 e modulo ufficiale della stessa vacancy. La [verifica pubblica](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44748297519) ha ricevuto HTTP 200 per homepage e catalogo e ha confrontato byte per byte il catalogo online con `7c5ce80`. SHA-256 `ed0bbca0364b4d9cad668263bd852401416e6cac08358ff171cb5783204fdd73`.
- Le quattro fonti hanno raccolto 144 schede e verificato sei candidature con 20 richieste, 15.524.027 byte e 26,61 s complessivi di lavoro per fonte. Hanno concluso senza errori. VIGO rappresenta 12.626.582 byte del lotto. Il catalogo globale resta parziale per lo stato di altre fonti.
- Prossimo passo: misurare la tenuta delle sei candidature e il costo VIGO dal prossimo ciclo ordinario già configurato.

## 20 novembre 2026 — lotto Recruitee con sei candidature confermate in staging

- Base `49f9b5f`, catalogo pubblicato con 877 ID e 33 stage con candidatura diretta. Sei nuovi ID verificati in staging portano il totale temporaneo a 883 ID e 39 stage diretti. Paesi Bassi 18 → 22, Belgio 3 → 4, Germania 3 → 4. Nessun ID precedente perso, nessun duplicato di ID e file di catalogo versionato invariato. [Prova live del lotto](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44738908240)
- Il lotto riunisce Ampelmann, VIGO, CHR Haute Senne e ABRIO. Il collector richiede feed corrente, coincidenza di titolo e ID, host rivisto e modulo pubblico per la stessa vacancy. Recruitee riusa la pagina fresca già letta per la verifica. Ampelmann ha impiegato quattro GET in questo ciclo. I candidati del lotto sono:

| Datore e sede | ID Recruitee e candidature |
| --- | --- |
| Ampelmann, Delft | [2822573 · People & Organisation](https://careers.ampelmann.nl/o/internship-people-organisation-1/c/new) |
| VIGO, Venray | [2834709 · Recruitment](https://werkenbijvigogroep.recruitee.com/o/meewerkstage-recruitment-venray-en-zetten/c/new), [2795750 · HR Leren & Ontwikkelen](https://werkenbijvigogroep.recruitee.com/o/stagiaire-hr-leren-ontwikkelen-32-uur-vigo-2027/c/new), [2532996 · HR Advies](https://werkenbijvigogroep.recruitee.com/o/afstudeerstage-hr-advies-venray/c/new) |
| CHR Haute Senne, Soignies | [2157482 · Développement RH](https://chrhautesenne.recruitee.com/o/stagiaire-en-ressources-humaines-developpement-des-ressources-humaines-soft-rh/c/new) |
| ABRIO, Francoforte | [2758064 · Recruiting & Employer Branding](https://abriogmbh.recruitee.com/o/praktikum-hr-recruiting-employer-branding-mwd-3/c/new) |

- Life Outdoor Living espone un host aziendale diverso dal tenant e un redirect esterno al perimetro verificato. Deerns pubblica URL di host estranei all'allowlist controllata. Gli indici correnti GoodDays e De Nieuwe Zaak non hanno restituito i link attesi al collector. Il controllo puntuale si è fermato rispettivamente alla prova di associazione con l'ID e alla validazione del percorso del modulo. Questi candidati restano in ricerca. [Inventario e hold](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44739418958) · [Verifica dei percorsi](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44739624176)
- Misura dei piloti live: 52 tentativi GET e 18.591.880 byte per il lotto e i controlli indipendenti. Il primo lotto ha impiegato 32 GET e 16.315.466 byte, dei quali 12.691.834 attribuiti al feed e alle pagine di VIGO. I quattro profili sono stati verificati in staging con hold prima del via libera. I rispettivi inventari sono esclusi dalle chiusure per assenza.
- Simulazione in memoria: attivazione delle sole quattro fonti, da 1.919 a 1.923 attive, zero fonti universali aggiunte, provisioning idempotente e 25 test mirati superati. La bozza consolida il codice delle [PR #80](https://github.com/nightlydeveloper8/eu-hr-internships/pull/80) e [#81](https://github.com/nightlydeveloper8/eu-hr-internships/pull/81) sulla base corrente. Rollout autorizzato il 20 novembre per le sole quattro fonti di questo lotto. La PR #86 abilita le quattro voci e rimuove i rispettivi hold. Il primo ciclo automatico deve confermare quali candidature sono pubblicabili. [Verifica di rilascio](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44739820014)

## 19 novembre 2026 — 33 candidature confermate, filtro dedicato e Ampelmann al secondo giorno

- **Raccolta ordinaria.** [Run #44479557241](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44479557241): 18/18 job riusciti. Catalogo pubblicato su main al commit [3f20f51](https://github.com/nightlydeveloper8/eu-hr-internships/commit/3f20f511092d7cd5cb12aa3428bf8b4edc0ca3e6), aggiornato alle 08:46 CET. Da `17aea99`: **816 → 835 ID**, +19 e zero persi, **379 → 398 stage attuali**. Fra i 398, **33** hanno una prova fresca del percorso di candidatura (+1, ProWurk, Surhuisterveen) e **365** sono elencati come attivi dai servizi pubblici (+18: EURES 360, JobTech 5). I 33 sono in NL 19, FR 6, BE 3, DE 3, ES 1 e PT 1. I due numeri misurano evidenze distinte. [Issue #1](https://github.com/nightlydeveloper8/eu-hr-internships/issues/1): 1.896 datori tentati, 71 collected, 34 verified-empty, 528 partial, 275 blocked-or-failed, 988 discovery-incomplete. La corrispondenza byte per byte del catalogo servito dal sito di produzione resta da verificare.
- **Interfaccia in revisione.** Il filtro **Application route confirmed** usa la prova strutturata e la verifica v2 entro 48 ore. Mappa, schede e report di copertura mostrano il livello di prova, con azione verso il servizio ufficiale o il percorso di candidatura verificato. L'impostazione iniziale continua a mostrare tutti gli stage attuali. Stessi ID, fonti, policy e cadenza. 29 casi del frontend verificati localmente. Zero richieste del collector per questa modifica, che resta sul branch della PR.
- **Ampelmann, prova live isolata.** [Run #44500469749](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44500469749) del 19/11 alle 10:53 CET. Stesso posting ufficiale `2822573` e stesso ID staging `b05fc810ebc3e04dc51b` del 17/11. Il feed XML e il modulo Recruitee pubblicato per lo stesso posting hanno prodotto +1 stage verified nello staging e conservato tutti i 363 record della baseline di prova. **5 GET, 943.779 byte, 5,741 s, 0 rendering e 0 invii.** Workflow temporaneo rimosso nel commit [81391cd](https://github.com/nightlydeveloper8/eu-hr-internships/commit/81391cddab4efeeb2d30be8a3104131337e7dc0e). Gate del giorno distinto soddisfatto. [PR #60](https://github.com/nightlydeveloper8/eu-hr-internships/pull/60) da riallineare a main e [PR #65](https://github.com/nightlydeveloper8/eu-hr-internships/pull/65) ancora in attesa della dipendenza e delle autorizzazioni. Ampelmann resta fuori dal catalogo main.
- **Prima attività residua.** Riallineare l'adapter Recruitee #60 al main attuale e verificare la compatibilità con la configurazione disabilitata #65. Per #63, portare a CI corrente la deduplica delle code prima di misurare il risparmio HTTP in produzione. L'audit precedente riguarda il 20,38% delle voci salvate, non una riduzione equivalente di HTTP. Nessun merge o attivazione in questa sessione.

## 17 novembre 2026 — riparato il gate CI che ha interrotto la raccolta programmata

**Incidente accertato:** la [run giornaliera #44038748025](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44038748025), avviata il 17 novembre 07:26 UTC dal cron (commit main `8aad7fa`), si è conclusa **failure** nel job `test` prima di `collect` e `publish` (entrambi **skipped**). Risultato: 451 test Python eseguiti, **2 falliti**, nessuna nuova raccolta né pubblicazione attribuibile a quella run. L'avviso Node.js 20 deprecato non è la causa del fallimento.

**Causa radice documentata nei log:** `tests/test_batch10_historical_ownership.py::test_real_registry_and_cumulative_finalize_preserve_existing_catalog` simulava `finalize()` con un timestamp fisso del 16 novembre alle 18:55 UTC, anteriore a verifiche più recenti del catalogo (ciclo delle 19:15); il controllo di freschezza ha legittimamente prodotto `incomplete` anziché `verified`. `tests/test_intake.py::test_published_records_ownership_policy_and_review_blocks_survive` assumeva esattamente due `review_note`, ma l'audit storico di ownership ha aggiunto altre note a record di terze parti (5 invece di 2). Sono **fixture/test non aggiornati al catalogo mutevole**, non una prova di difetto nella raccolta live né di annunci realmente chiusi.

**Correzione già pronta, revisionata e integrata:** la [PR #54](https://github.com/nightlydeveloper8/eu-hr-internships/pull/54), HEAD `252b747`, corregge entrambi i test (timestamp da `prior.last_attempt_at`; selezione esplicita degli URL con review `needs-verification`), aggiunge una regressione per `employmentType` JSON-LD contenente valori `null` e migliora il parser senza modificare i gate policy v2. Verificati i check CI [#43950990459](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/43950990459) e [#43951004591](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/43951004591) **success**, Cloudflare preview success, PR senza conflitti o review bloccanti. Eseguito **squash merge** su main, commit [`73d641d`](https://github.com/nightlydeveloper8/eu-hr-internships/commit/73d641d9149e3c915cfb903708c410dbd2737b89), senza integrare PR #56 o altre PR e senza ampliare le fonti, i budget o l'allowlist.

**Ripresa della pipeline:** il push del merge ha avviato [Daily employer collection #44042092898](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44042092898) e [Validate application #44042092969](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/44042092969). **Il job `test` post-merge è success**; al controllo successivo tutti i **16 shard collect risultano in progress**. Il gate iniziale della raccolta è quindi effettivamente riparato su `main`. Non dichiarare l'odierna raccolta o la pubblicazione riuscite senza controllare i successivi job `test`, i 16 shard `collect`, il job `publish`, il catalogo, il conteggio stage policy v2 e il check Cloudflare sul commit dati esatto. Il rerun del vecchio SHA non correggerebbe la causa. La ripresa è un trigger già esistente da push, non un nuovo scheduler.

**Costi/benefici:** diagnosi e revisione offline: 0 nuove richieste BudgetClient, 0 rendering, 0 candidature. Beneficio verificato prima del merge: test sulla PR verdi e fix dei due falsi fallimenti; beneficio di raccolta e costi delle richieste nella nuova run **non ancora misurati**. Non attribuire nuovi stage alla sola riparazione della CI; il conteggio confermato nell'ultimo ciclo antecedente era **27 HR internship verified** più un working student DE, non 28. Próssimo controllo concreto: esito completo della run post-merge, confronto ID/stati e produzione Cloudflare; se la raccolta si blocca nuovamente, identificare il nuovo step prima di qualsiasi ulteriore modifica.

## 16 novembre 2026 — verifica DOPO PR #53: quarantena effettiva, Malt timeout e produzione 27 stage

**Run realmente completato:** [Daily employer collection #43937080485](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/43937080485), avviato dal merge PR #53 commit `656183b4e616d7ad0624770dc36465cceaf465fb`: **18/18 job success** (1 test, 16 collect, 1 publish). Il publish ha creato su `main` il commit dati [`8aad7fa`](https://github.com/nightlydeveloper8/eu-hr-internships/commit/8aad7faac950499cda60c983bd9b6b13d93093a4), catalogo `updated_at=2026-11-16T19:26:03.398409+00:00`, `update_status=partial`. Commit esatto verificato, non confondere workflow verde con copertura completa.

**Confronto programmatico dei due cataloghi (prima `9ea1373`, dopo `8aad7fa`):** 362 → **362 ID**, 0 ID aggiunti, 0 persi, 230 record modificati. **28 → 27 stage HR open/verified policy v2**; 1 working student DE resta open/verified. **Unverified 306 → 307**, closed 27 → 27. Per paesi ora NL 18, BE 3, FR **4** (prima 5), ES 1, PT 1: **zero stage nuovi verificati**. La patch #53 ha marcato realmente **108** record storici `ownership_risk=historical-unreviewed-external-host`, di cui **98 unverified** e 10 closed, senza rimuoverne ID e mantenendo i closed. Il frontend già integrato non li presenta nelle candidature non verificate. Questi 98 non costituiscono nuove offerte né risultati di raccolta.

**La singola perdita verified è identificata:** ID catalogo `6656e514ade9446b3c5e`, **Malt — HR Internship - Talent Acquisition Specialist (January 2027)**, Parigi, ID Lever `2ed4df4e-f6dc-469f-ba40-52dc5b5c508d`. Ultima verifica v2 positiva `2026-11-16T18:42:38.461536+00:00`. Il ciclo delle 19:15:43 ha prodotto `The read operation timed out` e ha declassato `status=open, verification=verified` a `status=unverified, verification=incomplete`; `last_verified_at` resta storico e non va conteggiato come nuova prova. **Non è una chiusura dimostrata.** Una ricerca contestuale online del board ufficiale Malt e della pagina `/apply` mostra ancora la stessa posizione e campi candidatura, ma non equivale al preflight corrente con BudgetClient/robots e non giustifica una promozione manuale. Primo prossimo controllo: singola fonte `lever-malt`, bounded, robots/host allowlist, inventory corrente e candidatura same-ID, registrando GET, byte, tempo e risultato; non rieseguire per questo l'intera raccolta da 1.896 aziende.

**Copertura del ciclo:** Issue [#1](https://github.com/nightlydeveloper8/eu-hr-internships/issues/1) aggiornata automaticamente con **1.896 aziende attempted; 67 collected; 33 verified-empty; 528 partial; 276 blocked-or-failed; 992 discovery-incomplete**. Issue di qualità aperta **non significa workflow failed**. Il check GitHub **Cloudflare Pages = success** sul commit dati `8aad7fa` e fornisce preview `https://98b7ed97.people-placement-eu.pages.dev`; il lettore esterno non riesce a leggere il JSON del sito, quindi **uguaglianza del catalogo pubblico e SHA256 non verificata indipendentemente**.

**Costo e impatto:** nessuna nuova fonte, host, scheduler o rendering aggiuntivo introdotto dall'audit in questa ripresa. Controllo offline dei cataloghi GitHub e lettura contestuale web; **0 nuove richieste BudgetClient** in questa attività. I costi della nuova raccolta ordinaria (richieste/byte/rendering aggregati) **non sono stati ricalcolati** dal report fonte da 3,36 MB; non attribuire risparmi non misurati. Il confronto precedente (#43931128227) misurava 36.174 richieste e 3.286 rendering; non è il costo certificato del run #43937080485. Costo monetario non misurato, zero candidature inviate e zero bypass.

**Correzione riutilizzabile proposta in questa PR (non in produzione):** `collector/employer_pages.py` evita che un elenco Schema.org `employmentType` contenente `null` interrompa l'estrazione dell'annuncio, ignora i soli elementi non testuali e conserva le evidenze dichiarate. Test offline dedicato con lista mista, lista solo null, scalare null e stringa, più controllo host non approvato. L'errore `sequence item ... NoneType` è presente nei report di cinque record del lotto 10, fra cui due DAF; **non è dimostrato** che il medesimo punto del parser sia la causa per tutti, né che questa correzione renda gli annunci candidabili. Verificare CI sulla HEAD; nessuna verifica live o guadagno di stage attribuibile alla patch. Nessun cambiamento ai gate di candidatura, ownership, robots, host o budget.

**Manutenzione della CI a seguito del catalogo aggiornato:** due regressioni precedenti alla patch di parser (riscontrate anche sulla prima commit solo-documentale) dipendevano da dati mutevoli: il test ownership simulava una pubblicazione alle 18:55 UTC precedente alle verifiche delle 19:15, per cui la regola corretta 48h declassava un record; ora il replay usa `prior.last_attempt_at`. Il test intake contava esattamente due record con `review_note`, ma dopo la quarantena ce ne sono anche di terze parti; ora seleziona soltanto le URL con review esplicita `needs-verification`, mantenendo il controllo su entrambe le vacancy esaminate. Non è cambiato il codice produttivo relativo a scadenza, ownership o deduplica. Verificare CI definitiva sulla HEAD della PR; nessun benchmark live effettuato.

**Ordine dei punti aperti:** (1) nuova verifica circoscritta del timeout Malt senza trattamento privilegiato della vacancy; (2) recupero **strutturale** delle 44 anomalie di `application entry`, delle 18 con application ID differente e delle 16 con titolo/identità discordanti, senza allentare policy v2; (3) misure multi-giorno sul costo delle 1.832 fonti senza match HR nel precedente ciclo, prima di ridurne la frequenza. **EU27: coda di ricerca prevista per 27/27, mappatura nazionale completa per 0/27; solo cinque paesi con stage verified.** Questa nota di checkpoint è una proposta documentale separata: nessun nuovo merge o attivazione.

## 16 novembre 2026 — lotto 10 NL/BE/FR/ES/PT: 108 mirror storici fuori ownership, raccolta ordinaria pubblicata

**Risultato reale:** analizzati offline i 257 annunci del lotto 10 nel catalogo delle 16:51 UTC: **28 stage HR policy v2 verified**, 209 non verificati e 20 chiusi. **108** record storici legati a `auto-tilburg-university` provengono invece da `www.nationalevacaturebank.nl` (98 unverified, 10 closed), cioè un portale esterno con tanti datori differenti, non stage ufficiali dell'università. Nessun record aveva `last_verified_at`, l'ultima osservazione era del 7 novembre. Non ampliare budget Tilburg per tentare di recuperarli come stage ufficiali.

**Modifica strutturale predisposta:** il frontend `src/logic.js` esclude inoltre le righe con `ownership_risk` dal filtro **Include unverified** e dai KPI visibili, lasciandole nel JSON storico; i record non vengono trasformati in chiusure. Test Node dedicato.  segnalare automaticamente, senza cancellare record/ID o riattribuire datori, le sole righe storiche su host diversi da quelli della fonte con `ownership_scope=reviewed-hosts` o `require_employer_identity`, eccetto trasferimenti individuali già revisionati. Conservare i closed come tali, classificare gli unverified come `review-required` e registrare un contatore di qualità nell'output. Nuovo audit offline `python -m scripts.audit_batch10_recovery` con prove negative per sorgenti legittime, storico chiuso, rehoming e status. Beneficio offline: **98 righe etichettabili come ownership non confermata**, non offerte perse; la coda di **209 unverified scende a 111 da riesaminare per prove ufficiali** (NL62, BE1, FR36, ES12, PT0). Nessun nuovo stage prodotto né fonte abilitata.

**Problemi prioritari residui:** 44 casi senza application entry, 18 con identificativo candidatura differente, 16 con titolo/identità diversa e 8 su robots 403. Controlli web puntuali: L'Oréal stage RH Parigi ID 229626 ufficiale ma CTA su altro host `careers-apply.loreal.com` respinta HTTP 406 (non approvarlo implicitamente); DAF HR Officer stage Eindhoven ufficiale ma form non attestato, lingua olandese richiesta; AXS HR Stage indicizzato, la pagina esatta restituisce 404 nel lettore; JDE BE titolo differente; Amazon ES robots non disponibile (non riprovare con workaround). Nessuna verifica di formulario sufficiente per aumentare i verified.

**Verifica richiesta della nuova raccolta ordinaria:** [#43931128227](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/43931128227) **success**, 1 test + 16 collect + 1 publish riusciti. Pubblicazione su `main` commit **`9ea1373`**, 16 novembre 18:53:11 UTC: **362 record, 28 internship verified, 1 working student DE**, uguali a prima; 134 righe modificate, **0 nuovi ID, 0 ID persi e 0 verified guadagnati o persi**. Stato catalogo **partial**, report aziende: **1.896 attempted, 67 collected, 32 verified-empty, 530 partial, 277 blocked-or-failed, 990 discovery-incomplete**. Check Cloudflare Pages **success** sul commit esatto; impossibile scaricare da lettore web il JSON pubblico per confrontare SHA256: la pubblicazione indipendente lato browser resta **non verificata**. Il ciclo annullato precedente #43929695521 non va contato come riuscito.

**Test indipendenti dalla cronologia:** un fixture esistente costruiva nuovi annunci sintetici copiando anche `identity_aliases` dal primo record del catalogo, modificato legittimamente nel ciclo delle 18:53. È stato corretto il fixture per non far collidere identità fittizie, lasciando invariata la deduplica di produzione; controllare la CI della HEAD della PR.\n\n**Costo osservato del ciclo ordinario prima della correzione:** sui 1.894 rapporti aggiornati (esclusi 19 vecchi) risultano **36.174 richieste / 4.159.256.878 byte / 3.286 rendering / 43.410,44 secondi-fonte cumulati**. **1.832 fonti senza match HR in questo ciclo** consumano **34.192 richieste, 3.765.755.480 byte e 3.187 rendering**. Il costo monetario e il tempo wall-clock non sono ricavati da questi totali. Non spegnere fonti sulla base di un solo ciclo; misurare una politica conservativa di frequenza dopo l'integrazione. **Risparmio della patch lotto 10 non ancora provato in produzione**.

**Costi e confini:** audit offline e patch **0 nuove richieste collector, 0 rendering, 0 byte**, nessuna variazione di scheduling o `data/companies.json`/`data/sources.json`; la ricerca web non è metrica BudgetClient, costo monetario non misurato. Risparmio operativo effettivo del nuovo codice **ancora non misurato in produzione**. Nessun invio candidatura, login o aggiramento protezioni.

**Prove:** [BATCH-10-REVIEW.md](eu27-expansion/BATCH-10-REVIEW.md), [batch-10-recovery-audit-2026-11-16.json](eu27-expansion/batch-10-recovery-audit-2026-11-16.json). PR tecnica di questo checkpoint da controllare per CI/merge nella relativa conversazione GitHub; **la raccolta ordinaria citata è precedente alla patch**, che non deve essere presentata come già eseguita in produzione. Primo lavoro residuo: integrare solo se CI/review verdi, confrontare il primo ciclo successivo con gli stessi 362 ID e il conteggio dei 108 casi di ownership, poi lavorare sulle cause del mancato formulario senza allentare policy v2. **UE27 non mappata completamente**.

## 16 novembre 2026 — lotto 09 CZ/RO/IE/LU, PANDOO via email provata ma non promossa

**Risultato effettivo:** 4 paesi, 8 canali ufficiali nel preflight GET-only, **25 richieste, 2.410.101 byte, 22,233 secondi-fonte**, 0 rendering e **0 nuove vacancy verified**. Piste CZ SAP recruiting REF3475V (inglese + tedesco) e Amazon 10561439 (ceco + inglese), entrambi annunci/indici 200 ma senza form anonimo; RO BAT HR Intern req 81347 (form landing "Hi there") e Marquardt Mingle sUQZQQ (shell); IE TikTok 7694622895491205429 (pagina/redirect same-ID ma nessun modulo statico); LU PANDOO, EY HR Mobility Intern 1749932 e Deloitte L&D Intern 13618 (annunci pubblici, EY/Deloitte senza form). Manifesto CZ precedentemente 429 e Fidelity IE 404 non riprovati. **Nessuna fonte nuova attivata**.

**PANDOO LU:** il portale aziendale `pandoo.lu/jobs` elenca HR Intern F/M/D e la pagina ufficiale specifica `/hr-intern-f/m/d` contiene `mailto:hr@pandoo.lu` con etichetta **Apply now** e frase affermativa **“please send us your application”**. Nuovo supporto riutilizzabile per queste istruzioni inglesi dentro `application_check='official-email'`, senza cambiare policy v2, senza email inviate e senza accettare generici contatti. Il controllo finale con `verify_vacancy` sul contenuto live conferma `official-vacancy-email-instructions`, `delivery_verified=false`; riuso del documento già letto elimina un secondo GET di verification. **Non promuovere PANDOO**: la singola vacancy non specifica esplicitamente il luogo dello stage, mentre l'indirizzo Luxembourg compare soltanto nel footer societario; la sede lavorativa deve essere provata autonomamente. Nessun nuovo ID catalogo creato.

**Costo PANDOO reale:** tre run one-shot, ognuno 3 richieste / 45.842 byte, con errori di pilot nel primo (link non-HTTP) e secondo (triplice link grafico alla stessa vacancy), corretti e dichiarati; durate 5,201 + 3,786 + 3,739 secondi-fonte. **Totale lotto 09 incluse ripetizioni: 34 GET, 2.547.627 byte, 34,959 s-fonte, 0 rendering.** Nessun costo aggiuntivo quotidiano e costo monetario non misurato. Tutti i workflow pilot sono stati **rimossi** dai rami isolati, non integrati su main.

**Personio in parallelo:** PR tecnica [#51](https://github.com/nightlydeveloper8/eu-hr-internships/pull/51) **squash merged `bbfe4e8`**, CI 435 test Python/26 Node verde. I form Personio con campi nome/email/CV e submit inizialmente disabled restano **incomplete**, ma il collector evita rendering inutili senza agire sui dati personali; gli altri ATS mantengono il fallback. Beneficio economico live ancora da misurare.

**Evidenze:** [BATCH-09-REVIEW.md](eu27-expansion/BATCH-09-REVIEW.md) e [batch-09-live-preflight-2026-11-16.json](eu27-expansion/batch-09-live-preflight-2026-11-16.json), contenente i quattro run reali, redirect, hash e costi. Nuovo codice su PR review di lotto, non ancora integrato/attivato; catalogo precedente resta **362 record, 28 stage HR verified in cinque paesi + 1 working student DE** (ultimo snapshot 16:51:25 UTC). La CI, eventuale merge e produzione vanno verificati separatamente.

**Primo punto incompleto:** provare la località effettiva dello stage PANDOO su fonte ufficiale, poi eventuale proposta azienda+fonte disabled e approvazione specifica del rollout. Non attivare sulla sola sede legale. Per CZ/RO/IE cercare nuovi canali con modulo consentito e verificabile. Successivo lotto geografico **10 — NL, BE, FR, ES, PT**; **nessuna copertura nazionale UE27 dichiarata completa**.

## 16 novembre 2026 — lotto 08 AT/DE/DK/FI/PL/SE, feed Personio validi ma nessuna candidatura v2

**Risultato effettivo:** 6 paesi esaminati, 7 canali ATS/aziendali sottoposti a GET read-only su GitHub Actions isolata, più un controllo dei moduli e feed. **Zero nuovi stage HR candidabili e verificati policy v2, zero nuove fonti attivate, zero nuovi paesi con stage verified**. Catalogo di riferimento invariato nell'ultimo ciclo realmente letto: **362 record / 28 stage verified in 5 paesi + 1 working student DE** (16 novembre 16:51:25 UTC). L'ultima validazione post-merge di #49, [#43920247195](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/43920247195), è **success**. Nessuna evidenza di aumento della produzione attribuibile al lotto 08.

**Fonti e blocchi principali:**
- **DE Audi Business Innovation:** corporate→Personio esatto pubblicato; board e vacancy **2540621** e application same-ID HTTP 200; feed Personio XML corrente **4 posizioni totali**; form con 18 campi, CV/email/nome, ma **submit inizialmente disabled**. Il solo sito corporate Audi durante prova BudgetClient ha dato `robots.txt unavailable: 403`; Personio invece ha superato robots sulle URL consentite. Non accedere al corporate HTML in presenza del blocco.
- **DE Studyflix:** board/XML Personio corrente **19 posizioni totali** (non 19 stage), vacancy HR **1119149**, modulo con 8 campi ma **submit disabled**; collegamento datore→tenant esatto da riconciliare. Non verified.
- **FI StaffPoint:** HR-harjoittelija HoReCa **3Bkmpb**, deadline 22 novembre; employer site e CTA Talentadore 200, ma nella form statica solo token/hidden + `form_json`/timezone/submit, **non** nome/email/CV. Altra form riguarda withdrawal; non verified.
- **AT Peek & Cloppenburg:** corporate e CSOD 200, ma solo ATS shell e nessun specifico posting ID; annuncio HR da terzi non prova vacancy ufficiale. **DK Maersk** req R199126 Workday solo shell; **PL Michael Page** Stażysta HR JN-112026-7142697, 200 ma categoria `Stała` e form non provata; **SE SnabbPass** Talent Acquisition & Digital Growth Internship misto, listing 200 ma nessun form attivo; vecchi GANT e Compass HRG esplicitamente non disponibili.

**Costo misurato** su ramo pilota: [primo preflight #43923132314](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/43923132314) **28 richieste / 3.005.009 B / 21,121 s-fonte**; [ripetizione involontaria su push #43923524759](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/43923524759) **28 / 3.003.820 B / 17,131 s**; [diagnosi #43923560176](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/43923560176) **8 / 497.931 B / 4,885 s**. **Totale reale 64 richieste, 6.506.760 B, 43,137 s-fonte, zero rendering**. Registrare la duplicazione impedisce una sottostima. Tutti i run sono success; il workflow temporaneo è stato **rimosso dal ramo pilota**, mai inserito in main; nessun aumento delle richieste quotidiane o del costo collector in produzione. Nessun login, modulo compilato, POST, CAPTCHA, candidatura o ampliamento rollout.

**Evidenze riproducibili:** [BATCH-08-REVIEW.md](eu27-expansion/BATCH-08-REVIEW.md) e [batch-08-live-preflight-2026-11-16.json](eu27-expansion/batch-08-live-preflight-2026-11-16.json), con hash e dati di struttura senza dati personali. Modificati soltanto documenti e stato in PR separata, nessun cambio codice fonte/registri/catalogo/workflow di produzione. PR #41 e #46 restano draft non pronte.

**Primo punto incompleto:** decidere tramite review policy v2 come valutare form Personio che disabilitano il submit finché l'utente non compila i campi; **non** promuovere lo stage né fingere di abilitarlo. Valutare provider con app form abilitato e identità esatta, integrare solo quelli policy v2 validi. **Lotto 09 CZ/RO/IE/LU** è il prossimo geografico e non equivale a copertura nazionale completa.

## 16 novembre 2026 — lotto 07 CY/GR/HR/MT, GET pilot misurato senza fonti attive

**Risultato reale:** 8 indizi esaminati in 4 paesi, tre vacancy HR di fonte ufficiale con identità precisa ma **0 nuove candidature verified policy v2** e **0 nuove fonti enabled**. Baseline di produzione invariata nell'ultimo catalogo letto: **362 record, 28 stage HR open/verified in 5 paesi, 1 working student DE** (16 novembre 16:51:25 UTC). Nessun rollout né aggiornamento del catalogo da questo lotto.

**Piste prioritarie e prove:** Brainstorm Hospitality **CY** HR Intern Larnaca, Teamtailor ID **7649525**, inventario aziendale corrente e pagina specifica; form dinamico non leggibile in HTML statico. iKnowHow **GR** HR Intern (Talent Acquisition), Workable ID **3F368EAC02**, collegamento corporate→tenant esatto; form HTML statico assente e feed del board non stabilito. Marriott Westin **MT** HR Intern, ID **26132701**, listing aziendale e CTA Oracle con job ID conservato, ma l'HTML della pagina Oracle non mostra campi per candidarsi. Requisiti iKnowHow inglese fluente e iscrizione a istituto greco, Marriott stage 5–6 mesi/€835 lordi mensili. **Croazia:** Rimac People Operations Intern non appare nel board attuale nonostante la pagina vecchia; PLIVA AskHR scaduta il 9 novembre ed è working student, non stage. Xara MT HR Intern solo su mirror, Hilton MT solo fonte terza, Stoiximan CY programma HR senza vacancy corporate attuale: nessuno ammesso.

**Preflight GET reale e limitato:** su ramo separato di GitHub Actions, [run #43918927512](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/43918927512) **success**. Client originale BudgetClient con controllo robots attivo e allowlist redirect esatta. **11 richieste logiche totali**, di cui Brainstorm 3, iKnowHow 3, Marriott/Oracle 5; **1.356.253 byte letti** e **5,403 secondi-fonte cumulati**, **0 rendering, 0 HTTP 429**. Le 3 vacancy hanno HTTP 200, ma **nessuna pagina ha mostrato campi e submit anonimi abilitati**. La guardia robots ha consentito *queste URL*; il dump non registra direttive/status dei robots, né prova accesso all'intero sito. L'ambiente locale aveva DNS non disponibile, perciò la prova è stata eseguita sul runner; solo GET, niente login, CAPTCHA, POST o candidature. Nessuna fonte attivata: **incremento richieste quotidiane 0**, costo effettivo del singolo test 11 GET e 1,36 MB, costo monetario non misurato.

Prove in [BATCH-07-REVIEW.md](eu27-expansion/BATCH-07-REVIEW.md), [JSON indizi](eu27-expansion/batch-07-review-2026-11-16.json) e [JSON del probe live](eu27-expansion/batch-07-live-preflight-2026-11-16.json); il workflow pilota NON è su main, non è programmato come raccolta quotidiana. Modificati solo documenti e stato, PR dell'attività da verificare CI/merge. Le PR #41 e #46 restano draft indipendenti e non ready.

**Primo punto incompleto:** individuare per Teamtailor/Workable un percorso ufficiale e riutilizzabile verso il vero modulo anonimo senza abilitare indiscriminatamente renderer o variare policy v2; Oracle resta blocked/unverified quanto a form. In HR trovare una vacancy corrente sostitutiva. **Prossimo lotto 08: AT/DE/DK/FI/PL/SE**. Non dichiarare mappatura completa dei quattro paesi.


## 16 novembre 2026 — lotto 06 (EE/LV/LT/BG/IT/HU/SI/SK), audit UE27 senza rollout

**Baseline dopo PR #47:** workflow #43909444414 (raccolta) e #43909444577 (validazione) riusciti. Catalogo main 16 novembre 16:51:25 UTC: **362 annunci, 28 stage HR verified in cinque paesi, 1 working student DE, 306 unverified, 27 closed**. PR #47 squash merge 5364825: fix host 429 e messaggi filled. Nessun nuovo stage verificato attribuibile al lotto 06.

**Ricognizione lotto 06:** 8 paesi, 10 indizi, 9 datori, **0 nuove fonti abilitate / 0 nuove candidature policy v2**. Piste ancora non ammesse: DIGI MEDIA LV (ruolo HR e form visibile sulla pagina aziendale), Girteka LT (stage HR ma candidatura /talentcommunity incompleta), CCEP BG (People Services 2027, inglese e tedesco, form non stabilito), Heritage IT (due HR stage nel board Greenhouse corrente, ID 4945490101/4945390101, moduli presenti ma manca link dal sito corporate al tenant esatto). Altre cinque evidenze: Gameloft BG candidatura expired; Bolt EE scadenza esterna passata; Betsson HU ruolo non presente nel board corrente; Danfoss SI rimosso; Adient SK working student e non stage.

Prove in [BATCH-06-REVIEW.md](eu27-expansion/BATCH-06-REVIEW.md) e [JSON](eu27-expansion/batch-06-review-2026-11-16.json). [Piano EU27](eu27-expansion/EU27-MAPPING-PLAN.md) assegna i 27 paesi ai lotti 06–10 senza sovrapposizioni, ma pianificare non equivale a mappare. Nuovo script audit offline dei 27 paesi e test con filtro v2/freschezza, nessuna nuova esecuzione programmata. Nessuna copertura nazionale dichiarata completa.

**Costi:** 0 nuove richieste collector, 0 rendering e 0 carico quotidiano aggiuntivo perché nessuna fonte attivata. Ricerca web svolta, ma byte/durata/richieste web non misurate come costi collector. Accesso HTTPS diretto al preflight bloccato da DNS e robots dei canali prioritari non disponibili al tool: nessuna prova completa di inventario/candidatura.

**Primo punto incompleto:** preflight limitato con BudgetClient e robots su DIGI MEDIA LV e Heritage IT (una fonte, due posizioni), poi Girteka LT se il link arriva a modulo stesso annuncio. Misurare richieste, secondi, byte, deduplica e ripetibilità su due cicli. Review CI della PR audit e procedere col lotto 07 CY/GR/HR/MT senza promuovere indizi bloccati.

## 16 novembre 2026 — lotto 04 attivo e produzione verificata

**Risultato reale: 26 → 28 stage HR verificati, più 1 working student in Germania.** Tre nuove fonti ufficiali attive: Hotel TwentySeven (stage NL, Amsterdam), Bundl (stage BE, Antwerp) e Franklin Institute (posizione mista DE, München, conteggiata working student). Nessuna candidatura inviata, nessuna raccolta completa manuale, nessun gate Dynamic ATS o schedule ampliato.

L'utente ha autorizzato prossimo lotto e squash and merge autonomi del lavoro pronto: **PR #44 merged `464d87c` e PR #45 merged `8ab36e9`**. CI PR45 head `f406f16`: 413 Python, 26 Node, 64 esempi, coverage e build; run #43901346530/#43901406534 e dopo merge #43901780674 riusciti. PR #41 resta draft non pronta e non viene integrata. Autorizzazione agli squash pronti da mantenere senza richiederla nuovamente.

**Primo ciclo ordinario dopo #45: [#43901780885](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/43901780885), tutti i 18 job riusciti.** Dati main `d764bececa798a089893754afde022dff9a2f90e`, catalogo 16:08:16 UTC: **356 → 361 record, tutti i 356 ID precedenti conservati**, tre nuove candidature verificate; due altre aggiunte automatiche TNG/Yobbers restano unverified. Tutte le vecchie opportunità verificate conservate. Cloudflare Pages riuscito sullo stesso commit dati; GET pubblico 200 alle 16:09:32 UTC, 888.716 byte identici alla pubblicazione, hash nel rapporto. Il ciclo #44 #43898333473 era riuscito con 26 stage invariati; BSH inglese ora documented, sufficienza da solo unknown.

Costi di produzione delle tre fonti: **15 richieste logiche / 8,84 secondi-fonte / 3.768.689 byte / zero rendering**. Ciascuna usa 5 richieste, entro massimo 12/45 s, solo il proprio host Recruitee. Inventari 24+6+11 offerte, un match verificato ciascuno; completezza solo del feed restituito, closure_complete=false. Nuove aziende/fonti applicate atomicamente. Correzione riutilizzabile del client: documenti HTML, API JSON esplicito, robots testo semplice; identità bot, host, robots e budget preservati. Nessun catalogo promosso manualmente.

Bundl richiede inglese+olandese; Franklin tedesco+inglese nel testo, costrutto non ancora estratto; Hotel lingua unknown. Nessuna offerta dichiarata English-only, nessuna dimensione PMI inferita. Opportunità verificate per paese: NL 18 stage, FR 5, BE 3, ES 1, PT 1; DE 1 working student e 0 stage. **UE27 ancora incompleta**, non presentare sei paesi con qualche opportunità come sei mappature complete. Quadro dei 27 paesi in [COUNTRY-OUTCOMES.md](eu27-expansion/COUNTRY-OUTCOMES.md).

Ricerca/ammissione lotto 04: 52 richieste/26,114 s/11.849.666 byte, nove query web, zero rendering (include letture CMS errate e asset JS Social Hub da circa 4,7 MB, escluso dal monitoraggio). Kickmaker 403 intermedio, Zero Motorcycles e Social Hub ownership incompleta, Settels inizio febbraio 2026 e controllo datore fallito: nessuno attivato.

Lotto successivo preparato durante il ciclo: CZ/RO/SE/IE, 27 richieste/14,721 s/1.222.790 byte e 14 query, zero nuove fonti/verified. Manifesto CZ: corporate→tenant esatto confermato, 8 link, stage non retribuito ceco+inglese; modulo non stabilito, cinque URL distinti 429. Nessun ulteriore accesso oggi; il lettore generico continua altri URL dopo primo 429, difetto da correggere prima di ammettere questo canale. Singola offerta Continental RO esplicitamente chiusa; Fidelity IE 404, nessun retry; Electrolux SE JR81378 con sede strutturata Stockholm, candidatura/inventario incompleti. Non contare questi indizi come stage candidabili.

Prove: [rapporto di produzione](eu27-expansion/batch-04-first-production-cycle-2026-11-16.json), [review lotto 04](eu27-expansion/BATCH-04-REVIEW.md), preflight lotto 05 e `next-structural-priorities-2026-11-16.json`. **Primo punto incompleto:** verificare inventario/candidatura Electrolux SE e cercare sostituti ufficiali per le due offerte RO/IE non disponibili, senza ripetere i blocchi del giorno. In parallelo diagnosi della causa comune dei link senza identificativo partendo dai 13 record L'Oréal: sono record unverified, non 13 recuperi promessi; totale 36 di quel motivo nel catalogo di baseline. Nessun nuovo controllo AI futuro configurato.

## 16 novembre 2026 — lotto DE/DK/PL/FI verificato, nessuna nuova fonte ammissibile

**Quattro indizi → zero nuove fonti attivabili, zero nuovi stage aggiunti.**
Consegna nella [PR #44](https://github.com/nightlydeveloper8/eu-hr-internships/pull/44),
ramo `review/eu27-de-dk-pl-fi-20261116`, base main `876794a`.
Rapporto [BATCH-03-REVIEW.md](eu27-expansion/BATCH-03-REVIEW.md) e
[evidenze JSON](eu27-expansion/batch-03-review-2026-11-16.json).

Constructor: 28 posizioni nel feed, uno stage HR a Bremen, ID 4772353101,
modulo stesso titolo/ID visibile abilitato. Marchio e sito coerenti, ma nessun
collegamento ufficiale azienda→tenant esatto stabilito nelle pagine consentite.
Careers usa l'endpoint pubblicato `/api/v2/jobs`, vietato da robots: contenuto
non scaricato. Proposta incompleta fuori runtime in
`batch-03-constructor-pending-proposal.json`; non integrare sulla sola prova del
modulo o del backlink ATS→azienda. Limite di 12 richieste raggiunto; stop su questo caso.

FirstMind: 38 posizioni nel feed, Global Talent Intern assente, zero HR studenti
classificati; non è un errore attuale del filtro e non si promuovono ruoli sales.
Saint-Gobain: scheda HTTP 403 dopo robots 404, nessun retry; inventario e
candidatura sconosciuti, datore già censito. Barona: JobPosting 116361 a Tampere,
collegamento corporate→Barona Careers confermato; pagina “Sign in and Apply”,
nessuna candidatura anonima stabilita e nessun login. Inglese e finlandese
elencati, non una proposta di lavoro con solo inglese.

Preparati due miglioramenti riutilizzabili: forme polacche Stażysta/Stażystka
riconosciute, “staż pracy” distinto dall'esperienza richiesta in ruoli permanenti;
“Inglés nivel B2” riconosciuto con esclusione di corsi/CV e gestione di
opzionalità/negazione. Replay BSH: requisito inglese unknown → documented,
**inglese sufficiente da solo resta unknown**, nessuna disponibilità o timestamp
rinnovati. La lingua del CV e i corsi Constructor restano esclusi.

**407 test Python, 26 Node, 64 esempi e build passati**, 12 nuove regressioni.
Costo verifica: **22 richieste logiche, 10,940 secondi-fonte cumulati,
1.962.584 byte, zero rendering**, più cinque query web. Budget per datore 12/45 s
rispettato. Catalogo/registri/workflow invariati, nessun gate/host di produzione
esteso, nessun merge o attivazione; baseline **26 stage verificati** preservata.

**Primo punto incompleto:** review della PR con i filtri corretti; eventuale
merge richiede autorizzazione specifica. Nuovo lotto con collegamento pubblico
datore→ATS e candidatura anonima controllati in anticipo. Constructor resta
incompleta per ownership; non spendere una nuova sessione soltanto sui blocchi
di questo lotto e non aggirare 403/API vietate/sign-in.

## 16 novembre 2026 — BSH attiva, primo ciclo e pubblicazione verificati

**Risultato reale: 25 → 26 stage HR aperti e verificati (+1 distinto), primo
stage verificato in Spagna.** PR [#43](https://github.com/nightlydeveloper8/eu-hr-internships/pull/43)
integrata con squash su autorizzazione specifica dell'utente: head attivazione
`d0903bd01f75617aeb3453adcb5234b958f55119`, merge
`e101e7415b08c14b543a259053f1e67719310b5e`. CI e preview verdi, nessuna review
bloccante; 395 test Python, 26 Node e build superati.

Azienda `bsh-electrodomesticos-espana` e fonte `index-bsh-es` aggiunte insieme:
1.892 → 1.893 aziende, 1.936 → 1.937 sorgenti. Fonte abilitata su main,
unico host `jobs.bsh-group.de`, budget 10 richieste/75 s, crawl-delay 10 s;
provisioner idempotente. Nessun altro gate, host di produzione o schedule esteso.
Rollback: revert congiunto di azienda e fonte; disabilitare solo la fonte
lasciando l'azienda attiverebbe il fallback generico.

Raccolta ordinaria avviata automaticamente dal merge, evento push:
[run 43878488280](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/43878488280),
**18 job riusciti**, publish `946ebb7911641301defebd6e2d4d403210ead018`.
Catalogo del 16 novembre 14:56:56 ora svizzera (13:56:56 UTC): **352 → 355 ID**,
tutti i 352 precedenti preservati, nessun precedente stato modificato.
Un nuovo stage verificato: BSH, Prácticas Recursos Humanos - Formación,
Zaragoza, ID 46112. Gli altri due nuovi record (FITZ traineeship e Rohde & Schwarz
working student) restano **unverified** e non aumentano le opportunità disponibili.
Conteggio frontend confermato: **26 verifiedInternships**, zero altri tipi verificati.

BSH nel ciclo: 15 posizioni effettive, una corrispondenza HR con prova live
policy v2, inventario completo nello scope revisionato, nessun errore;
**5 richieste logiche, 61,16 secondi-fonte, 109.503 byte**, budget rispettati.
Zero rendering nel percorso BSH; non è il tempo a muro dell'intero workflow.
Chiusure per assenza ancora disabilitate; un solo ciclo ordinario non prova
il refresh seguente o disponibilità futura. Annuncio spagnolo, inglese B2
documentato manualmente; la frase B2 non è ancora riconosciuta dall'estrattore,
solo inglese non stabilito: nessun tag forzato.

Cloudflare Pages success sul commit dati `946ebb7`, deployment
`f093bcb5-b3be-4c5c-82ec-b2967fa7a32b`. Catalogo pubblico GET HTTP 200 e identico
byte per byte al file Git: pubblicazione e distribuzione effettivamente verificate.
Nessuna modifica manuale del catalogo, importazione di replay, workflow_dispatch,
raccolta completa manuale o nuova automazione AI. La pianificazione quotidiana
preesistente resta invariata (06:17 UTC, 07:17 ora svizzera in questa data).
Report: [bsh-first-production-cycle-2026-11-16.json](eu27-expansion/bsh-first-production-cycle-2026-11-16.json);
autorizzazione/baseline/rollback: [bsh-activation-2026-11-16.json](eu27-expansion/bsh-activation-2026-11-16.json).

Stage verificati osservati: NL 17, FR 5, BE 2, PT 1, ES 1. Sono cinque paesi con
opportunità recenti, non cinque mappature nazionali complete; gli zeri negli
altri paesi non provano mercati vuoti. Durante l'attesa preparati quattro indizi
ufficiali per DE/DK/PL/FI in
[next-uncovered-country-leads-2026-11-16.json](eu27-expansion/next-uncovered-country-leads-2026-11-16.json),
8 query di ricerca, zero feed letti o nuove fonti attivate. Saint-Gobain è già
censita e richiede un nuovo canale-paese, non una nuova azienda.

**Primo punto incompleto:** verificare in lotto identità, inventario, candidatura
e lingue dei nuovi canali DE/DK/PL/FI, priorità agli indizi HR espliciti già
compatibili col classificatore. FirstMind richiede prova delle mansioni HR,
Saint-Gobain review della forma polacca Stażysta/Stażystka. Mantenere fuori
runtime le proposte fino a nuova autorizzazione specifica. Il secondo ciclo BSH
compete alla raccolta ordinaria; nessun controllo AI futuro promesso.

## 16 novembre 2026 — lotto IT/ES/PT/AT verificato, BSH preparata senza rollout

**Otto indizi → una nuova integrazione ammissibile (BSH Spagna), una candidatura già in produzione (Emma), sei indizi non ammissibili.** Consegna nella [PR #43](https://github.com/nightlydeveloper8/eu-hr-internships/pull/43),
ramo `review/eu27-it-es-pt-at-20261116`, base main `2e68639182be2bda95cc2c9bf87b1d065c6ffc57`.
Rapporto [BATCH-02-REVIEW.md](eu27-expansion/BATCH-02-REVIEW.md), evidenze e costi
[batch-02-review-2026-11-16.json](eu27-expansion/batch-02-review-2026-11-16.json).

BSH: collegamento ufficiale datore→portale, 15 posizioni effettive coincidenti
con il conteggio pubblicato, due candidature spontanee escluse. Uno stage HR
Formación a Zaragoza, ID 46112; modulo dello stesso ID/titolo visibile abilitato.
**Pilota singola fonte riuscito: 5 richieste, 60,682 secondi, 109.503 byte,
zero rendering/errori**, budget 10/75 rispettato; crawl-delay 10 s e redirect
rispettati. Beneficio potenziale +1; **zero nuovi annunci pubblicati**.
Annuncio spagnolo, inglese B2 documentato; solo inglese non stabilito e frase B2
non ancora riconosciuta dall'estrattore automatico delle lingue, senza tag forzati.

Correzioni riutilizzabili: prefisso spagnolo Prácticas nel filtro; scope esatto e
conteggio degli elenchi, titoli completi opt-in prima di aprire le schede;
`publication-linked` verifica CTA osservata, identità e modulo dello stesso ID.
**395 test Python, 26 Node, 64 esempi e build superati**, 11 nuove regressioni,
due cicli offline con ID conservati. Fixture non sono nuove prove live.
Dopo il pilota corretta l'etichetta di report sui titoli: comportamento di rete
invariato. Bundle [batch-02-integration-bundle.json](eu27-expansion/batch-02-integration-bundle.json)
fuori runtime, fonte disabilitata: nessun registry/catalogo/workflow modificato,
nessun merge, gate o host di produzione esteso. Inserire azienda e fonte attiva
insieme solo dopo autorizzazione specifica, evitando fallback generici.

Altri esiti: Ginori/Kering e ENGIE bloccati da robots sul percorso di candidatura;
Gucci rimanda al listone (non dichiarato chiuso); Société Générale reindirizza
via JavaScript al login Taleo (nessuna autenticazione); Revolution Event ha XML
con 8 posizioni e una HR ma submit disabilitato/cf-turnstile e paese office non
risolto dal connettore; Unit4 429 su robots, nessun retry; Emma già verificata,
nessun doppione o nuova richiesta. **Costo totale lotto e pilota: 39 richieste
logiche, 115,265 secondi-fonte cumulati, zero rendering**, più tre query web.
Produzione resta baseline 352 record / 25 stage verificati del ciclo precedente.

**Primo punto incompleto:** review della PR, eventuale attivazione specificamente
autorizzata e primo ciclo ordinario BSH; nessuna raccolta completa manuale o
nuova automazione. Proseguire la ricerca di canali accessibili nei paesi non
coperti senza concentrare la sessione sui blocchi tecnici di questo lotto.

## 16 novembre 2026 — cinque fonti attive, primo ciclo e sito verificati

**Risultato reale: 20 → 25 stage HR aperti e verificati (+5 distinti, +25%).**
PR [#42](https://github.com/nightlydeveloper8/eu-hr-internships/pull/42) integrata
con squash su autorizzazione specifica dell'utente: head `bb2dfbd`, merge
`87e3c56fa0daac6e5badccabde713e2210a3f1a2`. CI e preview verdi, nessuna review
bloccante. 384 test Python, 26 Node e build superati.

Aggiunti insieme cinque datori e cinque sorgenti Recruitee abilitate:
Monsterscore e SKYTREE (NL), Ibexa (BE), Gérard Bertrand e SAS LOOK UP SPACE (FR).
Quest'ultimo è diritto sociale a supporto HR: sottotipo esplicito.
Registro 1.887 → 1.892 datori, 1.931 → 1.936 sorgenti; provision idempotente.
Ogni sorgente usa soltanto il tenant esatto revisionato, `recruitee-linked`,
12 richieste/45 s. Nessun altro host, gate Dynamic ATS o schedule esteso.
Rollback: revert congiunto delle cinque aggiunte aziende/fonti; disabilitare le
sole fonti lasciando i datori genererebbe fallback generici via provisioner.

Il merge ha avviato il workflow esistente, evento push, senza workflow_dispatch:
[run 43857890201](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/43857890201),
**18 job riusciti**, pubblicazione automatica `00b211644fb3fb8194b4b65b555b7ee22d243b97`.
Catalogo 16 novembre 11:41:24 UTC: **347 → 352 ID**, tutti i 347 precedenti
preservati, cinque nuove candidature con prova live policy v2. I due cambiamenti
su record precedenti sono unverified → closed, senza riduzione dei 20 verified.
Conteggio della logica frontend confermato: 25 verifiedInternships.

Costo incrementale delle cinque fonti nel ciclo: **25 richieste (5 ciascuna),
16,1 secondi-fonte cumulati, 5.052.141 byte**, nessun errore; budget rispettati.
Non è la durata a muro dell'intero workflow né un costo monetario misurato.
Inventari completi; `closure_complete=false` resta esplicito: questo primo ciclo
non dimostra ancora il refresh successivo o il comportamento di chiusura live.
Rapporto: `docs/eu27-expansion/first-production-cycle-2026-11-16.json`;
autorizzazione/configurazione: `activation-2026-11-16.json`.

**Produzione verificata:** Cloudflare Pages success sul commit dati `00b2116`,
deployment `04844850-2805-45e9-977c-beb80a2b6a63`. GET del catalogo pubblico
HTTP 200, timestamp e 352 record corrispondenti, confronto byte per byte identico
al file su Git. Nessuna modifica manuale del catalogo o importazione di replay.
La raccolta quotidiana preesistente rimane schedulata alle 06:17 UTC.
Nessuna nuova automazione AI configurata.

**Limiti e primo punto incompleto:** il successo di questi cinque canali non
rende completa la copertura UE27. Il report generale conserva 321 datori
blocked-or-failed, 514 partial e 964 discovery-incomplete; non sono inventari vuoti.
Restano 24 proposte del primo lotto non ammissibili. Per espandere i paesi,
preparati otto indizi ufficiali in IT/ES/PT/AT in
`next-country-leads-2026-11-16.json`: ancora da rivedere, nessuna fonte attivata.
Deduplicare Kering/Ginori/Gucci come gruppo; Emma è già monitorata; ENGIE ES
richiede review di host diverso dall'attuale fonte italiana. Prossimo intervento:
verificare in un lotto datore→ATS, accesso, inventario e candidature dei nuovi
canali IT/ES/PT/AT. Ulteriore rollout richiede autorizzazione specifica.
Il secondo ciclo live delle cinque fonti compete alla pianificazione ordinaria;
nessuna promessa di controllo AI automatico successivo.

## 16 novembre 2026 — verifica delle 29 proposte, cinque integrazioni ammissibili

Richiesta esplicita: verificare datore→ATS, feed, inventario e candidature delle
29 proposte, preparando l'integrazione senza merge o attivazioni. La PR #42 è
ancora aperta allo head `7d5940b`; questo lavoro ne completa il contenuto.

- **29 feed tentati, 21 inventari letti, 366 posizioni e 20 ruoli HR per studenti
  classificati.** Quattro fonti hanno risposto 429, senza retry. Tre XML Personio
  404; Hotel Beveren pubblica URL su un host diverso non approvato e rimane
  escluso. Le otto letture non stabilite non sono inventari vuoti.
- **Cinque stage distinti con prova live completa del pilota:** Monsterscore
  (HRM, Amsterdam NL), SKYTREE (HR & People Operations, Amsterdam NL), Ibexa
  (Human Resources, Louvain-la-Neuve BE), Gérard Bertrand (SIRH, Narbonne FR),
  SAS LOOK UP SPACE (diritto sociale a supporto HR, Toulouse FR).
  Per ognuno: collegamento ufficiale del datore al tenant esatto, feed letto,
  ID/titolo/datore corrispondenti e candidatura con campi visibili abilitati.
  Non equivalgono a cinque annunci già pubblicati sul sito.
- Correzione riutilizzabile **opt-in** `application_check=recruitee-linked`:
  conserva l'entry di candidatura realmente pubblicata nel feed, senza inventare
  `/c/new`; verifica ID/titolo/datore sulle due pagine, percorso, host, redirect,
  chiusure/scadenze e modulo visibile. Evita di prendere per prova il form nella
  scheda nascosta della vacancy. Connettori Recruitee già registrati invariati.
- Bundle fuori dal runtime: `docs/eu27-expansion/reviewed-integration-bundle.json`,
  cinque aziende/fonti disabilitate, metadati e prove. **Non aggiungere da sole
  aziende con fonti disabilitate:** `daily.provision` attiverebbe crawler generici.
  L'eventuale attivazione richiede integrazione congiunta nel medesimo commit e
  autorizzazione specifica. Nessun registry, catalogo o workflow modificato.
- Verifica offline su risposte salvate con il codice finale: due cicli
  **347 → 352 ID e 20 → 25 open/verified**, tutti gli ID precedenti conservati,
  idempotenza confermata. È una simulazione, non un conteggio di produzione e
  non rinnova le evidenze live. Il futuro collector dovrà rileggere tutto live;
  nessuno snapshot di questo pilota viene importato nel catalogo.
- Costo totale delle fasi: **165 richieste logiche**, 83,071 secondi-fonte,
  24,570 secondi a muro cumulati dei processi, zero rendering; massimo osservato
  10 richieste per datore su budget 12/45 secondi. Ulteriori 16 query web e
  7 aperture/find per la ricerca di pagine ufficiali; costi monetari non misurati.
- Restano **24 proposte non ammissibili**, con motivi nel report `REVIEW.md`:
  accesso/feed, identità societaria/pubblicatore, applicazione o classificazione.
  Altares e Toreon non mostrano nel feed lo stage HR indicizzato; non è una prova
  generale di chiusura. threon HRIS richiede review del filtro. Dimensioni/gruppi
  non qualificati come PMI; lingue e intake sconosciuti rimangono tali.

Consegna nella [PR #42](https://github.com/nightlydeveloper8/eu-hr-internships/pull/42),
con estensione opt-in e bundle disabilitato. **384 test Python 3.12, 26 Node,
64 esempi di classificazione e build superati**; dieci nuove regressioni sul
percorso Recruitee e due cicli con ID preservati. CI sul nuovo head da verificare.

**Primo punto incompleto:** review della modifica e del bundle dei cinque datori,
poi integrazione/attivazione solo con autorizzazione specifica. Dopo attivazione,
misurare il primo ciclo ordinario reale (cinque prove pilota non garantiscono
cinque nuove vacancy ancora aperte in quel ciclo). Avanzare in modo indipendente
su fonti dei paesi successivi, senza ritentare qui i quattro 429 né avviare una
raccolta completa manuale. Nessuna nuova automazione o schedulazione configurata.

## 16 novembre 2026 — coda UE27 e primo lotto di espansione preparati

Ripresa del lavoro locale interrotto sul ramo `plan/eu27-expansion-20261115`,
checkout isolato `fix-jde-20261115`. Base aggiornata al main `e99f263` senza
sovrascrivere il lavoro delle altre sessioni. Il catalogo delle 09:06 UTC ha
347 record e 20 open/verified; nessun aumento attribuito a questa preparazione.
La PR #40 è merged; #18/#23 restano aperte e non limitano la ricerca UE27
richiesta esplicitamente dall'utente. NL resta prioritario senza attendere la
mappatura completa delle 12 province per ricercare nel resto dell'UE.

- Generatore offline riproducibile e coda per **27 paesi**, 1.926 identità di
  ricerca, 2.202 attività su canali. Riutilizza registro, esiti recenti, catalogo
  e scansioni esistenti. Le 39 nuove identità web sono da rivedere per gruppo e
  dimensioni: non sono aziende giuridicamente uniche accertate o fonti attive.
- **Primo lotto: 37 attività**, NL 11, BE 10, DE 11, FR 3, IE 2: 34 nuovi canali
  candidati e 3 conversioni di crawler generici (2-CNNCT, Gemeente Achtkarspelen,
  VTG GmbH Ingenieurbüro). Non è stato raggiunto l'obiettivo iniziale di 50:
  connettori dedicati già attivi, vecchi recuperi, identità condivise e prove
  contraddittorie sono esclusi, senza riempire il lotto con lavoro duplicato.
- **29 bozze per adattatori già disponibili**, tutte disabilitate nel solo
  documento `batch-01.json`; nessun file di produzione le carica. Restano da
  dimostrare collegamento datore/tenant, identità del gruppo, accesso del feed,
  completezza dell'inventario, sede e candidatura policy v2. Dimensioni non
  qualificate per tutte le 37 attività: quota PMI della strategia non dimostrata.
- Preflight live limitato a una pagina già osservata per canale supportato:
  **33 datori, 34 tentativi** (Zero Motorcycles ha poi una nuova URL vacancy
  osservata, distinta dalla precedente URL solo candidatura), **64 richieste
  logiche, 7.137.457 byte, 34,168 secondi-fonte, 16,583 secondi a muro cumulati**
  dei due processi, zero rendering. Robots e redirect sul solo host esatto
  rispettati; nessuna candidatura, API inventory o raccolta completa.
- **28 pagine con titolo corrispondente**, non 28 candidature verificate.
  DocMedico 404; JD Sports FR restituisce board Netherlands; Theodo timeout;
  Hospitality Recruiters redirect fuori scope, non seguito. Fidelity già
  contraddetta da apertura 404 resta fuori dal lotto. eXtra Shop richiede
  revisione del titolo e distinzione alternance/stage. Nessun aggiramento.
- Ricerca web complessiva delle due sessioni: 40 query e 6 aperture; costi
  monetari non misurati. **Nuove fonti attivate 0, nuove candidature verificate 0**.
  Report: `docs/eu27-expansion/README.md`, `queue.json`, `batch-01.json`, manifest
  degli indizi e due preflight con URL, date, hash e costi.

Validazione: **374 test Python 3.12 e 26 test Node superati**, 64 esempi di
classificazione senza errori, build riuscita; rigenerazione deterministica,
nessuna modifica a catalogo, registry, workflow o codice di produzione.
La coda completa è conservata anche compressa, oltre alla versione leggibile locale.

[PR #42 aperta](https://github.com/nightlydeveloper8/eu-hr-internships/pull/42),
commit codice `f5864f87f951071d1cac285f4a89250148776ed5`. CI/preview avviate
automaticamente, esito ancora da verificare. Nessun merge o attivazione.

**Primo punto incompleto:** review e pilota circoscritto delle 29 proposte di
adattatore (priorità alle 28 con titolo live corrispondente), partendo dal legame
ufficiale datore→tenant e dal feed completo. Preparare l'integrazione soltanto
per canali con prove sufficienti, in un lotto; nessun merge/rollout implicito.
Per gli altri 22 paesi esiste la coda nazionale, non una nuova mappatura live.
Nessuna automazione di ricerca AI o nuova schedulazione configurata.

## Ripresa — verifica integrazione JDE

Verificata via API GitHub la PR #40: squash merge completato il 15 novembre 2026,
21:14:18 UTC, commit `216ea7300e5d666d6e78a0a1d2ba732d5109d502`.
La correzione di identità è quindi su main; i dettagli sotto descrivono la diagnosi
precedente al merge. Beneficio dimostrato dalla diagnosi: **0 nuove candidature**;
il target JDE restituiva JSON senza modulo. Nessuna PR duplicata, nuovo merge o
rollout in questa ripresa. Verifica della candidatura JDE e beneficio della raccolta
dopo merge ancora non attestati. Il runtime locale è disconnesso; stato aggiornato
tramite GitHub preservando il contenuto delle altre sessioni.

## 15 novembre 2026 — identità JDE e confronto Center Parcs/Landal

Ripresa dal primo punto incompleto sul main remoto `b51a602`. Checkout isolato
`fix-jde-20261115`, ramo `fix/jde-application-evidence-20261115`; preservato il
checkout principale e il lavoro delle altre sessioni.

- **Modifica proposta, non integrata:** riconoscimento conservativo dello stesso
  posting SmartRecruiters fra `job-posting-detail?id=` e prefisso numerico della
  CTA osservata. Nessun ID inferito dalla sola CTA; query ripetute, ID discordanti,
  host simili e ID nel tracking non bastano. Controlli titolo, host, redirect,
  chiusura e modulo restano obbligatori. Nessuna configurazione host/gate cambiata.
- **JDE: 0 nuove candidature verificate**, un solo record con tre URL osservate.
  Lettura live ufficiale e target ATS con robots: il target restituisce JSON della
  vacancy, non un modulo. Replay reale prima/dopo: errore d'identità risolto,
  successivo errore `Application page does not identify the same vacancy` mantenuto.
  Nessun aggiornamento del catalogo o timestamp di verifica da replay.
- Confronto live circoscritto: Center Parcs ha titolo/JobPosting della stessa
  vacancy e pulsante JavaScript `Solliciteren`, ma nessun href/modulo statico;
  Landal pubblica `JR104108`, mentre la CTA Workday osservata contiene `JR104108-1`.
  Nessuna promozione o presunzione di equivalenza della variante.
- Costi complessivi della diagnosi: **9 richieste / 17,505 secondi-fonte /
  0 rendering**, inclusi robots; JDE 5/4,685 s, Center Parcs 2/11,487 s,
  Landal 2/1,333 s. La correzione aggiunge una lettura del target nel replay;
  non dimostra un risparmio né nuove opportunità in produzione.
- Report riproducibile: `docs/jde-application-identity-2026-11-15.json`, due
  risposte reali compresse con SHA-256 e sei test nuovi, incluso replay in due cicli
  senza mutazione del record. Corretto anche il test WEBO che assumeva uno stage
  ancora assente dal catalogo: verifica ora inserimento e refresh/idempotenza.

Validazione locale: **362 test Python 3.12 e 26 Node superati**, 64 esempi di
classificazione senza errori, coverage e build riusciti. I file di copertura
rigenerati solo nel timestamp sono stati esclusi dal diff.

[PR #40 aperta](https://github.com/nightlydeveloper8/eu-hr-internships/pull/40),
commit codice `1f223d046368e3edc3f50087e7b448e36658f261`. CI GitHub e preview
avviate automaticamente, esito ancora da verificare. Nessun merge o attivazione.

**Primo punto incompleto:** diagnosi riutilizzabile del flusso DigitalRecruiters
Center Parcs attivato dal pulsante osservato, con letture non-submit e scope/budget
esistenti. Per JDE serve una prova ufficiale di candidatura oltre al JSON; per
Landal restano identità della variante Workday e modulo. Non ampliare rollout,
non avviare raccolte complete. Catalogo/produzione invariati; confronto pubblico
Cloudflare e Issue #18/#23 restano aperti. Nessun controllo AI futuro configurato.

## 15 novembre 2026 — esito della prima raccolta dopo #39

Ripreso il primo punto incompleto senza avviare raccolte manuali.
[Raccolta #43750497445](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/43750497445)
conclusa con successo alle 20:20 ora svizzera: test, 16 shard e publish riusciti.
Commit dati `1ad28a9cae8076d9181974fa4ea07940e263a93d`.

- Catalogo: **345 → 346 ID; 19 → 20 open/verified; 303 unverified e 23 closed invariati**.
  Tutti i vecchi ID conservati e nessun cambio di status sui record precedenti.
  Le 20 verifiche aperte hanno checked_at del 15 novembre, fra 19:07:47 e 19:08:08 UTC.
- **WEBO — Stage HRM, Rijssen**: nuovo ID `538388e73bc1c0592ab5`,
  candidatura ufficiale via email documentata dal collector live, policy v2,
  `official-vacancy-email-instructions`; inizio febbraio 2027, lingua di lavoro
  sconosciuta. Nessuna email o candidatura inviata. È una nuova opportunità verificata,
  già presente come vecchia scheda aggregatore unverified: non due opportunità distinte.
  Fonte parziale: 11 richieste, 23,17 s, zero rendering. Gli errori su open application
  e working student non invalidano la prova della vacancy HR né rendono completo l'inventario.
- Cinque fonti nuove, costo complessivo **50 richieste / 71,73 secondi-fonte**:
  WEBO 11/23,17 s → 1 HR verificato; Attero 30/35,85 s → 0 HR osservati,
  lettura parziale (una scheda senza JobPosting); Intergas 2/1,21 s → inventario
  14 offerte, 0 HR; SW 2/1,63 s → inventario 39 offerte, 0 HR;
  Reestmond 5/9,87 s → discovery incompleta, non prova di zero offerte.
  Questi tempi non sono tempo a muro né costo monetario.
- Drenthe: 40/40 tentati, 27 con dimensione qualificata, 2 stage verificati totali
  (1 presso datori qualificati). Stati: 21 partial, 10 discovery-incomplete,
  5 blocked-or-failed, 4 collected. Provincia ancora incompleta.
- Totale monitoraggio: 1.887 datori tentati; 57 collected, 31 verified-empty,
  513 partial, 977 discovery-incomplete, 309 blocked-or-failed.
- Cloudflare check-run `132927454054`: **success sul commit dati esatto 1ad28a9**,
  deployment `a2442ea2-8a3b-4496-a134-1497fe0fdad6`.
  Il success del deployment è attestato; confronto del catalogo servito ancora
  incompleto: precedente accesso HTTP 403 e tentativo browser corrente in timeout.
- Dynamic ATS: Bentacera, OPACK e Achmea restano unverified. Nessuna nuova prova
  di beneficio di produzione per #23; #18/#23 rimangono aperte. Gate e rollout invariati.
- Nessuna PR aperta all'avvio della ripresa. Nessun nuovo merge, ampliamento host,
  rollout, modifica al catalogo o workflow manuale in questa attività.

**Primo punto incompleto aggiornato:** diagnosi riutilizzabile dei link ufficiali
di candidatura sui canali NL già letti, partendo da JDE: tre URL osservate nella raccolta condividono
lo stesso posting ID `744000158015131` e falliscono `Application link lacks a matching vacancy identifier`;
non sono tre opportunità distinte. Confrontare poi Center Parcs e Landal, preservando
policy v2, robots e host autorizzati. Prove live circoscritte solo quando utili;
nessuna raccolta completa manuale. Proseguire la copertura comunale NL tramite fonti
ufficiali accessibili; CBS, Groothuis e Wikidata restano esclusi finché bloccati.
Il confronto del sito servito resta una verifica indipendente da completare.
Nessun controllo AI futuro configurato.

## 15 novembre 2026 — integrazione autorizzata delle PR pronte

L'utente ha autorizzato esplicitamente squash and merge di tutto il lavoro pronto.
Non chiedere di nuovo l'autorizzazione per completare questa integrazione.

- **PR #38 già merged**, squash `adf4c69dd1d47cc7f940a98421796940c818d7f3`.
  Verificati head esatto, CI/preview verdi e assenza di review bloccanti prima del merge.
- **PR #39 merged con squash**, `3a2830f558af8c3e58b1ec7673dbfd7df294fbef`.
  Include le modifiche pronte #20, #27, #28, #32, #33, #34, #35, #36, #37 e WEBO;
  il checkpoint #26 è superato dallo stato corrente. Le dieci vecchie PR sono
  chiuse come consolidate/superate, non come singoli merge; rami e prove preservati.
  Nessuna PR aperta resta al controllo finale. Checkout `merge-ready-20261115`.
- Due conflitti di codice risolti conservando sia i limiti host/checkpoint #38 sia
  titoli storici, telemetria e publisher ufficiali scoped delle #27/#28. Allarme
  testato anche avviando i test fuori dalla root, senza modificare gli script live.
- **356 test Python (3.12), 26 Node, 64 esempi, coverage e build riusciti.**
  La #28 aveva vecchie CI cancellate: non è stata assunta pronta sulla sola preview;
  il suo codice è incluso nella verifica combinata completa.
- Registro integrato: 1.887 datori e 1.931 fonti, cinque datori/fonti nuovi
  (Attero, Intergas, Reestmond, SW Vastgoedverbetering e WEBO). Le altre modifiche
  estendono o correggono identità/sedi e canali di datori già censiti.
- Tutti i 345 ID del catalogo corrente conservati, senza variazioni di status,
  identità o verifiche. Unica associazione aggiornata: Landal Nooitgedacht → NL13,
  derivata dalla sede ufficiale Drenthe già revisionata. Nessun snapshot storico
  di catalogo o coverage generale sovrascrive quello attuale.
- WEBO Stage HRM: 1 nuova candidatura verificabile nel pilota live del 15 novembre
  (3 richieste / 34,533 s), nessun invio. Fonte quotidiana configurata su main, parziale, host
  esatto e budget 80 richieste/120 s. Prima raccolta su main ancora da verificare;
  l'incremento effettivo di stage in produzione non è ancora attestato.
- Drenthe: lotto parziale di 40 datori, 27 qualificati nella ricerca del 14 novembre;
  non provincia completa. Overijssel: WEBO primo canale proposto; CBS 406 rispettato,
  municipality code ignoto. Le 171 vecchie schede OVI non sono aziende uniche.
- Directory/ATS discovery #33/#34 restano code offline, seed live disabilitati;
  #35 audit DIM conferma mantenimento storico, non nuove vacancy; #36 documenta un
  pilota Wikidata bloccato. Nessuna query o fonte live avviata per questi moduli.
- Gate Dynamic ATS `pilot-v1`, allowlist del pilota e schedule invariati. Nessuna
  raccolta completa manuale, email, candidatura o automazione AI aggiunta.

**Stato finale dell'integrazione:** CI prima del merge #43750190939/#43750185407
riuscita sullo head esatto `061426e`; CI dopo merge #43750497438 riuscita.
[Raccolta automatica #43750497445](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/43750497445)
avviata dal merge #39, ancora in corso all'ultimo controllo. Nessun workflow
manuale avviato e nessun controllo AI futuro configurato.

La precedente raccolta dopo #38, #43748284250, è riuscita: test, 16 shard e
publish tutti verdi, commit dati `19c4258`. Catalogo 18:55 UTC: 345 ID, 19 open,
303 unverified, 23 closed. Prima/dopo #38: 341 → 345 record ma 19 → 19 verified;
nessun nuovo verified attribuito al fix. DAF: richieste 86 → 75, durata
100,46 → 86,13 s, pending 2.332 → 57, solo host www.daf.com. Inventario ancora
parziale: il risparmio osservato non prova completezza né nuove candidature.

**Punto di ripresa precedente (completato sopra):** leggere l'esito del run #43750497445, verificare
publish, nuovi ID, freschezza e opportunità WEBO; misurare costi e canali Drenthe.
Non dichiarare un incremento di produzione prima di quel risultato. Il controllo
pubblico del catalogo Cloudflare ha restituito HTTP 403: deployment/contenuto
servito non attestati dal runtime, distinzione conservata rispetto a GitHub.
Issue #18 e #23 restano aperte finché tutti i criteri di produzione non sono provati.
Le vecchie modifiche locali WEBO sono già incluse: non creare una PR duplicata
partendo dal checkout storico. Dettagli in docs/integration-2026-11-15.md.

## 16 novembre 2026 — pilota Marquardt/SLB/TikTok e fix strutturali 429/filled (PR tecnica)

La review ufficiale delle tre schede e CTA produce **0 nuove candidature verified**: Marquardt RO ha vacancy HR Sibiu e CTA Mingle ma modulo non stabilito; SLB RO mostra configurazione Eightfold `disableLoggedOutApply: true`/`recaptchaEnabled: true`, senza applicazione anonima dimostrata; TikTok IE A187616 ha CTA verso ID corrispondente, ma il redirect finale non è leggibile dal tool e il datore era già nella coda precedente. **robots, inventari completi e moduli validi non attestati**; nessuna fonte ammissibile, nessun nuovo contatore di produzione. Baseline documentata invariata: **28 stage verificati + 1 working student**, 361 record; nessuna attivazione o raccolta completa.

Correzioni **proposte su ramo separato, non integrate**: `collector/runtime.py` applica uno stop nello stesso processo dopo primo HTTP 429 per host (no ulteriori chiamate di rete a quel host; altri host continuano). `collector/applications.py` riconosce “job ... has been filled” di Electrolux `JR81378` anche in presenza di JSON-LD obsoleto. Test offline per 429 multipli, client separati, redirect, robots, 503 non-bloccante, chiusura con JobPosting residuo. Esiti CI e merge da verificare, zero modifica registri/workflow, zero rollout.

Costo produzione aggiuntivo **0**. Il pilota web non dispone di conteggio HTTP/tempo/byte del collector: non equipararlo al preflight documentato (27 richieste, 14,721 secondi-fonte). Con ipotetico massimo 8 richieste/45 secondi per ciascuna di tre fonti, tetto condizionale 24 richieste e 135 secondi-fonte **solo dopo ammissione**, non misurazione live. Dettagli, evidenze e prossimi blocchi: [BATCH-05-PILOT-AND-429-FIX.md](eu27-expansion/BATCH-05-PILOT-AND-429-FIX.md).

**Primo punto incompleto:** controllare CI della PR tecnica; pilota client HTTPS/robots su Marquardt/SLB/TikTok e same-vacancy form anonimo, senza CAPTCHA/login. Non attivare i tre canali finché un percorso non supera policy v2; se nessuno passa, cercare fonti sostitutive.

