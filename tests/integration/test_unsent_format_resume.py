"""Explicit resume of a proven-unsent correction, with original history retained."""
from copy import deepcopy
import json
import pytest
from saqr.model_service.service import ModelUnavailable
from saqr.workflows.market_research import research_view
from test_unknown_draft_format import unknown_flow,hybrid


def unsent(hybrid,repository,monkeypatch):
    case,flow,calls=unknown_flow(hybrid,repository,monkeypatch);provider=flow.model._provider;original=provider._complete;once=[]
    def complete(request,**kw):
        ctx=json.loads(request.prompt.rsplit('\n',1)[1])
        if ctx.get('public_draft_format_feedback') and not once:
            once.append(True);raise ModelUnavailable('Authored guard blocked before HTTP',attribution={'not_sent':True})
        return original(request,**kw)
    monkeypatch.setattr(provider,'_complete',complete)
    result=flow.drive(case)
    assert result['status']=='failed' and result['state']['draft_format_correction']['status']=='blocked'
    assert result['actions'][-1]['result']['model']['not_sent'] is True and result['actions'][-1]['charged_units']==0
    return case,flow,calls,result


def test_one_explicit_unsent_recovery_preserves_every_action_receipt_and_original_deadline(hybrid,repository,monkeypatch):
    case,flow,calls,before=unsent(hybrid,repository,monkeypatch);old=deepcopy(before['actions'])
    result=flow.control(case,{'action':'resume'});record=result['state']['draft_format_correction']
    assert record['status']=='pending' and record['unsent_recovery_action_id']==old[-1]['id']
    result=flow.drive(case)
    assert result['state']['review_current'] and result['state']['review']['complete']
    assert result['state']['draft_format_correction']['status']=='validated'
    assert result['actions'][:len(old)]==old and result['state']['deadline']==before['state']['deadline'] and result['state']['limits']==before['state']['limits']
    formats=[a for a in result['actions'] if a['input'].get('draft_format_correction_of')]
    assert len(formats)==2 and formats[0]['charged_units']==0 and formats[1]['status']=='completed'
    assert not flow.database.fetch_all('select * from outbox') and not flow.database.fetch_all('select * from index_jobs')


@pytest.mark.parametrize('fault',['not_unsent','positive_charge','http_response','interrupted','missing_receipt','mismatched_parent','already_recovered'])
def test_unknown_sent_changed_or_repeated_format_dispatch_cannot_be_recovered(hybrid,repository,monkeypatch,fault):
    case,flow,calls,before=unsent(hybrid,repository,monkeypatch);db=flow.database;action=before['actions'][-1];call=action['model_call_id']
    if fault=='not_unsent':
        result=deepcopy(action['result']);result['model'].pop('not_sent');db.execute('update research_actions set result_json=? where id=?',(json.dumps(result),action['id']))
    elif fault=='positive_charge':db.execute('update research_actions set charged_units=1 where id=?',(action['id'],))
    elif fault=='http_response':db.execute('update model_calls set http_status=200 where id=?',(call,))
    elif fault=='interrupted':db.execute("update model_calls set interrupted_at='2026-10-20T00:00:00+00:00' where id=?",(call,))
    elif fault=='missing_receipt':db.execute('update model_calls set usage_receipt_sha256=NULL where id=?',(call,))
    elif fault=='mismatched_parent':
        inp=deepcopy(action['input']);inp['draft_format_correction_of']='wrong';db.execute('update research_actions set input_json=? where id=?',(json.dumps(inp),action['id']))
    else:
        state=deepcopy(before['state']);state['draft_format_correction']['unsent_recovery_action_id']=action['id'];db.execute('update market_research set state_json=? where case_id=?',(json.dumps(state),case))
    count=len(calls)
    try:r=flow.control(case,{'action':'resume'})
    except ValueError:pass
    else:
        assert r['state']['draft_format_correction']['status']!='pending'
    assert len(calls)==count
