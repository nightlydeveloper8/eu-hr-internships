# Diagnosi degli stage nell'Europa centro-orientale — 5 dicembre 2026

Perimetro: PL, CZ, SK, HU, RO, BG, SI, HR, LT, LV, EE. Fonti: 16 shard del run collect.yml [47493672178](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/47493672178), `data/sources.json`, `data/companies.json` (main `414d40a`) e una raccolta diagnostica mirata (branch `fix/cee-geography-leak-20261205`, non integrata).

## Conclusione
Il deficit è a monte, nelle fonti. Classificazione, vocabolario e geografia non spiegano perdite significative nella regione.

## Numeri
- Catalogo: 22 stage aperti in tutta la regione (PL 14, HU 6, CZ 1, LT 1); 11 dei 14 polacchi vengono da Randstad PL.
- Solo 7 fonti attive coprono esclusivamente la regione; le altre 18–27 per paese sono fonti paneuropee di multinazionali.
- 164 datori della regione in hold: PL 99, HU 21, BG 15, SK 13, CZ 5, LT 3, LV 2, RO 2, EE 2, HR 1, SI 1.
- Nel run solo 21 fonti hanno osservato almeno un annuncio nella regione; 17 annunci HR prodotti (PL 10, HU 4, CZ 2, LT 1).
- Fonti con molte letture e zero match: HelloFresh 356, Unilever 291, Adyen 247, Dept 203 (plausibile assenza di stage HR, non perdita).
- Vocabolario: in SK, BG, SI, LV ed EE circa 1 scarto «not-hr-student-role» per paese: gli annunci locali non vengono letti, non scartati.

## Ipotesi geografica (verificata e respinta)
56 candidati HR europei scartati per paese mancante. Raccolta mirata su sei fonti: Marriott 15, P&G 7 e HPE 3 hanno tutti paesi dichiarati fuori copertura; PMI: 57 record con località vuota, pagine informative e nessun ruolo HR; Sia usa SmartRecruiters (escluso) e non è stata letta. Costo della prova protetta: 166 operazioni client, 36.404.150 byte, 121 s; 1.421 → 1.421 ID.
Residuo reale ma non CEE: JDE «Supply Chain HR Intern» su careers-nl.jdepeets.com (ID 744000158480949, tre URL) e uno «Stage - Assistant(e) Ressources Humaines» (L’Or), con località estratta vuota.
Difetto collaterale: `python -m collector.pipeline --sources` fallisce sulle fonti universal-employer perché `Client` non espone `check()`.

## Leve, in ordine
1. Attivare a lotti i datori della regione, prima quelli su ATS supportati (PR #181), misurando la durata di collect.yml.
2. Agenzie della regione non escluse (Randstad PL dimostra la resa), previo riesame di robots e termini; richiede la riapertura del pilota.
3. Portali nazionali e universitari solo dopo esame dei termini caso per caso.
4. Controllo stagionale dei programmi estivi GBS a febbraio.
Non servono modifiche a vocabolario o geografia per la regione.
