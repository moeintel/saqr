"""Current correction patches saved work; it cannot silently replace it."""
from copy import deepcopy
from datetime import datetime, UTC, timedelta
import json
import pytest
from saqr.contracts.research import ResearchDecision
from saqr.model_service.providers.openai_compatible import _local_response_schema
from saqr.model_service.service import ModelResponse
from saqr.storage.database import read_json,json_text
from saqr.workflows.market_research import research_view
from test_draft_format_correction import format_flow,hybrid


def test_current_correction_preserves_saved_questions_and_reviews_every_updated_item(hybrid,repository,monkeypatch):
    case,flow,calls=format_flow(hybrid,repository,monkeypatch,max_requests=40)
    state=read_json(flow.database.fetch_one('select state_json from market_research where case_id=?',(case,))['state_json'])
    state['remaining_seconds']=3600;state['deadline']=(datetime.now(UTC)+timedelta(seconds=3600)).isoformat()
    flow.database.execute('update market_research set state_json=? where case_id=?',(json_text(state),case))
    provider=flow.model._provider;original=provider._complete;reviews=[];repairs=[];challenged=[]
    kept={'question':'Which additional distinct suppliers cover Dubai?','owner':'public_source','next_action':'Preserve the bounded collection gap.','material':True}
    added={'question':'Can the supplier confirm availability?','owner':'supplier','next_action':'Prepare an unsent question; no contact.','material':True}
    def answer(request,**kwargs):
        response=original(request,**kwargs);body=deepcopy(response.content);ctx=json.loads(request.prompt.rsplit('\n',1)[1])
        if request.task=='research_plan':
            if ctx['phase']=='repair':
                repairs.append(request)
                assert request.response_schema['properties']['findings']['maxItems']==0
                assert request.response_schema['properties']['open_points']['maxItems']==0
                assert 'explicit updates only' in request.prompt and 'Preserve a stated badge' in request.prompt
                assert not ctx.get('open_points') and not ctx.get('gaps')
                body['open_point_updates']=[added]
                for name in ('findings','open_points'):
                    invalid={**body,name:[kept]}
                    assert list(_local_response_schema(request.response_schema).iter_errors(invalid))
            else:
                assert request.response_schema['properties']['open_points']['maxItems']==12
                body['open_points']=[kept]
                source=ctx['sources'][0];body['finding_updates']=[{'item_id':'','statement':'The public fixture describes photography services.','evidence_ref':source['quote_refs'][0]['ref']}]
        else:
            reviews.append(request)
            reject=next((i for i in ctx['items'] if i['evidence_refs']),None) if not challenged else None
            if reject:
                challenged.append(reject['item_id']);body['items'][reject['item_id']].update(text_support='unclear',reason='Authored public wording challenge to require the single repair.')
        _local_response_schema(request.response_schema).validate(body)
        return ModelResponse(body,response.provider,response.model_id,response.model_version,response.latency_ms,response.input_units,response.output_units)
    monkeypatch.setattr(provider,'_complete',answer)
    before=research_view(repository,case);result=flow.drive(case)
    assert result['status']=='diminishing_returns',result['reason']
    assert result['state']['review']['complete'] and result['state']['review_current']
    assert result['state']['repair_cycles']==1 and len(repairs)==1 and len(reviews)>=2
    assert kept in result['state']['open_points'] and added in result['state']['open_points']
    assert result['state']['deadline']==before['state']['deadline'] and result['state']['limits']==before['state']['limits']
    assert not flow.database.fetch_all('select * from outbox') and not flow.database.fetch_all('select * from index_jobs')


@pytest.mark.parametrize('field',['findings','open_points'])
def test_native_guard_rejects_replacement_snapshot_before_any_mutation(hybrid,repository,monkeypatch,field):
    case,flow,_=format_flow(hybrid,repository,monkeypatch)
    state=deepcopy(research_view(repository,case)['state']);state['phase']='repair';before=deepcopy(state)
    value=({'statement':'Saved quote','source_id':'fixture','passage':'Exact fixture passage'} if field=='findings' else
        {'question':'Saved material question?','owner':'public_source','next_action':'Retain it.'})
    decision=ResearchDecision(action='finish',rationale='Authored invalid snapshot.',**{field:[value]})
    with pytest.raises(ValueError,match='explicit finding and open-point updates'):
        flow._apply_decision(case,state,decision,derive_outcome=True)
    assert state==before
