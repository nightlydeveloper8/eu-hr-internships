# Corsia Workday — replay rallentato del 2 dicembre 2026

Perimetro del [dossier tenant](workday-tenant-2026-12.md). Le PR #164, #165 e #166 erano aperte alla preparazione; i commit sono stati portati nella branch dedicata su main `3562c28`. Il registro include board ammessi con sitemap del site consentita sullo stesso host, anche dopo un 429, se il percorso era già documentato. Un robots illeggibile senza prova antecedente non basta al registro.

## Corsia quotidiana

Il workflow `workday-hosts.yml` parte ogni giorno alle 02:47 UTC. Un solo shard condivide gli slot GET; i worker possono attendere il proprio Retry-After senza occupare la coda. La coda di produzione assegna i turni in ordine di arrivo. La pausa configurabile è 10 s tra fine e inizio delle richieste. `collect.yml` importa lo snapshot completato, compatibile con le fonti attive e più recente di 48 ore. Lo snapshot non conta assenze e non blocca la pubblicazione quando manca.

A parità di osservazioni, stima **19m17s al giorno** con tutte le 36 fonti attive. La stima somma traffico dei tenant preparati, pausa di 10 s e tempo di inattività osservato nella sessione. Con 12 GET per fonte, il tetto è 432 GET, equivalenti a 71m50s di sole pause quando tutti lo raggiungono. Il budget della corsia è 120 minuti, con timeout del workflow a 125. Il suo snapshot è opzionale per la pubblicazione.

## Preparazione seconda tranche — 5 dicembre 2026

La verifica live richiesta dal cloud non è stata eseguita: l'ambiente cloud del repository non era avviabile dalla sessione locale. L'attivazione dei tre tenant è proposta al maintainer, con verifica nel successivo run notturno e rientro in hold su 429; non si tratta di un nuovo 429 osservato. Replay su dati live della tranche non disponibile.

| Tenant | Cluster | GET cloud | Byte | Secondi | Retry-After | Esito |
|---|---|---:|---:|---:|---|---|
| Hitachi | wd1 | 0 | — | — | — | verifica in attesa |
| Stryker | wd1 | 0 | — | — | — | verifica in attesa |
| HP | wd5 | 0 | — | — | — | verifica in attesa |

Ordine preparato: IQVIA, Pfizer, Lilly, Zebra, Hitachi, Stryker, HP, poi eventuali altre fonti per ID. Le ultime tre restano escluse dalla selezione perché disabilitate; l'ordine opera dopo un'eventuale attivazione autorizzata. Il cloud non condivide necessariamente l'IP dei runner GitHub: l'esame effettivo è il run notturno. [Elenco in staging](staging/workday-tranche2-activation-20261205.json).

## Risultato per tenant

**36 fonti disabilitate e in hold**, comprese 21 fermate dai 429 nella prova precedente. 8 esclusioni registrate. I datori senza una fonte attiva hanno l’hold di provisioning. Per Philips, Roche viene riusato il datore già monitorato e la fonte Workday è in hold.

**53** tenant in una sessione, 137 GET, 10.607.869 byte, 24m47s trascorsi e 46 risposte 429. Pausa minima misurata **10,000 s**. Il sottoinsieme dei 36 preparati ha fatto 105 GET, 10.604.995 byte e 16 risposte 429. Esito di tutti i replay secondo l’adattatore: 24 ok, 7 parziali, 22 falliti.

La sessione live ha misurato la serializzazione a 10 s. PwC ha esaurito il tempo per fonte in attesa di uno slot. La coda finale serve in ordine di arrivo e questa proprietà è coperta da un test concorrente. Le misure live provengono dall’unica sessione.

«—» indica una misura non disponibile. Zero osservati indica la resa del filtro e delle letture completate. I byte sono i corpi letti dal client, esclusi i corpi degli errori HTTP. I secondi per tenant comprendono la coda e il cooldown e si sovrappongono tra fonti. Robots riletto a ogni raccolta. Dopo due 429 della stessa fonte la sessione prosegue sugli altri board. Nessuna richiesta a CXS, nessun invio di candidature.

