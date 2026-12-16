# Idoneità degli studenti — valutazione condivisa (PP-34)

Analisi del 15 dicembre 2026, catalogo delle 20:12 UTC. [Misure](idoneita-studenti-2026-12-15.json), [esempi etichettati](../data/eligibility-evaluation.json). Riproduzione: `python3 -m scripts.eligibility_backtest` (offline, serve la storia Git).

## Causa

In `collector/pipeline.py` una sola catena di condizioni decideva insieme **se valutare** e **se escludere**. Estendere la valutazione a un adattatore avrebbe quindi attivato anche nuove esclusioni. Per questo 318 aperti su 604 non avevano alcun valore, 278 con una regola nazionale già scritta.

Ora i due passi sono separati in `collector/eligibility.py`:

- `enforced_scope`: le esclusioni di prima, con lo stesso identico perimetro;
- `assess`: la valutazione, uguale per ogni adattatore, sul testo completo già ricevuto e prima che venga scartato.

## Percorso del testo

| Adattatori | Testo disponibile alla valutazione | Cosa si perdeva |
| --- | --- | --- |
| eures-search, jobtech-search | descrizione della risposta, senza contatti | valutazione mai eseguita, salvo IT e NO |
| recruitee, personio-xml, greenhouse, lever, ashby, workable | descrizione e requisiti del feed | valutazione mai eseguita, salvo IT e NO |
| employer-index, universal-employer, amazon-search, hlb-index | JobPosting, pagina visibile o API | come sopra, più `educationRequirements` |
| employer-sitemap | descrizione del JobPosting | valutazione solo per IT, NO, FR e agenzie nazionali; `educationRequirements` |
| sitemap-jobposting, workday, sf-rmk | JobPosting o microdati | `educationRequirements`; parole come «Immatrikulation» non riconosciute |
| traffit, softgarden, homerun, teamtailor | descrizione del feed o pagina | stesse parole non riconosciute |
| recruitee XML senza descrizione, defabrique | nessun testo | non valutabile |

Dopo la valutazione il catalogo conservava solo un estratto di 260 caratteri, spesso tagliato prima della frase utile. `educationRequirements` compare in 20 dei 29 JobPosting delle fixture reali. Ora è usato solo per il **livello** di studio: da solo non conferma l'iscrizione.

## Valori

`student_requirement` affianca `student_eligibility`, che mantiene la tassonomia di progetto.

| `state` | Significato | `student_eligibility` |
| --- | --- | --- |
| `required` | iscrizione richiesta in modo esplicito | `confirmed` |
| `admitted` | studenti ammessi: Pflichtpraktikum, curriculare, alternativa con neolaureati | `confirmed` |
| `preferred` | iscrizione solo gradita | `not_stated` |
| `not_stated` | nessuna informazione | `not_stated` |
| `conflicting` | requisiti in contrasto | `not_stated` |
| `excluded` | una regola esistente escluderebbe, ma il percorso non era autorizzato a farlo | campo assente, annuncio visibile |

`level`: `university` (HBO, WO, Hochschule, Bachelor…), `university_and_vocational` (MBO e HBO), `vocational_only`, `unspecified`. **Solo MBO non diventa mai `confirmed`.** `evidence` è una citazione di massimo 180 caratteri, senza contatti o nomi di referenti. Se la frase contiene un referente, la citazione manca.

Regole di lettura: ogni frase è valutata da sola; stage o internship nel titolo non bastano; «idealmente in HR» dopo l'iscrizione non la rende facoltativa; «ohne Immatrikulation» non conferma; le mansioni verso altri studenti («gestione dei tirocini curriculari») non sono requisiti; «in 2 minuti sei iscritto» al portale non è iscrizione universitaria.

## Riesame dei 24 confermabili di PP-32

- **23 corretti:** 15 universitari, 4 MBO e HBO, 4 senza livello.
- **1 falso positivo:** ASA Talent, «Binnen 2 minuten ben je ingeschreven» riguarda la registrazione al sito.
- Tra gli annunci senza campo se ne aggiungono altri 54. Il caso più frequente è «Je volgt een hbo-opleiding»: la regola cercava solo «je volgt een opleiding».

## Backtest

Insieme di controllo: 214 casi valutati (144 positivi, 70 negativi) e 5 ambigui separati, in 18 paesi. 175 vengono da annunci reali, 39 sono costruiti per negazioni, preferenze e alternative.

| | Veri positivi | Falsi negativi | Veri negativi | Falsi positivi |
| --- | --- | --- | --- | --- |
| Regole esistenti estese a tutti | 73 | 71 | 66 | 4 |
| Valutazione condivisa | 144 | 0 | 70 | 0 |

**Lo zero errori non è una stima di accuratezza:** le regole sono state corrette guardando gran parte di questi casi. Sei frasi di annunci tenuti da parte e tre giri di frasi nuove hanno fatto emergere altri errori, poi corretti. La misura indipendente va fatta su annunci della prossima raccolta.

Catalogo, sui soli estratti conservati (91 aperti su 604 hanno un estratto):

| | Prima | Dopo |
| --- | --- | --- |
| Confermati | 60 | 151 |
| Non dichiarato | 226 | 452 |
| Senza valore | 318 | 1 |
| Diretti confermati | 0 | 13 |

I 91 nuovi confermati sono stati letti uno per uno: 61 nominano un livello universitario, 30 no. Nessuno dei 60 precedenti è contraddetto da un estratto conservato, ma 43 non ne hanno e saranno riletti solo nella prossima raccolta. Paesi: NL 11 → 67, DE 8 → 28, BE 1 → 9, FR 5 → 8, CH 0 → 2, ES 10 → 11, GB 0 → 1. Adattatori: EURES 7 → 67, recruitee 0 → 8, sitemap-jobposting 20 → 27, employer-sitemap 28 → 34, sf-rmk 5 → 10, employer-index 0 → 3, personio e greenhouse 0 → 1.

Storia: su 166 pubblicazioni e 380 annunci con estratto, i confermati passano da 132 a 311. Solo 3 testi perdono la conferma: categorie protette, solo MBO, registrazione al sito.

Confronto tra vecchia e nuova pipeline sugli stessi record, 19 percorsi: 11.656 record pubblicati e 8.635 scartati identici per ID, stato, verifica, candidatura, motivo di scarto e URL esclusi. Cambiano solo i due campi di idoneità.

**Costo:** zero HTTP, circa 5 ms di CPU e 0,13 MB di picco per annuncio HR di 6.000 caratteri.

## Limiti

- Il dopo-raccolta non è misurato: i testi completi esistono solo durante una raccolta ordinaria.
- Nessuna frase convalidata per danese, svedese, portoghese, ungherese e altre lingue poco presenti: restano le regole nazionali o `not_stated`.
- 20 dei 91 sono schede di siti aziendali, che per la decisione della PR #144 mostrano solo i metadati: il valore è nel catalogo, non sulla scheda.
- «Stage évolutif vers alternance» (1 aperto) è segnalato dalla regola francese ma resta visibile. Va deciso se correggere la regola.
