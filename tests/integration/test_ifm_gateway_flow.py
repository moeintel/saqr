"""Native offline gateways and worker guards. No supplier quality claim/network."""
from copy import deepcopy
from datetime import datetime,UTC,timedelta
from dataclasses import replace
import hashlib, json
import pytest
from saqr.model_service.service import AccountedModelService, ModelUnavailable
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.providers.transport import ModelTransportTimeout
from saqr.storage.database import read_json, json_text
from saqr.workflows import research_methods
from saqr.workflows.research_authorization import guard
from saqr.workflows.embedding_build import EmbeddingBuilds
from test_accounted_model_service import setup
from test_evidence_correction import setup_flow
from test_hybrid_retrieval import hybrid, OWNER
from test_ifm_draft_latency_flow import configured
from test_research_review import save_state


def test_routing_is_bound_in_native_accounting_and_legacy_none_fingerprint_stays_exact(repository,monkeypatch):
    _,request,sends,_=setup(repository,monkeypatch)
    provider=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    model=AccountedModelService(repository,provider)
    request=replace(request,task='research_plan',agent='supplier_intelligence',capability='research')
    for i,session in enumerate([None,'a'*64,'a'*64,'b'*64]):
        model.complete(replace(request,session_id=session),operation_key='route-'+str(i))
    rows=repository.database.fetch_all('SELECT * FROM model_calls ORDER BY rowid')
    old=hashlib.sha256(json_text([model.binding_id,provider.request_body(request)]).encode()).hexdigest()
    assert rows[0]['request_fingerprint']==old
    assert rows[1]['request_fingerprint']==rows[2]['request_fingerprint']
    assert len({rows[i]['request_fingerprint'] for i in (0,1,3)})==3
    assert len(sends)==4 and all('session_id' not in body for body in sends)
    assert all('Private prompt' not in f.read_text() for f in model.receipts.path.glob('model_*.json'))


def test_native_draft_gets_an_opaque_run_identity_and_low_effort_without_a_retry(hybrid,repository,monkeypatch):
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','0');monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','0')
    case,flow,_=setup_flow(hybrid,repository)
    provider=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    flow.model=provider
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','0');monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','0')
    seen=[]
    def stop(request,**kw):
        seen.append(request)
        raise ModelUnavailable('Authored no-send stop',attribution={'not_sent':True})
    monkeypatch.setattr(provider,'_complete',stop)
    state=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
    # The live-shaped draft now reserves a180-second complete review as well.
    state['deadline']=(datetime.now(UTC)+timedelta(seconds=900)).isoformat();state['remaining_seconds']=900
    state['limits']['max_model_units']=state['limits']['max_requests']*flow.model_units_per_request
    save_state(repository,case,state)
    before=flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))
    authorization=read_json(before['state_json'])['unified']['authorization_hash']
    result=flow.drive(case)
    assert len(seen)==1,result['reason']
    assert seen[0].session_id==hashlib.sha256(('saqr-ifm-run:'+authorization).encode()).hexdigest()
    assert seen[0].reasoning_effort=='low' and seen[0].timeout_seconds==180
    assert case not in seen[0].session_id and len(seen[0].session_id)==64
    assert result['status']=='failed' and not result['report']['recommendation']['handover_available']
    assert result['state']['deadline']==read_json(before['state_json'])['deadline']


def test_old_policy_build_stays_failed_and_a_new_current_job_inspects_every_source(hybrid,repository,monkeypatch):
    case,flow,_=setup_flow(hybrid,repository)
    db,_,encoder,config=hybrid
    state=read_json(db.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
    auth=state['unified']['authorization_hash'];jobs=EmbeddingBuilds(db,encoder=encoder)
    payload={'expected_config_id':config,'request_key':'old-worker-build','pool':'public_index','case_id':case,
        'category':'Marketing & Media','area':'Dubai','fixture':True,'seconds':180,'parent_authorization':auth}
    old=jobs.start(payload,actor=OWNER)
    with monkeypatch.context() as patch:
        patch.setattr(research_methods,'REPORT_REVIEW_POLICY','complete-report-review-v8-draft-latency')
        stopped=jobs.step(old['id'])
    assert stopped['status']=='needs_review'
    retained=deepcopy(db.fetch_one('SELECT * FROM embedding_builds WHERE id=?',(old['id'],)))
    assert jobs.step(old['id'])['status']=='needs_review'
    current=jobs.start({**payload,'request_key':'new-reviewed-worker-build'},actor=OWNER)
    for _ in range(30):
        done=jobs.step(current['id'])
        if done['status'] not in {'queued','running'}:break
    result=jobs.get(current['id'],actor=OWNER)
    assert result['status']=='completed'
    assert result['state']['source_cursor']==len(result['state']['selection'])==result['state']['eligible_sources']
    assert db.fetch_one('SELECT * FROM embedding_builds WHERE id=?',(old['id'],))==retained
    assert not db.fetch_all('SELECT * FROM index_requests') and not db.fetch_all('SELECT * FROM outbox')


def test_received_usage_and_timeout_phase_settle_without_release_or_deadline_reset(repository,monkeypatch):
    case,flow,state,provider=configured(repository)
    state['price_rates']=['0','0','0'];save_state(repository,case,state)
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','0');monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','0')
    def timeout(*a,**kw):raise ModelTransportTimeout({'phase':'generating_reasoning','http_status':200,
        'partial_response':{'usage':{'prompt_tokens':11,'completion_tokens':7},'choices':[{'message':{},'finish_reason':None}]}})
    monkeypatch.setattr('saqr.model_service.providers.openai_compatible.urlopen',timeout)
    result=flow.step(case)
    assert result['status']=='failed' and 'while the model was reasoning' in result['reason']
    assert result['state']['deadline']==state['deadline'] and result['state']['limits']==state['limits']
    call=flow.database.fetch_all('SELECT * FROM model_calls ORDER BY rowid')[-1]
    assert call['provider_outcome']=='timeout_generating_reasoning' and call['input_units']==11 and call['output_units']==7
    assert call['usage_state']=='reported' and call['usage_receipt_sha256']
    assert not result['state']['review_current']
    assert not flow.database.fetch_all('SELECT * FROM outbox')
