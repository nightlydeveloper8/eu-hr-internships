# Ricerca del modulo di candidatura

Base 3358cb4, snapshot del 13 dicembre alle 21:32 UTC. 127 ID e 127 URL distinti su 37 host sono rimasti senza un ingresso di candidatura riconosciuto. In tutti i casi il link di candidatura memorizzato coincide con la pagina della posizione. Non è una prova che il datore abbia chiuso le candidature.

## Perimetro

- 60 su careers.adeccogroup.com. Nessun nuovo accesso per i limiti documentati nell’[audit precedente](audit-lead-2026-12.md). Il registro esistente non è stato cambiato.
- Cinque su SmartRecruiters e due su Ashby, esclusi dai tentativi.
- Altri 60 distribuiti fra NL 30, FR 9, IT 6, DE 4, ES 3, SE 3, PL 2, AT 1, PT 1 e CH 1. È un insieme da verificare, senza garanzia che le schede siano ancora pubbliche o distinte.
- Quattro verifiche esterne di robots.txt per HB RTS, Technicum, Van Doren e Center Parcs senza esito leggibile. Nessun dettaglio richiesto in seguito. Tempi e byte del servizio esterno non disponibili.

## Prova sulle pagine storiche

Eseguire `python3 -m scripts.entry_replay` sul catalogo di riferimento. Il confronto usa l’URL, tollera la barra finale nel percorso di destinazione, controlla SHA-256 del contenuto decompresso e conta una sola copia per URL. È una prova del riconoscimento aggiuntivo, non della disponibilità di oggi.

| Segnale | URL | Osservazione |
|---|---:|---|
| Pulsante senza destinazione verificabile | 2 | Center Parcs mostra Solliciteren con finestra dinamica |
| Link fuori dal percorso richiesto | 1 | Elevation Group rimanda a un frammento della pagina |
| Nessun comando riconosciuto dal controllo aggiuntivo | 5 | OPACK, HB RTS, BAS, Sijperda e NNCZ |
| Senza copia confrontabile | 119 | Nessuna deduzione sul modulo |

Zero ingressi aggiuntivi dimostrati sulle otto copie, 0 GET e 0 byte di rete in 0,34 s. I nuovi contatori per fonte in application_entry_hints distinguono i tre segnali quando la verifica non riesce. Si riferiscono ai tentativi della singola raccolta, non al totale storico.

## Regola e costo

Quando il controllo precedente non trova un link ammesso, leggere anche etichette locali esplicite e aria-label di icone senza testo. Seguire unicamente un link osservato sullo stesso host e immediatamente sotto il percorso della vacancy, senza query o frammenti. Conservare i controlli su redirect, chiusura e identità. Richiedere titolo corrispondente e modulo con controlli attivi in modalità rigorosa. Nessuna costruzione di URL, nessun invio, nessun nuovo host o aumento dei limiti.

Nel test sintetico in tests/test_entry_controls.py, Je postule, Aplikuj teraz, Ansök nu e un’icona Apply now con modulo valido passano da 0 a 4 riconoscimenti. Client simulato da 4 a 8 letture e da 270 a 722 byte, rispettivamente 0,073 e 0,046 secondi locali. Nessuna stima sulla latenza di rete. Al massimo una lettura aggiuntiva del modulo per percorso riconosciuto, entro il budget. Restano esclusi ID errati, host diversi, pulsanti disabilitati e moduli generici.

Il [run di integrazione](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/49178187563) non contiene questa modifica. Dopo integrazione confrontare per ID i 127 record con lo snapshot successivo e distinguere le candidature dirette dalle sole riconferme dell’annuncio.
