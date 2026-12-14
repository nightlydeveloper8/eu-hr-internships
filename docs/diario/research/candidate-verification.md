## 14 dicembre 2026 — Verifica tecnica delle fonti candidate
Nuovo punto d'ingresso in staging che riusa process_source(staging=True), robots, host ammessi e verifica policy v2.
Accetta solo l'elenco revisionato docs/staging/candidate-verification.json, oggi vuoto; workflow manuale spento senza PP_CANDIDATE_VERIFICATION=enabled.
Limiti per fonte: 12 GET, 180 s, 5 MB; report JSON e riepilogo con catalogo, esclusivi, lead e prove di candidatura separati.
Nove test offline su ammissione, robots, 403, redirect, feed incompleto, duplicati e budget; nessuna richiesta live.
Stage e HR non separati dall'adattatore: si riportano i motivi di scarto. Costo stimato meno di 1 minuto Actions per fonte.
Prossimo passo: revisione, poi inserire quattro tenant softgarden revisionati e autorizzare il run.
