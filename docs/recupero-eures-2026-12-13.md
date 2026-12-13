# Rinnovi e ricerche EURES del 13 dicembre

Base 53853c9, [raccolta](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/49143426358). Il [monitor #155](https://github.com/nightlydeveloper8/eu-hr-internships/issues/155) aveva segnalato ritardi. Nell'ultimo rapporto importato risultano 326 ID EURES ricontrollati entro 24 ore e zero aperti oltre 36 ore dall'ultima consultazione. Una consultazione non rinnova automaticamente la prova di pubblicazione.

## Rischio di scadenza

A parità di budget, tra le schede con ricontrollo dovuto da oltre 36 ore la proposta anticipa quelle aperte con prova di età superiore a 36 e al massimo 48 ore, poi le altre aperte con prova oltre 48 ore. A parità di gruppo, prima la prova più vecchia. Le restanti mantengono l'ordine precedente. Nessuna modifica alla soglia di pubblicazione o alla convalida. La ricerca conserva il massimo di cinque controlli di soccorso. Le schede oltre le 48 ore possono attendere più a lungo.

Riproduzione su un checkout con la storia disponibile tramite `python -m scripts.eures_recovery_replay`. Ultimi 20 cataloghi fino a 53853c9, soli ID aperti con lookup noto, ritardi ipotizzati di 0, 6, 12, 18 e 24 ore. I tempi sono confrontati prima di ogni arrotondamento.

| Misura | Prima | Proposta |
|---|---:|---:|
| Scenari con coda su 100 | 65 | 65 |
| Posti esaminati nella coda | 313 | 313 |
| Prove oltre 36 ed entro 48 ore | 148 | 195 |
| Prove già oltre 48 ore | 16 | 4 |

Scenari sovrapposti, non ID unici. Il miglioramento di 47 posizioni non misura annunci recuperati. Il test non stima errori di rete né l'effetto sulle schede senza lookup.

## Ricerche territoriali

Il rapporto contiene 160 coppie su 160 raggiunte e 29 ricerche territoriali senza nuovi candidati nella finestra osservata. Per 15 paesi la modifica alterna due formulazioni locali già configurate e una inglese. Mantiene i paesi ammessi e sostituisce solo pagine successive di query improduttive secondo la regola esistente. Nessun aumento del tetto. La prova seguente è esplorativa, include formulazioni non introdotte nel codice.

| Paese | Titolo cercato | Righe | ID con classificazione stage HR |
|---|---|---:|---:|
| DE | praktikant human resources | 50 | 2 |
| FR | stage assistant rh | 50 | 7 |
| BE | stage recrutement | 50 | 15 |
| IT | stage recruiter | 0 | 0 |
| PL | praktyki kadry | 50 | 0 |
| AT | praktikum recruiting | 46 | 1 |
| FI | harjoittelija henkilöstö | 42 | 4 |
| LU | stage ressources humaines | 28 | 0 |
| CH | stage ressources humaines | 45 | 6 |
| ES | prácticas selección | 50 | 2 |
| NL | stage recruitment | 50 | 19 |
| PT | estágio recrutamento | 0 | 0 |

Una prima pagina per paese, 461 righe e 56 ID pertinenti. 55 URL già presenti. [Intelect Turnhout, ID aggiuntivo](https://europa.eu/eures/portal/jv-se/jv-details/MzMyZDkxOTEtY2M1Mi00NjAxLWE0NjgtZmU0YWI4MmQ0MWZhIDM?lang=en) e [ID noto](https://europa.eu/eures/portal/jv-se/jv-details/Yjg1NWM5MzQtMDA5Ni00YzkzLWIwMTQtNmJhZjZkMTZlZjcwIDM?lang=en) hanno stesso testo, datore, titolo e sede. Nessun incremento netto. La modifica corregge il punteggio storico delle query per impronte ripetute nello stesso ciclo, indipendentemente dall'ordine di arrivo. Non conserva il testo per confronti fra cicli. La deduplicazione del catalogo resta invariata.

Costi EURES inclusi robots e verifica comparativa dei dettagli, 12 POST di ricerca in sola lettura e 6 GET, 2.860.092 byte e 169,73 s. Nessuna candidatura inviata.

## Alternative nazionali

- [Groningen, Rechtbank Noord-Nederland](https://www.werkenvoornederland.nl/vacatures/stage-personeel-organisatie-RO-2026-9134), scadenza dichiarata 25 dicembre. [Den Haag, Ministerie van Sociale Zaken en Werkgelegenheid](https://www.werkenvoornederland.nl/vacatures/meewerkstage-campus-recruiter-SZW-2026-1910), 22 dicembre. Due offerte già in staging, riconfermate su 1.223 URL con riscontro sitemap e dettaglio secondo policy v2, nessuna diretta provata. 4 GET, 454.857 byte, 16,94 s.
- [PASS](https://www.pass.fonction-publique.gouv.fr/flux/offres_stages), 747 voci, 23 preselezionate e 5 dettagli coerenti con ID, titolo, sede francese, categoria e livello di studi. Nessuna coincidenza esatta per URL o titolo normalizzato nel catalogo. Scadenza, effettive mansioni e candidatura da verificare. 7 GET, 1.845.662 byte, 41,09 s.

- [S-2026-245348](https://www.pass.fonction-publique.gouv.fr/offre/un-une-stagiaire-pour-le-service-recrutement-et-mobilite)
- [S-2026-245270](https://www.pass.fonction-publique.gouv.fr/offre/assistant-ressources-humaines-12)
- [S-2026-245156](https://www.pass.fonction-publique.gouv.fr/offre/stagiaire-en-ressources-humaines-hf-dpvrh)
- [S-2026-245057](https://www.pass.fonction-publique.gouv.fr/offre/assistant-gestion-administration-du-personnel-1)
- [S-2026-244826](https://www.pass.fonction-publique.gouv.fr/offre/assistante-recrutement)
