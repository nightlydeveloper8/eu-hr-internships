# Riesame mirato ATS — 30 novembre 2026

Riesame dei soli 14 tenant con 17 ID HR nel checkpoint del 23 novembre, senza ripetere il censimento. Le date rappresentano la lettura del feed, non la verifica della candidatura. Una presenza nel feed non dimostra la candidatura same-ID. I feed letti non rendono completa la copertura ATS.

| Tenant | Segnale 23/11: ID (paese) | Feed 30/11: ID (paese) e decisione |
|---|---|---|
| `aampere.jobs.personio.de` | 2844259 (DE) | 2844259 (DE); preparata in hold; Aampere GmbH; v2 same-ID 2844259 |
| `audi-business-innovation-gmbh.jobs.personio.de` | 2540621 (DE) | 2540621 (DE); preparata in hold; Audi Business Innovation GmbH; v2 same-ID 2540621 |
| `avantgarde.jobs.personio.com` | 2888187 (DE) | 2888187 (DE); fonte già registrata |
| `bloomwell.jobs.personio.com` | 2888191 (DE) | 2888191 (DE); fonte già registrata |
| `eu/seb` | 486931a5-6fa2-4e4f-8fb8-6092c1ccec81 (PL) | 486931a5-6fa2-4e4f-8fb8-6092c1ccec81 (PL); esclusione SEB documentata in AGENTS.md |
| `careloop.jobs.personio.com` | 2144283 (DE), 1032543 (DE) | 2144283 (DE), 1032543 (DE), 1696791 (DE); scartato: Careloop GmbH identificata; termini del datore vietano scraper sulla piattaforma, applicabilità al tenant Personio non dimostrata |
| `aaff.recruitee.com` | 2777570 (NL), 2777243 (NL) | 2777570 (NL), 2777243 (NL); datore già registrato; riconciliazione fonte necessaria |
| `abriogmbh.recruitee.com` | 2758064 (DE) | nessuno; scartato: nessun segnale nel feed letto |
| `fanaticscollectibles` | 4510457009 (GB) | 4510457009 (GB); fonte già registrata |
| `isaraerospace` | 5013229101 (DE) | 5013229101 (DE); scartato: Isar Aerospace SE identificata, attribuzione del posting alla specifica entità del gruppo e diritti di riuso non dimostrati |
| `mirakl` | 6220219004 (FR) | 6220219004 (FR); scartato: Mirakl SAS identificata, ma informativa di recruiting comprende anche affiliate; entità del posting non dimostrata |
| `quberesearchandtechnologies` | 8926642002 (GB) | 8926642002 (GB); scartato: Qube Research & Technologies Limited identificata, ma entità del posting di gruppo non dimostrata |
| `simtrabps` | 5284816007 (DE) | 5284816007 (DE); scartato: Simtra Deutschland GmbH identificata e form same-ID verificato, applicabilità dei termini di riuso al feed non dimostrata |
| `wppmedia` | 5163716008 (NL), 4964382008 (NL) | 5163716008 (NL), 4964382008 (NL); scartato: attribuzione legale della vacancy olandese non dimostrata da careers/imprint ufficiale |

Due nuove fonti sono disabilitate e con hold sul datore e sulla fonte. Tutti e sei i tenant del riesame non entrano nel lotto per i motivi indicati, non per assenza di stage. SEB è escluso secondo la regola permanente; le fonti già registrate non sono duplicate.

Lettura: 24 GET, 31.792.556 byte e 19,99 secondi cumulati per i 14 tenant; robots condiviso per host, limite tre GET per tenant, delay minimo 1 s o crawl delay maggiore. Due GET ulteriori (202.431 byte) hanno salvato i feed dei due candidati per replay: tre GET ciascuno includendo robots. Nessuna candidatura inviata. I tempi di questi due GET ulteriori non sono stati misurati.

## Prove e replay