| Tenant | Corsia / registro | Robots e sitemap | GET | Byte | Secondi | 429 | Slug live | Stage HR europei |
|---|---|---|---:|---:|---:|---:|---:|---|
| Fidelity Investments | Escluso per termini | — | 0 | 0 | — | 0 | — | — |
| Stryker | Hold, nuovo replay · `held-workday-stryker` | [robots](https://stryker.wd1.myworkdayjobs.com/robots.txt) 429 → 200 · [/StrykerCareers/siteMap.xml](https://stryker.wd1.myworkdayjobs.com/StrykerCareers/siteMap.xml) 429 | 3 | 241 | 273,685 | 2 | — | — |
| Eli Lilly | Proposto · `held-ie-eli-lilly-workday` | [robots](https://lilly.wd115.myworkdayjobs.com/robots.txt) 200 · [/CMP/siteMap.xml](https://lilly.wd115.myworkdayjobs.com/CMP/siteMap.xml) 200 | 4 | 154.064 | 325,916 | 0 | 2 | 1 · IE [R-115672](https://lilly.wd115.myworkdayjobs.com/CMP/job/Ireland-Kinsale/Intern---People-Development_R-115672) (lead) · parziale (luogo fuori perimetro o assente) |
| Logitech | Escluso per termini | — | 0 | 0 | — | 0 | — | — |
| KION Group | Proposto · `held-workday-kiongroup` | [robots](https://kiongroup.wd3.myworkdayjobs.com/robots.txt) 200 · [/KIONGroup/siteMap.xml](https://kiongroup.wd3.myworkdayjobs.com/KIONGroup/siteMap.xml) 200 | 2 | 280.157 | 147,075 | 0 | 0 | 0 |
| Sanofi | Proposto · `held-workday-sanofi` | [robots](https://sanofi.wd3.myworkdayjobs.com/robots.txt) 200 · [/SanofiCareers/siteMap.xml](https://sanofi.wd3.myworkdayjobs.com/SanofiCareers/siteMap.xml) 200 | 2 | 183.372 | 158,628 | 0 | 0 | 0 |
| CANPACK | Proposto · `held-workday-giorgiglobal` | [robots](https://giorgiglobal.wd3.myworkdayjobs.com/robots.txt) 200 · [/canpack/siteMap.xml](https://giorgiglobal.wd3.myworkdayjobs.com/canpack/siteMap.xml) 429 → 200 | 3 | 91.170 | 346,663 | 1 | 0 | 0 |
| Brambles | Escluso per termini | — | 0 | 0 | — | 0 | — | — |
| Motorola Solutions | Fuori registro · sitemap del site senza prova | [robots](https://motorolasolutions.wd5.myworkdayjobs.com/robots.txt) 429 → 429 | 2 | 0 | 232,117 | 2 | — | — |
| Philips | Proposto · `held-workday-philips` | [robots](https://philips.wd3.myworkdayjobs.com/robots.txt) 200 · [/jobs-and-careers/siteMap.xml](https://philips.wd3.myworkdayjobs.com/jobs-and-careers/siteMap.xml) 200 | 2 | 197.012 | 190,779 | 0 | 0 | 0 |
| Abbott | Fuori registro · sitemap del site senza prova | [robots](https://abbott.wd5.myworkdayjobs.com/robots.txt) 429 → 429 | 2 | 0 | 252,995 | 2 | — | — |
| Signify | Proposto · `held-workday-lighting` | [robots](https://lighting.wd3.myworkdayjobs.com/robots.txt) 200 · [/jobs-and-careers/siteMap.xml](https://lighting.wd3.myworkdayjobs.com/jobs-and-careers/siteMap.xml) 429 → 200 | 5 | 173.602 | 612,706 | 1 | 2 | 1 · NL [367074](https://lighting.wd3.myworkdayjobs.com/jobs-and-careers/job/Amsterdam/Global-Employer-Branding-Intern_367074) (lead) · parziale (identità datore) |
| Huntsman | Escluso per termini | — | 0 | 0 | — | 0 | — | — |
| Labcorp | Hold, nuovo replay · `held-workday-labcorp` | [robots](https://labcorp.wd1.myworkdayjobs.com/robots.txt) 429 → 429 · [/External/siteMap.xml](https://labcorp.wd1.myworkdayjobs.com/External/siteMap.xml) | 2 | 0 | 284,026 | 2 | — | — |
| AB InBev | Fuori registro · sitemap del site senza prova | [robots](https://abinbev.wd1.myworkdayjobs.com/robots.txt) 200 | 1 | 2.746 | 21,602 | 0 | — | — |
| Sandoz | Fuori registro · sitemap del site senza prova | [robots](https://sandoz.wd103.myworkdayjobs.com/robots.txt) 429 → 429 | 2 | 0 | 200,870 | 2 | — | — |
| GE Aerospace | Fuori registro · sitemap del site senza prova | [robots](https://geaerospace.wd5.myworkdayjobs.com/robots.txt) 429 → 429 | 2 | 0 | 283,186 | 2 | — | — |
| Zebra Technologies | Proposto · `held-workday-zebra` | [robots](https://zebra.wd501.myworkdayjobs.com/robots.txt) 200 · [/Zebra_careers/siteMap.xml](https://zebra.wd501.myworkdayjobs.com/Zebra_careers/siteMap.xml) 200 | 2 | 750.343 | 210,799 | 0 | 0 | 0 |
| Tricentis | Fuori registro · sitemap del site senza prova | [robots](https://tricentis.wd1.myworkdayjobs.com/robots.txt) 429 → 429 | 2 | 0 | 282,996 | 2 | — | — |
| FNZ | Proposto · `held-workday-fnz` | [robots](https://fnz.wd3.myworkdayjobs.com/robots.txt) 200 · [/fnz_careers/siteMap.xml](https://fnz.wd3.myworkdayjobs.com/fnz_careers/siteMap.xml) 200 | 2 | 26.500 | 219,740 | 0 | 0 | 0 |
| Hitachi | Hold, nuovo replay · `held-workday-hitachi` | [robots](https://hitachi.wd1.myworkdayjobs.com/robots.txt) 200 · [/hitachi/siteMap.xml](https://hitachi.wd1.myworkdayjobs.com/hitachi/siteMap.xml) 429 → 429 | 3 | 123 | 401,348 | 2 | — | — |
| Airbus | Proposto · `held-workday-ag` | [robots](https://ag.wd3.myworkdayjobs.com/robots.txt) 200 · [/Airbus/siteMap.xml](https://ag.wd3.myworkdayjobs.com/Airbus/siteMap.xml) 200 | 3 | 142.822 | 336,589 | 0 | 1 | 0 · parziale (identità datore) |
| TransPerfect | Fuori registro · sitemap del site senza prova | [robots](https://transperfect.wd5.myworkdayjobs.com/robots.txt) 429 → 429 | 2 | 0 | 295,050 | 2 | — | — |
| BorgWarner | Proposto · `held-workday-borgwarner` | [robots](https://borgwarner.wd5.myworkdayjobs.com/robots.txt) 200 · [/BorgWarner_Careers/siteMap.xml](https://borgwarner.wd5.myworkdayjobs.com/BorgWarner_Careers/siteMap.xml) 429 → 200 | 3 | 299.944 | 403,281 | 1 | 0 | 0 |
| Air Liquide | Proposto · `held-workday-airliquidehr` | [robots](https://airliquidehr.wd3.myworkdayjobs.com/robots.txt) 200 · [/AirLiquideExternalCareer/siteMap.xml](https://airliquidehr.wd3.myworkdayjobs.com/AirLiquideExternalCareer/siteMap.xml) 200 | 2 | 572.935 | 232,019 | 0 | 0 | 0 |
| ING | Hold, nuovo replay · `held-workday-ing` | [robots](https://ing.wd3.myworkdayjobs.com/robots.txt) 200 · [/ICSGBLCOR/siteMap.xml](https://ing.wd3.myworkdayjobs.com/ICSGBLCOR/siteMap.xml) 200 | 7 | 1.159.655 | 900,007 | 0 | 7 | 5 · LU [REQ-10115027](https://ing.wd3.myworkdayjobs.com/ICSGBLCOR/job/Luxembourg-Sige-Lux-House/INTERNSHIP---HR-Operations_REQ-10115027) (lead) · FR [REQ-10121282-2](https://ing.wd3.myworkdayjobs.com/ICSGBLCOR/job/Paris-Richelieu/HRBP-Intern-H-F-X_REQ-10121282-2) (lead) · DE [REQ-10124251](https://ing.wd3.myworkdayjobs.com/ICSGBLCOR/job/Frankfurt/Praktikant-Human-Resources---Knowledge-Management--w-m-d-_REQ-10124251) (lead) · DE [REQ-10123697](https://ing.wd3.myworkdayjobs.com/ICSGBLCOR/job/Frankfurt/Praktikant-Human-Resources---Young-Talents--w-m-d-_REQ-10123697) (lead) · DE [REQ-10123704](https://ing.wd3.myworkdayjobs.com/ICSGBLCOR/job/Frankfurt/Praktikant-Payroll--m-w-d-_REQ-10123704) (lead) · parziale (budget esaurito in coda) |
| Procter & Gamble | Escluso per termini | — | 0 | 0 | — | 0 | — | — |
| Greenbrier | Fuori registro · sitemap del site senza prova | [robots](https://greenbriereurope.wd103.myworkdayjobs.com/robots.txt) 429 → 429 | 2 | 0 | 296,883 | 2 | — | — |
| Roche | Hold, nuovo replay · `held-workday-roche` | [robots](https://roche.wd3.myworkdayjobs.com/robots.txt) 200 · [/roche-ext/siteMap.xml](https://roche.wd3.myworkdayjobs.com/roche-ext/siteMap.xml) 200 | 7 | 2.507.047 | 900,006 | 0 | 7 | 0 · parziale (identità datore, budget esaurito in coda) |
| Valeo | Proposto · `held-workday-valeo` | [robots](https://valeo.wd3.myworkdayjobs.com/robots.txt) 200 · [/valeo_jobs/siteMap.xml](https://valeo.wd3.myworkdayjobs.com/valeo_jobs/siteMap.xml) 200 | 2 | 267.743 | 233,910 | 0 | 0 | 0 |
| Levi Strauss & Co. | Fuori registro · sitemap del site senza prova | [robots](https://levistraussandco.wd5.myworkdayjobs.com/robots.txt) 429 → 429 | 2 | 0 | 297,756 | 2 | — | — |
| PwC | Hold, nuovo replay · `held-workday-pwc` | [robots](https://pwc.wd3.myworkdayjobs.com/robots.txt) 200 · [/Global_Campus_Careers/siteMap.xml](https://pwc.wd3.myworkdayjobs.com/Global_Campus_Careers/siteMap.xml) 200 | 8 | 1.662.338 | 900,006 | 0 | 24 | 0 · parziale (identità datore, budget esaurito in coda) |
| Danaher / Cytiva | Fuori registro · sitemap del site senza prova | [robots](https://danaher.wd1.myworkdayjobs.com/robots.txt) 429 → 429 | 2 | 0 | 296,374 | 2 | — | — |
| Freshfields | Proposto · `held-workday-freshfields` | [robots](https://freshfields.wd3.myworkdayjobs.com/robots.txt) 200 · [/FBD_101/siteMap.xml](https://freshfields.wd3.myworkdayjobs.com/FBD_101/siteMap.xml) 200 | 3 | 42.999 | 327,658 | 0 | 1 | 0 |
| Magna | Fuori registro · sitemap del site senza prova | [robots](https://magna.wd3.myworkdayjobs.com/robots.txt) 200 | 1 | 128 | 118,571 | 0 | — | — |
| Lindt & Sprüngli | Fuori registro · sitemap del site senza prova | [robots](https://lindtspruengli.wd103.myworkdayjobs.com/robots.txt) 429 → 429 | 2 | 0 | 294,025 | 2 | — | — |
| HP | Hold, nuovo replay · `held-workday-hp` | [robots](https://hp.wd5.myworkdayjobs.com/robots.txt) 429 → 200 · [/ExternalCareerSite/siteMap.xml](https://hp.wd5.myworkdayjobs.com/ExternalCareerSite/siteMap.xml) 429 | 3 | 172 | 429,643 | 2 | — | — |
| If Insurance | Escluso per termini | — | 0 | 0 | — | 0 | — | — |
| Telia Company | Proposto · `held-workday-teliacompany` | [robots](https://teliacompany.wd3.myworkdayjobs.com/robots.txt) 200 · [/Telia_careers/siteMap.xml](https://teliacompany.wd3.myworkdayjobs.com/Telia_careers/siteMap.xml) 200 | 2 | 14.312 | 231,264 | 0 | 0 | 0 |
| Maersk | Escluso per termini | — | 0 | 0 | — | 0 | — | — |
| ROCKWOOL | Proposto · `held-workday-rockwoolgroup` | [robots](https://rockwoolgroup.wd3.myworkdayjobs.com/robots.txt) 200 · [/ROCKWOOL/siteMap.xml](https://rockwoolgroup.wd3.myworkdayjobs.com/ROCKWOOL/siteMap.xml) 200 | 3 | 339.552 | 336,566 | 0 | 1 | 0 · parziale (identità datore) |
| Saxo Bank | Proposto · `held-workday-saxobank` | [robots](https://saxobank.wd3.myworkdayjobs.com/robots.txt) 200 · [/CareeratSaxoBank/siteMap.xml](https://saxobank.wd3.myworkdayjobs.com/CareeratSaxoBank/siteMap.xml) 200 | 2 | 17.497 | 240,697 | 0 | 0 | 0 |
| Hamamatsu Photonics | Hold, nuovo replay · `held-workday-photonics` | [robots](https://photonics.wd103.myworkdayjobs.com/robots.txt) 429 → 429 · [/Photonics/siteMap.xml](https://photonics.wd103.myworkdayjobs.com/Photonics/siteMap.xml) | 2 | 0 | 282,219 | 2 | — | — |
| Huhtamaki | Fuori registro · sitemap del site senza prova | [robots](https://huhtamaki.wd103.myworkdayjobs.com/robots.txt) 429 → 429 | 2 | 0 | 302,578 | 2 | — | — |
| Aalto University | Proposto · `held-workday-aalto` | [robots](https://aalto.wd3.myworkdayjobs.com/robots.txt) 200 · [/aalto/siteMap.xml](https://aalto.wd3.myworkdayjobs.com/aalto/siteMap.xml) 200 | 2 | 14.196 | 240,394 | 0 | 0 | 0 |
| IQVIA | Proposto · `held-workday-iqvia` | [robots](https://iqvia.wd1.myworkdayjobs.com/robots.txt) 200 · [/IQVIA/siteMap.xml](https://iqvia.wd1.myworkdayjobs.com/IQVIA/siteMap.xml) 200 | 2 | 227.756 | 231,138 | 0 | 0 | 0 |
| Pfizer | Proposto · `held-workday-pfizer` | [robots](https://pfizer.wd1.myworkdayjobs.com/robots.txt) 200 · [/PfizerCareers/siteMap.xml](https://pfizer.wd1.myworkdayjobs.com/PfizerCareers/siteMap.xml) 200 | 2 | 283.753 | 242,167 | 0 | 0 | 0 |
| Covestro | Proposto · `held-workday-covestro` | [robots](https://covestro.wd3.myworkdayjobs.com/robots.txt) 200 · [/cov_external/siteMap.xml](https://covestro.wd3.myworkdayjobs.com/cov_external/siteMap.xml) 200 | 2 | 169.535 | 242,862 | 0 | 0 | 0 |
| Adient | Proposto · `held-workday-adient` | [robots](https://adient.wd3.myworkdayjobs.com/robots.txt) 200 · [/External/siteMap.xml](https://adient.wd3.myworkdayjobs.com/External/siteMap.xml) 200 | 2 | 90.386 | 252,881 | 0 | 0 | 0 |
| Sensata Technologies | Fuori registro · sitemap del site senza prova | [robots](https://sensata.wd1.myworkdayjobs.com/robots.txt) 429 → 429 | 2 | 0 | 294,659 | 2 | — | — |
| A1 Group / A1 Bulgaria | Proposto · `held-workday-a1group` | [robots](https://a1group.wd3.myworkdayjobs.com/robots.txt) 200 · [/A1_Jobs_bg/siteMap.xml](https://a1group.wd3.myworkdayjobs.com/A1_Jobs_bg/siteMap.xml) 429 → 200 | 3 | 114.843 | 380,765 | 1 | 0 | 0 |
| Infobip | Proposto · `held-workday-infobip` | [robots](https://infobip.wd3.myworkdayjobs.com/robots.txt) 200 · [/InfobipCareers/siteMap.xml](https://infobip.wd3.myworkdayjobs.com/InfobipCareers/siteMap.xml) 200 | 2 | 30.899 | 232,850 | 0 | 0 | 0 |
| TaskUs | Fuori registro · sitemap del site senza prova | [robots](https://taskus.wd1.myworkdayjobs.com/robots.txt) 429 → 429 | 2 | 0 | 253,466 | 2 | — | — |
| BMI Group | Proposto · `held-workday-gafsgi` | [robots](https://gafsgi.wd5.myworkdayjobs.com/robots.txt) 429 → 200 · [/BMI/siteMap.xml](https://gafsgi.wd5.myworkdayjobs.com/BMI/siteMap.xml) 200 | 3 | 14.316 | 330,685 | 1 | 0 | 0 |
| Cencora | Proposto · `held-workday-myhrabc` | [robots](https://myhrabc.wd5.myworkdayjobs.com/robots.txt) 429 → 200 · [/Global/siteMap.xml](https://myhrabc.wd5.myworkdayjobs.com/Global/siteMap.xml) 200 | 3 | 293.451 | 330,437 | 1 | 0 | 0 |
| Stoneridge | Fuori registro · sitemap del site senza prova | [robots](https://stoneridge.wd5.myworkdayjobs.com/robots.txt) 429 → 429 | 2 | 0 | 253,158 | 2 | — | — |
| Circle K | Proposto · `held-workday-circlek` | [robots](https://circlek.wd3.myworkdayjobs.com/robots.txt) 200 · [/CircleKStoreJobs/siteMap.xml](https://circlek.wd3.myworkdayjobs.com/CircleKStoreJobs/siteMap.xml) 200 | 2 | 235.049 | 168,598 | 0 | 0 | 0 |
| Finnair | Fuori registro · sitemap del site senza prova | [robots](https://finnair.wd103.myworkdayjobs.com/robots.txt) 429 → 429 | 2 | 0 | 315,630 | 2 | — | — |
| Posti | Proposto · `held-workday-posti` | [robots](https://posti.wd3.myworkdayjobs.com/robots.txt) 200 · [/baltics_external/siteMap.xml](https://posti.wd3.myworkdayjobs.com/baltics_external/siteMap.xml) 200 | 2 | 1.305 | 155,881 | 0 | 0 | 0 |
| Ferring | Proposto · `held-workday-ferring` | [robots](https://ferring.wd3.myworkdayjobs.com/robots.txt) 200 · [/Ferring/siteMap.xml](https://ferring.wd3.myworkdayjobs.com/Ferring/siteMap.xml) 200 | 3 | 245.906 | 172,225 | 0 | 1 | 0 |
| Regeneron | Escluso per termini | — | 0 | 0 | — | 0 | — | — |

## Esclusioni registrate

| Tenant escluso | Clausola citata |
|---|---|
| Brambles | «Use any robot, spider, scraper, or other automated or manual means to access the System» [CHEP Terms, (o)](https://www.chep.com/terms-use-3) |
| Fidelity Investments | «Not to use any automated means or processes to “crawl” this Website» [Careers §§1, 7](https://jobs.fidelity.com/media/5knbhrn3/fidelity-careers-sites-terms-of-use24944153.pdf) |
| Huntsman | «“scrape,” data mine, or otherwise use any information or content obtained from or through this Site» [Terms, uso dei contenuti](https://www.huntsman.com/terms-and-conditions) |
| If Insurance | «Users must not permit or perform screen-scraping of any content» [Terms §5](https://www.if.no/en/website-terms-and-conditions) |
| Logitech | «Use any robot, spider, scraper, or other automated means to access this Website or services» [Your Use of the Website](https://www.logitech.com/en-gb/tos/terms) |
| Maersk | «web-scraping or similar activities are specifically not allowed» [Digital Services §§2.4, 3.3(d)](https://terms.maersk.com/digital-services) |
| Procter & Gamble | «including copying by use of “scraping” or robot, spider or other automated means» [Personal Use of Sites](https://termsandconditions.pg.com/en-us/) |
| Regeneron | «use software robots, spiders, crawlers, or similar data gathering and extraction tools» [§4(vii)](https://www.regeneron.com/terms) |

## Filtro dei titoli

**14/20 → 20/20** URL Workday reali del CSV e di due annunci ufficiali Workday, più otto negativi reali. I test linguistici coprono anche le forme di slug prodotte da «gyakornok», «stażysta», «praktykantka», «stážista» e «stagiar», oltre a People Operations Intern e Talent Acquisition Intern. Vengono provati anche due slug pubblicati su altri portali [CZ](https://www.jenprace.cz/brigada/we6wt/stazista-stazistka-personalniho-oddeleni-a14) e [PL](https://www.pracuj.pl/praca/praktykant-praktykantka-w-dziale-hr-krakow-pawia-7%2Coferta%2C1004720073). Il rumeno «stagiar» usa un percorso di test perché non è emerso uno slug Workday reale con quella forma.

L’applicazione del filtro finale ai corpi XML letti nella sessione aggiunge [R-110797-1](https://lilly.wd115.myworkdayjobs.com/CMP/job/Ireland-Limerick/Undergraduate---HR_R-110797-1) (Eli Lilly), [REQ2026083966](https://valeo.wd3.myworkdayjobs.com/valeo_jobs/job/Skawina/Sta-w-dziale-Administracji-Danymi-HR--M-K-N-_REQ2026083966) (Valeo). Questi slug non aggiungono stage confermati al replay.

## Simulazione e proposta

Baseline `3562c28`, orologio della simulazione 17:15:06 CET. Variante con tutte le fonti preparate abilitate in memoria e riuso delle osservazioni del replay.

**620 → 620 aperti**, 38 → 38 candidature dirette v2, 451 → 458 lead (somme per paese). **1.371 → 1.378 ID, zero persi**.

| Paese con variazioni | Aperti | Dirette v2 | Lead |
|---|---:|---:|---:|
| DE | 96 → 96 | 5 → 5 | 45 → 48 |
| FR | 73 → 73 | 6 → 6 | 137 → 138 |
| IE | 0 → 0 | 0 → 0 | 0 → 1 |
| LU | 2 → 2 | 0 → 0 | 1 → 2 |
| NL | 223 → 223 | 18 → 18 | 155 → 156 |

Stage osservati: **7** totali, **0** aperti, **0** diretti v2.

**Prima tranche, 28 fonti** con robots consentito e sitemap letta in questa sessione, compresi i board senza stage osservati. Eli Lilly, Signify, A1 Group / A1 Bulgaria, Aalto University, Adient, Air Liquide, Airbus, BMI Group, BorgWarner, CANPACK, Cencora, Circle K, Covestro, FNZ, Ferring, Freshfields, IQVIA, Infobip, KION Group, Pfizer, Philips, Posti, ROCKWOOL, Sanofi, Saxo Bank, Telia Company, Valeo, Zebra Technologies. **8 da riesaminare dopo i blocchi di accesso o di budget:** Stryker, Labcorp, Hitachi, ING, Roche, PwC, HP, Hamamatsu Photonics. L’attivazione della tranche richiede un’autorizzazione separata del maintainer.

## Hold wd3 e seconda tranche — 4 dicembre 2026

Il [run 47263127953](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/47263127953) ha ricevuto 429 alla prima GET robots per Aalto, Adient e Airbus (wd3), senza Retry-After, nonostante la pausa di 20 s; Zebra (wd501) e Lilly (wd115) hanno risposto 200 a tutte le GET. Il 3 dicembre 13/15 tenant hanno ricevuto 429, di cui 11 su wd3. Il cluster wd3 è in hold per questi limiti dai runner GitHub: escluso dalla discovery e dai candidati fino a nuova verifica. Una fonte bloccata non dimostra l'assenza di annunci.

Delle 13 fonti restanti della tranche proposta di 28, i tre candidati non-wd3 sono **BorgWarner** (`wd5`, slug `borgwarner`), **BMI Group** (`wd5`, `gafsgi`) e **Cencora** (`wd5`, `myhrabc`); restano disabilitati e in hold. Gli altri dieci sono esclusi per hold wd3: CANPACK (`giorgiglobal`), Philips (`philips`), Signify (`lighting`), Freshfields (`freshfields`), ROCKWOOL (`rockwoolgroup`), Saxo Bank (`saxobank`), A1 Group (`a1group`), Circle K (`circlek`), Posti (`posti`) e Ferring (`ferring`). Nessun candidato è attivato. Gli otto tenant che richiedevano già un riesame restano separati e in hold.
