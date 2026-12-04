# Universal-employer: analisi preliminare della rotazione — 4 dicembre 2026

Analisi locale in corso, non una proposta attivata. Baseline `184861fba4b5fa8be25249d6259cda63a2dbe87d`, ultimo [collect riuscito 47331588402](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/47331588402), 7m34s da creazione a completamento. Una corsa sotto 20 minuti non dimostra stabilità. Nessuna raccolta live avviata.

## Metodo e limiti

`python3 scripts/audit_universal_rotation.py` ricostruisce le misure dalla storia Git disponibile. 225 fonti oggi abilitate con adapter universal-employer; 113 commit storici di coverage e catalogo dal 5 novembre, primo giorno disponibile nella storia del repository, fino al 4 dicembre. Le 21.726 osservazioni sono deduplicate per ID fonte e `checked_at`, e filtrate agli ultimi 30 giorni. Le medie GET e secondi usano solo report con entrambi i campi; sono somme di richieste/secondi-fonte, non durata wall-clock. I record HR sono la somma del campo `collected` per osservazione: possono ripetere una vacancy fra corse. Gli ID aperti sono distinti nei cataloghi storici disponibili, attribuiti all'ID fonte; non attestano disponibilità attuale. Ultimo stage è la data massima di verifica/avvistamento di un record di tipo internship presente come open in uno snapshot. La finestra dei 60 giorni è incompleta prima del 5 novembre: nessun dato è interpretato come prova di assenza precedente.

Classi provvisorie: a se almeno uno stage aperto è apparso nella storia disponibile; d se tutte le osservazioni hanno status failed e nessuno stage aperto storico; c fra le rimanenti senza stage storico se media almeno 30 s; b altrimenti. La soglia di 30 s serve al triage, non prova improduttività. Le cifre nelle colonne errori indicano il numero di osservazioni contenenti il segnale nel messaggio generale o nei `page_errors` conservati, non necessariamente eventi distinti né una dimostrazione di errore permanente. Robot/403/429 continuano a rispettare le regole di arresto: non è autorizzata l'elusione di blocchi.

Le categorie ottenute sono a: 37, b: 84, c: 101, d: 3. La somma delle medie fonte è 11.628,6 s-fonte e 7.918,7 GET per raccolta nell'ipotesi di esecuzione di tutte le fonti; non è il tempo dello workflow e non include altre fonti. Una scansione settimanale non può garantire il rilevamento di un nuovo annuncio apparso e rimosso fra due visite. Restano da definire il compromesso richiesto, il meccanismo e una simulazione con protezione degli annunci noti.

## Rotazione e promozione

Su 104 fonti inizialmente classificabili c/d, 12 presentano in realtà almeno uno stage HR non chiuso nei cataloghi storici, anche senza prova `open`: le teniamo quotidiane in modo conservativo. Con il criterio di promozione richiesto sarebbero state promosse **12 fonti** di questo gruppo; in totale 50 delle 225 fonti hanno avuto almeno un record stage HR non chiuso nella storia disponibile (37 con almeno un open). Dati anteriori al 5 novembre non disponibili, quindi non sono 60 giorni completi. La configurazione contiene 92 ID c/d: la fonte rimane abilitata, riceve uno dei sette giorni UTC tramite hash stabile e resta quotidiana se ha un record non chiuso o se è stata promossa. Un nuovo record classificato internship la promuove alla raccolta quotidiana anche se non ancora verificato; la promozione è conservata nel report fra tentativi, anche falliti. Il provisioning continua a vedere fonti abilitate. I risultati rinviati sono marcati `deferred`, non vengono inviati a riconciliazione e non costituiscono uno snapshot mancante; il merge rifiuta rinvii non autorizzati. Restano valide le normali restrizioni robots e di accesso.

## Simulazione senza rete

Usare Python 3.12 come in CI: Python 3.9 elabora in modo diverso alcune date ISO e non riproduce gli stessi stati.

`python3 scripts/simulate_universal_rotation.py`: sulla fotografia dei report, 383 fonti regolari e 92 configurate in rotazione; 73–84 fonti rinviate al giorno. GET regolari 7.955 → media 4.573 (intervallo 4.286–5.130); le richieste delle corsie indipendenti non sono comprese. Nel modello semplificato, 16 shard e sei worker, tempo del collo di bottiglia 264,2 → 175,8–226,7 s; estrapolando solo questa differenza al run reale di 7m34s, stima indicativa 6m06s–6m57s. Non si modellano tempi di installazione, attese condivise, ordine effettivo, variazioni di rete o tempi delle altre fasi: non prova che `collect.yml` resterà sotto 20 minuti.

