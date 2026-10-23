"""Authored/native control regressions; real saved-response replay stays private."""
from copy import deepcopy
from datetime import datetime,UTC,timedelta
import json
import pytest
from saqr.model_service.service import ModelUnavailable
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.storage.database import json_text,read_json
from saqr.workflows.market_research import research_view
from saqr.workflows.research_privacy import action_feedback,public_state,public_context
from saqr.workflows.research_methods import research_item_id,source_finding
from test_hybrid_retrieval import hybrid
from test_evidence_correction import setup_flow


def rejected(hybrid,repository):
    case,flow,planner=setup_flow(hybrid,repository,max_requests=24)
    original=planner.complete
    def complete(request):
        response=original(request)
        if request.task=='research_plan':
            context=json.loads(request.prompt.rsplit('\n',1)[-1])
            page=next(s for s in context['sources'] if s['source_family']=='supplier')
            response.content['finding_updates']=[{'item_id':'shahid-adam-event-photography-uae' if len(planner.calls)==1 else '',
                'statement':'The supplier states it offers event photography.', 'evidence_ref':page['evidence_ref']}]
        return response
    planner.complete=complete
    result=flow.drive(case)
    assert result['status']=='failed',result['reason']
    assert result['actions'][-1]['result']['validation_issues']==[{'check':'Update references an unknown saved finding'}]
    assert not result['state']['findings'] and not result['state']['candidates']
    return case,flow,planner,result


def native_state(flow,case):
    return read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])


def packet(flow,case,state=None):
    state=state or native_state(flow,case)
    return action_feedback(flow.database,case,state,public_state(state),flow._model_binding())


def test_known_received_id_failure_gets_only_fixed_public_advice_on_explicit_continue(hybrid,repository):
    case,flow,planner,failed=rejected(hybrid,repository)
    state=native_state(flow,case);original=deepcopy(state);before=deepcopy(failed['usage'])
    feedback=packet(flow,case)
    assert feedback['code']=='unknown_finding_id' and set(feedback)=={'version','code','instruction'}
    assert packet(flow,case)==feedback and native_state(flow,case)==original
    # No automatic retry, source dispatch, allowance increase or result mutation.
    assert len(planner.calls)==1 and research_view(repository,case)['usage']==before
    flow.control(case,{'action':'resume'});done=flow.drive(case)
    assert len(planner.calls)==2 and planner.calls[-1]['public_action_feedback']==feedback
    assert planner.calls[-1]['previous_validation_error'] is None
    assert done['state']['findings'] and done['state']['review_current']
    assert done['status']=='diminishing_returns' and done['report']['status']=='Partial'
    assert not done['report']['recommendation']['handover_available']
    assert done['state']['deadline']==failed['state']['deadline'] and done['state']['limits']==failed['state']['limits']
    assert done['usage']['requests']>before['requests'] and done['usage']['model_units']>before['model_units']
    assert not flow.database.fetch_all('SELECT * FROM index_requests') and not flow.database.fetch_all('SELECT * FROM outbox')


@pytest.mark.parametrize('change',['unknown_error','mixed_error','expired','phase','model','runtime_model','scope',
    'run','brief','corpus','source','source_expiry','private_selection','partial_usage','timeout','action_kind','attempt'])
def test_unknown_uncertain_private_or_changed_native_context_never_gets_feedback(hybrid,repository,change):
    case,flow,_,_=rejected(hybrid,repository);state=native_state(flow,case);db=flow.database
    action=db.fetch_one('SELECT * FROM research_actions WHERE case_id=? ORDER BY rowid DESC LIMIT 1',(case,))
    if change=='unknown_error':state['last_validation_error']=[{'check':'PRIVATE ERROR CANARY'}]
    elif change=='mixed_error':state['last_validation_error'].append({'check':'PRIVATE ERROR CANARY'})
    elif change=='expired':state['deadline']=(datetime.now(UTC)-timedelta(seconds=1)).isoformat()
    elif change=='phase':state['phase']='repair'
    elif change=='model':state['model_binding']='changed'
    elif change=='runtime_model':state['runtime_model']['model_version']='changed'
    elif change=='scope':state['source_mode']='private'
    elif change=='run':db.execute('UPDATE market_research SET request_key=? WHERE case_id=?',('new-run',case))
    elif change=='brief':db.execute('UPDATE cases SET active_requirement_version=active_requirement_version+1 WHERE id=?',(case,))
    elif change=='corpus':db.execute("UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='access'")
    elif change=='source':state['sources'][0]['text']+=' Changed.'
    elif change=='source_expiry':
        # Time-only expiry: the saved and supplied source bytes still agree.
        for s in state['sources']:s['valid_until']=(datetime.now(UTC)-timedelta(seconds=1)).isoformat()
        db.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),case))
    elif change=='private_selection':
        inp=read_json(action['input_json']);inp['source_ids']=['PRIVATE-SOURCE-CANARY'];db.execute('UPDATE research_actions SET input_json=? WHERE id=?',(json_text(inp),action['id']))
    elif change=='partial_usage':db.execute("UPDATE model_calls SET usage_state='partial' WHERE id=?",(action['model_call_id'],))
    elif change=='timeout':db.execute("UPDATE model_calls SET dispatch_state='attempted',provider_outcome='transport_error',http_status=NULL WHERE id=?",(action['model_call_id'],))
    elif change=='action_kind':db.execute("UPDATE research_actions SET kind='search' WHERE id=?",(action['id'],))
    else:state['_retry_model']='model_other'
    assert packet(flow,case,state) is None


