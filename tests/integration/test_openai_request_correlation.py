"""Provider-searchable IDs use existing native attempts; all transport is offline."""
import json
import sqlite3
from dataclasses import replace

import pytest

from saqr.model_service.providers import openai_compatible as transport_module
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.providers.transport import ModelTransportTimeout
from saqr.model_service.service import AccountedModelService, ModelUnavailable
from saqr.storage.database import json_digest, json_text
from test_accounted_model_service import setup


def configured(repository, monkeypatch):
    _, request, _, _ = setup(repository, monkeypatch)
    case = repository.require_case(request.case_id)
    repository.database.execute('UPDATE cases SET mandate_json=? WHERE id=?',
        (json_text({**case['mandate'], 'operating_budget': '1'}), request.case_id))
    for key in ('SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(key, '1')
    provider = OpenAIProvider(base_url='https://api.openai.com', api_key='offline-private-key')
    return AccountedModelService(repository, provider), request, provider


def test_native_id_is_sent_once_and_prepared_audit_binds_unchanged_body_fingerprint(repository, monkeypatch):
    gateway, request, provider = configured(repository, monkeypatch)
    received = []

    class Reply:
        status = 200
        headers = {'x-request-id': 'offline-provider-id'}
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def read(self, size=-1):
            return json.dumps({'id': 'offline-response', 'model': 'offline-revision',
                'usage': {'prompt_tokens': 10, 'completion_tokens': 3},
                'choices': [{'finish_reason': 'stop', 'message': {'content': '{}'}}]}).encode()

    def exchange(wire, **options):
        call = repository.database.fetch_one('SELECT * FROM model_calls')
        audit = repository.database.fetch_one(
            "SELECT * FROM audit_log WHERE event_type='model_request_identity_prepared'")
        assert wire.get_header('X-client-request-id') == call['id']
        assert json.loads(audit['detail_json']) == {
            'attempt_id': call['id'], 'client_request_id': call['id'],
            'request_fingerprint': call['request_fingerprint'],
        }
        body = json.loads(wire.data)
        assert body == provider.request_body(request)
        assert body['store'] is False
        assert call['request_fingerprint'] == json_digest([gateway.binding_id, body])
        assert 'offline-private-key' not in audit['detail_json']
        assert request.prompt not in audit['detail_json']
        received.append(wire)
        return Reply()

    monkeypatch.setattr(transport_module, 'urlopen', exchange)
    response = gateway.complete(request, operation_key='correlated-request')
    assert len(received) == 1
    assert response.attempt_id == received[0].get_header('X-client-request-id')
    with pytest.raises(ModelUnavailable):
        gateway.complete(request, operation_key='correlated-request')
    assert len(received) == 1


def test_before_headers_timeout_preserves_unknown_usage_positive_hold_and_one_attempt(repository, monkeypatch):
    gateway, request, _ = configured(repository, monkeypatch)
    received = []

    def timeout(wire, **options):
        received.append(wire.get_header('X-client-request-id'))
        raise ModelTransportTimeout({'phase': 'waiting_headers'})

    monkeypatch.setattr(transport_module, 'urlopen', timeout)
    with pytest.raises(ModelUnavailable):
        gateway.complete(request, operation_key='timed-out-request')
    call = repository.database.fetch_one('SELECT * FROM model_calls')
    assert received == [call['id']]
    assert call['provider_request_id'] is None and call['provider_response_id'] is None
    assert call['usage_state'] == 'unknown' and call['provider_outcome'] == 'timeout_waiting_headers'
    reservation = repository.database.fetch_one('SELECT * FROM budget_reservations')
    assert reservation['status'] == 'uncertain' and float(reservation['charged_aed']) > 0
    operation = repository.database.fetch_one('SELECT * FROM runtime_operations WHERE attempt_id=?', (call['id'],))
    assert operation['state'] == 'uncertain'
    with pytest.raises(ModelUnavailable):
        gateway.complete(request, operation_key='timed-out-request')
    assert received == [call['id']]
    assert repository.database.fetch_one('SELECT * FROM budget_reservations') == reservation


def test_identity_audit_failure_prevents_transport_and_records_proven_unsent_zero_usage(repository, monkeypatch):
    gateway, request, _ = configured(repository, monkeypatch)
    original_audit = repository._audit

    def fail_identity(connection, case, actor, event, detail):
        if event == 'model_request_identity_prepared':
            raise sqlite3.OperationalError('Authored audit write failure')
        return original_audit(connection, case, actor, event, detail)

    monkeypatch.setattr(repository, '_audit', fail_identity)
    monkeypatch.setattr(transport_module, 'urlopen', lambda *a, **k: pytest.fail('Transport must remain unsent'))
    with pytest.raises(ModelUnavailable, match='request identity'):
        gateway.complete(request, operation_key='identity-write-failed')
    call = repository.database.fetch_one('SELECT * FROM model_calls')
    assert call['dispatch_state'] == 'not_sent'
    assert call['input_units'] == call['output_units'] == 0
    assert repository.database.fetch_one('SELECT * FROM budget_reservations')['charged_aed'] == '0'


def test_generic_provider_does_not_emit_openai_identity_audit(repository, monkeypatch):
    gateway, request, sent, _ = setup(repository, monkeypatch)
    original = transport_module.urlopen
    def exchange(wire, **options):
        assert wire.get_header('X-client-request-id') is None
        return original(wire, **options)
    monkeypatch.setattr(transport_module, 'urlopen', exchange)
    gateway.complete(request, operation_key='unchanged-generic-provider')
    assert len(sent) == 1
    assert repository.database.fetch_one(
        "SELECT count(*) n FROM audit_log WHERE event_type='model_request_identity_prepared'")['n'] == 0


@pytest.mark.parametrize('change', ['revoked', 'expired'])
def test_original_permission_lost_after_identity_preparation_still_prevents_send(repository, monkeypatch, change):
    from saqr.controls.access import AccessService
    from saqr.controls.provider_data import ProviderDataPermissions
    gateway, request, _ = configured(repository, monkeypatch)
    repository.database.execute("UPDATE cases SET data_label='recorded' WHERE id=?", (request.case_id,))
    actor = AccessService(repository.database).ensure_development_principal().id
    request = replace(request, requested_by=actor)
    approval = ProviderDataPermissions(repository).approve(case_id=request.case_id,
        provider_binding=gateway.binding_id, tasks=[request.task], approved_by=actor,
        reason='Constructed offline permission-race test; no real provider or private source data.',
        terms_confirmed=True, hours=1)
    original = repository._audit

    def withdraw_at_preparation(connection, case, principal, event, detail):
        original(connection, case, principal, event, detail)
        if event == 'model_request_identity_prepared':
            field = 'revoked_at' if change == 'revoked' else 'expires_at'
            connection.execute(f'UPDATE provider_data_approvals SET {field}=? WHERE id=?',
                ('2000-01-01T00:00:00+00:00', approval['id']))

    monkeypatch.setattr(repository, '_audit', withdraw_at_preparation)
    monkeypatch.setattr(transport_module, 'urlopen', lambda *a, **k: pytest.fail('Lost permission must prevent transport'))
    with pytest.raises(ModelUnavailable, match='permission'):
        gateway.complete(request, operation_key='late-permission-' + change)
    call = repository.database.fetch_one('SELECT * FROM model_calls')
    assert call['dispatch_state'] == 'not_sent' and call['input_units'] == call['output_units'] == 0
    assert repository.database.fetch_one('SELECT * FROM budget_reservations')['charged_aed'] == '0'
    assert repository.database.fetch_one(
        "SELECT count(*) n FROM audit_log WHERE event_type='model_request_identity_prepared'")['n'] == 1
    with pytest.raises(ModelUnavailable):
        gateway.complete(request, operation_key='late-permission-' + change)
    assert repository.database.fetch_one('SELECT count(*) n FROM model_calls')['n'] == 1


@pytest.mark.parametrize('ident', ['model_not-native', 'model_123\r\nInjected: value', '', 3])
def test_invalid_native_identity_is_rejected_before_transport(repository, monkeypatch, ident):
    _, request, provider = configured(repository, monkeypatch)
    monkeypatch.setattr(transport_module, 'urlopen', lambda *a, **k: pytest.fail('Invalid identity must remain unsent'))
    with pytest.raises(ModelUnavailable, match='Invalid native request identity') as failed:
        provider._complete(request, capture_usage=lambda *a, **k: None, attempt_id=ident)
    assert failed.value.attribution['not_sent'] is True
