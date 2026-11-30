# Riesame mirato ATS — 30 novembre 2026

Riesame dei soli 14 tenant con 17 ID HR nel checkpoint del 23 novembre, senza ripetere il censimento. Le date rappresentano la lettura del feed, non la verifica della candidatura. Una presenza nel feed non dimostra la candidatura same-ID. I feed letti non rendono completa la copertura ATS.

| Tenant | Segnale 23/11: ID (paese) | Feed 30/11: ID (paese) e decisione |
|---|---|---|
| `aampere.jobs.personio.de` | 2844259 (DE) | 2844259 (DE); preparata in hold; Aampere GmbH |
| `audi-business-innovation-gmbh.jobs.personio.de` | 2540621 (DE) | 2540621 (DE); preparata in hold; Audi Business Innovation GmbH |
| `avantgarde.jobs.personio.com` | 2888187 (DE) | 2888187 (DE); fonte già registrata |
| `bloomwell.jobs.personio.com` | 2888191 (DE) | 2888191 (DE); fonte già registrata |
| `eu/seb` | 486931a5-6fa2-4e4f-8fb8-6092c1ccec81 (PL) | 486931a5-6fa2-4e4f-8fb8-6092c1ccec81 (PL); esclusione SEB documentata in AGENTS.md |
| `careloop.jobs.personio.com` | 2144283 (DE), 1032543 (DE) | 2144283 (DE), 1032543 (DE), 1696791 (DE); identità legale e attribuzione non dimostrate |
| `aaff.recruitee.com` | 2777570 (NL), 2777243 (NL) | 2777570 (NL), 2777243 (NL); datore già registrato; riconciliazione fonte necessaria |
| `abriogmbh.recruitee.com` | 2758064 (DE) | nessuno; scartato: nessun segnale nel feed letto |
| `fanaticscollectibles` | 4510457009 (GB) | 4510457009 (GB); fonte già registrata |
| `isaraerospace` | 5013229101 (DE) | 5013229101 (DE); entità del posting e diritti da verificare |
| `mirakl` | 6220219004 (FR) | 6220219004 (FR); attribuzione del posting alla specifica entità non dimostrata |
| `quberesearchandtechnologies` | 8926642002 (GB) | 8926642002 (GB); attribuzione del posting alla specifica entità non dimostrata |
| `simtrabps` | 5284816007 (DE) | 5284816007 (DE); identità legale e attribuzione non dimostrate |
| `wppmedia` | 5163716008 (NL), 4964382008 (NL) | 5163716008 (NL), 4964382008 (NL); attribuzione del posting alla specifica entità non dimostrata |

Due nuove fonti sono disabilitate e con hold sul datore e sulla fonte. I sei tenant con attribuzione o condizioni ancora da chiarire non sono scartati come privi di stage: il loro inserimento resta incompleto. SEB è escluso secondo la regola permanente; le fonti già registrate non sono duplicate.

Lettura: 24 GET, 31.792.556 byte e 19,99 secondi cumulati per i 14 tenant; robots condiviso per host, limite tre GET per tenant, delay minimo 1 s o crawl delay maggiore. Due GET ulteriori (202.431 byte) hanno salvato i feed dei due candidati per replay: tre GET ciascuno includendo robots. Nessuna candidatura inviata. I tempi di questi due GET ulteriori non sono stati misurati.

## Prove e replay

I feed XML del 30/11 contenevano ID `2844259` (People & Talent Intern, München) e `2540621` (Praktikum People & Culture / HR, Munich). Identità legale: [Aampere GmbH](https://aampere.jobs.personio.de/privacy-policy?language=en), [Audi Business Innovation GmbH](https://audi-business-innovation-gmbh.jobs.personio.de/privacy-policy?language=de). SHA-256 dei feed salvati in staging:
- `aampere.jobs.personio.de`: `ec62aa3ac47b1e8c2bbd5527f62a71ccc9e4c486dbacbc73335cfcad083982a3`.
- `audi-business-innovation-gmbh.jobs.personio.de`: `dfbba2112f18d5a8268846341c9549ca72a01d5c6743ac52e11135e99d2f83bf`.

Replay offline isolato su catalogo `7270350`, con i due XML salvati e verifica della candidatura disabilitata: 1.321 → 1.323 ID, **zero persi**; stage aperti verificati 635 → 635. I due record aggiunti sono lead non verificati, non candidature attuali dimostrate. Nessun dato del replay è pubblicato nel catalogo.

Proposta separata: nessuna attivazione ancora. Per Aampere e Audi servono verifica del percorso di candidatura ufficiale same-ID, controllo dei termini applicabili e budget di raccolta; per gli altri tenant completare identità, accesso e riconciliazione senza superare i limiti autorizzati.