def test_raw_errors_rejected_text_and_caller_packets_cannot_bypass_public_projection(hybrid,repository):
    case,flow,_,_=rejected(hybrid,repository);state=native_state(flow,case);db=flow.database
    row=db.fetch_one('SELECT id,result_json FROM research_actions WHERE case_id=? ORDER BY rowid DESC LIMIT 1',(case,));result=read_json(row['result_json']);result['rejected_proposal']={'private':'PRIVATE REJECTED CANARY'}
    db.execute('UPDATE research_actions SET result_json=? WHERE id=?',(json_text(result),row['id']))
    ctx=public_context({'sources':state['sources'],'previous_validation_error':'PRIVATE ERROR CANARY','public_action_feedback':{'private':'CALLER CANARY'}},public_state(state),review_state=state,database=db,case_id=case,model_binding=flow._model_binding())
    assert ctx['previous_validation_error'] is None and ctx['public_action_feedback']['code']=='unknown_finding_id'
    assert 'CANARY' not in json.dumps(ctx)
    bare=public_context({'sources':[],'public_action_feedback':{'private':'CALLER CANARY'}},public_state(state))
    assert 'public_action_feedback' not in bare


def test_request_schema_and_native_acceptance_allow_only_supplied_public_finding_ids(hybrid,repository):
    case,flow,_,_=rejected(hybrid,repository);state=native_state(flow,case)
    public=next(s for s in state['sources'] if s['source_family']=='supplier')
    private={**public,'id':'PRIVATE-SOURCE-CANARY','directory_record_id':'PRIVATE-RECORD-CANARY','text':'PRIVATE photography CANARY'}
    public_finding=source_finding(state,public,public['text'],'Photography is a supplier-stated service.')
    private_finding=source_finding(state,private,private['text'],'PRIVATE photography CANARY')
    state['sources'].append(private);state['findings']=[public_finding,private_finding]
    flow.model=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
    request=flow._model_request(case,state);context=json.loads(request.prompt.rsplit('\n',1)[-1]);schema=request.response_schema
    ids=schema['$defs']['ResearchFindingUpdate']['properties']['item_id']['enum']
    assert ids==['',research_item_id('findings',public_finding)]
    assert research_item_id('findings',private_finding) not in ids
    assert 'CANARY' not in request.prompt+json.dumps(schema)
    assert "New findings use item_id=''" in request.prompt
    assert len(request.prompt.encode())<=25000


def test_timeout_retains_uncertain_usage_and_never_creates_feedback_or_auto_replays(hybrid,repository):
    case,flow,planner,failed=rejected(hybrid,repository)
    original=planner.complete
    def timeout(request):
        if request.task=='research_plan':raise ModelUnavailable('Authored transport timeout')
        return original(request)
    planner.complete=timeout;flow.control(case,{'action':'resume'});timed=flow.drive(case)
    assert timed['status']=='failed' and timed['actions'][-1]['usage_state']=='estimated'
    assert packet(flow,case) is None
    calls=len(timed['actions']);usage=deepcopy(timed['usage']);flow.drive(case)
    after=research_view(repository,case)
    assert len(after['actions'])==calls and after['usage']==usage
    assert after['state']['deadline']==failed['state']['deadline'] and after['state']['limits']==failed['state']['limits']


@pytest.mark.parametrize('supplied',[False,True])
def test_native_replacement_requires_an_exact_id_supplied_in_this_request(hybrid,repository,supplied):
    case,flow,planner,failed=rejected(hybrid,repository);state=native_state(flow,case)
    page=next(s for s in state['sources'] if s['source_family']=='supplier' and 'Example Studio' in s['text'])
    quote='event photography' if supplied else 'Example Studio'
    finding=source_finding(state,page,quote,'Authored exact quotation for replacement control.')
    ident=research_item_id('findings',finding);state['findings']=[finding]
    flow.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),case))
    original=planner.complete
    def complete(request):
        response=original(request)
        if request.task=='research_plan':
            allowed=request.response_schema['$defs']['ResearchFindingUpdate']['properties']['item_id']['enum']
            assert (ident in allowed)==supplied
            response.content['finding_updates'][0]['item_id']=ident
        return response
    planner.complete=complete;flow.control(case,{'action':'resume'});done=flow.drive(case)
    assert done['state']['deadline']==failed['state']['deadline'] and done['state']['limits']==failed['state']['limits']
    if supplied:
        assert done['status']=='diminishing_returns' and done['state']['review_current']
        assert done['state']['resolution_history'][0]['previous']==finding
    else:
        assert done['status']=='failed' and done['state']['findings']==[finding] and not done['state']['candidates']
        assert done['actions'][-1]['result']['validation_issues']==[{'check':'Update references an unknown saved finding'}]
