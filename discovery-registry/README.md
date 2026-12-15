# Discovery registry (PP-24)

Registro persistente e offline delle scoperte. Fuori da `data/` e `src/`: la build Cloudflare non lo copia
e nessun workflow di produzione lo osserva. `registry.json` e' generato da `scripts/discovery_registry.py`.
Comandi: `import`, `review`, `report`, `compact`, `authorize`, `export-pp16`. L'import non concede mai autorizzazioni.
