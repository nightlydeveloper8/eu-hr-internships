# Revisione termini e SF-RMK — 2 dicembre 2026

Base `e677c6084534926a282b6a2c10e5f0a5e6ddb094`. Preparazione parziale, nessuna attivazione, nessun catalogo modificato.

## Nestlé

La pagina [Stage Talent acquisition](https://jobdetails.nestle.com/job/Issy-les-Moulineaux-Stage-Talent-acquisition-FH-92130/1455053933) collega dal footer le [condizioni globali](https://www.nestle.com/info/tc): **nessuna clausola sul career site** tra i termini collegati esaminati. Il testo australiano restrittivo, distinto, non dimostra l'applicabilità a questo host. La fonte `held-sitemap-jobposting-jobdetails-nestle-com` rimane invariata. Controllo entro cinque GET, includendo il tentativo non accessibile; nessuna lettura della sitemap.

## Candidati SF-RMK

Tutti e quattro i robots rispondono HTTP 200: 252 byte ciascuno, `User-agent: *`, vietano fra gli altri `/applybutton/`, `/talentcommunity/`, `/services/` e `/preapply/`; nessuno dichiara una sitemap. I percorsi di candidatura esclusi non sono stati letti.

| Datore | Robots | Termini e proposta | Replay |
|---|---|---|---|
| Metso | [robots](https://careers.metso.com/robots.txt) | Il [testo legale](https://www.metso.com/legal-and-privacy/legal-notice/) collegato dal footer vieta “reproduction, transfer, distribution or storage” senza consenso scritto, salvo uso personale. Non preparare fonte. | Non eseguito |
| OMV / OMV Petrom | [robots](https://careers.omv.com/robots.txt) | Nessuna clausola trovata nel footer esaminato; l'[imprint OMV](https://www.omv.com/en/imprint) limita la riproduzione a “personal, informative purposes” e vieta altri usi: ambito sul career site da chiarire. Sitemap non dichiarata. | Non eseguito |
| ZF Group | [robots](https://jobs.zf.com/robots.txt) | L'[imprint](https://www.zf.com/site/meta/en/imprint.html) collegato vieta riproduzioni in pubblicazioni elettroniche senza consenso scritto; chiarire ambito e condizioni prima di preparare fonte. | Non eseguito |
| Atos | [robots](https://jobs.atos.net/robots.txt) | Footer con privacy, nessuna clausola trovata per il dominio carriere. Le [condizioni Atos Group](https://www.atosgroup.com/en/terms-and-conditions) vietano lo scraping ma definiscono come sito `atosgroup.com`, non dimostrano da sole l'ambito di `jobs.atos.net`. [Sitemap](https://jobs.atos.net/sitemap.xml) accessibile, non dichiarata: datore e fonte in hold. | 0 candidati HR sui 727 URL, 2 GET / 138.531 byte / 2,28 s; filtro titolo parziale |

Per Metso, OMV e ZF il replay non è stato eseguito: non interpretare come zero stage. Atos: replay isolato con copia temporanea senza hold, 0 candidature dimostrate; un primo tentativo TLS con CA di sistema ha fallito (1 richiesta, 0 byte, 0,06 s), il secondo usa bundle CA standard verificato. Il controllo preliminare della sitemap è costato un GET / 138.279 byte / 0,298 s. Prima di procedere chiarire le condizioni e verificare sitemap e replay degli altri siti.

## Esclusioni richieste

Esclusione preventiva dell'intero dominio e sottodomini dalla discovery; la citazione documenta ciò che il testo effettivamente dice, senza presumere che tutti i testi disciplinino automaticamente ogni sottodominio.

| Datore | Host escluso | Testo ufficiale |
|---|---|---|
| Vestas | `vestas.com` | [Disclaimer](https://www.vestas.com/en/pages/site-disclaimer): “You may not copy, reproduce, republish” per uso pubblico o commerciale senza permesso. |
| Umicore | `umicore.com` | [Termini §10](https://www.umicore.com/en/terms-of-use): “use any robot, spider, or other automatic device” vietato. |
| Wärtsilä | `wartsila.com` | [Termini](https://www.wartsila.com/legal-privacy): vieta “reproduction, transfer, distribution or storage” senza permesso salvo uso personale. |
| Carlsberg | `carlsberg.com` | [Termini UK](https://www.carlsberg.com/en-gb/terms-of-use/): “publication, alteration or distribution” senza permesso vietate; il testo definisce il sito UK, non dimostra di per sé l'ambito del sito carriere. |
| Neste | `neste.com` | [Termini](https://www.neste.com/terms-of-use): “not to copy any material or other data” salvo copia per uso personale. |
| Barry Callebaut | `barry-callebaut.com` | [Informazioni legali](https://www.barry-callebaut.com/it-CH/legal-information): “Any other use is expressly prohibited” oltre alla memorizzazione temporanea per visualizzazione; l'ambito del sito carriere va chiarito. |

Le esclusioni sono richieste dal maintainer e non modificano le fonti attive né il catalogo. Umicore: il motore web ha restituito il testo ufficiale indicizzato, ma il successivo tentativo di apertura diretta è fallito; verifica live della pagina ancora necessaria.
