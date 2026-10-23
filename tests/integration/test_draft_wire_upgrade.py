"""One explicit known-received v1→v2 successor; never reset prior corrections."""
from copy import deepcopy
import json,hashlib
import pytest
from saqr.model_service.service import ModelUnavailable
from saqr.workflows import research_privacy
from test_unknown_draft_format import unknown_flow,hybrid


def old_consumed(hybrid,repository,monkeypatch):
    case,flow,calls=unknown_flow(hybrid,repository,monkeypatch);p=flow.model._provider;original=p._complete;failing=[True]
    def complete(request,**kw):
        ctx=json.loads(request.prompt.rsplit('\n',1)[1])
        if ctx.get('public_draft_format_feedback') and failing[0]:
            raise ModelUnavailable('Authored received v1 footer-schema failure',attribution={'provider':'openai_compatible','model_id':p.model_id,'provider_outcome':'response','http_status':200,'finish_reason':'stop','input_units':100,'output_units':50,'response_schema_failed':True})
        return original(request,**kw)
    monkeypatch.setattr(p,'_complete',complete);before=flow.drive(case);assert before['status']=='failed'
    parent=before['actions'][-1]
    # Authored historical protocol label; no real response or history is imported.
    flow.database.execute("update model_calls set prompt_version='market-research-structured-v7-records-native' where id=?",(parent['model_call_id'],))
    failing[0]=False
    return case,flow,calls,before


def test_native_one_wire_successor_keeps_old_ledger_and_finishes_complete_current_review(hybrid,repository,monkeypatch):
    case,flow,calls,before=old_consumed(hybrid,repository,monkeypatch);history=deepcopy(before['state']['draft_format_correction']);old=deepcopy(before['actions'])
    resumed=flow.control(case,{'action':'resume'});state=resumed['state'];record=state['draft_format_correction']
    assert state['draft_format_history']==[history] and record['wire_upgrade']['from']=='records-v1' and record['wire_upgrade']['to']=='records-v2'
    assert record['rejected_action_id']==old[-1]['id'] and record['attempt_id']==old[-1]['model_call_id']
    assert 'draft_format_history' not in research_privacy.public_state(state)
    result=flow.drive(case)
    assert result['state']['review']['complete'] and result['state']['review_current'] and result['status']=='diminishing_returns',result['reason']
    assert result['actions'][:len(old)]==old and result['state']['draft_format_history']==[history]
    assert result['state']['deadline']==before['state']['deadline'] and result['state']['limits']==before['state']['limits']
    assert result['state']['draft_format_correction']['status']=='validated'
    assert not flow.database.fetch_all('select * from outbox') and not flow.database.fetch_all('select * from index_jobs')


@pytest.mark.parametrize('fault',['already_v2','timeout','not_received','unknown_quantities','other_model','history_exists','changed_source'])
def test_wire_successor_cannot_replay_current_uncertain_changed_or_repeated_failures(hybrid,repository,monkeypatch,fault):
    case,flow,calls,before=old_consumed(hybrid,repository,monkeypatch);db=flow.database;parent=before['actions'][-1];call=parent['model_call_id']
    if fault=='already_v2':db.execute("update model_calls set prompt_version='market-research-structured-v8-records-native' where id=?",(call,))
    elif fault=='timeout':db.execute("update model_calls set finish_reason=NULL,provider_outcome='timeout_waiting_headers' where id=?",(call,))
    elif fault=='not_received':
        result=deepcopy(parent['result']);result['received_response']=False;db.execute('update research_actions set result_json=? where id=?',(json.dumps(result),parent['id']))
    elif fault=='unknown_quantities':db.execute("update model_calls set usage_state='unknown',input_units=NULL where id=?",(call,))
    elif fault=='other_model':db.execute("update model_calls set model_id='another-model' where id=?",(call,))
    else:
        state=deepcopy(before['state'])
        if fault=='history_exists':state['draft_format_history']=[deepcopy(state['draft_format_correction'])]
        else:
            source=next(x for x in state['sources'] if x['id'] in state['selected_source_ids'])
            source['text']+=' Changed native source.';source['content_hash']=hashlib.sha256(source['text'].encode()).hexdigest()
        db.execute('update market_research set state_json=? where case_id=?',(json.dumps(state),case))
    count=len(calls)
    try:r=flow.control(case,{'action':'resume'})
    except ValueError:pass
    else:assert not r['state']['draft_format_correction'].get('wire_upgrade')
    assert len(calls)==count
