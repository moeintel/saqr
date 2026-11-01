from datetime import UTC, datetime, timedelta
import pytest
from conftest import create_case
from saqr.prototype import PrototypeAllowance


def test_allowance_is_durable_and_cannot_be_rearmed(repository):
    allowance = PrototypeAllowance(repository)
    allowance.arm_once()
    before = allowance.snapshot()
    with pytest.raises(Exception):
        allowance.arm_once()
    assert PrototypeAllowance(repository).snapshot() == before
    with pytest.raises(ValueError):
        allowance.arm_once(limit_aed='11')


def test_zero_cost_pending_attempt_still_blocks(repository):
    allowance = PrototypeAllowance(repository)
    allowance.arm_once()
    repository.database.execute('INSERT INTO prototype_attempts VALUES (?,?,?,?,?,?,?)',
        ('key','case','lead_decision','0',None,'pending',datetime.now(UTC).isoformat()))
    assert allowance.snapshot()['status'] == 'AI request pending'
    assert allowance.snapshot()['pending_requests'] == 1


def test_expiry_and_stop_survive_new_instances(repository):
    allowance = PrototypeAllowance(repository)
    allowance.arm_once()
    repository.database.execute('UPDATE prototype_run SET deadline=?', ((datetime.now(UTC)-timedelta(seconds=1)).isoformat(),))
    assert PrototypeAllowance(repository).snapshot()['status'] == 'Allowance expired'
    allowance.stop()
    assert PrototypeAllowance(repository).snapshot()['status'] == 'Stopped'


def test_recorded_cases_cannot_enter_synthetic_approval(repository):
    case = create_case(repository)
    repository.database.execute("UPDATE cases SET data_label='user_supplied' WHERE id=?", (case,))
    with pytest.raises(ValueError, match='constructed'):
        PrototypeAllowance(repository).approve_synthetic_inputs(case)


def test_global_cap_and_source_change_block_before_native_dispatch(repository, monkeypatch):
    from saqr.prototype import PrototypeModelService
    from saqr.model_service.service import AccountedModelService, ReplayModelService, ModelRequest, ModelUnavailable
    case = create_case(repository)
    allowance = PrototypeAllowance(repository); allowance.arm_once()
    allowance.approve_synthetic_inputs(case)
    model = PrototypeModelService(repository, ReplayModelService({}), allowance)
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','1000')
    monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','1000')
    calls=[]
    monkeypatch.setattr(AccountedModelService,'complete',lambda *a,**kw: calls.append(a))
    request=ModelRequest('decision','Synthetic input',{},case_id=case)
    repository.database.execute('INSERT INTO prototype_attempts VALUES (?,?,?,?,?,?,?)',
        ('spent',case,'decision','9','9','settled',datetime.now(UTC).isoformat()))
    with allowance.validation_scope(), pytest.raises(ModelUnavailable,match='budget'):
        model.complete(request,operation_key='cannot-fit')
    assert calls==[] and allowance.snapshot()['requests']==1
    repository.database.execute("UPDATE cases SET description='Changed unapproved text' WHERE id=?",(case,))
    with allowance.validation_scope(), pytest.raises(ModelUnavailable,match='inputs changed'):
        model.complete(request,operation_key='changed-input')
    assert calls==[] and allowance.snapshot()['requests']==1


def test_unknown_cost_retains_global_reservation(repository, monkeypatch):
    from saqr.prototype import PrototypeModelService
    from saqr.model_service.service import AccountedModelService, ReplayModelService, ModelRequest, ModelUnavailable
    case=create_case(repository); allowance=PrototypeAllowance(repository); allowance.arm_once()
    allowance.approve_synthetic_inputs(case)
    model=PrototypeModelService(repository,ReplayModelService({}),allowance)
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','1')
    monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','1')
    def unknown(*a,**kw): raise ModelUnavailable('Transport failed; usage unknown')
    monkeypatch.setattr(AccountedModelService,'complete',unknown)
    with allowance.validation_scope(), pytest.raises(ModelUnavailable):
        model.complete(ModelRequest('decision','Synthetic input',{},case_id=case),operation_key='uncertain')
    state=PrototypeAllowance(repository).snapshot()
    assert state['status']=='Unsettled request needs review'
    assert state['attempts'][0]['status']=='uncertain'
    assert float(state['reserved_aed'])>0


@pytest.mark.parametrize('input_rate,output_rate', [('0','1'),('1','0'),('0','0'),(None,'1')])
def test_unpriced_validation_never_dispatches_or_records_an_attempt(repository, monkeypatch, input_rate, output_rate):
    from saqr.prototype import PrototypeModelService
    from saqr.model_service.service import AccountedModelService, ReplayModelService, ModelRequest
    case = create_case(repository)
    allowance = PrototypeAllowance(repository); allowance.arm_once()
    allowance.approve_synthetic_inputs(case)
    for key, value in [('SAQR_MODEL_INPUT_AED_PER_MILLION', input_rate),
                       ('SAQR_MODEL_OUTPUT_AED_PER_MILLION', output_rate)]:
        if value is None: monkeypatch.delenv(key, raising=False)
        else: monkeypatch.setenv(key, value)
    calls = []
    monkeypatch.setattr(AccountedModelService, 'complete', lambda *a, **kw: calls.append(a))
    model = PrototypeModelService(repository, ReplayModelService({}), allowance)
    with allowance.validation_scope(), pytest.raises(ValueError, match='price'):
        model.complete(ModelRequest('rfq','Synthetic input',{},case_id=case), operation_key='unpriced')
    assert not calls and allowance.snapshot()['requests'] == 0
