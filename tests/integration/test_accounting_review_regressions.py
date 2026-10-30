"""Approved accounting corrections: adversarial offline boundary proofs."""
from dataclasses import replace
import io
import json
import sqlite3
from urllib.error import HTTPError

import pytest
from conftest import create_case
from test_accounted_model_service import setup
from saqr.contracts.schemas import RequirementInput
from saqr.model_service.providers import openai_compatible
from saqr.model_service.receipts import AccountingUnavailable, UsageReceipts
from saqr.model_service.service import AccountedModelService, ModelRequest, ModelUnavailable
from saqr.storage.database import json_text
from saqr.storage.model_usage import record_outcome, usage_view, valid_count
from saqr.workflows.agent_conversation import converse
from saqr.workflows.case_flow import CaseFlow


@pytest.mark.parametrize('stage',['oversized','admission','budget'])
def test_verified_local_chat_failures_are_not_live_ai_calls(repository,monkeypatch,stage):
    gateway,request,sends,_=setup(repository,monkeypatch)
    if stage=='oversized':
        requirements=[RequirementInput(key=f'r{i}',label=f'Requirement {i}',value='x'*1400,mandatory=True).model_dump() for i in range(40)]
        repository.database.execute('UPDATE requirement_versions SET requirements_json=? WHERE case_id=?',(json_text(requirements),request.case_id))
    else:
        def broken(*a,**k):raise sqlite3.OperationalError('Offline pre-dispatch fault')
        monkeypatch.setattr('saqr.storage.model_usage.begin_attempt' if stage=='admission' else 'saqr.controls.budget.reserve',broken)
    turn=converse(repository,gateway,request.case_id,'brief',{'message':'Explain the saved requirements','request_key':'local-'+stage})
    view=usage_view(repository,days=0)
    assert sends==[] and turn['status']=='failed' and turn['message']=='Explain the saved requirements'
    assert view['totals']['calls']==view['totals']['unknown']==view['totals']['reported_units']==0
    assert view['coverage']['excluded_local_or_not_sent']==1
    row=repository.database.fetch_one('SELECT * FROM model_calls')
    assert row['dispatch_state']=='not_sent' and row['agent']=='lead' and row['capability']=='brief' and row['task']=='agent_conversation'
    assert row['input_units'] is row['output_units'] is None
    assert turn['model']['not_sent'] and turn['model']['agent']=='lead'


def test_unproven_no_attempt_blocks_without_losing_failed_chat_input(repository,monkeypatch):
    gateway,request,sends,_=setup(repository,monkeypatch)
    def unproven(*a,**k):raise ModelUnavailable('Synthetic unproven outcome',attribution={'input_units':10,'output_units':3})
    monkeypatch.setattr(gateway,'complete',unproven)
    with pytest.raises(AccountingUnavailable,match='no admitted attempt'):
        converse(repository,gateway,request.case_id,'brief',{'message':'Keep this buyer input','request_key':'unproven'})
    turn=repository.database.fetch_one('SELECT * FROM agent_conversations')
    assert turn['status']=='failed' and turn['message']=='Keep this buyer input'
    assert json.loads(turn['model_json'])['input_units']==10
    assert gateway.accounting_blocked and (gateway.receipts.path/'.blocked').exists()
    assert sends==[] and not repository.database.fetch_all('SELECT * FROM model_calls')
    with pytest.raises(AccountingUnavailable):gateway.recover()


@pytest.mark.parametrize('unproven',[False,True])
def test_draft_preserves_failed_input_and_provenance_when_admission_or_guard_fails(repository,monkeypatch,unproven):
    gateway,request,sends,_=setup(repository,monkeypatch)
    if unproven:
        def broken(*a,**k):raise ModelUnavailable('Unproven observation',attribution={'input_units':10,'output_units':3})
        monkeypatch.setattr(gateway,'complete',broken)
    else:
        def broken(*a,**k):raise sqlite3.OperationalError('No model admission')
        monkeypatch.setattr('saqr.storage.model_usage.begin_attempt',broken)
    action=lambda:CaseFlow(repository,model=gateway).generate_draft(request.case_id,{'surface':'brief','request_key':'failed-draft','input_text':'Retain accepted input'})
    if unproven:
        with pytest.raises(AccountingUnavailable):action()
    else:assert action()['status']=='failed'
    row=repository.database.fetch_one('SELECT * FROM generation_drafts')
    metadata=json.loads(row['model_json'])
    assert row['status']=='failed' and row['input_text']=='Retain accepted input' and not row['body']
    assert metadata['execution_owner_id']==gateway.execution_owner_id
    assert sends==[] and usage_view(repository,days=0)['totals']['calls']==0
    assert metadata['input_units']==10 if unproven else metadata['not_sent'] is True


