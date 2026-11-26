"""Native authored controls; no imported suppliers, endpoint or quality labels."""
from copy import deepcopy
from datetime import datetime,UTC,timedelta
import pytest
from saqr.model_service.service import accounted_model,ModelUnavailable
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.workflows.research_methods import final_review_items
from test_research_review import drafted,save_state


def configured(repository):
    from unittest.mock import patch
    with patch.dict('os.environ',{'SAQR_MODEL_INPUT_AED_PER_MILLION':'0','SAQR_MODEL_OUTPUT_AED_PER_MILLION':'0'}):
        case,flow,_,_,state=drafted(repository)
    provider=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
    flow.model=accounted_model(provider,repository)
    state['model_binding']=flow._model_binding()
    # Authored IFM-shape fixture reserves complete180-second review closure.
    state['deadline']=(datetime.now(UTC)+timedelta(seconds=900)).isoformat();state['remaining_seconds']=900
    state['limits']['max_model_units']=state['limits']['max_requests']*flow.model_units_per_request
    flow._begin_review(case,state)
    return case,flow,state,provider


def test_draft_and_review_have_explicit_times_without_changing_sources_or_items(repository):
    case,flow,state,_=configured(repository);before=deepcopy(state)
    review=flow._model_request(case,state)
    assert review.task=='research_review' and review.timeout_seconds==180
    state['pending']=None;state['phase']='research'
    draft=flow._model_request(case,state)
    assert draft.task=='research_plan' and draft.timeout_seconds==180
    assert draft.reasoning_effort=='low' and draft.max_output_tokens==32768
    assert state['sources']==before['sources'] and state['limits']==before['limits'] and state['deadline']==before['deadline']
    assert final_review_items(state)[0]==final_review_items(before)[0]


def test_closure_reserve_adds_actual_draft_seconds_and_all_review_seconds(repository):
    case,flow,state,_=configured(repository);before=deepcopy(state)
    with_finish=flow._closure_allowance(state,case_id=case)
    without_finish=flow._closure_allowance(state,case_id=case,include_finish=False)
    assert with_finish['seconds']==180+180*with_finish['review_requests']
    assert without_finish['seconds']==180*without_finish['review_requests']
    assert with_finish['seconds']-without_finish['seconds']==180
    assert state==before


def test_ninety_seconds_cannot_admit_a_one_hundred_eighty_second_draft(repository,monkeypatch):
    case,flow,state,provider=configured(repository)
    state['pending']=None;state['phase']='research';state['review']=None
    request=flow._model_request(case,state)
    state['deadline']=(datetime.now(UTC)+timedelta(seconds=90)).isoformat();state['remaining_seconds']=90
    save_state(repository,case,state)
    calls=[]
    def forbidden(*a,**kw):calls.append(True);raise AssertionError('No dispatch with insufficient time')
    monkeypatch.setattr(provider,'_complete',forbidden)
    monkeypatch.setattr(flow,'_model_request',lambda *a,**kw:request)
    before=flow.database.fetch_all('SELECT * FROM research_actions WHERE case_id=? ORDER BY rowid',(case,))
    result=flow.step(case)
    assert result['status']=='limit' and not calls
    assert flow.database.fetch_all('SELECT * FROM research_actions WHERE case_id=? ORDER BY rowid',(case,))==before
    assert result['state']['deadline']==state['deadline'] and result['state']['limits']==state['limits']


def test_each_condition_branch_retains_complete_native_fields_and_exact_sources(repository):
    case,flow,state,_=configured(repository);state['pending']=None;state['phase']='research';state['mode']='suppliers'
    request=flow._model_request(case,state);schema=request.response_schema['$defs']['RetrievalCondition']
    assert set(schema)=={'anyOf'} and len(schema['anyOf'])==3
    required={'request_key','area','status','reason','gap_owner','source_refs'}
    source_ids={s['id'] for s in state['sources']}
    for branch in schema['anyOf']:
        assert set(branch['required'])==required
        assert branch['type']=='object' and branch['additionalProperties'] is False
        refs=branch['properties']['source_refs'];assert refs['maxItems']==8
        assert set(refs['items']['enum'])<=source_ids
        assert branch['properties']['reason']['minLength']==3
    supported=schema['anyOf'][0]
    assert supported['properties']['source_refs']['minItems']==1
    assert supported['properties']['status']['enum']==['supported']
    assert supported['properties']['gap_owner']['enum']==['none']
    assert schema['anyOf'][1]['properties']['gap_owner']['enum']==['supplier']


@pytest.mark.parametrize(('stage','remaining'),[('draft',240),('draft',185),('review',600)])
def test_admitted_lease_covers_exact_request_but_never_extends_investigation(repository,monkeypatch,stage,remaining):
    case,flow,state,provider=configured(repository)
    if stage=='draft':state['pending']=None;state['phase']='research';state['review']=None
    request=flow._model_request(case,state)
    assert request.timeout_seconds==180
    state['deadline']=(datetime.now(UTC)+timedelta(seconds=remaining)).isoformat();state['remaining_seconds']=remaining
    state['price_rates']=['0','0','0']
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','0')
    monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','0')
    save_state(repository,case,state);observed=[]
    def inspect_lease(*a,**kw):
        row=flow.database.fetch_one('SELECT lease_until,state_json FROM market_research WHERE case_id=?',(case,))
        observed.append((datetime.fromisoformat(row['lease_until']),datetime.now(UTC)))
        raise ModelUnavailable('Authored no-send test stop',attribution={'not_sent':True})
    monkeypatch.setattr(provider,'_complete',inspect_lease)
    monkeypatch.setattr(flow,'_model_request',lambda *a,**kw:request)
    result=flow.step(case)
    assert len(observed)==1,result['reason']
    expiry,now=observed[0];duration=(expiry-now).total_seconds()
    assert duration>=request.timeout_seconds-1
    assert expiry<=datetime.fromisoformat(state['deadline'])
    if stage=='review':assert 208<duration<=210
    if stage=='draft' and remaining==240:assert 208<duration<=210
    assert result['state']['deadline']==state['deadline'] and result['state']['limits']==state['limits']
