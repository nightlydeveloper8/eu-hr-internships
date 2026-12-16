# PP-40 — Rapporto di riconciliazione offline

Campione allegato: cinque righe interamente sintetiche; vedi `tests/fixtures/pp40/leads.json` e code in `docs/pp40/`. Non rappresentano vacancy reali, stato live o copertura geografica. L'esecuzione usa il catalogo locale al commit base, senza richieste. Nessuna fonte è attivata.

La regressione costruisce inoltre un catalogo sintetico con vacancy aperta verificata, chiusa e datore con alias. I negativi difficili comprendono nome e titolo uguali con città diversa, solo nome e titolo compatibili, identificativo senza fonte e tenant incompatibile. Su questi quattro casi il collegamento certo errato è **0/4 (0%)**; questo è un controllo mirato, non una stima statistica dell'errore reale. Le corrispondenze deboli restano in revisione; il caso identità URL e quello ID con fonte confermata sono controlli positivi. Il campione PP-39 non è disponibile e il benchmark completo resta da eseguire.