def cleanup_transport(monkeypatch,sends,*,http_error=False):
    payload={'id':'offline-response','model':'resolved-fixture','usage':{'prompt_tokens':10,'completion_tokens':3,'total_tokens':13},'choices':[{'finish_reason':'stop','message':{'content':'{}'}}]}
    class Reply:
        status=200
        headers={'x-request-id':'offline-request'}
        def __enter__(self):return self
        def __exit__(self,*a):raise OSError('Offline cleanup failure')
        def read(self, size=-1):return json.dumps(payload).encode()
    def transport(*a,**k):
        sends.append('offline-send')
        if http_error:
            error=HTTPError('https://offline.invalid',429,'Offline fixture',{'x-request-id':'offline-request'},io.BytesIO(json.dumps(payload).encode()))
            def fail_close():raise OSError('Offline HTTP-error cleanup failure')
            error.close=fail_close
            raise error
        return Reply()
    monkeypatch.setattr(openai_compatible,'urlopen',transport)


@pytest.mark.parametrize('http_error',[False,True])
def test_cleanup_failure_preserves_received_usage_and_replays_once(repository,monkeypatch,http_error):
    gateway,request,sends,_=setup(repository,monkeypatch)
    cleanup_transport(monkeypatch,sends,http_error=http_error)
    with pytest.raises(ModelUnavailable) as failed:gateway.complete(request,operation_key='cleanup')
    row=repository.database.fetch_one('SELECT * FROM model_calls')
    assert len(sends)==1 and row['status']=='failed' and row['usage_receipt_sha256']
    assert (row['input_units'],row['output_units'],row['provider_total_units'])==(10,3,13)
    assert row['http_status']==(429 if http_error else 200)
    assert row['provider_request_id']=='offline-request' and row['provider_response_id']=='offline-response'
    assert failed.value.attribution['attempt_id']==row['id']
    assert failed.value.attribution['input_units']==10
    before=dict(row)
    assert UsageReceipts(repository).recover()==UsageReceipts(repository).recover()==0
    assert before==repository.database.fetch_one('SELECT * FROM model_calls')
    view=usage_view(repository,days=0)
    assert view['totals']['calls']==view['totals']['failed']==1
    assert view['totals']['reported_units']==view['totals']['failed_units']==13
    assert view['totals']['unknown']==0 and len(list(gateway.receipts.path.glob('model_*.json')))==1


@pytest.mark.parametrize('http_error',[False,True])
@pytest.mark.parametrize('fault',['apply','save'])
def test_cleanup_cannot_mask_accounting_fault_or_capture_again(repository,monkeypatch,http_error,fault):
    gateway,request,sends,provider=setup(repository,monkeypatch)
    cleanup_transport(monkeypatch,sends,http_error=http_error)
    calls=[]
    target=gateway.receipts.apply if fault=='apply' else gateway.receipts._atomic_write
    def broken(*a,**k):
        calls.append(1)
        if fault=='save' and a[0].name=='.blocked':
            return target(*a,**k)
        raise sqlite3.OperationalError('Primary accounting fault')
    with monkeypatch.context() as patch:
        patch.setattr(gateway.receipts,'apply' if fault=='apply' else '_atomic_write',broken)
        with pytest.raises(AccountingUnavailable) as failed:gateway.complete(request,operation_key='capture-fault')
    assert failed.value.attribution['input_units']==10 and failed.value.attribution['output_units']==3
    assert len(sends)==1 and gateway.accounting_blocked
    # save failure also attempts the pre-existing blocking-marker write.
    assert len(calls)==(1 if fault=='apply' else 2)
    row=repository.database.fetch_one('SELECT * FROM model_calls')
    assert row['status']=='failed' and (row['input_units'],row['output_units'])==(10,3)
    if fault=='apply':
        restarted=AccountedModelService(repository,provider)
        assert not restarted.accounting_blocked
        assert repository.database.fetch_one('SELECT usage_receipt_sha256 FROM model_calls')['usage_receipt_sha256']
        assert restarted.receipts.recover()==0
    else:assert (gateway.receipts.path/'.blocked').exists()


