from dataclasses import replace
import hashlib
import json

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from saqr.api.refactor_journey import evidence_id, install_refactor_journey_routes
from saqr.controls.access import Principal


OWNER = Principal('owner', 'test-local', 'owner', 'Owner', None, ('data_owner',), development=True)


def index_fixture(tmp_path, content=b'Preserved failed attempt\n'):
    evidence = tmp_path / 'retained.log'
    evidence.write_bytes(content)
    digest = hashlib.sha256(content).hexdigest()
    row = {'id': evidence_id(str(evidence), digest), 'path': str(evidence), 'name': evidence.name,
           'sha256': digest, 'bytes': len(content), 'kind': 'log', 'phase': 'Sprint 04',
           'access': 'owner-only', 'download_allowed': True}
    payload = {'schema_version': 'saqr-owner-journey-index-v1', 'owner_principal_id': OWNER.id,
               'catalogue_sha256': 'a' * 64, 'entries': [row]}
    path = tmp_path / 'owner-index.json'
    return path, evidence, row, payload


def client(monkeypatch, path, payload, principal=OWNER):
    path.write_text(json.dumps(payload)); path.chmod(0o600)
    monkeypatch.setenv('SAQR_REFACTOR_JOURNEY_INDEX', str(path))
    monkeypatch.setenv('SAQR_REFACTOR_JOURNEY_INDEX_SHA256', hashlib.sha256(path.read_bytes()).hexdigest())
    app = FastAPI()

    @app.middleware('http')
    async def identity(request, call_next):
        request.state.principal = principal
        return await call_next(request)

    install_refactor_journey_routes(app)
    return TestClient(app)


def test_complete_owner_record_preserves_exact_failed_log_and_private_headers(tmp_path, monkeypatch):
    path, evidence, row, payload = index_fixture(tmp_path)
    with client(monkeypatch, path, payload) as api:
        catalogue = api.get('/api/refactor-journey/catalogue')
        assert catalogue.status_code == 200
        assert catalogue.json()['entries'] == [row]
        response = api.get('/api/refactor-journey/evidence/' + row['id'])
        assert response.status_code == 200
        assert response.content == evidence.read_bytes()
        assert response.headers['cache-control'] == 'private, no-store'
        assert response.headers['content-security-policy'] == 'sandbox'
        assert response.headers['x-content-type-options'] == 'nosniff'
        assert response.headers['content-type'].startswith('text/plain')


@pytest.mark.parametrize('principal', [replace(OWNER, id='another-owner'), replace(OWNER, development=False)])
def test_role_or_another_actor_never_opens_owner_archive(tmp_path, monkeypatch, principal):
    path, _, row, payload = index_fixture(tmp_path)
    with client(monkeypatch, path, payload, principal) as api:
        for url in ['/api/refactor-journey/catalogue', '/api/refactor-journey/evidence/' + row['id']]:
            response = api.get(url)
            assert response.status_code in {403, 404}
            assert str(tmp_path) not in response.text


def test_missing_opt_in_keeps_archive_closed(tmp_path, monkeypatch):
    path, _, _, payload = index_fixture(tmp_path)
    with client(monkeypatch, path, payload) as api:
        path.unlink()
        assert api.get('/api/refactor-journey/catalogue').status_code == 404


def test_owner_index_cannot_be_replaced_without_its_approved_digest(tmp_path, monkeypatch):
    path, _, _, payload = index_fixture(tmp_path)
    with client(monkeypatch, path, payload) as api:
        path.write_text(json.dumps({**payload, 'owner_principal_id': 'changed'}))
        assert api.get('/api/refactor-journey/catalogue').status_code == 404


def test_group_readable_owner_index_is_rejected(tmp_path, monkeypatch):
    path, _, _, payload = index_fixture(tmp_path)
    with client(monkeypatch, path, payload) as api:
        path.chmod(0o644)
        assert api.get('/api/refactor-journey/catalogue').status_code == 404


@pytest.mark.parametrize('change', ['same-size', 'growth', 'removed', 'symlink'])
def test_changed_or_replaced_evidence_never_publishes_new_bytes(tmp_path, monkeypatch, change):
    path, evidence, row, payload = index_fixture(tmp_path, b'original')
    with client(monkeypatch, path, payload) as api:
        if change == 'same-size': evidence.write_bytes(b'changed!')
        elif change == 'growth': evidence.write_bytes(b'original plus unreviewed')
        elif change == 'removed': evidence.unlink()
        else:
            other = tmp_path / 'private.log'; other.write_bytes(b'not an admitted source')
            evidence.unlink(); evidence.symlink_to(other)
        response = api.get('/api/refactor-journey/evidence/' + row['id'])
        assert response.status_code in {404, 409}
        assert b'changed!' not in response.content and b'not an admitted source' not in response.content


def test_unknown_ids_and_traversal_are_not_file_selectors(tmp_path, monkeypatch):
    path, _, _, payload = index_fixture(tmp_path)
    with client(monkeypatch, path, payload) as api:
        for identity in ['0' * 64, 'arbitrary-file', '%2e%2e%2fcase.db']:
            assert api.get('/api/refactor-journey/evidence/' + identity).status_code == 404


def test_metadata_only_archive_reference_has_no_body_route(tmp_path, monkeypatch):
    path, _, row, payload = index_fixture(tmp_path)
    row['download_allowed'] = False
    with client(monkeypatch, path, payload) as api:
        assert api.get('/api/refactor-journey/catalogue').status_code == 200
        assert api.get('/api/refactor-journey/evidence/' + row['id']).status_code == 404


@pytest.mark.parametrize('change', ['duplicate', 'forged-id', 'negative-size', 'database-body', 'wrong-schema'])
def test_incomplete_or_unsafe_admission_is_withheld_as_a_whole(tmp_path, monkeypatch, change):
    path, _, row, payload = index_fixture(tmp_path)
    if change == 'duplicate': payload['entries'].append(dict(row))
    elif change == 'forged-id': row['id'] = 'f' * 64
    elif change == 'negative-size': row['bytes'] = -1
    elif change == 'database-body':
        row['path'] = str(tmp_path / 'case.db'); row['id'] = evidence_id(row['path'], row['sha256'])
    else: payload['schema_version'] = 'unreviewed'
    with client(monkeypatch, path, payload) as api:
        assert api.get('/api/refactor-journey/catalogue').status_code == 404
