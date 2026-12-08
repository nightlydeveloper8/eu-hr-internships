# Est Europa, punto A — 164 datori CEE in hold (8 dicembre 2026)

Perimetro: datori con `collection_activation_hold` e almeno un paese tra PL, CZ, SK, HU, RO, BG, HR, SI, EE, LV, LT, GR, CY. Tutti erano già nel censimento ATS del 7/12 ([run 47893990424](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/47893990424)): nessun nuovo censimento.

## Ripartizione per piattaforma (164)
- Sito proprio o non riconosciuto 89; robots non leggibile o bloccante 21; challenge 5; irraggiungibili 3.
- Workday 17 (fermi per wd3, verifica il 14/12; ESET, con prova HR, è anch'essa su `eset.wd3.myworkdayjobs.com`).
- Piattaforme supportate 15: SuccessFactors 8, Traffit 3, Recruitee 2, Greenhouse 1, Phenom 1.
- Oracle 6 (incerto per termini); non supportate 10 (Pinpoint 2, iCIMS 2, Cornerstone, Eightfold, Avature, Ashby, …).

## Replay delle piattaforme supportate (8/12, ~30 GET)
Zero stage HR. KBC 249 annunci in sitemap, Trivium 497, LEO 72, Kemira, Flint: nessun URL di stage HR; AGCO e Colgate con sitemap vuota; Sonova senza firma RMK nel robots; JIT 181 pubblicazioni Traffit, 0 HR; Accedia, One Mobility, Helprise, SOFLAB già rivisti (0 HR); Mondelez (Phenom) non ancora individuato.
Aggiunte in hold: `held-census-sf-rmk-{kbc-global-services,trivium-packaging-colour,leo,kemira}`, `held-traffit-jit`, `held-greenhouse-wargaming` (board `wargamingen`, 26 annunci, 0 HR; datore con prova HR).

## Siti propri (89): sonda robots + sitemap (315 GET)
53 senza sitemap di offerte, 2 robots non leggibili, 34 con URL di tipo offerta (euristica rumorosa: molte pagine informative). Inventario in [staging](staging/east-point-a-probe-2026-12-08.json). Con prova HR: Allegro (offerte da SuccessFactors classico `career55.sapsf.eu`, sitemap senza annunci: non supportato), ESET (Workday wd3), Wargaming (Greenhouse, aggiunta), Amazon (escluso).
Sitemap di offerte vere da rivedere: Billennium, Conectys, Deviniti, Hicron, ITDS, Pandora, Pega, Sony Pictures, Soitron, ADP, Cognizant; nessuno con prova HR.

## Lettura
A dicembre le fonti CEE raggiungibili non mostrano stage HR. Il punto A rende soprattutto infrastruttura pronta per febbraio; la leva più grande resta Workday wd3 (17 datori + ESET) il 14/12.
