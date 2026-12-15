## 15 dicembre 2026 — Motore offline di discovery delle fonti (PP-31)
Pipeline da vacancy EURES/JobTech già ricevute a coda di revisione privata: identità, esclusioni bloccanti, priorità spiegata, riapertura solo con nuove prove. [Architettura](source-discovery-engine.md).
Storia reale: 136 datori nominati in quattro settimane, 132 entità, 11 da rivedere. In Germania 10 domini nuovi legati a stage HR noti, contro 349 totali.
Le 13 fonti nate dai datori EURES hanno dato 9 stage, tutti già su EURES: migliora la prova, non la quantità. Il punteggio non batte il caso. [Benchmark](source-discovery-benchmark-2026-12-15.md).
Nessuna richiesta, fonte attivata o modifica a `collector/**` e `data/**`. 100.000 osservazioni sintetiche: 4,9 s import, 8,6 s coda.
Limiti: domini reali non conservati finora; artefatti pubblici, quindi persistenza automatica solo cifrata e da autorizzare. Quattro stage contati due volte fra EURES e datore.
Prossimo passo: integrare #245, poi decidere su chiave pubblica e osservatore in `eures.yml`.
