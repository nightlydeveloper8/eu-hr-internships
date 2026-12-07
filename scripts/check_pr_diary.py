#!/usr/bin/env python3
"""Check PR diary changes against the merge base."""
import os
import re
import subprocess
import sys


def git(*args):
    return subprocess.check_output(['git', *args])


def main():
    if os.environ.get('GITHUB_EVENT_NAME') != 'pull_request':
        print('Controllo del diario saltato: evento diverso da pull_request.')
        return 0
    base = os.environ['PR_BASE_SHA']
    head = os.environ['PR_HEAD_SHA']
    raw = git('diff', '--no-ext-diff', '--no-renames', '--name-status', '-z', f'{base}...{head}', '--')
    fields = raw.split(b'\0')
    changes = list(zip(fields[0::2], fields[1::2]))
    errors = []
    for status, path in changes:
        if path == b'docs/stato-progetto.md':
            errors.append('La PR modifica docs/stato-progetto.md: usa il frammento docs/diario/<branch>.md (AGENTS.md §9).')
        if status != b'A' or not path.startswith(b'docs/diario/'):
            continue
        name = os.fsdecode(path)
        content = git('show', f'{head}:{name}')
        lines = content.split(b'\n')
        if lines[-1] == b'':
            lines.pop()
        try:
            first_line = lines[0].decode('utf-8').rstrip('\r') if lines else ''
        except UnicodeDecodeError:
            first_line = ''
        if len(lines) > 8:
            errors.append(f'{name}: massimo 8 righe fisiche; trovate {len(lines)} (AGENTS.md §9).')
        if not re.fullmatch(r'## (?=[^—]*\d)\S(?:.*\S)? — \S(?:.*\S)?', first_line):
            errors.append(f'{name}: la prima riga deve essere «## <data> — <titolo>» (AGENTS.md §9).')
    if errors:
        for error in errors:
            print(f'::error::{error}', file=sys.stderr)
        return 1
    print('Controllo del diario superato.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
