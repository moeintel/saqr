"""A completed response with unknown quantities is not uncertain execution."""
from copy import deepcopy
import pytest
from saqr.model_service.service import ModelUnavailable
from saqr.storage.database import read_json
from saqr.workflows.market_research import research_view
from saqr.workflows import research_correction as correction
from test_request_candidate_contract import current_flow,hybrid


def unknown_flow(hybrid,repository,monkeypatch):
    case,flow,calls=current_flow(hybrid,repository,monkeypatch);provider=flow.model._provider;original=provider._complete
    def complete(request,**kwargs):
        try:return original(request,**kwargs)
        except ModelUnavailable as exc:
            if request.task!='research_plan' or not exc.attribution.get('response_json_failed'):raise
            attr={**exc.attribution,'input_units':None,'output_units':None}
            raise ModelUnavailable('Authored complete malformed response; quantities omitted.',attribution=attr) from exc
    monkeypatch.setattr(provider,'_complete',complete)
    return case,flow,calls


def test_complete_unknown_quantity_draft_keeps_full_estimate_and_one_correction_then_complete_review(hybrid,repository,monkeypatch):
    case,flow,calls=unknown_flow(hybrid,repository,monkeypatch);before=research_view(repository,case);view=flow.drive(case)
    assert view['status']=='diminishing_returns',view['reason']
    assert view['state']['review_current'] and view['state']['review']['complete']
    record=view['state']['draft_format_correction'];assert record['status']=='validated' and record['usage_policy']=='current-draft-full-reservation-v1'
    parent=flow.database.fetch_one('select * from research_actions where id=?',(record['rejected_action_id'],));call=flow.database.fetch_one('select * from model_calls where id=?',(parent['model_call_id'],))
    assert parent['charged_units']==parent['reserved_units']>0 and parent['usage_state']=='estimated' and call['usage_state']=='unknown'
    assert call['provider_outcome']=='response' and call['http_status']==200 and call['finish_reason']=='stop' and call['error']=='invalid_json'
    assert view['state']['deadline']==before['state']['deadline'] and view['state']['limits']==before['state']['limits']
    assert len([q for q,c in calls if q.task=='research_plan'])==2
    assert not flow.database.fetch_all('select * from outbox') and not flow.database.fetch_all('select * from index_jobs')


def stopped_unknown(hybrid,repository,monkeypatch):
    case,flow,calls=unknown_flow(hybrid,repository,monkeypatch);queue=correction.queue_format
    monkeypatch.setattr(correction,'queue_format',lambda *a,**k:False)
    view=flow.drive(case);assert view['status']=='failed' and not view['state'].get('draft_format_correction')
    monkeypatch.setattr(correction,'queue_format',queue)
    return case,flow,calls,view


def test_explicit_resume_can_queue_the_same_known_complete_unknown_quantity_draft(hybrid,repository,monkeypatch):
    case,flow,calls,stopped=stopped_unknown(hybrid,repository,monkeypatch);old=deepcopy(stopped['actions'])
    resumed=flow.control(case,{'action':'resume'});assert resumed['state']['draft_format_correction']['task']=='research_plan'
    result=flow.drive(case)
    assert result['state']['review_current'] and result['state']['draft_format_correction']['status']=='validated'
    assert result['actions'][:len(old)]==old and result['state']['deadline']==stopped['state']['deadline']
    assert len([q for q,c in calls if q.task=='research_plan'])==2


def test_unknown_quantities_cannot_bypass_a_full_positive_native_reservation(hybrid,repository,monkeypatch):
    case,flow,calls,stopped=stopped_unknown(hybrid,repository,monkeypatch);parent=stopped['actions'][-1]
    flow.database.execute('update research_actions set charged_units=reserved_units-1 where id=?',(parent['id'],))
    flow.control(case,{'action':'resume'});used=len(calls);result=flow.drive(case)
    assert len(calls)==used and not result['state']['review_current']
    assert result['status']in {'needs_review','failed'},result['reason']


def test_legacy_or_uncertain_draft_never_inherits_the_current_unknown_quantity_exception():
    from saqr.workflows.research_methods import REPORT_REVIEW_POLICY
    s={'unified':{'authorization':{'report_review':REPORT_REVIEW_POLICY}},'phase':'research'}
    a={'provider_outcome':'response','http_status':200,'finish_reason':'stop','attempt_id':'authored','response_json_failed':True,'input_units':None,'output_units':None}
    assert not correction.queue_format(None,s,'action',a,'binding',constrained=True)
    s['request_facts_policy']='request-candidate-v1'
    for patch in ({'provider_outcome':'timeout_waiting_body'},{'finish_reason':None},{'not_sent':True},{'http_status':503},{'input_units':-1},{'output_units':True}):
        assert not correction.queue_format(None,s,'action',{**a,**patch},'binding',constrained=True)