Replay con gli stessi fallimenti sintetici per tutte le fonti e senza osservazioni nuove: 1.407 → 1.407 ID, **zero persi**, 611 → 611 stage aperti e zero record cambiati tra i due scenari, con Python 3.12. Il catalogo in ingresso ha 611 record open. Il replay non prova la disponibilità live né simula stage nuovi. Gli stage brevi pubblicati e rimossi tra due visite possono non essere scoperti; limite accettato dal maintainer per questa modifica.

## Misure per fonte

| Fonte | Classe | Osservazioni | Record HR cumulati | ID stage aperti storici | Ultimo aperto | GET medi | Secondi medi | Errori ricorrenti |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: | --- |
| auto-50-mobiel | b | 99 | 814 | 0 | — | 18.97 | 13.48 | 403:99, 404:1, robots:99 |
| auto-ab-texel | b | 96 | 5770 | 0 | — | 18.3 | 19.42 | — |
| auto-ab-vakwerk | c | 96 | 1898 | 0 | — | 37.79 | 98.75 | 404:19, timeout:1 |
| auto-abiant-uitzendbureau | c | 96 | 2792 | 0 | — | 56.66 | 84.46 | timeout:1 |
| auto-accenture-dienstleistungen-gmbh | c | 99 | 0 | 0 | — | 73.8 | 84.08 | 429:48, robots:42 |
| auto-accor | a | 98 | 537 | 2 | 2026-11-06 | 52.28 | 103.24 | 404:14, robots:23, timeout:1 |
| auto-acquario | c | 96 | 315 | 0 | — | 26.72 | 96.81 | 403:6, robots:6 |
| auto-adriaan-van-den-heuvel-makelaars-en-adviseurs | b | 99 | 0 | 0 | — | 8.08 | 13.49 | — |
| auto-afas-software | c | 87 | 9 | 0 | — | 43.49 | 63.0 | 404:87, timeout:76 |
| auto-akkodis | c | 99 | 385 | 0 | — | 44.63 | 100.0 | 404:9, timeout:11 |
| auto-all-in-group-gmbh | a | 99 | 6030 | 1 | 2026-11-06 | 15.89 | 31.96 | 403:3, robots:3 |
| auto-altarea | a | 98 | 413 | 1 | 2026-11-06 | 51.44 | 38.79 | 403:68, robots:69 |
| auto-anew-flooring | b | 96 | 95 | 0 | — | 8.75 | 21.57 | timeout:1 |
| auto-apotheekhoudende-huisartsenpraktijk-comello | c | 96 | 1778 | 0 | — | 45.98 | 98.99 | 404:84, timeout:95 |
| auto-arbodienst-medprevent | b | 96 | 0 | 0 | — | 8.45 | 13.72 | timeout:1 |
| auto-areajob-spa | c | 99 | 683 | 0 | — | 42.65 | 99.62 | 404:1, timeout:4 |
| auto-aspiag-service-s-r-l | a | 99 | 187 | 3 | 2026-11-06 | 78.98 | 95.83 | 403:1, 404:10, robots:21, timeout:2 |
| auto-axs-logistiek | a | 99 | 6123 | 1 | 2026-11-06 | 47.17 | 87.34 | — |
| auto-bagels-beans | c | 96 | 410 | 0 | — | 24.26 | 32.68 | — |
| auto-baker-tilly | c | 99 | 11 | 0 | — | 60.85 | 65.13 | 429:22, timeout:1 |
| auto-bakker-vakkeuken | b | 96 | 3 | 0 | — | 10.99 | 22.56 | — |
| auto-balink-glas-en-aluminium | b | 96 | 96 | 0 | — | 8.09 | 16.51 | — |
| auto-bam-infra-wegen-regio-oost | a | 96 | 631 | 2 | 2026-11-06 | 84.93 | 63.8 | 404:21, robots:1, timeout:3 |
| auto-belsimpel-gomibo-group | c | 95 | 2618 | 0 | — | 47.18 | 94.45 | 404:58 |
| auto-bentacera | b | 96 | 3426 | 0 | — | 29.62 | 24.71 | 429:8 |
| auto-berenschot | a | 87 | 9770 | 1 | 2026-11-27 | 44.59 | 48.35 | 404:86, robots:76, timeout:1 |
| auto-bibliotheken-noord-fryslan | a | 96 | 561 | 1 | 2026-11-06 | 56.54 | 90.0 | 404:2, robots:1, timeout:1 |
| auto-biemans-accountants-en-belastingadviseurs | b | 99 | 88 | 0 | — | 10.62 | 13.46 | 403:1, robots:1 |
| auto-bmw-group | c | 99 | 483 | 0 | — | 28.82 | 118.87 | robots:9, timeout:1 |
| auto-bodega-y-tapas-sneek | b | 96 | 0 | 0 | — | 10.54 | 28.59 | — |
| auto-bol-adviseurs | b | 99 | 3115 | 0 | — | 14.49 | 9.17 | — |
| auto-bosch | a | 99 | 257 | 2 | 2026-11-06 | 72.72 | 94.88 | 403:22, robots:31, timeout:27 |
| auto-brandweer-fryslan | c | 96 | 2627 | 0 | — | 31.95 | 98.8 | 404:34, timeout:3 |
| auto-bvng | c | 96 | 2173 | 0 | — | 42.32 | 100.31 | 404:96 |
| auto-cbo-meilan | b | 96 | 326 | 0 | — | 6.66 | 8.01 | — |
| auto-cbs-corporate-business-solutions-unternehmensberatung-gmbh | c | 99 | 2485 | 0 | — | 49.23 | 99.5 | 404:11 |
| auto-centraal-beheer-achmea | a | 96 | 3708 | 1 | 2026-11-06 | 64.69 | 62.23 | 404:3, 429:21, timeout:1 |
| auto-centraal-justitieel-incassobureau-cjib | a | 96 | 125 | 3 | 2026-11-06 | 56.72 | 85.03 | 404:75, robots:52, timeout:2 |
| auto-chr-mayr-gmbh-co-kg | c | 99 | 160 | 0 | — | 42.87 | 58.85 | 404:32 |
| auto-citema-group-gmbh | c | 99 | 0 | 0 | — | 12.35 | 31.38 | 403:96, timeout:2 |
| auto-cloud86 | b | 96 | 21 | 0 | — | 7.38 | 12.21 | timeout:96 |
| auto-conet-holding-gmbh | c | 99 | 8640 | 0 | — | 41.86 | 91.48 | 404:15, timeout:7 |
| auto-countus-groep | b | 96 | 1191 | 0 | — | 39.97 | 29.65 | 404:2 |
| auto-crif-s-p-a | c | 99 | 3427 | 0 | — | 58.1 | 45.13 | 404:61, robots:98, timeout:1 |
| auto-customs-knowledge | b | 96 | 21 | 0 | — | 8.25 | 13.95 | 403:1, robots:1 |
| auto-daf-trucks | a | 99 | 481 | 2 | 2026-11-06 | 63.68 | 95.3 | 404:18 |
| auto-damen | b | 99 | 95 | 0 | — | 36.81 | 22.35 | 429:68, robots:63, timeout:13 |
| auto-damen-shiprepair-harlingen | b | 96 | 33 | 0 | — | 31.46 | 14.29 | 429:68, robots:58 |
| auto-dassault-systemes | c | 99 | 2309 | 0 | — | 57.91 | 62.82 | — |
| auto-de-enk-groen-golf | b | 96 | 1674 | 0 | — | 7.5 | 5.48 | 404:63 |
| auto-de-mandemakers-groep | c | 99 | 0 | 0 | — | 40.63 | 94.0 | 403:7, robots:7, timeout:3 |
| auto-de-vries-scheepsbouw-makkum | c | 96 | 54 | 0 | — | 62.24 | 62.02 | 429:21, timeout:2 |
| auto-de-zijlen | c | 95 | 613 | 0 | — | 28.33 | 97.09 | 404:16, timeout:3 |
| auto-defensie | c | 96 | 100 | 0 | — | 56.44 | 89.94 | 403:1, 404:20, robots:1, timeout:1 |
| auto-dgmr | b | 96 | 1689 | 0 | — | 6.9 | 5.98 | timeout:1 |
| auto-digidays | b | 96 | 445 | 0 | — | 6.77 | 5.93 | — |
| auto-dmt-environmental-technology | b | 96 | 292 | 0 | — | 6.42 | 11.72 | — |
| auto-doc-kaas-b-v | c | 94 | 97 | 0 | — | 60.93 | 99.57 | 404:9, timeout:26 |
| auto-donker-groep | c | 96 | 14806 | 0 | — | 30.68 | 53.6 | 404:2, timeout:1 |
| auto-driessen-groep | c | 99 | 820 | 0 | — | 66.28 | 94.38 | 403:19, 404:6, timeout:4 |
| auto-driessen-uitzendbureau | c | 96 | 237 | 0 | — | 79.38 | 91.6 | 403:66, 404:13, timeout:3 |
| auto-dsm-firmenich | d | 99 | 0 | 0 | — | 2.0 | 0.64 | robots:99 |
| auto-dven-accountants-adviesgroep | c | 96 | 761 | 0 | — | 16.45 | 44.27 | 404:83, timeout:1 |
| auto-dynergie-group | b | 99 | 395 | 0 | — | 7.07 | 3.7 | 403:99 |
| auto-econvert-water-energy-b-v | a | 96 | 927 | 3 | 2026-11-06 | 52.54 | 58.34 | — |
| auto-elevation-group-b-v | a | 99 | 735 | 1 | 2026-11-06 | 44.23 | 75.12 | 404:6 |
| auto-elis-cleanroom | c | 96 | 8811 | 0 | — | 31.73 | 60.65 | 404:12, timeout:13 |
| auto-ennov | b | 99 | 72 | 0 | — | 6.09 | 9.4 | — |
| auto-etos | c | 96 | 4538 | 0 | — | 56.88 | 94.09 | 404:65, timeout:2 |
| auto-european-investment-bank | a | 99 | 387 | 1 | 2026-11-07 | 55.81 | 100.62 | 403:84, 404:79, robots:84 |
| auto-expert-meijer-groep-b-v | c | 96 | 4193 | 0 | — | 26.11 | 65.61 | 404:40, robots:32 |
| auto-ey | c | 99 | 196 | 0 | — | 75.01 | 76.35 | — |
| auto-farmakander | b | 96 | 472 | 0 | — | 18.31 | 7.65 | 429:59, robots:34 |
| auto-fev-consulting-gmbh | b | 99 | 0 | 0 | — | 8.35 | 11.06 | — |
| auto-flynth-adviseurs-en-accountants | c | 96 | 35 | 0 | — | 39.18 | 99.89 | — |
| auto-forvis-mazars | c | 99 | 4591 | 0 | — | 25.12 | 94.47 | 404:10, timeout:2 |
| auto-fries-trading | b | 96 | 276 | 0 | — | 11.17 | 27.88 | 403:5, timeout:95 |
| auto-frisius-mc | c | 96 | 3686 | 0 | — | 46.52 | 56.15 | 404:94, timeout:37 |
| auto-gemeente-almere | b | 86 | 0 | 0 | — | 8.47 | 10.99 | robots:22 |
| auto-gemeente-assen | b | 94 | 805 | 0 | — | 9.78 | 15.62 | 403:94, robots:94 |
| auto-gemeente-de-bilt | c | 87 | 896 | 0 | — | 25.94 | 52.23 | timeout:1 |
| auto-gemeente-houten | b | 87 | 324 | 0 | — | 12.01 | 23.14 | — |
| auto-gemeente-leusden | c | 87 | 53 | 0 | — | 52.89 | 87.83 | 403:2, robots:2, timeout:2 |
| auto-gemeente-meppel | b | 94 | 566 | 0 | — | 11.86 | 17.43 | 404:1 |
| auto-gemeente-noordenveld | c | 94 | 7556 | 0 | — | 33.6 | 52.23 | — |
| auto-gemeente-stichtse-vecht | c | 87 | 1580 | 0 | — | 81.17 | 76.17 | — |
| auto-gemeente-vijfheerenlanden | b | 87 | 2186 | 0 | — | 11.3 | 14.41 | — |
| auto-gemeente-woerden | c | 87 | 1657 | 0 | — | 20.56 | 30.81 | timeout:1 |
| auto-ggd-fryslan | b | 96 | 890 | 0 | — | 6.17 | 5.92 | — |
| auto-gr-peelgemeenten | b | 99 | 1452 | 0 | — | 7.86 | 12.71 | — |
| auto-grunecker-patent-und-rechtsanwalte-partg-mbb | c | 99 | 418 | 0 | — | 72.76 | 50.94 | 404:11, 429:4, robots:99 |
| auto-headhuntersteam | c | 96 | 0 | 0 | — | 63.2 | 84.13 | — |
| auto-helwa-wafelbakkerij | b | 96 | 300 | 0 | — | 12.69 | 16.2 | 403:4, 404:94, timeout:1 |
| auto-henri-willig-groep | c | 96 | 37 | 0 | — | 73.93 | 98.17 | 404:96 |
| auto-hitachi-energy | c | 99 | 735 | 0 | — | 79.06 | 90.61 | 429:50, robots:50, timeout:7 |
| auto-hk | b | 96 | 768 | 0 | — | 10.0 | 13.92 | — |
| auto-hoekstra-transport | b | 96 | 190 | 0 | — | 6.28 | 5.46 | — |
| auto-horjus-paneel-en-meubel | b | 96 | 0 | 0 | — | 8.76 | 11.0 | 404:93, timeout:1 |
| auto-hti-leitner-prinoth-demaclenko-skadii-troyer-leitwind | c | 99 | 2362 | 0 | — | 46.74 | 63.45 | 403:1, 404:88, robots:1 |
| auto-huhtamaki | b | 96 | 57 | 0 | — | 19.78 | 6.44 | 429:68, robots:59 |
| auto-hytrans-systems-b-v | b | 96 | 484 | 0 | — | 8.18 | 18.64 | 403:1, 404:38, robots:1, timeout:2 |
| auto-icit | b | 96 | 672 | 0 | — | 4.88 | 14.88 | — |
| auto-illwerke-vkw-ag | c | 99 | 2246 | 0 | — | 70.05 | 38.87 | 403:60, robots:73 |
| auto-imc | c | 99 | 5678 | 0 | — | 53.2 | 98.6 | 403:3, 404:22, robots:1 |
| auto-infineon-technologies-ag | c | 99 | 0 | 0 | — | 90.12 | 57.36 | robots:99, timeout:1 |
| auto-ing-ferrari-s-p-a | c | 99 | 0 | 0 | — | 17.45 | 48.71 | 403:5, 404:1, robots:5 |
| auto-interlogement-93 | a | 98 | 98 | 1 | 2026-11-06 | 13.93 | 11.7 | 403:30, 429:65, robots:69 |
| auto-jam | c | 99 | 10316 | 0 | — | 62.25 | 91.17 | 404:62 |
| auto-jde-peet-s | a | 100 | 839 | 4 | 2026-11-06 | 84.55 | 75.89 | 403:40, robots:42, timeout:37 |
| auto-jember-gmbh | c | 99 | 99 | 0 | — | 8.58 | 32.39 | 404:98 |
| auto-jumbo-supermarkten | c | 99 | 0 | 0 | — | 47.49 | 86.77 | 403:2, robots:2, timeout:7 |
| auto-junction-creative-digital-agency | b | 96 | 556 | 0 | — | 7.22 | 10.57 | — |
| auto-kenonz | a | 96 | 99 | 1 | 2026-11-06 | 14.98 | 20.18 | 404:3 |
| auto-km-yachtbuilders | b | 96 | 319 | 0 | — | 7.39 | 16.25 | timeout:4 |
| auto-koninklijke-utermohlen-nv | b | 96 | 1 | 0 | — | 9.05 | 13.66 | — |
| auto-korte-friesland-bv | b | 96 | 285 | 0 | — | 5.0 | 4.14 | — |
| auto-krones-ag | c | 99 | 6186 | 0 | — | 64.46 | 98.61 | 404:3, robots:16 |
| auto-kus-e-v | c | 99 | 581 | 0 | — | 26.76 | 66.2 | 404:90 |
| auto-kwant-controls | b | 96 | 0 | 0 | — | 5.66 | 5.79 | — |
| auto-landal | a | 96 | 805 | 3 | 2026-11-06 | 86.07 | 68.91 | 429:44, robots:3 |
| auto-laride | c | 99 | 845 | 0 | — | 16.92 | 56.84 | 404:99 |
| auto-leger-des-heils | c | 96 | 16700 | 0 | — | 45.89 | 46.76 | 404:86 |
| auto-lego | c | 99 | 0 | 0 | — | 90.47 | 74.95 | 404:98, 429:67, robots:62 |
| auto-lesaffre | a | 99 | 3428 | 4 | 2026-11-06 | 48.23 | 100.89 | robots:5 |
| auto-lidl | c | 99 | 604 | 0 | — | 69.7 | 74.25 | 404:55, robots:52, timeout:2 |
| auto-lidl-italia | c | 99 | 773 | 0 | — | 68.48 | 71.12 | 404:73, robots:81, timeout:1 |
| auto-liebherr | c | 99 | 219 | 0 | — | 74.94 | 90.0 | 404:63, robots:79, timeout:23 |
| auto-ltb-schilders | b | 96 | 192 | 0 | — | 13.25 | 19.88 | — |
| auto-machine-en-apparatenbouw-berco-b-v | c | 96 | 534 | 0 | — | 33.92 | 97.88 | 403:3, robots:4 |
| auto-manpower | c | 96 | 1724 | 0 | — | 67.42 | 91.93 | 404:5, timeout:8 |
| auto-markteffect | c | 99 | 471 | 0 | — | 65.84 | 40.82 | 404:10, 429:4, robots:99, timeout:2 |
| auto-max-planck-institut-fur-plasmaphysik-ipp | c | 99 | 277 | 0 | — | 63.3 | 93.77 | 404:66 |
| auto-max-streicher-gmbh-co-kg-aa | c | 99 | 0 | 0 | — | 52.13 | 103.27 | timeout:46 |
| auto-mediahuis-nederland | b | 96 | 3887 | 0 | — | 15.01 | 25.57 | timeout:1 |
| auto-meerpaal | b | 86 | 424 | 0 | — | 4.71 | 4.57 | — |
| auto-mf-horeca | b | 96 | 3585 | 0 | — | 22.41 | 29.66 | timeout:1 |
| auto-mobacc-group | b | 95 | 18 | 0 | — | 7.82 | 27.08 | timeout:10 |
| auto-movacolor-b-v | c | 96 | 0 | 0 | — | 92.65 | 74.95 | 404:8, timeout:2 |
| auto-mtu-aero-engines | a | 99 | 254 | 2 | 2026-11-06 | 50.87 | 98.61 | 404:42, timeout:67 |
| auto-mynaric-ag | a | 99 | 2028 | 1 | 2026-11-06 | 40.51 | 77.89 | 404:3, robots:31, timeout:4 |
| auto-n-xt-accountants-en-adviseurs | b | 99 | 294 | 0 | — | 10.28 | 19.7 | 404:98 |
| auto-neways-electronics-international-n-v | c | 99 | 6584 | 0 | — | 41.51 | 100.05 | 404:34 |
| auto-neways-leeuwarden | c | 96 | 5685 | 0 | — | 39.78 | 99.74 | 404:41 |
| auto-newtone | a | 99 | 3004 | 2 | 2026-11-05 | 60.68 | 64.94 | 404:9, 429:20 |
| auto-nimble-institute-b-v | b | 96 | 24 | 0 | — | 4.44 | 6.69 | timeout:1 |
| auto-noardling-b-v | c | 96 | 1030 | 0 | — | 19.17 | 42.67 | 404:5 |
| auto-noorderbreedte | c | 96 | 5461 | 0 | — | 50.67 | 82.33 | 403:4 |
| auto-nxtgen | b | 96 | 288 | 0 | — | 6.38 | 11.34 | — |
| auto-omrin | c | 96 | 1845 | 0 | — | 61.43 | 95.26 | 403:1, 404:85, robots:1 |
| auto-onvz | b | 87 | 398 | 0 | — | 14.92 | 14.49 | robots:12 |
| auto-oosterwolde-plastic-industrie-b-v | a | 96 | 435 | 1 | 2026-11-06 | 34.4 | 46.68 | — |
| auto-opnieuw | b | 96 | 0 | 0 | — | 9.39 | 26.56 | — |
| auto-patyna | b | 96 | 7352 | 0 | — | 16.65 | 29.44 | — |
| auto-philip-morris-international | a | 99 | 9287 | 1 | 2026-11-06 | 75.85 | 87.52 | 404:10 |
| auto-pizzeria-ristorante-la-gondola | b | 96 | 0 | 0 | — | 9.08 | 15.09 | timeout:1 |
| auto-polem-b-v | b | 96 | 56 | 0 | — | 7.06 | 7.91 | — |
| auto-post-cleaning-schoonmaak | b | 96 | 96 | 0 | — | 6.12 | 5.95 | — |
| auto-pranger-rosier-installaties | b | 96 | 5323 | 0 | — | 12.34 | 16.39 | 404:68 |
| auto-priore-accountants-belastingadviseurs | d | 96 | 0 | 0 | — | 3.01 | 3.73 | 404:95, timeout:1 |
| auto-prodrive-technologies | b | 99 | 5124 | 0 | — | 20.08 | 25.63 | 404:80 |
| auto-provincie-flevoland | b | 86 | 828 | 0 | — | 11.9 | 15.03 | — |
| auto-prowurk | a | 96 | 492 | 1 | 2026-12-04 | 48.54 | 100.97 | 404:35, timeout:1 |
| auto-quantum-systems-gmbh | a | 99 | 13507 | 1 | 2026-11-24 | 26.56 | 54.58 | 404:29, timeout:37 |
| auto-randstad-italia-spa | a | 99 | 131 | 24 | 2026-11-06 | 27.02 | 106.0 | 403:11, 404:3, robots:11, timeout:3 |
| auto-recreatiebedrijf-de-blikvaart | c | 95 | 471 | 0 | — | 33.77 | 96.95 | 403:4, robots:6 |
| auto-recreatieschap-marrekrite | d | 96 | 0 | 0 | — | 3.0 | 2.77 | 404:96 |
| auto-recruitmenthuis | b | 96 | 41 | 0 | — | 19.89 | 22.05 | — |
| auto-reply-deutschland-se | c | 99 | 1535 | 0 | — | 80.21 | 60.61 | robots:95, timeout:8 |
| auto-rheinmetall-ag | c | 99 | 699 | 0 | — | 69.94 | 91.83 | 404:21, timeout:63 |
| auto-rituals | c | 99 | 336 | 0 | — | 92.74 | 45.97 | 404:6, timeout:1 |
| auto-roland-berger | c | 99 | 210 | 0 | — | 59.85 | 89.08 | 403:28, 404:34, robots:6, timeout:1 |
| auto-royal-bodewes | b | 95 | 95 | 0 | — | 7.74 | 7.8 | — |
| auto-royal-vriesco-a-house-of-happiness | b | 96 | 958 | 0 | — | 15.1 | 21.36 | — |
| auto-salomon | a | 98 | 796 | 1 | 2026-11-06 | 67.43 | 56.71 | 403:4, robots:5 |
| auto-scab | b | 99 | 130 | 0 | — | 10.23 | 13.63 | — |
| auto-schoonmaakbedrijf-landman-b-v | b | 96 | 42 | 0 | — | 10.4 | 20.31 | timeout:1 |
| auto-scoreplay | a | 99 | 98 | 1 | 2026-11-06 | 8.43 | 6.06 | 404:2, robots:7 |
| auto-script | c | 96 | 302 | 0 | — | 25.67 | 96.32 | 403:6, robots:7 |
| auto-securitas | c | 99 | 141 | 0 | — | 57.68 | 81.09 | 403:1, 429:22 |
| auto-sekuer-notarissen | c | 96 | 173 | 0 | — | 74.29 | 57.13 | 404:82, timeout:8 |
| auto-sfc-energy-ag | c | 99 | 77 | 0 | — | 39.54 | 51.48 | — |
| auto-sia | a | 98 | 2221 | 2 | 2026-11-06 | 77.52 | 78.78 | 403:64, 404:2, robots:69 |
| auto-sietzema-techniek | c | 96 | 480 | 0 | — | 77.62 | 96.03 | 404:96 |
| auto-silver-atena-gmbh | b | 99 | 2994 | 0 | — | 20.96 | 21.06 | — |
| auto-smartwares-group | c | 99 | 0 | 0 | — | 25.72 | 64.74 | 403:3, 404:87, robots:3, timeout:1 |
| auto-smcp | a | 98 | 1289 | 1 | 2026-11-06 | 84.15 | 76.35 | 403:69, robots:69 |
| auto-smi-groep | c | 96 | 766 | 0 | — | 8.9 | 31.16 | 403:2, robots:2 |
| auto-smollan | c | 96 | 614 | 0 | — | 46.29 | 44.54 | timeout:86 |
| auto-sopra-steria | c | 87 | 1716 | 0 | — | 55.36 | 98.25 | 403:8, robots:23, timeout:2 |
| auto-spie-nederland | c | 96 | 261 | 0 | — | 84.75 | 82.93 | 404:21, timeout:2 |
| auto-spimed-ai | b | 99 | 97 | 0 | — | 7.05 | 5.12 | timeout:1 |
| auto-staatsbosbeheer | c | 96 | 1484 | 0 | — | 55.92 | 80.92 | 404:4, robots:32 |
| auto-startel-b-v | b | 96 | 384 | 0 | — | 6.5 | 10.69 | — |
| auto-talan | c | 99 | 6590 | 0 | — | 74.64 | 59.52 | 403:68, 404:50, robots:9 |
| auto-technicum | a | 96 | 6578 | 1 | 2026-11-06 | 62.16 | 98.18 | 404:2, timeout:1 |
| auto-the-schippers-group | c | 99 | 4154 | 0 | — | 37.16 | 69.62 | 404:96 |
| auto-thuiszorg-het-friese-land | c | 96 | 1664 | 0 | — | 60.5 | 95.84 | 404:5 |
| auto-tilburg-university | a | 99 | 562 | 1 | 2026-11-07 | 72.59 | 65.67 | 403:19, 404:53, robots:20, timeout:20 |
| auto-timmerfabriek-de-jong-woudsend | b | 96 | 576 | 0 | — | 4.75 | 2.39 | — |
| auto-topwindows | b | 96 | 63 | 0 | — | 4.74 | 5.03 | robots:32, timeout:1 |
| auto-traffic-company | c | 96 | 486 | 0 | — | 34.11 | 96.27 | 403:4, 429:1, robots:5 |
| auto-travyk-online-marketing-bureau | b | 96 | 246 | 0 | — | 9.47 | 13.55 | 403:1, 404:85, robots:1 |
| auto-tres | b | 96 | 21 | 0 | — | 5.23 | 4.54 | — |
| auto-urban-care-group | b | 99 | 693 | 0 | — | 5.0 | 2.37 | 404:22 |
| auto-van-campen-dijkstra | b | 96 | 484 | 0 | — | 5.61 | 3.25 | — |
| auto-van-der-weerd-installatietechniek | b | 96 | 455 | 0 | — | 5.02 | 11.68 | 403:1, 404:20 |
| auto-van-oers | b | 99 | 960 | 0 | — | 24.91 | 29.71 | 403:4, 404:82 |
| auto-van-walraven | c | 87 | 1636 | 0 | — | 22.9 | 36.56 | 403:87, 404:35, robots:87, timeout:87 |
| auto-van-wijnen | a | 96 | 111 | 2 | 2026-11-30 | 46.81 | 79.36 | 404:28, 429:49, robots:43, timeout:2 |
| auto-vandoren | c | 96 | 2892 | 0 | — | 25.67 | 89.39 | 403:1, robots:1, timeout:1 |
| auto-vdbkeuring | b | 96 | 0 | 0 | — | 7.38 | 5.73 | 404:96 |
| auto-verhoeven-international | b | 99 | 1620 | 0 | — | 9.22 | 17.51 | 403:3 |
| auto-vinted | c | 99 | 0 | 0 | — | 104.72 | 89.53 | 404:2, timeout:5 |
| auto-visser-bv | b | 96 | 178 | 0 | — | 13.83 | 13.08 | — |
| auto-voort | c | 99 | 812 | 0 | — | 25.81 | 100.34 | 404:2 |
| auto-vorm4 | b | 96 | 593 | 0 | — | 4.54 | 3.02 | 404:18 |
| auto-wesselman | b | 99 | 4218 | 0 | — | 24.41 | 23.92 | — |
| auto-whisper-power | c | 96 | 0 | 0 | — | 32.75 | 71.3 | 403:3, 404:82, robots:3 |
| auto-wierenga-de-graaf | b | 96 | 4944 | 0 | — | 21.78 | 24.91 | 404:2, timeout:4 |
| auto-wrk-frl | c | 96 | 527 | 0 | — | 32.75 | 99.4 | 403:1, robots:1 |
| auto-yobbers | a | 96 | 3251 | 1 | 2026-11-06 | 75.91 | 87.78 | timeout:3 |
| auto-yource | c | 96 | 2865 | 0 | — | 47.77 | 88.68 | 403:3, 404:23 |
| auto-zefir | a | 99 | 99 | 1 | 2026-11-06 | 12.78 | 14.7 | 404:6, robots:6 |
| auto-zijlstra-bouw-b-v | c | 96 | 538 | 0 | — | 35.45 | 98.39 | 403:2, robots:4 |
| auto-zuken-gmbh | c | 99 | 5 | 0 | — | 6.31 | 100.93 | — |
