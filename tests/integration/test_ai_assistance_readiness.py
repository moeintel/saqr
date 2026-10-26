"""No real data, provider calls or permissions: exercise the full setup boundary."""
from datetime import UTC, datetime, timedelta

import pytest

from conftest import create_case
from saqr.controls.operations import RuntimeControl, acting_as
from saqr.controls.provider_data import ProviderDataPermissions
from saqr.model_service.readiness import AssistanceBlocked, assistance_status
from saqr.model_service.service import AccountedModelService, ModelUnavailable
from saqr.workflows.agent_conversation import converse
from test_course_runtime_controls import owner
from test_shared_budget import PaidFixture, mandate, request


@pytest.fixture
def setup(repository, monkeypatch):
    case = create_case(repository)
    actor = owner(repository, case)
    repository.database.execute("UPDATE cases SET data_label='recorded' WHERE id=?", (case,))
    mandate(repository, case, '1')
    provider = PaidFixture()
    model = AccountedModelService(repository, provider)
    RuntimeControl(repository.database).control()
    for key in ('SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(key, '1')
    return case, actor, model, provider


def approve(repository, case, actor, model, **changes):
    review = assistance_status(repository, model, case, actor=actor)['permission_review']
    return ProviderDataPermissions(repository).approve(case_id=case, provider_binding=model.binding_id,
        tasks=['agent_conversation'], approved_by=actor, terms_confirmed=True,
        reason='Constructed records only, reviewed receiving service terms and purpose for isolated testing.',
        expected_source_digest=review['source_digest'], expected_provider_binding=review['provider_binding'], **changes)


def codes(status):
    return {b['code'] for b in status['blockers']}


def test_read_reports_all_setup_blocks_without_side_effects(repository, setup, monkeypatch):
    case, actor, model, provider = setup
    monkeypatch.delenv('SAQR_MODEL_INPUT_AED_PER_MILLION')
    mandate(repository, case, '0')
    runtime = RuntimeControl(repository.database)
    runtime.set_draining(actor=actor, expected_version=runtime.snapshot()['version'], reason='Read-only isolated setup check')
    before = repository.database.fetch_all('SELECT * FROM runtime_control')
    status = assistance_status(repository, model, case, actor=actor)
    assert not status['can_send']
    assert {'dispatch_paused', 'model_pricing', 'provider_permission'} <= codes(status)
    assert status['permission_review']['can_approve']
    assert 'SAQR_MODEL_' not in str(status)
    assert status['remote_availability'] == 'not_checked'
    assert provider.calls == 0
    for table in ('model_calls', 'budget_reservations', 'agent_conversations', 'provider_data_approvals'):
        assert repository.database.fetch_all(f'SELECT * FROM {table}') == []
    assert repository.database.fetch_all('SELECT * FROM runtime_control') == before


def test_blocked_submit_does_not_use_a_turn_or_key_and_fixed_setup_can_send(repository, setup):
    case, actor, model, provider = setup
    payload = {'message': 'Explain the current brief', 'request_key': 'same-draft'}
    with acting_as(actor):
        for _ in range(2):
            with pytest.raises(AssistanceBlocked):
                converse(repository, model, case, 'brief', payload)
    assert not repository.database.fetch_all('SELECT * FROM agent_conversations')
    assert not repository.database.fetch_all('SELECT * FROM model_calls')
    assert not repository.database.fetch_all('SELECT * FROM budget_reservations')
    assert provider.calls == 0
    approve(repository, case, actor, model)
    with acting_as(actor):
        turn = converse(repository, model, case, 'brief', payload)
        assert turn['status'] == 'succeeded'
        assert converse(repository, model, case, 'brief', payload)['id'] == turn['id']
    assert provider.calls == 1
    runtime = RuntimeControl(repository.database)
    runtime.set_draining(actor=actor, expected_version=runtime.snapshot()['version'], reason='Retain prior reply while paused')
    with acting_as(actor):
        assert converse(repository, model, case, 'brief', payload)['id'] == turn['id']
    assert provider.calls == 1


def test_permission_expiry_changed_data_and_stale_review_remain_blocked(repository, setup):
    case, actor, model, provider = setup
    review = assistance_status(repository, model, case, actor=actor)['permission_review']
    approval = approve(repository, case, actor, model)
    assert assistance_status(repository, model, case, actor=actor)['can_send']
    assert 'provider_permission' in codes(assistance_status(repository, model, case, actor=actor, task='research_intake'))
    repository.database.execute('UPDATE provider_data_approvals SET expires_at=? WHERE id=?',
        ((datetime.now(UTC)-timedelta(seconds=1)).isoformat(), approval['id']))
    assert 'provider_permission' in codes(assistance_status(repository, model, case, actor=actor))
    approve(repository, case, actor, model)
    repository.database.execute("UPDATE cases SET description='Changed source data' WHERE id=?", (case,))
    assert 'provider_permission' in codes(assistance_status(repository, model, case, actor=actor))
    with pytest.raises(ValueError, match='changed'):
        ProviderDataPermissions(repository).approve(case_id=case, provider_binding=model.binding_id,
            tasks=['agent_conversation'], approved_by=actor, terms_confirmed=True,
            reason='Constructed data and receiving service terms reviewed for isolated testing.',
            expected_source_digest=review['source_digest'], expected_provider_binding=review['provider_binding'])
    assert provider.calls == 0


def test_exact_request_price_and_rolling_allowance_checked_before_turn(repository, setup):
    case, actor, model, provider = setup
    approve(repository, case, actor, model)
    # A positive balance is still too small for the complete bounded prompt.
    mandate(repository, case, '0.000001')
    approve(repository, case, actor, model)
    with acting_as(actor), pytest.raises(AssistanceBlocked) as error:
        converse(repository, model, case, 'brief', {'message': 'Explain my request', 'request_key': 'too-small'})
    assert 'case_budget' in codes(error.value.status)
    mandate(repository, case, '1');approve(repository, case, actor, model)
    runtime = RuntimeControl(repository.database)
    policy=runtime.snapshot()['policy'];policy['buyer_calls_24h']=1
    runtime.configure(policy, actor=actor, expected_version=runtime.snapshot()['version'], reason='One isolated model request limit')
    with acting_as(actor):
        assert converse(repository, model, case, 'brief', {'message':'Explain my request','request_key':'first'})['status']=='succeeded'
        with pytest.raises(AssistanceBlocked) as error:
            converse(repository, model, case, 'brief', {'message':'Another question','request_key':'limited'})
    assert 'capacity' in codes(error.value.status)
    assert provider.calls == 1
    assert len(repository.database.fetch_all('SELECT * FROM agent_conversations')) == 1


def test_missing_price_has_specific_error_and_no_dispatch(repository, setup, monkeypatch):
    case, actor, model, provider = setup
    approve(repository, case, actor, model)
    monkeypatch.delenv('SAQR_MODEL_INPUT_AED_PER_MILLION')
    with acting_as(actor), pytest.raises(ModelUnavailable, match='prices need setup') as error:
        model.complete(request(case), operation_key='pricing')
    assert error.value.attribution['not_sent'] is True
    assert 'SAQR_MODEL_' not in str(error.value)
    assert provider.calls == 0


def test_case_get_returns_setup_and_blocked_post_returns_actionable_status(client, monkeypatch):
    repository=client.app.state.repository
    case=client.post('/api/demo').json()['id']
    provider=PaidFixture();client.app.state.flow.model=AccountedModelService(repository,provider)
    monkeypatch.delenv('SAQR_MODEL_INPUT_AED_PER_MILLION', raising=False)
    response=client.get(f'/api/cases/{case}')
    assert response.status_code==200
    assert 'model_pricing' in codes(response.json()['ai_assistance'])
    response=client.post(f'/api/cases/{case}/agents/brief/conversation',json={'message':'A test question','request_key':'blocked-request'})
    assert response.status_code==409
    assert response.json()['code']=='ai_setup_required'
    assert 'model_pricing' in codes(response.json()['ai_assistance'])
    assert provider.calls==0


def test_review_never_grants_a_viewer_data_owner_authority(repository, setup):
    from saqr.controls.access import AccessService
    case, actor, model, provider = setup
    access=AccessService(repository.database)
    viewer=access.upsert_oidc_principal(issuer='urn:test',subject='viewer',display_name='Fixture viewer',email=None)
    access.assign_role(viewer.id,'reviewer',assigned_by=actor)
    access.grant_case(viewer.id,case,'view',granted_by=actor)
    status=assistance_status(repository,model,case,actor=viewer.id)
    assert 'case_access' in codes(status)
    assert not status['permission_review']['can_approve']
    with pytest.raises(PermissionError):
        approve(repository,case,viewer.id,model)
    assert provider.calls==0
    assert repository.database.fetch_all('SELECT * FROM provider_data_approvals')==[]


def test_changed_provider_and_unavailable_checks_fail_closed(repository, setup, monkeypatch):
    case, actor, model, provider = setup
    review=assistance_status(repository,model,case,actor=actor)['permission_review']
    model.binding_id='f'*64
    with pytest.raises(ValueError,match='changed'):
        ProviderDataPermissions(repository).approve(case_id=case,provider_binding=model.binding_id,
            tasks=['agent_conversation'],approved_by=actor,terms_confirmed=True,
            reason='Constructed case and receiving service reviewed for this test.',
            expected_source_digest=review['source_digest'],expected_provider_binding=review['provider_binding'])
    def unavailable(*args,**kwargs):raise OSError('Isolated inspection failure')
    monkeypatch.setattr('saqr.model_service.readiness.configured_prices',unavailable)
    status=assistance_status(repository,model,case,actor=actor)
    assert codes(status)=={'checks_unavailable'} and not status['can_send']
    with acting_as(actor),pytest.raises(AssistanceBlocked):
        converse(repository,model,case,'brief',{'message':'Keep this request','request_key':'unavailable-check'})
    assert not repository.database.fetch_all('SELECT * FROM agent_conversations')
    assert provider.calls==0


@pytest.mark.parametrize('price',['','-1','NaN','Infinity','unknown'])
def test_invalid_price_is_not_treated_as_free(repository, setup, monkeypatch, price):
    case, actor, model, provider = setup
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION',price)
    status=assistance_status(repository,model,case,actor=actor)
    assert 'model_pricing' in codes(status) and not status['can_send']
    assert provider.calls==0
