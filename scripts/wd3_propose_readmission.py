#!/usr/bin/env python3
"""Validate the complete observation and print a review-only queue proposal."""
import json
import sys
from pathlib import Path
from wd3_reprobe import TENANTS


def propose(data):
    rows = data.get('results') if isinstance(data, dict) else None
    if not isinstance(data, dict) or data.get('version') != 1 or data.get('complete') is not True or not isinstance(rows, list):
        raise ValueError('Artefatto incompleto o non valido: hold mantenuto')
    if len(rows) != len(TENANTS) or any(not isinstance(row, dict) for row in rows):
        raise ValueError('Osservazioni incomplete: hold mantenuto')
    if [row.get('host') for row in rows] != list(TENANTS):
        raise ValueError('Host mancanti, duplicati o inattesi: hold mantenuto')
    if any(type(row.get('status')) is not int or row['status'] != 200 for row in rows):
        raise ValueError('Non tutti i robots hanno risposto 200: hold mantenuto')
    return [list(TENANTS[i:i + 3]) for i in range(0, len(TENANTS), 3)]


def main():
    if len(sys.argv) != 2:
        sys.exit('Uso: python scripts/wd3_propose_readmission.py <artefatto.json>')
    try:
        batches = propose(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')))
    except (OSError, ValueError, TypeError) as exc:
        sys.exit(str(exc))
    print('Proposta per revisione, non attivazione: dopo IQVIA e Pfizer; verificare robots, percorsi e termini.')
    for index, batch in enumerate(batches, 1):
        print(f'Lotto {index}: ' + ', '.join(batch))


if __name__ == '__main__':
    main()
