"""Confirmed workspace selection must preserve native custody and use one engine."""
import json
import os
import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from saqr.api.local_workspace import LocalBuyerPolicy, create_local_workspace
from saqr.controls.local_workspace import ACTOR, SELECTION, buyer_case, credential_from_env
from saqr.model_service.local_workspace import BuyerModel
from saqr.controls.operations import RuntimeControl
from saqr.model_service.service import AccountedModelService, ModelRequest, ModelUnavailable
from test_goal_first_intake import create, enable


def test_buyer_policy_keeps_native_access_origin_and_send_boundaries(client):
    enable(client)
    case = create(client)['id']
    db = client.app.state.database
    client.app.state.local_workspace_policy = LocalBuyerPolicy(db, operator_token='private-test-token',
        fixture_case=case, review_message='message_fixture')
    assert buyer_case(db, case)
    for host in ('localhost:4310', '127.0.0.1:4310'):
        with TestClient(client.app, base_url='http://' + host) as browser:
            headers = {'origin': 'http://' + host}
            assert browser.get(f'/api/cases/{case}').status_code == 200
            # Native validation receives allowed work; it is not the local boundary's 403.
            assert browser.post(f'/api/cases/{case}/compare', json={}, headers=headers).status_code != 403
            assert browser.post(f'/api/cases/{case}/compare', json={},
                                headers={'origin': 'http://outside.example'}).status_code == 403
            response = browser.post(f'/api/cases/{case}/messages', json={},
                headers={**headers, 'x-saqr-trial-operator': 'private-test-token'})
            assert response.status_code == 403
            assert response.json()['detail'] == 'Supplier sending is disabled.'
            assert browser.post('/api/fixtures/robot-arm', headers=headers).status_code == 403
            # A revoked case fails native access before the local policy reads its ownership.
            client.app.state.access.revoke_case(ACTOR, case)
            assert browser.get(f'/api/cases/{case}').status_code == 403
            client.app.state.access.grant_case(ACTOR, case, 'owner', granted_by=ACTOR)


def test_buyer_model_does_not_widen_provider_case_or_capability_access(client, monkeypatch):
    from saqr.model_service.providers.openai import OpenAIProvider
    from saqr.workflows.specialist_chat import PROMPT_VERSION
    enable(client)
    case = create(client)['id']
    model = BuyerModel(client.app.state.repository,
        OpenAIProvider(base_url='https://api.openai.com', api_key='isolated-test'))
    calls = []
    monkeypatch.setattr(AccountedModelService, 'complete', lambda self, request, **kw: calls.append(request) or 'native')
    assert model.execution_blocker(case_id=case, task='research_plan') is None
    assert model.execution_blocker(case_id=case, task='send_message') == 'session_inputs_changed'
    assert model.execution_blocker(case_id='case_0000000000000000', task='research_plan')
    allowed = ModelRequest(task='agent_conversation', prompt='', response_schema={},
        case_id=case, capability='brief', requested_by=ACTOR)
    assert model.complete(allowed, operation_key='test') == 'native'
    standalone = ModelRequest(task='agent_conversation', prompt='', response_schema={},
        prompt_version=PROMPT_VERSION, requested_by=ACTOR)
    assert model.complete(standalone, operation_key='test-standalone') == 'native'
    forbidden = ModelRequest(task='agent_conversation', prompt='', response_schema={},
        case_id=case, capability='outreach', requested_by=ACTOR)
    with pytest.raises(ModelUnavailable):
        model.complete(forbidden, operation_key='test-forbidden')
    extraction = ModelRequest(task='commercial_extraction', agent='commercial_intelligence',
        capability='comparison', prompt='Synthetic quotation only', response_schema={},
        case_id=case, requested_by=ACTOR)
    assert model.complete(extraction, operation_key='test-extraction') == 'native'
    review = ModelRequest(task='commercial_review', agent='commercial_intelligence',
        capability='comparison', prompt='Synthetic quotation only', response_schema={},
        case_id=case, requested_by=ACTOR)
    assert model.execution_blocker(case_id=case, task='commercial_review') is None
    assert model.complete(review, operation_key='test-table-review') == 'native'
    assert model.execution_blocker(case_id='case_0000000000000000', task='commercial_extraction')
    assert len(calls) == 4


