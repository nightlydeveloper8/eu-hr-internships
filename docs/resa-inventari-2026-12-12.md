# Confronto tra classificazione e inventario ufficiale, 12 dicembre

Base GitHub 47f48c3, integrazione delle PR 211, 217, 218, 219 e 220. Il catalogo pubblico letto dopo l'integrazione era ancora lo snapshot dell'11 dicembre alle 23:31 UTC con 648 correnti alla data di pubblicazione, 29 dirette e zero ID persi rispetto a bf23d49. Il [run ordinario](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/49010930187) è separato dalle prove seguenti.

## Francia, confronto tra feed e categoria

Il comando `python3 -m scripts.pass_sector_audit` confronta il feed RSS di PASS con il [filtro Stage e Risorse umane](https://www.pass.fonction-publique.gouv.fr/recherche-offre?field_type_de_contrat_value%5Bstage%5D=stage&field_domaine_d_activite_target_id%5B%5D=1103&page=0). [Revisione del dominio](pass-inventari-2026-12.md). Robots 200, nessun divieto applicabile a /recherche-offre. Nessun accesso a portali esterni o moduli. La prova verifica filtri, conteggio, sovrapposizioni di pagina e presenza nel feed. Un inventario incoerente interrompe il confronto. Massimo quattro pagine e sei dettagli aggiuntivi, entro 12 richieste.

749 voci RSS, 20 titoli candidati e 24 record nella categoria filtrata. Intersezione di 19, un titolo fuori categoria e cinque schede aggiuntive. [Riferimenti e osservazioni](staging/pass-sector-2026-12-12.json). Il campo matched-detail conferma solo la corrispondenza dei dati formali e non assegna il ruolo HR.

| Riferimento | Lettura della descrizione del feed | Decisione di staging |
|---|---|---|
| S-2026-244505 | Analisi dei divari retributivi e di avanzamento | Candidato HR da verificare |
| S-2026-233259 | Gestione dati del personale e dossier di candidatura | Candidato HR da verificare |
| S-2026-244088 | Supporto informatico | Escludere |
| S-2026-232937 | Archiviazione, senza prova sufficiente di mansioni HR | Escludere |
| S-2026-231360 | Candidatura spontanea | Escludere |

La categoria da sola introdurrebbe tre casi non pertinenti sui cinque aggiuntivi. Conservare il confronto come diagnosi periodica e verificare mansioni, idoneità, scadenze e duplicati prima di qualsiasi promozione. Prima ricognizione 4 GET, 1.903.810 byte e 28,265 s. Esecuzione completa dello strumento con cinque dettagli aggiuntivi 9 GET, 2.017.516 byte e 52,950 s. Costo incrementale dei cinque dettagli rispetto alle due pagine e al feed pari a 113.706 byte a dimensioni invariate.

## EURES, resa effettiva delle prime pagine

Prova limitata dell'API già autorizzata, con controllo robots e intervallo di almeno dieci secondi. Una pagina per ricerca, massimo 50 risultati. Confronto per URL con tutti gli ID storici del catalogo. Il numero dichiarato dall'API include ruoli non pertinenti. I candidati sono quelli del classificatore prima della validazione finale.

| Paese e ricerca | Totale dichiarato | Letti nel paese | Candidati HR | URL assenti |
|---|---:|---:|---:|---:|
| DE praktikum personal | 5.771 | 50 | 2 | 0 |
| ES prácticas recursos humanos | 95 | 50 | 2 | 0 |
| PL staż hr | 53 | 50 | 0 | 0 |
| IE intern human resources | 3 | 3 | 0 | 0 |
| RO stagiu resurse umane | 14 | 14 | 0 | 0 |
| PT estágio recursos humanos | 2 | 2 | 0 | 0 |

Prima serie 1 GET e 6 POST, 818.741 byte e 65,034 s. I 169 risultati restituiti rispettano il paese. I quattro candidati già conosciuti non implicano quattro annunci ancora aperti. Il confronto non consente di stimare l'intero mercato.

Seconda serie a pari budget con termini alternativi.

| Paese e ricerca | Totale dichiarato | Letti nel paese | Candidati HR | URL assenti |
|---|---:|---:|---:|---:|
| DE Praktikum Personalentwicklung | 418 | 50 | 2 | 0 |
| DE Praktikum Recruiting | 658 | 50 | 2 | 0 |
| DE Praktikum Personalmanagement | 553 | 50 | 0 | 0 |
| ES becario rrhh | 44 | 44 | 1 | 0 |
| PL praktyki hr | 13 | 13 | 0 | 0 |
| IE internship hr | 1 | 1 | 0 | 0 |

Seconda serie 1 GET e 6 POST, 1.329.659 byte e 63,544 s. Totale 377 righe prima della deduplicazione, nove occorrenze candidate, zero URL nuovi. Le due serie non sono un confronto causale perché cambia anche il mix di paesi. Nessun aumento proposto del budget EURES. Priorità ai feed indipendenti e al controllo incrociato delle categorie.

## Controllo mirato dei requisiti PASS

Ulteriori 3 GET incluse le regole robots, 47.504 byte e 13,127 s. S-2026-244505 indica livello 7, profilo di Master 2 in sociologia, gennaio 2027 e sei mesi. Sono presenti campi di contatto e collegamento esterno. S-2026-233259 indica livello 5, gennaio 2027 come riferimento flessibile, durata da due a sei mesi nella descrizione e sei mesi nel campo strutturato. È presente un campo di contatto. Nessuna scadenza certa rilevata nei campi esaminati. Il contatto da solo non prova l'accettazione delle candidature. Non sono stati seguiti link esterni né inviati messaggi.
