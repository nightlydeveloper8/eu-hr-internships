## 15 dicembre 2026 — PP-29, affidabilità delle Actions
Audit main 9–15 dicembre: 13/26 avvii EURES, 6/7 Workday, 6/7 slow-hosts, 6/7 collect, 10/154 monitor; attribuzione esatta dei cron non dimostrata. Gap massimo monitor 21,4 h; EURES 25,2 h, catalogo 25,7 h.
Monitor anche al completamento collect; recupero collect e corsie lente dopo 26h dall'ultimo avvio riuscito, guardia run attivi e refresh pre-dispatch, marker persistente e tentativi distanziati 24h. Massimo un recupero per invocazione.
CI originale 49513242224: 898 test Python, 67 Node, valutazione, coverage, build riusciti. Nessuna raccolta, 0 GET ai datori, catalogo invariato; nessun costo live misurato.
Limiti: cron tardivi possono ancora duplicare lavoro sequenziale, monitor dipende da GitHub; nessuna modifica EURES o PASS/NL. Dopo integrazione autorizzata misurare recuperi, ritardi e minuti.