def test_buyer_document_routes_keep_origin_ownership_and_send_boundaries(client):
    enable(client)
    case = create(client)['id']
    fixture = client.post('/api/demo').json()['id']
    db = client.app.state.database
    client.app.state.local_workspace_policy = LocalBuyerPolicy(db, operator_token='private-test-token',
        fixture_case=fixture, review_message='message_fixture')
    with TestClient(client.app, base_url='http://localhost:4310') as browser:
        headers = {'origin': 'http://localhost:4310', 'X-Saqr-Money-Contract': 'decimal-v1'}
        upload = browser.post(f'/api/cases/{case}/documents', headers=headers,
            files={'file': ('synthetic-copy.txt', b'Synthetic quotation copy only.', 'text/plain')})
        assert upload.status_code == 201, upload.text
        analysis = f'/api/cases/{case}/agents/commercial_intelligence/analyses'
        assert browser.post(analysis, json={}, headers=headers).json()['code'] == 'goal_action_blocked'
        finalize = f'/api/cases/{case}/working-brief/inputs/finalize'
        for path in [f'/api/cases/{case}/documents', analysis, finalize]:
            assert browser.post(path, json={}, headers={**headers, 'origin': 'http://outside.example'}).status_code == 403
        for suffix in ['documents', 'agents/commercial_intelligence/analyses', 'working-brief/inputs/finalize']:
            assert browser.post(f'/api/cases/{fixture}/{suffix}', json={}, headers=headers).status_code == 403
        assert browser.post(f'/api/cases/{case}/agents/lead/analyses', json={}, headers=headers).status_code == 403
        assert browser.post(f'/api/cases/{case}/messages', json={}, headers=headers).status_code == 403
    assert db.fetch_all('SELECT * FROM model_calls') == []


@pytest.mark.parametrize('characters', [1809, 18256, 52902])
def test_buyer_commercial_analysis_receives_complete_text(client, characters):
    from saqr.model_service.service import ReplayModelService
    from saqr.storage.database import read_json
    enable(client)
    case = create(client)['id']
    prefix = 'Synthetic quotation text.\n'
    clause = 'Delivery within 42 days after order receipt.'
    text = prefix + 'x' * (characters - len(prefix) - len(clause) - 1) + '\n' + clause
    requests = []
    offer = {'conditions': [{'kind': 'delivery', 'text': clause, 'trigger': 'order receipt',
                            'source': {'page': 1, 'excerpt': clause}}]}
    class RecordingReplay(ReplayModelService):
        def complete(self, request):
            requests.append(request)
            return super().complete(request)
    repository = client.app.state.repository
    client.app.state.flow.model = AccountedModelService(repository,
        RecordingReplay({'commercial_extraction': offer}))
    client.app.state.local_workspace_policy = LocalBuyerPolicy(repository.database,
        operator_token='private-test-token', fixture_case=case, review_message='message_fixture')
    with TestClient(client.app, base_url='http://localhost:4310') as browser:
        headers = {'origin': 'http://localhost:4310', 'X-Saqr-Money-Contract': 'decimal-v1'}
        supplier = browser.post(f'/api/cases/{case}/suppliers',
            json={'name': 'Synthetic comparison supplier'}, headers=headers)
        assert supplier.status_code == 201, supplier.text
        supplier_id = supplier.json()['id']
        upload = browser.post(f'/api/cases/{case}/documents',
            params={'agent': 'commercial_intelligence', 'capability': 'comparison',
                    'supplier_id': supplier_id}, headers=headers,
            files={'file': ('synthetic-recovered-copy.txt', text.encode(), 'text/plain')})
        assert upload.status_code == 201, upload.text
        saved = repository.database.fetch_one('SELECT * FROM documents WHERE id=?', (upload.json()['id'],))
        assert saved['extracted_text'] == text
        assert read_json(saved['pages_json'])[0]['text'] == text
        endpoint = f'/api/cases/{case}/agents/commercial_intelligence/analyses'
        analysis_payload = {'document_id': saved['id'], 'supplier_id': supplier_id,
                            'request_key': 'full-text-analysis'}
        blocked = browser.post(endpoint, json=analysis_payload, headers=headers)
        assert blocked.status_code == 409 and blocked.json()['code'] == 'goal_action_blocked'
        assert requests == []
        state = browser.get(f'/api/cases/{case}/working-brief').json()
        settlement = {'request_key': 'settle-full-text', 'expected_draft_version': state['draft_version'],
                      'expected_input_version': state['input_version'], 'document_ids': [saved['id']]}
        stale = browser.post(f'/api/cases/{case}/working-brief/inputs/finalize', headers=headers,
            json={**settlement, 'expected_input_version': state['input_version'] - 1})
        assert stale.status_code == 409
        settled = browser.post(f'/api/cases/{case}/working-brief/inputs/finalize',
            json=settlement, headers=headers)
        assert settled.status_code == 200, settled.text
        assert requests == []
        result = browser.post(endpoint, json=analysis_payload, headers=headers)
        assert result.status_code == 201, result.text
        assert len(requests) == 1
        supplied = json.loads(requests[0].prompt.split('\n', 1)[1])['source_pages']
        assert len(supplied) == 1 and supplied[0]['text'] == text
        assert result.json()['body']['offer']['conditions'][0]['trigger'] == 'order receipt'
        assert result.json()['body']['assessment']['commercial_action'] == 'HOLD'
        assert result.json()['model']['provider'] == 'development_replay'
        repeated = browser.post(endpoint, json=analysis_payload, headers=headers)
        assert repeated.status_code == 201 and repeated.json()['id'] == result.json()['id']
        assert len(requests) == 1


