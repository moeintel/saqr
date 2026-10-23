"""Current native reference bindings and full-review controls, entirely offline."""
from copy import deepcopy
from datetime import datetime,UTC,timedelta
import json
import pytest
from saqr.storage.database import json_text,read_json
from saqr.model_service.service import ModelResponse
from saqr.model_service.providers.openai_compatible import _local_response_schema
from saqr.workflows.market_research import research_view
from saqr.workflows.research_methods import final_review_items,REPORT_REVIEW_POLICY
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from test_draft_format_correction import format_flow,hybrid
from test_research_review import drafted
from test_long_source_review import long_draft


VERSIONS={'market-research-review-structured-v6-native-basis','market-research-review-structured-v7-native-basis','market-research-review-structured-v8-complete-context'}


def test_current_unified_flow_binds_each_review_basis_after_counted_format_correction(hybrid,repository,monkeypatch):
    case,flow,calls=format_flow(hybrid,repository,monkeypatch)
    before=research_view(repository,case);result=flow.drive(case)
    assert result['status']=='diminishing_returns',result['reason']
    assert result['state']['review']['complete'] and result['state']['review_current']
    assert result['state']['deadline']==before['state']['deadline'] and result['state']['limits']==before['state']['limits']
    reviews=[(q,c) for q,c in calls if q.task=='research_review']
    assert reviews and all(q.prompt_version in VERSIONS for q,_ in reviews)
    for request,context in reviews:
        for item in context['items']:
            saved=result['state']['review']['results'][item['item_id']]
            assert saved['evidence_refs']==item['evidence_refs']
            props=request.response_schema['properties']['items']['properties'][item['item_id']]['properties']
            assert set(props)=={'text_support','reason'}
    assert result['report']['draft_format_correction']['count']==1
    assert not result['report']['recommendation']['handover_available']
    assert result['usage']['requests']==2+len(calls)
    assert not flow.database.fetch_all('select * from outbox') and not flow.database.fetch_all('select * from index_jobs')


def test_one_substantive_correction_requires_complete_current_re_review(hybrid,repository,monkeypatch):
    case,flow,calls=format_flow(hybrid,repository,monkeypatch,max_requests=40)
    state=read_json(flow.database.fetch_one('select state_json from market_research where case_id=?',(case,))['state_json'])
    state['remaining_seconds']=3600;state['deadline']=(datetime.now(UTC)+timedelta(seconds=3600)).isoformat()
    flow.database.execute('update market_research set state_json=? where case_id=?',(json_text(state),case))
    provider=flow.model._provider;original=provider._complete;rejected=[]
    def once(request,**kwargs):
        response=original(request,**kwargs)
        context=json.loads(request.prompt.split('\n',1)[1])
        if request.task=='research_plan' and not context.get('public_review_feedback'):
            content=deepcopy(response.content)
            ref=context['sources'][0]['quote_refs'][0]['ref']
            content['finding_updates']=[{'item_id':'','statement':'Authored possible photography lead; current capacity remains unknown.','evidence_ref':ref}]
            _local_response_schema(request.response_schema).validate(content)
            return ModelResponse(content,response.provider,response.model_id,response.model_version,response.latency_ms,response.input_units,response.output_units)
        if request.task=='research_review' and not rejected:
            own=next((i for i in context['items'] if i['kind']=='finding_interpretation' and i['evidence_refs']),None)
            if own is None:return response
            content=deepcopy(response.content);key=own['item_id']
            content['items'][key].update(text_support='unsupported',reason='Authored first-review failure requiring the bounded correction.')
            _local_response_schema(request.response_schema).validate(content);rejected.append(key)
            return ModelResponse(content,response.provider,response.model_id,response.model_version,response.latency_ms,response.input_units,response.output_units)
        return response
    monkeypatch.setattr(provider,'_complete',once)
    result=flow.drive(case)
    assert rejected and result['state']['repair_cycles']==1,result['reason']
    assert result['status']=='diminishing_returns' and result['state']['review_current'],result['reason']
    assert result['state']['review']['complete']
    assert set(result['state']['review']['results'])=={i['item_id'] for i in final_review_items(result['state'])[0]}
    assert result['state']['deadline']==state['deadline']
    assert sum(q.task=='research_plan' for q,_ in calls)==3
    assert any(c.get('public_review_feedback') for q,c in calls if q.task=='research_plan')
    assert result['usage']['requests']==2+len(calls)
    assert not result['report']['recommendation']['handover_available']


@pytest.mark.parametrize('fault',['references','missing','unknown'])
def test_invalid_review_wire_stops_without_review_retry_or_correction(hybrid,repository,monkeypatch,fault):
    case,flow,calls=format_flow(hybrid,repository,monkeypatch)
    provider=flow.model._provider;original=provider._complete
    def bad(request,**kwargs):
        response=original(request,**kwargs)
        if request.task=='research_review':
            content=deepcopy(response.content);key=next(iter(content['items']))
            if fault=='references':content['items'][key]['evidence_refs']=['ref_foreign']
            elif fault=='missing':content['items'].pop(key)
            else:content['items']['review_foreign']=content['items'].pop(key)
            # Deliberately bypass provider schema to exercise the native backstop.
            return ModelResponse(content,response.provider,response.model_id,response.model_version,response.latency_ms,response.input_units,response.output_units)
        return response
    monkeypatch.setattr(provider,'_complete',bad)
    result=flow.drive(case)
    assert result['status']=='failed' and result['state']['repair_cycles']==0
    assert sum(q.task=='research_review' for q,_ in calls)==1
    assert not result['state']['review_current'] and not result['report']['recommendation']['handover_available']


def test_generic_nonunified_review_keeps_original_contract(repository):
    case,flow,_,_,state=drafted(repository)
    request=flow._review_request(case,state,0)
    assert request.prompt_version not in VERSIONS
    assert request.response_schema['properties']['items']['type']=='array'
    assert 'evidence_refs' in request.response_schema['$defs']['ResearchReviewItem']['properties']


def test_current_joint_schema_and_planner_use_same_native_prompt(repository):
    case,flow,_,_,state=long_draft(repository)
    # Authored schema/planning isolation only; no endpoint or account is involved.
    flow.model=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    state['model_binding']=flow._model_binding()
    for source in state['sources']:source['source_profile_id']='authored-reviewed-source'
    state['unified']={'authorization':{'report_review':REPORT_REVIEW_POLICY}}
    state['sources'][-1]['text']*=3  # Authored oversized fallback beyond the new direct envelope.
    flow._begin_review(case,state)
    requests=[flow._review_request(case,state,n,capacity=True) for n in range(len(state['review']['batches']))]
    joint=[q for q in requests if q.prompt_version=='market-research-review-structured-v7-native-basis']
    assert joint and all(len(q.prompt.encode())<=25000 for q in requests)
    assert all('Return only text_support and reason' in q.prompt for q in joint)
    for request in joint:
        assert all(set(v['properties'])=={'text_support','reason'} for v in request.response_schema['properties']['items']['properties'].values())
