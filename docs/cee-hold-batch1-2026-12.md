# Lotto CEE in hold — ricognizione incompleta, 6 dicembre 2026

Base `82ff1e1`. Gli hold non sono modificati. **Nessun datore è ammesso**: non sono completati termini, percorsi ATS e replay. La lista è preliminare e non dimostra che tutti i candidati siano compatibili con universal-employer. Accedia è già oggetto della [PR #181](https://github.com/nightlydeveloper8/eu-hr-internships/pull/181); SPS vi figura tra i casi incerti.

| Datore | Paesi target | Esito | Verifica e limite |
| --- | --- | --- | --- |
| airbaltic | LV | incerto | [200](https://careers.airbaltic.com/robots.txt); [301](https://careers.airbaltic.com/); careers non leggibile o redirect da verificare |
| bolt | EE | incerto | [200](https://bolt.eu/robots.txt); [200](https://bolt.eu/en/careers/); [200](https://bolt.eu/en/legal/); Termini acquisiti: revisione umana, formato e percorsi ATS da verificare |
| eset | SK | incerto | [200](https://www.eset.com/robots.txt); [timeout durante la lettura; risposta e byte non acquisiti](https://www.eset.com/int/about/careers/); The read operation timed out |
| sennder | DE, ES, FR, IT, NL, PL | incerto | [200](https://job-boards.greenhouse.io/robots.txt); [404](https://job-boards.greenhouse.io/sennder); careers non leggibile o redirect da verificare |
| rossum-czech-republic-s-r-o | CZ | incerto | [200](https://rossum.ai/robots.txt); [200](https://rossum.ai/careers/); [URLError](https://rossum.ai/terms/); termini non leggibili o redirect |
| university-of-new-york-in-prague-s-r-o | CZ | incerto | [200](https://www.unyp.cz/robots.txt); [200](https://www.unyp.cz/jobs-at-unyp/); termini non identificati nella pagina careers |
| foreigners-cz | CZ | incerto | [200](https://www.foreigners.cz/robots.txt); [301](https://www.foreigners.cz/career); careers non leggibile o redirect da verificare |
| accedia | BG | incerto | [200](https://accedia.com/robots.txt); [200](https://accedia.com/careers/job-openings); termini non identificati nella pagina careers; un terzo tentativo GET al [robots del tenant](https://accedia.recruitee.com/robots.txt) ha subito un reset della connessione, senza risposta utilizzabile |
| infragistics | BG | escluso | [200](https://www.infragistics.com/robots.txt); [200](https://www.infragistics.com/about-us/careers); [200](https://www.infragistics.com/legal/terms-of-use); Uso personale e non commerciale; limitazioni alla distribuzione del contenuto. |
| proxiad-see | BG | incerto | [200](https://see.proxiad.com/robots.txt); [timeout durante la lettura; risposta e byte non acquisiti](https://see.proxiad.com/careers/); The read operation timed out |
| soitron-bulgaria | BG | incerto | [200](https://www.soitron.bg/robots.txt); [200](https://www.soitron.bg/career/); termini non identificati nella pagina careers |
| hiab | BG | incerto | [200](https://www.hiabgroup.com/robots.txt); [308](https://www.hiabgroup.com/en/career); careers non leggibile o redirect da verificare |
| lucidlink | BG | incerto | [200](https://www.lucidlink.com/robots.txt); [200](https://www.lucidlink.com/careers); termini non identificati nella pagina careers |
| aeven | HU | incerto | [200](https://www.aevengroup.com/robots.txt); [TimeoutError](https://www.aevengroup.com/careers/); careers non leggibile o redirect da verificare |
| profexec-services | HU | incerto | [200](https://profexec.com/robots.txt); [200](https://profexec.com/career/); termini non identificati nella pagina careers |
| spsglobal-com | HU | incerto | [200](https://www.spsglobal.com/robots.txt); [200](https://www.spsglobal.com/en/careers); termini non identificati nella pagina careers |
| xr-global | HU | incerto | [200](https://apply.workable.com/robots.txt); [200](https://apply.workable.com/extremereach/); termini non identificati nella pagina careers |
| ascendion | PL | escluso | [200](https://ascendion.com/robots.txt); [200](https://ascendion.com/who-we-are/careers/); [200](https://ascendion.com/terms-of-use/); Copia, visualizzazione e stampa solo per uso personale non commerciale. |
| tate-and-lyle | PL | escluso | [200](https://www.tateandlyle.com/robots.txt); [200](https://www.tateandlyle.com/careers-0); [200](https://www.tateandlyle.com/terms-and-conditions); Uso personale; divieto di ripubblicazione senza consenso. |
| bcf | PL | incerto | [200](https://bcf-software.com/robots.txt); [200](https://bcf-software.com/careers); termini non identificati nella pagina careers |

Le risposte sono state richieste il 6 dicembre 2026 con `PeoplePlacementBot/1.0 (public HR internship discovery; source: README.md)`, distanza minima di 2 s tra gli avvii e al massimo quattro GET per datore. Per ESET e Proxiad il timeout durante la lettura non è stato misurato dallo script: sono inclusi come GET avviati, con byte e durata non disponibili. Il corpo dei file è limitato a 1 MB, perciò i byte registrati non misurano necessariamente la risposta intera. I redirect delle careers non sono stati seguiti. I robots sono stati interpretati con le regole del repository; una risposta leggibile non sostituisce la verifica del percorso ATS successivo.

**Clausole osservate il 6 dicembre:** [Infragistics](https://www.infragistics.com/legal/terms-of-use), “Personal and Non-Commercial Use Limitation” e restrizioni alla distribuzione; [Ascendion](https://ascendion.com/terms-of-use/), materiali per uso personale non commerciale; [Tate & Lyle](https://www.tateandlyle.com/terms-and-conditions), uso personale e divieto di ripubblicazione senza consenso. Sono esclusioni caute dal presente lotto.

Krka è stata sondata separatamente: [robots originario](https://www.krka.biz/robots.txt) HTTP 302 verso [robots rumeno](https://www.krka.ro/robots.txt) HTTP 200; [careers registrata](https://www.krka.biz/careers/) HTTP 404. Tre GET, senza replay; non inclusa nei 20.

Non è stato eseguito alcun replay: il comando `collector.pipeline --sources` seleziona soltanto fonti abilitate e scrive normalmente in `data/`, quindi richiede una copia temporanea separata con sorgenti abilitate solo in staging. Non sono misurati stage HR, ID persi nel replay, durata aggiunta a `collect.yml` o limite di 20 minuti. Gli attuali 1.427 ID nel catalogo sono distinti; nessuna riconciliazione è stata eseguita.

Controlli su Python 3.12.16: 731 test Python superati; Node 24: 61 test; valutazione 217 esempi senza errori; coverage, build, provision, validazione e metrica paese superati. File generati dal bot ripristinati.

Prossimo passo: completare le verifiche ancora possibili nel budget residuo, escludere ATS non supportati, rivedere i termini dei percorsi effettivi, eseguire replay isolati e stimare il percorso critico prima di proporre qualunque attivazione.