@pytest.mark.parametrize('task', ['commercial_extraction', 'commercial_review'])
@pytest.mark.parametrize('missing_gate', ['source_permission', 'case_budget'])
def test_buyer_commercial_extraction_keeps_native_permission_and_budget_gates(client, monkeypatch, missing_gate, task):
    from saqr.controls.provider_data import ProviderDataPermissions
    from saqr.model_service.providers.openai import OpenAIProvider
    enable(client)
    case = create(client)['id']
    repository = client.app.state.repository
    for key in ['SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION']:
        monkeypatch.setenv(key, '1')
    model = BuyerModel(repository, OpenAIProvider(base_url='https://api.openai.com', api_key='isolated-test'))
    request = ModelRequest(task=task, agent='commercial_intelligence',
        capability='comparison', case_id=case, requested_by=ACTOR,
        prompt='Synthetic quotation only', response_schema={}, max_output_tokens=100)
    if missing_gate == 'case_budget':
        ProviderDataPermissions(repository).approve(case_id=case, provider_binding=model.binding_id,
            tasks=[task], approved_by=ACTOR, terms_confirmed=True, hours=1,
            reason='Synthetic isolated test permission only; no source or live provider dispatch.')
    error = 'No current permission' if missing_gate == 'source_permission' else 'operating budget'
    with pytest.raises(ModelUnavailable, match=error) as failure:
        model.complete(request, operation_key='blocked-commercial-extraction')
    assert failure.value.attribution.get('not_sent') is True
    assert repository.database.fetch_all('SELECT * FROM model_calls') == []
    assert repository.database.fetch_all('SELECT * FROM budget_reservations') == []


def test_credentials_are_existing_private_files_never_shell_commands(tmp_path):
    path = tmp_path / 'existing.env'
    path.write_text("OPENAI_API_KEY='literal-$(do-not-execute)' # comment\n")
    path.chmod(0o600)
    assert credential_from_env(path, 'OPENAI_API_KEY') == 'literal-$(do-not-execute)'
    path.chmod(0o644)
    with pytest.raises(ValueError, match='owner-only'):
        credential_from_env(path, 'OPENAI_API_KEY')
    path.chmod(0o600)
    link = tmp_path / 'link'
    link.symlink_to(path)
    with pytest.raises(OSError):
        credential_from_env(link, 'OPENAI_API_KEY')
    path.write_text('OPENAI_API_KEY=one\nOPENAI_API_KEY=two\n')
    with pytest.raises(ValueError, match='exactly once'):
        credential_from_env(path, 'OPENAI_API_KEY')


def test_selected_workspace_refuses_missing_store_and_background_workers(tmp_path, monkeypatch):
    profile = tmp_path / 'workspace.json'
    profile.write_text(json.dumps({'version': 1, 'model': {'enabled': False}}))
    profile.chmod(0o600)
    with pytest.raises(ValueError, match='database is missing'):
        create_local_workspace(tmp_path)
    assert not (tmp_path / 'case.db').exists()
    monkeypatch.setenv(SELECTION, str(tmp_path))
    from saqr.worker import _open_flow, _run
    for start in (_open_flow, _run):
        with pytest.raises(RuntimeError, match='workers are disabled'):
            start()


