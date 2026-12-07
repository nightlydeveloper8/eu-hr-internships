## 2026-12-07 — Verifica dei lead residui e prova Current listing
Adecco FR, 8 casi. Tre HTTP 404, un annuncio oltre 180 giorni senza scadenza, quattro JobPosting coerenti con segnali di alternanza esclusi dalle regole FR.
Su 58 lead Adecco, 26 già esclusi, 20 oltre 180 giorni e 12 recenti da ricontrollare. Un solo JobPosting per pagina e URL dichiarati coerenti con l’inventario. [Raccolta](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/47779224566)
Cinque fonti aggiuntive. ID Cegid diverso dal dettaglio, percorso FR e attribuzione Saur da rivedere, due redirect e una chiusura. Estensione rinviata.
Adecco 9 GET, 535.543 byte, 20,725 s. Altre fonti 10 GET, 833.412 byte, 80,326 s. Replay FR/NL, zero riaperture, zero candidature dirette, 1.435 ID conservati.
§7 superato con Python 3.12 (760 test), Node (62), valutazione senza errori, copertura, build, provisioning, validazione e metriche.
Controllo sugli aperti di main. 50 GET, 8.457.626 byte, 98,806 s. Adecco 37/37 e Marriott 8/8 restano aperti con entrambe le regole. Sui 48 dettagli, 47 restano aperti e un ABB risponde HTTP 410 con entrambe. Zero retrocessioni dovute alla PR.
Prossimo passo dopo un eventuale merge. Monitorare la raccolta ordinaria e usare prove dell’inventario per valutare eventuali estensioni.
