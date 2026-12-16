# PP-43 — recupero vacancy: verifica parziale, 16 dicembre 2026

Base `d536cac`, 1.661 ID. PP-42 è una segnalazione esterna; il resolver [PP-40 #254](https://github.com/nightlydeveloper8/eu-hr-internships/pull/254) è offline e la PR è aperta. Riproduzione offline sul CSV: nessun ID esatto o possibile fra i 1.661 per questi dieci; ciò non esclude duplicati semantici, alias o annunci anonimi. Nessuna prova di esclusività.

[PP-16 #244](https://github.com/nightlydeveloper8/eu-hr-internships/pull/244) richiede fonte disabilitata, access_review allowed, revisione termini, host e budget; Recruitee non è tra gli adapter ammessi. [PP-30 #247](https://github.com/nightlydeveloper8/eu-hr-internships/pull/247) ha sei host fissi differenti da questi e revisione umana; [PP-35 #252](https://github.com/nightlydeveloper8/eu-hr-internships/pull/252) corregge un crash del report ma è ancora aperta. Non si sono estesi allowlist, autorizzazioni o gate né eseguito PP-16. Le letture manuali sotto non sono verifiche del collector.

| Candidato e link segnalato | Esito e prova | Accesso/candidatura | ATS e monitoraggio | GET, byte, tempo |
|---|---|---|---|---|
| [WZA](https://www.wza.nl/werken-en-leren/vacatures/stagiair-human-resource-management) | Scheda ufficiale letta: HR, iscrizione a percorso anche HBO, Assen, ID 302; testo «prima del 17 dicembre 2026», giorno della settimana errato | robots `Allow: /`, scheda HTTP 200; link modulo stesso ID su `werkenbij.wza.nl`, host non nella fonte, non controllato | AFAS ipotizzato da Dot, non dimostrato; inventario e termini da riesaminare; quotidiano non dimostrato | 2 GET manuali, 33.357 byte, 0,161 s HTTP sommati |
| [O My Bag](https://omybag.recruitee.com/o/hr-stage) | Board e percorso segnalati; risposta scheda HTTP 200, identità/idoneità non ancora valutate dal collector; prova storica 13/12 in [rapporto](ats-polonia-2026-12-13.md) | robots consente i percorsi; scheda e URL form HTTP 200: campi e policy v2 non verificati in questa prova | Recruitee già registrato; feed storico `https://omybag.recruitee.com/api/feeds/offers.xml` non riesaminato; quotidiano non dimostrato | 3 GET manuali, 551.656 byte, 6,554 s wall incluse pause |
| [Bufab Flos](https://werkenbijbufabflos.recruitee.com/o/hbobachelor-hrm-stage) | Segnalazione da verificare | robots, termini, form non verificati | Recruitee segnalato; inventario e staging da rivedere | 0 GET |
| [Cefetra Group](https://cefetragroup.recruitee.com/o/hr-internship) | Segnalazione da verificare | robots, termini, form non verificati | Recruitee segnalato; inventario e staging da rivedere | 0 GET |
| [Amarosa](https://werkenbijamarosa.recruitee.com/o/afstudeeropdracht-hrm) | Segnalazione da verificare | robots, termini, form non verificati | Recruitee segnalato; inventario e staging da rivedere | 0 GET |
| [Happy Horizon](https://werkenbijhappyhorizon.com/o/meewerkstage-hr) | Segnalazione da verificare | robots, termini, form non verificati | Dominio personalizzato: Recruitee segnalato, non accertato; inventario e staging da rivedere | 0 GET |
| [Benchmark Electronics](https://werkenbijbenchmark.nl/o/hrstagiair) | Segnalazione da verificare; date di inizio discordanti secondo Dot | robots, termini, form non verificati | Dominio personalizzato: Recruitee segnalato, non accertato; inventario e staging da rivedere | 0 GET |
| [OIM Orthopedie](https://www.oim.nl/werken-bij/vacatures/544-hrm-stagiaire) | Segnalazione da verificare | robots, termini, form non verificati | AFAS ipotizzato, non dimostrato; inventario e staging da rivedere | 0 GET |
| [Driessen](https://vacatures.driessengroep.nl/vacatures/hrm-meewerkstage/803e1a41-bd31-4164-94e9-a44369237a89) | Segnalazione da verificare; possibile collegamento aziendale al gruppo, non identità vacancy | robots, termini, form non verificati | ATS e inventario da accertare | 0 GET |
| [LifeGoods Group](https://lifegoodsgroup.com/vacatures/hr-stagiair-e/) | Segnalazione da verificare | robots, termini, form non verificati | ATS e inventario da accertare | 0 GET |

Le metriche HTTP WZA non includono il tempo fra le due chiamate. Nessun nuovo stage policy v2 o nuovo inventario riutilizzabile dimostrato; nessun monitoraggio autonomo dimostrato.

## Storico fonti

`recruitee-omybag-nl` è nata già disabilitata nel commit `84a9edb`, stato `reviewed-disabled`, come una delle quattro fonti preparate in hold per rollout separato, non risulta una disattivazione successiva dovuta a errore o cicli vuoti. Il rapporto storico mostra una candidatura simulata il 13/12, non prova fresca.

`auto-wilhelmina-ziekenhuis-assen` era attiva e fu disabilitata nel commit `fb6a6b0` con stato `disabled-after-14-empty-cycles` e nota «nessuno stage aperto in 14 cicli, crawler generico», revisionata 25/11. La scheda attuale non smentisce il dato storico e non prova che i 14 cicli abbiano coperto l'inventario odierno.

## Seguito

Analizzare i termini e i robots entro i gate previsti, aggiungere solo configurazioni e supporto staging circoscritti con test, verificare inventario completo e percorso candidatura sullo stesso ID, poi eseguire il collector in staging entro il budget e riconciliare alias e storico. Nessuna fonte attivata, nessun invio, nessuna raccolta completa, merge o rollout.
