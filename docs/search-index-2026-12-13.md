# Ricerca negli indici web del 13 dicembre 2026

Campione su main 53853c9, senza modifiche alla raccolta. Un solo risultato con ruolo HR, località e requisito universitario esplicito selezionato per approfondimento. Zero nuove candidature verificate.

| Città | Aperti nel paese | Generica | Domini | Locale | Oracle |
|---|---:|---:|---:|---:|---:|
| Bucarest | 1 | 10 | 6 | 0 | 1 |
| Sofia | 0 | 10 | 10 | 3 | 0 |
| Bratislava | 0 | 10 | 2 | 0 | 0 |
| Praga | 1 | 10 | 6 | 0 | 0 |
| Dublino | 0 | 10 | 0 | 0 | 0 |
| Vilnius | 1 | 10 | 0 | 5 | 0 |

Le ultime quattro colonne contano occorrenze con URL, inclusi duplicati e pagine elenco. Nessuna stima della copertura europea. Le ricerche cambiavano sia termini sia domini, quindi il confronto è descrittivo.

- Generica con nome inglese della città e `"HR intern" university student careers 2027 inurl:job -linkedin -indeed`. I filtri negativi non hanno eliminato gli aggregatori.
- Domini aziendali e ATS con sinonimi inglesi. Molte pagine elenco e risultati indesiderati. Ho incluso per errore BAT nel filtro dell’indice. Scartato per esclusione permanente, senza accesso diretto. Per ripetere usare solo domini ammessi dal registro prima della ricerca.
- Locale con tre domini per città e vocaboli locali. A Sofia `"стажант" "човешки ресурси"` ritrova Postbank 1585 e 1630 già segnalati chiusi il 9 dicembre, oltre a 1854 del 25 febbraio. Indicizzazione recente insufficiente per dedurre apertura. Gameloft 744000083478145 dalla ricerca generica indica un contratto di lungo periodo, idoneità universitaria non dimostrata.
- Oracle con `site:oraclecloud.com/hcmUI/CandidateExperience "<city>" "HR intern" student`. Un solo risultato, già trovato dalla generica. Una ricerca supplementare per ID conferma il requisito nella copia indicizzata.

## Riscontro riproducibile

Honeywell, Intern - Human Resources, Bucarest. Il testo indicizzato richiede una laurea triennale in corso in ambito pertinente. Nessun altro annuncio romeno in catalogo oltre a SAP. Eseguire dalla radice con gli URL dei risultati su stdin.

```sh
python3 -m scripts.oracle_index <<'URLS'
https://ibqbjb.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/Honeywell/job/160446
https://ibqbjb.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/Honeywell/job/160446
https://ibqbjb.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/job/160446
URLS
```

Sui 94 risultati delle 25 ricerche, 3 occorrenze Oracle, 2 URL, 1 coppia host/ID assente dai campi url e apply_url del catalogo. Il raggruppamento serve solo alla revisione e non unisce record pubblici. Non intercetta copie su altri domini. Costo delle prime 24 ricerche 10,764 secondi cumulativi, tempo dell’ultima e traffico HTTP del motore non disponibili. Zero GET del collector e zero costo giornaliero aggiunto.

Host Oracle assente dal registro. Restano da verificare autorizzazione, robots, termini, inventario corrente e modulo sullo stesso ID. Prima di investire in un adattatore, misurare quanti altri annunci ammissibili emergono su tenant consentiti. Nessuna interrogazione automatica quotidiana del motore configurata.
