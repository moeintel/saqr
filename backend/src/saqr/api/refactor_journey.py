"""Opt-in, owner-bound reads of exact historical engineering evidence.

The shared journey contains no private paths or raw evidence. This optional
local index is supplied outside the repository and bound at process startup.
It grants no case, provider, research, sharing or operating authority.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import stat
from threading import BoundedSemaphore

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, Response

MAX_INDEX_BYTES = 16 * 1024 * 1024
MAX_EVIDENCE_BYTES = 64 * 1024 * 1024
MAX_RECORDS = 20_000
READERS = BoundedSemaphore(2)
IDENTITY = re.compile(r'^[a-f0-9]{64}$')
TEXT_SUFFIXES = {'.txt', '.md', '.json', '.jsonl', '.log', '.xml', '.csv', '.diff', '.patch',
                 '.html', '.svg', '.py', '.js', '.mjs', '.css', '.toml', '.yaml', '.yml', '.sh', '.lock'}
BINARY_SUFFIXES = {'.pdf', '.zip', '.docx', '.png', '.jpg', '.jpeg', '.gz', '.z'}


def evidence_id(path: str, digest: str) -> str:
    return hashlib.sha256((path + '\0' + digest).encode()).hexdigest()


def _unavailable() -> HTTPException:
    return HTTPException(404, 'The owner evidence catalogue is unavailable.')


def _load_index(path: Path | None, expected: str | None, principal) -> dict:
    # The existing development identity is loopback-only and owns local cases.
    # OIDC, another principal or a role label alone never opens this archive.
    if not principal or not principal.development:
        raise HTTPException(403, 'The private engineering archive is restricted to its local owner.')
    if path is None or not expected or not IDENTITY.fullmatch(expected):
        raise _unavailable()
    try:
        if not path.is_absolute() or path.resolve(strict=True) != path:
            raise _unavailable()
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(descriptor, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o600 or info.st_size > MAX_INDEX_BYTES:
                raise _unavailable()
            raw = stream.read(MAX_INDEX_BYTES + 1)
        if len(raw) > MAX_INDEX_BYTES or hashlib.sha256(raw).hexdigest() != expected:
            raise _unavailable()
        index = json.loads(raw)
        if (index.get('schema_version') != 'saqr-owner-journey-index-v1' or index.get('owner_principal_id') != principal.id
                or not isinstance(index.get('catalogue_sha256'), str) or not IDENTITY.fullmatch(index['catalogue_sha256'])):
            raise _unavailable()
        entries = index['entries']
        if not isinstance(entries, list) or not entries or len(entries) > MAX_RECORDS:
            raise _unavailable()
        identifiers = set()
        for row in entries:
            target, digest = row['path'], row['sha256']
            if (not isinstance(target, str) or not Path(target).is_absolute()
                    or not isinstance(digest, str) or not IDENTITY.fullmatch(digest)
                    or row['id'] != evidence_id(target, digest) or row['id'] in identifiers
                    or type(row['bytes']) is not int or not 0 <= row['bytes'] <= MAX_EVIDENCE_BYTES
                    or type(row.get('download_allowed')) is not bool
                    or row['download_allowed'] and Path(target).suffix.lower() not in TEXT_SUFFIXES | BINARY_SUFFIXES
                    or not all(isinstance(row.get(key), str) for key in ('name', 'kind', 'phase', 'access'))):
                raise _unavailable()
            identifiers.add(row['id'])
        return index
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError):
        raise _unavailable()


def _read_evidence(row: dict) -> bytes:
    path = Path(row['path'])
    try:
        if path.resolve(strict=True) != path:
            raise _unavailable()
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(descriptor, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size != row['bytes']:
                raise HTTPException(409, 'The evidence changed; the original reviewed identity is required.')
            body = stream.read(MAX_EVIDENCE_BYTES + 1)
        if len(body) != row['bytes'] or hashlib.sha256(body).hexdigest() != row['sha256']:
            raise HTTPException(409, 'The evidence changed; the original reviewed identity is required.')
        return body
    except (OSError, RuntimeError):
        raise _unavailable()


def install_refactor_journey_routes(app: FastAPI) -> None:
    selected = os.environ.get('SAQR_REFACTOR_JOURNEY_INDEX')
    index_path = Path(selected) if selected else None
    index_digest = os.environ.get('SAQR_REFACTOR_JOURNEY_INDEX_SHA256')

    @app.get('/api/refactor-journey/catalogue', include_in_schema=False)
    def owner_catalogue(request: Request) -> JSONResponse:
        index = _load_index(index_path, index_digest, request.state.principal)
        return JSONResponse({'schema_version': index['schema_version'], 'catalogue_sha256': index['catalogue_sha256'], 'entries': index['entries']},
                            headers={'Cache-Control': 'private, no-store'})

    @app.get('/api/refactor-journey/evidence/{reference_id}', include_in_schema=False)
    def owner_evidence(reference_id: str, request: Request) -> Response:
        index = _load_index(index_path, index_digest, request.state.principal)
        if not IDENTITY.fullmatch(reference_id):
            raise _unavailable()
        row = next((row for row in index['entries'] if row['id'] == reference_id), None)
        if row is None or not row['download_allowed']:
            raise _unavailable()
        if not READERS.acquire(blocking=False):
            raise HTTPException(503, 'Two complete evidence reads are already in progress. Try again after they finish.')
        try:
            body = _read_evidence(row)
        finally:
            READERS.release()
        suffix = Path(row['path']).suffix.lower()
        textual = suffix in TEXT_SUFFIXES
        return Response(body, media_type='text/plain' if textual else 'application/octet-stream', headers={
            'Cache-Control': 'private, no-store', 'X-Content-Type-Options': 'nosniff',
            'Content-Security-Policy': 'sandbox',
            'Content-Disposition': ('inline' if textual else 'attachment') + '; filename="saqr-evidence-' + reference_id[:12] + suffix + '"',
        })