@pytest.mark.parametrize('damage',['delete','count','request_id','flags'])
def test_full_audit_detects_missing_expected_receipt_or_observation_drift(repository,monkeypatch,damage):
    gateway,request,sends,provider=setup(repository,monkeypatch)
    response=gateway.complete(request,operation_key='audited')
    record_outcome(repository,request.case_id,{'attempt_id':response.attempt_id},'succeeded')
    path=gateway.receipts.path/(response.attempt_id+'.json')
    if damage=='delete':path.unlink()
    elif damage=='count':repository.database.execute('UPDATE model_calls SET input_units=999')
    elif damage=='request_id':repository.database.execute("UPDATE model_calls SET provider_request_id='changed'")
    else:repository.database.execute("UPDATE model_calls SET usage_flags_json='[\"tampered\"]'")
    before=repository.database.fetch_one('SELECT * FROM model_calls')
    raw=path.read_bytes() if path.exists() else None
    restarted=AccountedModelService(repository,provider)
    assert restarted.accounting_blocked
    with pytest.raises(AccountingUnavailable):restarted.complete(request,operation_key='never-resend')
    assert len(sends)==1 and before==repository.database.fetch_one('SELECT * FROM model_calls')
    if raw is not None:assert path.read_bytes()==raw


def test_receipt_audit_preserves_later_workflow_outcome_and_budget_link(repository,monkeypatch):
    gateway,request,sends,_=setup(repository,monkeypatch)
    response=gateway.complete(request,operation_key='later-validation')
    record_outcome(repository,request.case_id,{'attempt_id':response.attempt_id},'failed','Existing quality rejection')
    row=repository.database.fetch_one('SELECT * FROM model_calls')
    assert row['status']=='failed' and row['error']=='task_validation_failed'
    repository.database.execute("UPDATE budget_reservations SET status='uncertain' WHERE id=?",(row['budget_reservation_id'],))
    assert gateway.receipts.recover()==gateway.receipts.recover()==0
    assert row==repository.database.fetch_one('SELECT * FROM model_calls')
    assert repository.database.fetch_one('SELECT status FROM budget_reservations')['status']=='uncertain'
    assert len(sends)==1


def test_completed_aliases_reconcile_filtered_totals_groups_and_pagination(repository,monkeypatch):
    gateway,request,sends,_=setup(repository,monkeypatch)
    for key,status in [('one','succeeded'),('two','completed')]:
        response=gateway.complete(request,operation_key=key)
        record_outcome(repository,request.case_id,{'attempt_id':response.attempt_id},status)
    for alias in ('succeeded','completed'):
        view=usage_view(repository.scoped({request.case_id}),days=0,status=alias,case_id=request.case_id,agent='brief',limit=1)
        assert view['totals']['calls']==view['pagination']['total']==2 and len(view['calls'])==1
        assert view['totals']['reported_units']==26
        assert view['groups']['agent'][0]['input_units']+view['groups']['agent'][0]['output_units']==26
        assert view['groups']['agent'][0]['calls']==2 and view['groups']['case_id'][0]['calls']==2
        assert sum(day['calls'] for day in view['daily'])==2
    assert usage_view(repository,days=0)['totals']['reported_units']==26
    assert len(sends)==2


def test_usage_api_reports_safe_fault_flag_without_auditing_or_sending(client,monkeypatch):
    gateway=client.app.state.flow.model
    def forbidden(*a,**k):raise AssertionError('Usage read must not invoke recovery/provider')
    monkeypatch.setattr(gateway,'recover',forbidden)
    monkeypatch.setattr(gateway,'complete',forbidden)
    assert client.get('/api/model-usage?days=0').json()['coverage']['accounting_blocked'] is False
    gateway._fault=RuntimeError('private-accounting-error-do-not-expose')
    result=client.get('/api/model-usage?days=0')
    assert result.status_code==200 and result.json()['coverage']['accounting_blocked'] is True
    assert 'private-accounting-error' not in result.text
    gateway._fault=None;gateway.receipts.block()
    assert client.get('/api/model-usage?days=0').json()['coverage']['accounting_blocked'] is True


