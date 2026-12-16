# PP-33 — Audit dell'identità fra fonti

Base `f393fc8`, catalogo 15 dicembre 20:12 UTC: 1.612 ID, 604 stage correnti e 31 candidature dirette secondo `opportunityCounts` al timestamp del catalogo. Con `python -m scripts.cross_source_audit_pp33` si legge l'intero catalogo senza scriverlo. Il programma produce coppie candidate per fonte diversa, stesso nome normalizzato e paese in comune, titoli uguali o simili. È una ricerca non esaustiva: nomi diversi, datori anonimi e traduzioni possono sfuggire. Il confronto non modifica la pipeline, né giudica candidabilità o prova di identità.

## Le quattro coppie del benchmark

| Datore e ruolo | ID EURES | ID datore | Identificativi originali / elementi concordanti | Limite |
|---|---|---|---|---|
| Diakonie Stetten, personalabteilung | `c9c49faffb36e5dbf83f` | `97dee3509c9d91b6d8c0` | EURES decodificato `14927-2o4z6x11sg2-S`; datore `61243932`; stesso ruolo e datore | Rems-Murr-Kreis / Kernen, date 5 dicembre / 17 luglio; nessun ponte fra ID |
| WVV, Arbeitgebermarketing | `3b25679c8cdaf3d8204b` | `8b531531b221b5bc2893` | `15945-0068850285-S` / `68850200`; Würzburg, stesso ruolo | Pubblicazioni 19 / 23 novembre; nessun ponte fra ID |
| WVV, Personalentwicklung | `aee6792df3dbe040c759` | `2563aa7e27cfd30a1da5` | `15945-0068850035-S` / `59125143`; Würzburg, stesso ruolo; 19 novembre su entrambe | Nessun ponte fra ID; distinguere dalla posizione Arbeitgebermarketing |
| SEIRO, HR Baar | `cd5bdf96d833e68d2061` | `3f34e6db065ab6e1bd50` | `6fd6fd10-1a15-4b1c-8461-e88b8b6b2040` / `vacancies-4986-B`; Baar/Zug, 2 dicembre | Nessun ponte fra ID; annuncio svizzero, non tedesco |

I quattro casi sono **probabili**, non identità confermate. Nel primo il comune è nel distretto riportato dal feed; nel quarto Baar è nel cantone di Zug, non sono stringhe di località uguali. Lo stato EURES archiviato del [run 49523044954](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/49523044954) conferma i record e non contiene il collegamento univoco al dettaglio del datore. I codici a destra appartengono a namespace diversi: coincidenza o differenza non prova identità. Il benchmark usava contenimento delle parole del titolo e primo segmento del nome, non un identificativo condiviso; la frase secondo cui tutti e quattro i casi sono tedeschi va corretta. Le due schede BA pubbliche (riferimenti `15945-0068850285-S` e `15945-0068850035-S`) confermano ruoli e sede, non collegano gli ID degli annunci del datore.

## Intero catalogo e causa

L'audit segnala 35 coppie possibili fra fonti su 1.612 ID, incluse quattro aperto/aperto, tutte elencate sopra. Le altre 31 hanno almeno un record chiuso o da verificare; sono candidati, non duplicati confermati. Gli insiemi si sovrappongono e non vanno sottratti dal catalogo. Zero coppie identificate tramite `external_application_url` uguale all'URL della vacancy diretta. Non è stato svolto un confronto esaustivo di descrizioni o fonti non presenti in catalogo.

In `collector.pipeline.align_observations`, le chiavi comprendono URL e ID riconosciuti, non collegano questi quattro ID. Poi `public_sources.merge_public_duplicates` cerca URL di candidatura esterna o nome/titolo/paese esatti; qui i titoli differiscono. Infine il sito conta le righe correnti: l'effetto riguarda sia riconciliazione sia pubblicazione. Attenzione: il fallback nome/titolo/paese esistente non controlla sede, requisizione o annualità e `_fold_into` elimina fisicamente una delle righe, senza mantenere sistematicamente il suo `catalog:id`: non è sicuro estenderlo ai titoli fra parentesi.

## Decisione e prossima prova

Nessun accorpamento automatico né cambio alla UI: allo stato zero coppie sono confermate e non c'è prova sufficiente per trasferire una candidatura. Prima/dopo invariato: 1.612 ID/1.612, 604 righe correnti/604, 31 candidature dirette/31; variazione di stage distinti dimostrata zero, non una stima del vero totale. L'audit non trasferisce evidenze né rimuove record.

Per una futura correzione servono prove durature di stessa vacancy: link esplicito dalla fonte pubblica alla scheda ufficiale specifica o corrispondenza documentata tra ID, con controllo di univocità e conflitti su sede, annualità e requisizione. Progettare una proiezione delle opportunità che mantenga fisicamente ogni ID e le rispettive provenienze; una prova diretta rimane attribuita al suo record e non viene estesa a copie solo probabili. Verificare chiusure, freschezza, nuove osservazioni e reversibilità prima di attivare. I sette test includono sedi e requisizioni diverse, filiali, ruoli simili, lingue e annualità; sono test dell'audit offline, non di una deduplica produttiva.
