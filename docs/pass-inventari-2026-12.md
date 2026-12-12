# Inventari nazionali e capacità del catalogo

Il 12 dicembre il maintainer ha riaperto la ricerca ad alto volume nei 30 paesi e autorizzato adattatori in staging e revisione della scala. Attivazioni e integrazioni restano separate. Prima prova su PASS, selezionato perché distingue stage e apprendistato e distribuisce un intero inventario per più amministrazioni.

## Accesso verificato il 12 dicembre

La [home PASS](https://www.pass.fonction-publique.gouv.fr/) collega il [feed Stage](https://www.pass.fonction-publique.gouv.fr/flux/offres_stages). [Robots](https://www.pass.fonction-publique.gouv.fr/robots.txt) HTTP 200, gruppo generale, nessun divieto su /flux/offres_stages o /offre/, nessun ritardo dichiarato. Le [note legali](https://www.pass.fonction-publique.gouv.fr/mentions-legales) autorizzano i collegamenti e vietano di incorporare le pagine. Nessun divieto di automazione individuato. Nessuna licenza generale dedotta. Conservati solo riferimenti, titoli, URL ed esiti preliminari. La possibilità di usare i metadati in produzione richiede revisione.

Louvre S-2026-245348 indica febbraio 2027 e sei mesi. Requisiti discordanti fra campo strutturato Bac+2 e profilo Master 2. Il [robots del portale esterno](https://louvre.softy.pro/robots.txt) vieta ChatGPT-User e GPTBot. Nessuna lettura del modulo. Toulon S-2026-245156 indica marzo 2027 e tre mesi. [Note legali esterne](https://univ-tln.nous-recrutons.fr/rgpd/) con divieto di utilizzo senza consenso. Fermati prima del percorso di candidatura. Nessuna email di contatto raccolta nel report.

## Esiti e costi di staging

749 voci uniche, escluse 5 con riferimento A-, 20 titoli candidati dopo classificazione. [Elenco con riscontri](staging/pass-fr-2026-12-12.json). Il dettaglio di 19 conferma riferimento, titolo, contratto Stage, Francia, dominio Risorse umane e livello di diploma 5–8. S-2026-241877 resta da rivedere. Non sono verificati tutti i requisiti, le scadenze o la possibilità di invio. Nessuna promozione a policy v2. Zero corrispondenze esatte per titolo normalizzato o URL nei 1.592 ID a bf23d49. I quattro titoli con similarità SequenceMatcher oltre 0,84 in FR hanno località diverse. La deduplicazione semantica resta aperta.

| Fase | GET | Byte | Secondi |
|---|---:|---:|---:|
| Accesso, feed, tre dettagli e controlli esterni | 11 | 2.039.662 | 52,910 |
| Prima ripresa, dieci dettagli | 12 | 1.962.379 | 54,152 |
| Seconda ripresa, sette dettagli | 9 | 1.904.289 | 46,311 |
| Ripetizione senza modifiche | 2 | 1.749.765 | 9,498 |
| Totale | 34 | 7.656.095 | 162,871 |

Prima fase in tempi HTTP sommati, esclusi intervalli manuali e consultazioni web. Le altre includono le pause del client. Il primo robots è stato letto anche una volta in anteprima separata senza misura completa, esclusa dalla tabella. Le prime tre schede hanno inizializzato lo stato tecnico con gli stessi controlli. Riproduzione da zero con due esecuzioni di `python3 -m scripts.pass_inventory --details 10` nella radice del repository. Le letture future possono dare esiti diversi. Nessuno scheduler. Solo hash, orario ed esito sotto .staging. Nessun rinnovo della prova per semplice uguaglianza del digest. Nessuna chiusura automatica per assenza. Il limite di 10 schede per esecuzione richiede almeno due passaggi per rivederne 20 ogni 36 ore. Nuove letture richieste anche se cambia il contenuto. Un singolo passaggio giornaliero non basta.

## Prototipo per 20.000 e 60.000 record

`node scripts/catalog_scale.mjs` replica ciclicamente i record correnti di bf23d49 con ID sintetici. Suddivide per insieme di paesi e dimensione UTF-8, mantenendo una sola copia delle offerte internazionali. Verifica il ritorno degli ID e dei conteggi. Dimensioni JSON compatto dei soli record, esclusi i metadati.

| Record simulati | Byte complessivi | Blocchi | Massimo in byte | Byte relativi a FR | Tempo di partizione |
|---|---:|---:|---:|---:|---:|
| 20.000 | 41.196.209 | 34 | 1.999.987 | 6.440.457 | 435 ms |
| 60.000 | 123.610.987 | 72 | 1.999.987 | 19.274.391 | 440 ms |

Campioni sintetici, singola misura locale, senza rete o rendering. La build pubblica usa ancora il catalogo intero. Prima di attivare la distribuzione a blocchi servono indice versionato, ordinamento globale, gestione di preferiti, aggiornamenti atomici e prove mobile.

## Priorità successive

Una fonte da 19 riscontri preliminari equivale a meno dello 0,1% dell'obiettivo di 20.000. Cercare prima inventari con più datori e aggiornamenti incrementali. Confrontare resa netta per 100 GET e saldo a sette giorni. Per i 29 paesi EURES incrociare la rotazione proposta nella PR 219 con fonti nazionali indipendenti. Per GB servono reti di placement ammesse e inventari diretti. Evitare le esclusioni già documentate in [fonti pubbliche](fonti-pubbliche.md). La fattibilità per mercato resta da dimostrare.