@pytest.mark.parametrize('key',['prompt_tokens','completion_tokens','total_tokens','reasoning_tokens','cached_tokens'])
def test_oversized_usage_component_cannot_poison_new_receipts(repository,monkeypatch,key):
    usage={'prompt_tokens':10,'completion_tokens':3,'total_tokens':13,'completion_tokens_details':{'reasoning_tokens':1},'prompt_tokens_details':{'cached_tokens':2}}
    field={'prompt_tokens':'input_units','completion_tokens':'output_units','total_tokens':'provider_total_units','reasoning_tokens':'reasoning_units','cached_tokens':'cached_input_units'}[key]
    if key=='reasoning_tokens':usage['completion_tokens_details'][key]=2**63
    elif key=='cached_tokens':usage['prompt_tokens_details'][key]=2**63
    else:usage[key]=2**63
    payload={'usage':usage,'choices':[{'finish_reason':'stop','message':{'content':'{}'}}]}
    gateway,request,sends,provider=setup(repository,monkeypatch,payload=payload)
    response=gateway.complete(request,operation_key='invalid-count')
    row=repository.database.fetch_one('SELECT * FROM model_calls')
    assert row[field] is None and 'invalid_'+field in json.loads(row['usage_flags_json'])
    if field!='output_units':assert row['output_units']==3
    if field!='input_units':assert row['input_units']==10
    assert row['usage_receipt_sha256'] and len(sends)==1
    restarted=AccountedModelService(repository,provider)
    assert not restarted.accounting_blocked and restarted.receipts.recover()==0
    assert valid_count((1<<63)-1) and not valid_count(1<<63)


def test_all_saved_chat_preparation_failures_preserve_failed_turn(repository,monkeypatch):
    gateway,request,sends,_=setup(repository,monkeypatch)
    def broken(*a,**k):raise ValueError('Offline context preparation fault')
    monkeypatch.setattr(repository,'get_case_view',broken)
    turn=converse(repository,gateway,request.case_id,'brief',{'message':'Preserve preparation input','request_key':'preparation'})
    assert turn['status']=='failed' and turn['message']=='Preserve preparation input'
    assert turn['model']['not_sent'] and not sends
    assert usage_view(repository,days=0)['totals']['calls']==0


def test_explicit_audit_fault_persists_block_before_another_dispatch(repository,monkeypatch):
    gateway,request,sends,_=setup(repository,monkeypatch)
    response=gateway.complete(request,operation_key='expected-receipt')
    (gateway.receipts.path/(response.attempt_id+'.json')).unlink()
    with pytest.raises(AccountingUnavailable):gateway.receipts.recover()
    assert gateway.accounting_blocked and (gateway.receipts.path/'.blocked').exists()
    with pytest.raises(AccountingUnavailable):gateway.complete(request,operation_key='blocked')
    assert len(sends)==1


@pytest.mark.parametrize('surface',['chat','draft'])
def test_guard_marker_storage_failure_remains_a_runtime_accounting_fault(repository,monkeypatch,surface):
    gateway,request,sends,_=setup(repository,monkeypatch)
    def unproven(*a,**k):raise ModelUnavailable('Unproven fixture',attribution={'input_units':10,'output_units':3})
    def full(*a,**k):raise OSError('Offline marker storage failure')
    monkeypatch.setattr(gateway,'complete',unproven)
    monkeypatch.setattr(UsageReceipts,'block',full)
    with pytest.raises(AccountingUnavailable):
        if surface=='chat':converse(repository,gateway,request.case_id,'brief',{'message':'Retain marker-fault input','request_key':'marker-chat'})
        else:CaseFlow(repository,model=gateway).generate_draft(request.case_id,{'surface':'brief','input_text':'Retain marker-fault input','request_key':'marker-draft'})
    assert gateway.accounting_blocked
    with pytest.raises(AccountingUnavailable):gateway.recover()
    table='agent_conversations' if surface=='chat' else 'generation_drafts'
    row=repository.database.fetch_one('SELECT * FROM '+table)
    assert row['status']=='failed' and json.loads(row['model_json'])['input_units']==10
    assert sends==[] and not repository.database.fetch_all('SELECT * FROM model_calls')



def test_budget_rejection_retains_known_agent_inferred_from_task(repository,monkeypatch):
    gateway,request,sends,_=setup(repository,monkeypatch)
    monkeypatch.delenv('SAQR_MODEL_INPUT_AED_PER_MILLION')
    with pytest.raises(ModelUnavailable) as failed:
        gateway.complete(replace(request,task='brief',agent=None),operation_key='no-pricing')
    assert failed.value.attribution['not_sent'] and failed.value.attribution['agent']=='lead'
    assert sends==[]
