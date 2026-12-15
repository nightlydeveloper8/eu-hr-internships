"""Seal a private batch for a place that is publicly readable.

Artifacts of a public repository can be downloaded by other GitHub users, so a
batch must never be uploaded in clear. ``seal`` encrypts to a public
certificate (CMS, AES-256) with the system ``openssl``; the collection side
holds no secret. Only the holder of the private key can ``unseal`` it.
"""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from .store import private_path


def _run(*args):
    tool = shutil.which('openssl')
    if not tool:
        raise SystemExit('openssl is not available')
    result = subprocess.run([tool, 'cms', *args], capture_output=True)
    if result.returncode:
        raise SystemExit('openssl cms failed; no output was produced')  # never echo content


def seal(source, certificate, target):
    target = Path(target)
    try:
        _run('-encrypt', '-binary', '-aes-256-cbc', '-outform', 'DER', '-in', str(source), '-out', str(target), str(certificate))
        if b'BEGIN PRIVATE' in Path(certificate).read_bytes():
            raise SystemExit('The certificate file contains a private key')
    except SystemExit:
        target.unlink(missing_ok=True)
        raise
    return target


def unseal(source, certificate, key, target):
    target = private_path(target)
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.close(os.open(target, os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o600))
    try:
        _run('-decrypt', '-binary', '-inform', 'DER', '-in', str(source), '-out', str(target), '-recip', str(certificate), '-inkey', str(key))
    except SystemExit:
        target.unlink(missing_ok=True)
        raise
    return target
