# PP-38 — audit accessi, fotografia offline parziale

Base `d536cac`, `data/coverage.json` generato 2026-12-16 17:17:35 UTC; 2.184 fonti, 2.119 aziende, 1.661 ID catalogo. La fotografia conserva risultati di fonti a date diverse (05-11–16-12), non rappresenta una singola raccolta. Registro discovery nel repository vuoto; registri esterni, log e artefatti storici non sono stati acquisiti integralmente. Questi risultati non sono un audit completo né misurano la persistenza.

## Matrice minima riproducibile

Lo script `python3 scripts/access_bottleneck_audit.py --csv <file>` legge esclusivamente errori persistiti, `page_errors` compresi, senza rete. Conteggi per categoria: fonti distinte, host **esplicitamente presenti nell'errore**, aziende collegate per `source_ids`. Uno stesso elemento può comparire in più categorie; assenza di righe significa «non osservato con questo metodo», non assenza del problema. Paesi nel CSV sono paesi target della fonte, non luoghi provati delle vacancy; adapter è l'adattatore configurato, non necessariamente famiglia ATS effettiva. Gli errori possono essere troncati e gli host non ricavabili: zero host noti non significa zero host coinvolti. `historical_catalog_ids` conta ID associati alla fonte, **non** vacancy bloccate o recuperabili, e si ripete per riga.

| Categoria | Fonti | Host noti | Aziende collegate note |
|---|---:|---:|---:|
| robots Disallow | 99 | 60 | 95 |
| robots 401 | 10 | n/d | 7 |
| robots 403 | 125 | n/d | 125 |
| robots 429 | 27 | n/d | 27 |
| robots 5xx | 5 | n/d | 5 |
| timeout o DNS | 81 | n/d | 78 |
| redirect | 7 | n/d | 7 |
| challenge/CAPTCHA | 36 | n/d | 36 |
| host non approvato | 1 | n/d | 1 |
| JavaScript richiesto | 1 | n/d | 1 |
| robots non interpretabile | 0 osservati | n/d | n/d |
| termini proibitivi | 0 osservati | n/d | n/d |
| termini non revisionati | 0 osservati | n/d | n/d |
| login obbligatorio | 0 osservati | n/d | n/d |
| percorso candidatura bloccato | 0 osservati | n/d | n/d |
| configurazione incompleta | 0 osservati | n/d | n/d |
| errore adattatore | 0 osservati | n/d | n/d |

372 fonti distinte in almeno una categoria; nessuna estrapolazione a stage. In `docs/staging/access-review.json` sei host hanno termini/accesso `unreviewed`: registro diverso, non sommabile alla tabella senza riconciliazione. Le misure di frequenza nel tempo, stage HR universitari, sovrapposizioni e recuperabilità per categoria non sono ricostruite da questa fotografia. Il CSV riporta gli input di riconciliazione, non un'autorizzazione o una coda attivabile.

## Stato delle iniziative

PP-16 [#244](https://github.com/nightlydeveloper8/eu-hr-internships/pull/244) e PP-30 [#247](https://github.com/nightlydeveloper8/eu-hr-internships/pull/247) integrate; PP-32 [#249](https://github.com/nightlydeveloper8/eu-hr-internships/pull/249) e PP-35 [#252](https://github.com/nightlydeveloper8/eu-hr-internships/pull/252) aperte. PP-35 corregge un crash effettivamente ancora presente in `scripts/access_review.py:450`; evitare correzione duplicata. PP-32 documenta 13 fonti con nove stage già su EURES/JobTech: non nove aggiuntivi distinti.

## Audit tecnico iniziale

`Client.permitted` usa `urllib.robotparser.RobotFileParser`; `sitemap_jobposting` implementa un parser separato. Nel Python locale 3.9 una fixture produce: `Disallow: /` poi `Allow: /jobs`: il primo vieta, il secondo consente; `Disallow: /private*` su `/private123`: il primo consente, il secondo vieta; due gruppi specifici identici con divieti separati: il primo ignora il secondo. La prima differenza è una possibile restrizione, le altre possibili omissioni di restrizioni. Non generalizzare il risultato alla produzione: Actions usa Python 3.12, qui non disponibile. Serve riproduzione con tale versione e suite RFC 9309 prima di ogni modifica; non sostituire i parser in modo da indebolire i controlli.

Il parser sitemap esamina varianti URL codificata e decodificata e rifiuta se una vieta; non dimostra conformità RFC sul percent encoding. Il client comune registra in cache per origine senza scadenza esplicita, condivisa nel processo `BudgetClient`; 401/403/429/5xx arrestano e le risposte temporanee non diventano permessi. Redirect robots limitati a cinque e soggetti a scope quando configurato; il redirect ordinario ricontrolla robots sulla destinazione. `Retry-After` è gestito in percorsi diversi: date e secondi nel percorso BudgetClient/Workday, mentre `Client.request` base usa solo secondi e un limite di 60 s. Non è stato dimostrato che tutti i call-site rispettino ugualmente questo intervallo. Separazione inventory/dettaglio/candidatura e applicazione per ogni host restano da verificare end-to-end. Nessuna conclusione di conformità completa RFC.

## Recupero e beneficio

Non esiste base sufficiente per classificare 30 recuperi con valore dimostrato. Due piste già documentate, da rivalutare senza nuove richieste in questa attività: Stryker già coperto dalla sitemap `careers.stryker.com` nonostante hold Workday; PP-31 indica nove stage sui canali diretti già osservati su EURES. I feed Teamtailor/softgarden e altre sitemap citati in `docs/stato-progetto.md` sono canali da rivedere per tenant, non alternative automaticamente consentite. Costi di sviluppo, autorizzazioni e rendimento live non misurati; costo dello script: zero HTTP aggiuntive, tempo e memoria non misurati. Nessuna fonte attivata, nessuna promozione o verifica live.

**Risposta misurabile:** minimo dimostrato da questo intervento **0 stage aggiuntivi**. Potenziale quantitativo e numero realistico non stimabili con evidenze disponibili; zero non significa che il potenziale reale sia nullo. Priorità: completare inventario artefatti/log e matching identity same-vacancy, osservare il normale ciclo con telemetria di host/stadio/stato priva di URL sensibili, riprodurre le fixture su Python 3.12 e analizzare solo canali alternativi ufficiali autorizzati. Richieste, budget, policy v2 e freschezza devono restare invariati.
