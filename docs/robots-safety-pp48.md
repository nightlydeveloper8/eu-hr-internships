# PP-48 — sicurezza delle decisioni robots

La [RFC 9309, sezioni 2.2–2.3](https://www.rfc-editor.org/rfc/rfc9309.html) richiede gruppi applicabili uniti, direttive più specifiche, wildcard, terminatore `$` e confronto degli ottetti codificati. Le fixture PP-47 riproducono su Python 3.9.25 e 3.12.16 due omissioni della libreria standard: `Disallow: /private*` e un secondo gruppo specifico. Il [workflow corretto PP-47](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/49880687154) è riuscito. I workflow operativi usano 3.12; 3.9 è mantenuto come confronto aggiuntivo, senza sostenere che sia la versione di produzione.

## Ambito e compatibilità

`RFCPolicy` applica la selezione per token, unisce i gruppi, ignora i record sconosciuti senza chiudere il gruppo, confronta pattern e URL normalizzati e valuta la regola più specifica. In caso di parità opposta nega, più prudente della preferenza RFC per Allow; direttive Disallow non interpretabili e codifica corrotta chiudono l'accesso. Un Disallow vuoto non vieta percorsi. I caratteri percent-encoded riservati restano distinti; quelli unreserved sono decodificati. Le ricerche wildcard sono lineari, senza espressioni regolari a backtracking sulla lunghezza della risposta.

La decisione è l'intersezione con il parser precedente di ogni percorso: **nessun precedente divieto diventa permesso**. Permane la gestione preesistente di robots 401/403/429/5xx, challenge, timeout, limiti, redirect, ritardi e host approvati; questo intervento non certifica la conformità completa del trasporto o della cache. Regole particolarmente restrittive del parser storico possono quindi prevalere su un Allow RFC.

Percorsi decisionali: `Client.permitted` e `BudgetClient` (anche browser, TLS e client derivati); parser sitemap riutilizzato da Workday, weekly discovery, Traffit, Homerun, Teamtailor, softgarden, CEE discovery e access review; parser indipendente del censimento ATS; parser SuccessFactors RMK; parser dello script enterprise yield. Altri riferimenti a robots censiscono o riportano evidenze e non decidono regole di percorso. Le restrizioni specifiche dei singoli adapter e le verifiche di accesso non sono sostituite.

## Misura riproducibile, solo offline

`PYTHONPATH=. python scripts/pp48_robots_measure.py` confronta separatamente il risultato precedente, la decisione conservativa e l'eventuale ampliamento di una decisione RFC isolata. La misura riguarda sei fixture sintetiche PP-47 e 30 URL (sitemap e percorsi nelle direttive) derivati da sei snapshot robots Workday conservate; non rappresenta una raccolta, la situazione attuale degli host o tutta la produzione.

| Insieme | Gate | Vecchio permesso → nuovo divieto | Vecchio divieto → nuovo permesso | Invariati |
|---|---|---:|---:|---:|
| PP-47, 6 | stdlib | 2 | 0 | 4 |
| PP-47, 6 | sitemap | 0 | 0 | 6 |
| PP-47, 6 | enterprise | 1 | 0 | 5 |
| snapshot Workday, 30 | ciascuno dei tre | 0 | 0 | 30 |

**Da rivedere separatamente:** nella fixture `longest`, il vecchio parser standard vieta `/jobs` con `Disallow: /` seguito da `Allow: /jobs`; la sola interpretazione RFC lo consentirebbe. Il controllo combinato continua a vietarlo. Nessuna autorizzazione aggiuntiva viene attivata. Altri cambiamenti potenziali non sono quantificabili senza un inventario più completo dei documenti robots e degli URL effettivamente richiesti.

Test: `python -m unittest tests.test_pp48_robots tests.test_robots_rfc -v` e matrice CI Python 3.9/3.12; la suite ordinaria copre anche gli adapter. Nessun HTTP aggiuntivo o raccolta live.
