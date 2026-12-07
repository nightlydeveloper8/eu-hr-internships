# EURES — budget di ricerca e riverifica, 6 dicembre 2026

## Misura iniziale

Il run del 6 dicembre ha consumato **270 richieste, 10.380.062 byte e 2.697,65 s**. L'artefatto registra 239 lookup di vacancy, una GET di robots.txt e 30 POST di ricerca. Solo **5 coppie** hanno restituito almeno una pagina prima dello stop a `stage rh`. Il valore storico `queries=269` somma lookup e pagine di ricerca. Le coppie distinte configurate su `d149fd2` sono **157**. La riverifica risultava a 346/346 entro 48 ore con zero aperti oltre 36 ore. Il catalogo di partenza conta 321 stage EURES aperti, di cui 190 NL, 18 DE e zero nei sei paesi centro-orientali del campione. [Run 47612522720](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/47612522720)

## Accesso e pianificazione

Il 6 dicembre `https://europa.eu/robots.txt` ha risposto HTTP 200 senza redirect. Il gruppo `*` consente i percorsi pubblici di ricerca e dettaglio sotto `/eures/api/` e indica `Crawl-delay: 10`. RFC 9309 §2.2.4 ammette direttive aggiuntive, fra cui il ritardo adottato dal servizio. Entrambe le modalità mantengono almeno 10 s fra richieste allo stesso host, usano lo user agent People Placement e interrompono il ciclo in caso di blocco. [robots.txt](https://europa.eu/robots.txt), [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309.html#section-2.2.4)

| Modalità | Avvii UTC | Budget della fonte per run | Lavoro |
|---|---|---|---|
| Riverifica | 01:17 e 13:17 | 270 operazioni, 45 min | Lookup oltre 36 ore in ordine di anzianità, poi vacancy mai riverificate e lookup più recenti in ordine di anzianità. Un errore transitorio può essere ritentato una volta entro il budget. Solo HTTP 404 sul dettaglio produce una chiusura EURES. |
| Ricerca | 09:17 e 21:17 | 110 operazioni, 20 min | Prima pagina di 23 coppie in rotazione, poi coppie che hanno trovato nuovi candidati HR negli ultimi sette giorni e mancano ancora nella giornata UTC, ordinate per resa tramite `rank_eures_queries`. Seguono il filtro globale `internship` e la paginazione delle coppie selezionate finché resta budget. |

Sette lotti coprono tutte le 157 coppie anche con una sola ricerca disponibile al giorno. I due run quotidiani danno margine per ritardi, errori e coppie produttive. Lo stato salva la prossima coppia e la resa delle pagine riuscite. Le metriche espongono le coppie raggiunte nei sette giorni e le produttive ancora da eseguire in giornata. Il budget protegge le prime pagine e può rinviare la paginazione. La copertura effettiva dipende dalla disponibilità dell'API e dei runner.

Il job ha un tetto di 60 minuti. Le finestre nominali lasciano più di due ore di margine attorno a `collect.yml`, pianificato alle 06:17 UTC. Il 6 dicembre la raccolta pianificata è partita alle 07:21 UTC ed è terminata alle 07:28 UTC. Un ritardo eccezionale di GitHub può spostare gli orari. Le due modalità EURES condividono la stessa concorrenza. [Limiti di GitHub Actions](https://docs.github.com/en/actions/reference/limits), [Run di collect.yml](https://github.com/nightlydeveloper8/eu-hr-internships/actions/workflows/collect.yml)

Ogni fase eredita lo stato precedente e conserva osservazioni e 404 ancora freschi. `collect.yml` importa come prima l'ultimo artefatto `eures-state` completato su `main`, con registro compatibile ed età inferiore a 48 ore, oppure continua il publish senza quell'artefatto. Il monitor segnala ogni divario fra `rechecked_48h` e `known`, oltre alla soglia delle 36 ore sulle vacancy aperte.

## Filtro per paese

La [prova precedente DK/NO](danimarca-norvegia-2026-11.md) ha verificato che `locationCodes` accetta un codice paese. Il 6 dicembre, con `positionOfferingCodes: ["internship"]` e un paese per richiesta, PL, CZ, SK, HU, RO e BG hanno restituito HTTP 200 e `numberRecords: 0` ciascuno. Costo del campione **1 GET, 6 POST, 138.623 byte e 60,76 s**. Il calendario mantiene il filtro globale e usa i termini locali per cercare anche stage privi del codice nazionale `internship`. Il campione riguarda quel filtro e quella data.

## Prova locale in staging

| Passo | Operazioni a budget | Risposte HTTP completate | Byte | Secondi | Esito |
|---|---:|---|---:|---:|---|
| Riverifica iniziale, 48 s | 6 | 5 GET | 23.106 | 43,38 | 4 lookup riusciti, 342/342 entro 48 ore |
| Ricerca, 87 s | 10 | 1 GET e 8 POST | 2.930.227 | 85,60 | 8 prime pagine, 0 lookup, 2 nuovi stage aperti |
| Riverifica successiva, 48 s | 3 | 2 GET | 8.702 | 51,06 | Lookup SE riuscito, timeout di handshake sul lookup NL |
| Ripresa dal checkpoint, 55 s | 7 | 6 GET | 28.493 | 50,39 | 5 lookup riusciti, incluso NL, 344/344 nello stato |

I contatori di budget includono quattro operazioni prive di risposta completata. Le GET includono un robots.txt per fase. Il tempo somma le durate delle quattro fasi e include le pause. Per i test live il runtime Python portatile ha usato il trust store di macOS dopo il primo tentativo fermato dalla verifica TLS.

Query eseguite `intern hr`, `intern human resources`, `intern recruitment`, `intern talent acquisition`, `intern learning development`, `intern payroll`, `intern people` e `internship hr`. Cursore salvato a `internship human resources` e conservato dai run di riverifica. Risultati nuovi **NL 1, SE 1**. La simulazione di publish ha assorbito quello svedese in un annuncio già censito. Il risultato EURES passa da 321 a 322 stage aperti (NL 190→191), con 21 lead e 0 candidature dirette verificate in entrambi i casi. Il catalogo passa da **1.427 a 1.428 ID, zero persi**, con **343/343 riverificati entro 48 ore e zero aperti oltre 36 ore** dopo la ripresa. File locali in `.staging/eures-budget/`.

## Controlli e prossimo passo

Python 3.12.16 con 731 test, Node 24 con 61 test e valutazione con zero errori su 217 esempi. Copertura, build, anteprima locale HTTP 200, validazione, metrica paesi, doppio provisioning idempotente (390 fonti attive) e sintassi YAML/Bash verificati. File generati dal bot ripristinati. I test simulano sette lotti di rotazione, la ripresa con budget esaurito, il rango giornaliero, la priorità oltre 36 ore, la conservazione degli ID e la chiusura tramite 404.

Dopo l'eventuale integrazione, verificare sui run ordinari una finestra di sette giorni con 157/157 coppie raggiunte e, al publish, `rechecked_48h = known` e `overdue_open = 0`. La prova live ridotta ha verificato il passaggio fra modalità e la conservazione del catalogo. Il comportamento settimanale è stato verificato offline.

## Adeguamento del 7 dicembre

Il run [47794437442](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/47794437442) ha raggiunto 270 richieste e interrotto la riverifica; riporta 346/346 note entro 48 ore, 267 entro 24 ore e zero aperte oltre 36 ore. Il limite sale a 300 operazioni e 52 minuti per modalità, con pausa invariata di almeno 10 secondi e timeout job di 60 minuti. Due run senza errori hanno un tetto teorico di 598 lookup, detratto un robots per run: supera 346, ma tempi HTTP, retry, errori, variazioni del catalogo e ritardi possono ridurre la capacità. Non è una garanzia di freschezza.

Il monitor richiede una sola ripresa per modalità mancante da oltre 14 ore, dopo aver registrato il marcatore nell'issue; non la richiede se un run EURES è in corso o in coda. In caso di artefatti non leggibili non deduce l'assenza. Il marcatore evita tentativi ripetuti finché un nuovo report della stessa modalità non è disponibile; un dispatch fallito richiede intervento umano. La concorrenza del workflow resta il presidio per eventuali corse con gli schedule.

Le coppie esplicite richieste sono presenti; la deduplicazione conserva ora le grafie distinte polacca `staż` e ceca/slovacca `stáž`. Aggiunta `intéirneacht acmhainní daonna` per l'irlandese: [esempio di terminologia](https://www.gov.ie/ga/an-roinn-dl%C3%AD-agus-cirt-gn%C3%B3tha%C3%AD-baile-agus-imirce/eolas-eagraiochta/cl%C3%A1r-int%C3%A9irneachta%C3%AD-innealt%C3%B3ireachta-tumtha%C3%AD-bogearra%C3%AD-ise-ollscoil-luimnigh-dl%C3%AD/). Aggiunta anche `internship riżorsi umani` per Malta ([esempio](https://mt.premiumdermalmart.com/pages/careers)); l'inglese è presente per Malta e Regno Unito. Non è dimostrata l'esaustività delle varianti maltesi o regionali. Le query non garantiscono che EURES disponga di annunci per ogni paese.
