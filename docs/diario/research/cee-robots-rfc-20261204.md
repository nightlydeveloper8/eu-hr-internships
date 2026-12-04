## 4 dicembre 2026 — Robots RFC e ripresa discovery CEE
Client robots aggiornato: 401/403/429, 5xx, timeout e challenge fermano; termini invariati.
[Ricognizione](cee-member-discovery-2026-12.md): 395 GET, 30.348.697 byte, 180,137 s HTTP; 33 nuovi datori in hold, 100 host in coda.
PL 0→290 membri e 0→49 candidati; CZ 9→9, BG 22→22, HU 21→24, SK 9→12 candidati.
Ricalcolo offline: sette 403 già bloccati; Nokia e HEINEKEN rimossi dalla coda, zero nuove GET.
716 test Python 3.12, 61 Node, 217 esempi, copertura, build, validazione e provisioning idempotente superati; catalogo invariato.
Prossimo passo: revisione dei match e dei termini; la ricerca PL resta parziale per quota e per i limiti dell’elenco pubblico.
Main aggiornato a `48bf7a1` durante il lavoro: catalogo esterno non modificato dalla PR; nessun controllo post-merge.