def test_factory_uses_selected_case_index_and_editable_ui_without_rearming(client, tmp_path, monkeypatch):
    from saqr.workflows.case_flow import CaseFlow
    enable(client)
    buyer = create(client)['id']
    fixture = CaseFlow(client.app.state.repository).create_development_scenario()
    db = client.app.state.database
    supplier = db.fetch_one('SELECT id FROM suppliers WHERE case_id=? LIMIT 1', (fixture,))
    db.execute('INSERT INTO messages (id,case_id,supplier_id,direction,subject,body,status,dedupe_key,created_at) '
               'VALUES (?,?,?,?,?,?,?,?,?)',
        ('message_review_fixture', fixture, supplier['id'], 'inbound', 'Isolated review',
         'Fictional supplier reply', 'received', 'r6-falcon-sdk-followup-buyer-review-2026-11-14',
         '2026-11-20T00:00:00+00:00'))
    runtime = RuntimeControl(db)
    runtime.set_draining(actor=ACTOR, reason='Isolated restoration fixture',
                         expected_version=runtime.control()['version'])
    directory = tmp_path / 'selected'
    directory.mkdir(mode=0o700)
    public_key = directory / 'existing-public-search-key'
    public_key.write_text('isolated-test-key')
    public_key.chmod(0o600)
    for name, value in [('workspace.json', json.dumps({'version': 1, 'model': {'enabled': False},
                                                      'tavily_key_file': str(public_key)})),
                         ('case-id', fixture), ('operator-token', 'isolated-operator-token')]:
        path = directory / name
        path.write_text(value)
        path.chmod(0o600)
    with sqlite3.connect(db.path) as old, sqlite3.connect(directory / 'case.db') as new:
        old.backup(new)
    preserved = ('cases', 'sourcing_create_requests', 'operating_config_versions', 'authority_versions',
                 'model_calls', 'research_actions', 'runtime_control')
    def rows(database):
        return {name: [dict(row) for row in database.fetch_all(f'SELECT * FROM {name} ORDER BY rowid')]
                for name in preserved}
    before = rows(db)
    monkeypatch.setenv('SAQR_WEB_PATH', str(tmp_path / 'wrong-old-build'))
    monkeypatch.setenv('SAQR_TAVILY_API_KEY_FILE', 'wrong-old-key-reference')
    from saqr.api import app as api_module
    native_factory = api_module.create_app
    def observe_factory(**kwargs):
        assert os.environ['SAQR_TAVILY_API_KEY_FILE'] == str(public_key)
        return native_factory(**kwargs)
    monkeypatch.setattr(api_module, 'create_app', observe_factory)
    app = create_local_workspace(directory)
    assert app.state.database.path == directory / 'case.db'
    assert app.state.local_research_available(buyer)
    assert not app.state.local_research_available(fixture)
    assert app.state.flow.search.index.database.path == directory / 'case.db'
    assert rows(app.state.database) == before
    for host in ('localhost:4310', '127.0.0.1:4310'):
        with TestClient(app, base_url='http://' + host) as browser:
            assert browser.get(f'/api/cases/{buyer}').json()['id'] == buyer
            assert browser.get('/src/agents/roles.js').content == (
                Path(__file__).parents[2] / 'web/src/agents/roles.js').read_bytes()
            assert browser.get('/api/settings/runtime-control').json()['state'] == 'draining'
    assert rows(app.state.database) == before
    # The normal native pause/resume button needs no hidden launcher header.
    with TestClient(app, base_url='http://localhost:4310') as browser:
        headers = {'origin': 'http://localhost:4310'}
        control = browser.get('/api/settings/runtime-control').json()
        response = browser.post('/api/settings/runtime-control/resume', headers=headers,
            json={'expected_version': control['version'], 'reason': 'Explicit isolated owner resume'})
        assert response.status_code == 200, response.text
        assert response.json()['state'] == 'accepting'
        assert browser.post(f'/api/cases/{buyer}/messages', headers=headers, json={}).status_code == 403
        assert browser.post('/api/settings/runtime-control/drain', headers=headers,
            json={'expected_version': response.json()['version'], 'reason': 'Explicit isolated owner pause'}).status_code == 200
        # Configuration-policy changes retain the original operator boundary.
        assert browser.post('/api/settings/runtime-control/policy', headers=headers, json={}).status_code == 403