I feed XML del 30/11 contenevano ID `2844259` (People & Talent Intern, München) e `2540621` (Praktikum People & Culture / HR, Munich). Identità legale: [Aampere GmbH](https://aampere.jobs.personio.de/privacy-policy?language=en), [Audi Business Innovation GmbH](https://audi-business-innovation-gmbh.jobs.personio.de/privacy-policy?language=de). SHA-256 dei feed salvati in staging:
- `aampere.jobs.personio.de`: `ec62aa3ac47b1e8c2bbd5527f62a71ccc9e4c486dbacbc73335cfcad083982a3`.
- `audi-business-innovation-gmbh.jobs.personio.de`: `dfbba2112f18d5a8268846341c9549ca72a01d5c6743ac52e11135e99d2f83bf`.

## Riesame accesso e candidatura

Il 30/11 sono stati riletti robots e vacancy per i sei tenant, riutilizzando robots per host condivisi. Sui cinque esclusi sono state tentate solo letture necessarie, entro tre GET per tenant: l’attribuzione o i termini sono rimasti non dimostrati. [Careloop: recruiting e privacy](https://careloop.jobs.personio.com/privacy-policy), [imprint](https://careloop.io/impressum/) e [termini della piattaforma](https://careloop.io/agb/); il divieto di scraper riguarda la piattaforma Careloop, e non è dimostrato che si estenda a Personio. [Isar imprint](https://isaraerospace.com/legal-notice); [Mirakl informativa recruiting](https://www.mirakl.com/recruitment-privacy-notice/); [Qube disclosure](https://www.qube-rt.com/disclosure); [WPP Media recruiting privacy](https://www.wppmedia.com/nl/pages/privacy-policy).

[Imprint Simtra](https://simtra.com/de/impressum/) identifica Simtra Deutschland GmbH a Halle, sede della vacancy; l’API è documentata da [Greenhouse](https://docs.greenhouse.io/job-board.html). Il [contratto clienti Greenhouse](https://www.greenhouse.com/master-subscription-agreement) riguarda i clienti; il [divieto di automazione My Greenhouse](https://my.greenhouse.io/users/agreement) riguarda quel servizio con account, non è stato esteso per inferenza alla Job Board API pubblica. I [termini Simtra](https://simtra.com/terms-of-use/) limitano esplicitamente il riuso pubblico o commerciale dei contenuti del proprio sito; il testo distingue i siti esterni. Non è dimostrato che tale clausola si estenda al feed Greenhouse: la distinzione e i diritti sul contenuto restano da rivalutare prima del rollout. Robots dei percorsi API e vacancy letti e consentiti; Simtra è esclusa dal lotto per incertezza sui termini.

| Datore e posting | Esito v2 del 30/11 |
|---|---|
| Aampere GmbH `2844259` | [Vacancy](https://aampere.jobs.personio.de/job/2844259) e [form stesso ID](https://aampere.jobs.personio.de/job/2844259/apply), metodo `personio-feed-same-id-static-form`. |
| Audi Business Innovation GmbH `2540621` | [Vacancy](https://audi-business-innovation-gmbh.jobs.personio.de/job/2540621) e [form stesso ID](https://audi-business-innovation-gmbh.jobs.personio.de/job/2540621/apply), stesso metodo. |
| Simtra Deutschland GmbH `5284816007` | [Vacancy e form](https://job-boards.greenhouse.io/simtrabps/jobs/5284816007), metodo `same-vacancy-applicant-form`, ID identico al feed. |

Il limite configurato di tre richieste per fonte può non coprire nello stesso ciclo robots, XML, vacancy e modulo: il budget operativo resta da rivedere prima dell’attivazione. Le verifiche Personio usano il gate specifico del repository per il form statico, che ammette anche il submit disabilitato nel markup iniziale; non è una prova di invio o completamento. Nessun modulo è stato inviato. Simtra non è inclusa nel replay; le fonti già registrate non fanno parte delle due nuove fonti verificate; SEB resta esclusa e Abrio senza segnali nel feed.

Riesame aggiuntivo: 15 GET diretti, 2.562.001 byte e 21,293 secondi cumulati, inclusi due robots distinti per i due candidati Personio, un robots Careloop e un robots Greenhouse condiviso. Include il secondo feed Simtra. Le ricerche di pagine ufficiali tramite indice web sono separate e i loro GET non sono misurati. Insieme alla lettura precedente: 41 GET diretti e 34.556.988 byte; durata totale non dimostrata perché due GET precedenti non furono cronometrati.

## Replay isolato aggiornato

Su catalogo `7270350`, i due feed salvati e gli esiti v2 osservati: **1.321 → 1.323 ID, zero persi; stage verificati 635 → 637; candidature dirette 43 → 45; lead 365 → 365**. I conteggi prima/dopo usano lo stesso orologio `2026-11-30T15:02:00Z` e il criterio del lead audit. Le due prove Personio sono riprodotte dai risultati del verificatore live. Il replay è simulato e non pubblica dati; non rappresenta una raccolta di produzione.

Proposta separata: Aampere e Audi sono candidati a una futura attivazione dopo revisione dei termini d’uso/riuso, del budget operativo e autorizzazione esplicita. Nessuna attivazione ora.
