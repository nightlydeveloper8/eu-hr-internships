## 14 dicembre 2026 — Verifica tecnica delle fonti candidate
Punto d'ingresso in staging che riusa process_source(staging=True), robots, host ammessi e verifica policy v2; elenco revisionato vuoto, workflow spento senza PP_CANDIDATE_VERIFICATION.
Limiti per fonte 12 GET, 180 s, 5 MB; ogni lettura dello script è troncata al budget residuo più un byte e respinta; collector invariato.
Riconciliazione con identity_keys del collector: match certo, probabile duplicato per datore e titolo, non riconciliato; nessuna esclusività dimostrata.
Il riepilogo Actions riporta tutti gli indicatori, separando aperti, candidature v2, lead e non riconciliati.
13 test offline su ammissione, robots, 403, redirect, feed incompleto, duplicati e budget di byte; nessuna richiesta live.
Prossimo passo: revisione dei domini annuncio/inventario softgarden prima di inserire i tenant.
