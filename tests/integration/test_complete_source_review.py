"""Authored complete-context controls; no independent sourcing-quality claim."""
from copy import deepcopy
import json
import pytest
from saqr.model_service.service import ModelUnavailable
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider,_local_response_schema
from saqr.workflows import research_review as review
from saqr.workflows.research_methods import final_review_items,REPORT_REVIEW_POLICY
from saqr.storage.database import read_json
from test_long_source_review import long_draft,native_replay


def complete_context(repository):
    case,flow,_,_,state=long_draft(repository)
    flow.model=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    state['model_binding']=flow._model_binding()
    for source in state['sources']:source['source_profile_id']='authored-reviewed-source'
    state['unified']={'authorization':{'report_review':REPORT_REVIEW_POLICY}}
    return case,flow,state


def test_whole_sources_and_every_exact_native_item_fit_before_scans(repository):
    case,flow,state=complete_context(repository);items,evidence=final_review_items(state)
    flow._begin_review(case,state);plan=state['review']['plan'];seen=[];sizes=[]
    assert plan['direct_prompt_limit_bytes']==64000
    assert all(s['stage']=='direct' for s in plan['steps'])
    for index in range(len(plan['steps'])):
        request=flow._review_request(case,state,index,capacity=True);ctx=json.loads(request.prompt.split('\n',1)[1]);sizes.append(len(request.prompt.encode()))
        assert request.prompt_version=='market-research-review-structured-v8-complete-context'
        assert request.timeout_seconds==180 and request.max_output_tokens==32768
        assert len(ctx['items'])<=6
        seen.extend(i['item_id'] for i in ctx['items'])
        for packet in ctx['evidence']:
            source=evidence[packet['evidence_ref']];context=ctx['contexts'][packet['context_ref']]
            assert context==source['context']
            assert context[packet['passage_start']:packet['passage_end']]==source['passage']
        assert all(set(v['properties'])=={'text_support','reason'} for v in request.response_schema['properties']['items']['properties'].values())
    assert len(seen)==len(set(seen))==len(items) and set(seen)=={i['item_id'] for i in items}
    assert 25000<max(sizes)<=64000
    closure=flow._closure_allowance(state,case_id=case,include_finish=False)
    assert closure['requests']==len(plan['steps']) and closure['seconds']==180*len(plan['steps'])
    requests=[flow._review_request(case,deepcopy(state),n,capacity=True) for n in range(len(plan['steps']))]
    assert closure['model_units']==sum(len(q.prompt.encode())+len(json.dumps(q.response_schema,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode())+2048+q.max_output_tokens for q in requests)


def test_openai_constrains_exact_native_review_keys_without_changing_the_contract(repository):
    case, flow, state = complete_context(repository)
    provider = OpenAIProvider(base_url='https://api.openai.com', api_key='offline')
    flow.model = provider
    state['model_binding'] = flow._model_binding()
    flow._begin_review(case, state)
    request = flow._review_request(case, state, 0, capacity=True)
    native_schema = deepcopy(request.response_schema)
    body = provider.request_body(request)
    wire = body['response_format']['json_schema']
    assert body['response_format']['type'] == 'json_schema' and wire['strict'] is True
    assert wire['schema'] == native_schema == request.response_schema
    assert body['messages'][1]['content'] == request.prompt
    keys = native_schema['properties']['items']['required']
    packet = {'items': {key: {'text_support': 'unclear', 'reason': 'Unconfirmed by this source.'} for key in keys}}
    validator = _local_response_schema(wire['schema'])
    assert validator.is_valid(packet)
    packet['items'].pop(keys[0])
    assert not validator.is_valid(packet)


@pytest.mark.parametrize('fault',['provider_limit','plan_limit','prompt_hash'])
def test_changed_frozen_envelope_stops_even_with_rehashed_plan(repository,fault):
    case,flow,state=complete_context(repository);flow._begin_review(case,state)
    if fault=='provider_limit':flow.model._provider.research_protocol['direct_review_prompt_bytes']=25000
    elif fault=='plan_limit':state['review']['plan']['direct_prompt_limit_bytes']=25000
    else:state['review']['plan']['scan_prompt_sha256']='0'*64
    plan=state['review']['plan'];plan['digest']=review.digest({k:v for k,v in plan.items() if k!='digest'})
    with pytest.raises(ValueError,match='envelope changed'):flow._review_request(case,state,0,capacity=True)


@pytest.mark.parametrize('value',[True,'64000',0,64001,-1])
def test_only_explicit_reviewed_envelopes_are_accepted(repository,value):
    _,flow,state=complete_context(repository);flow.model._provider.research_protocol['direct_review_prompt_bytes']=value
    with pytest.raises(ValueError,match='envelope changed'):flow._direct_review_limit(state)


def test_legacy_authority_and_generic_providers_keep_original_limit(repository):
    _,flow,state=complete_context(repository)
    state['unified']['authorization']['report_review']='complete-report-review-v15-native-review-basis'
    assert flow._direct_review_limit(state)==25000
    state['unified']['authorization']['report_review']=REPORT_REVIEW_POLICY
    flow.model=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='other')
    assert flow._direct_review_limit(state)==25000


def test_oversized_fallback_keeps_complete_scans_and_unchanged_selection_semantics(repository):
    case,flow,state=complete_context(repository);state['sources'][-1]['text']*=3
    flow._begin_review(case,state);plan=state['review']['plan'];items,evidence=final_review_items(state)
    review.validate_plan(plan,items,evidence,{s['id']:s for s in state['sources']})
    scans=[]
    for index,step in enumerate(plan['steps']):
        request=flow._review_request(case,state,index,capacity=True)
        if step['stage']=='direct':assert len(request.prompt.encode())<=64000;continue
        assert len(request.prompt.encode())<=25000
        if step['stage']!='scan':continue
        scans.append(step);assert request.prompt_version=='market-research-scan-structured-v3-aligned'
        assert 'Return only item_id' not in request.prompt
        assert 'Do not output an item_id field inside an item' in request.prompt
        body={'items':{key:{'selections':[],'overflow':True,'unresolved_context':False} for key in step['item_ids']}}
        validator=_local_response_schema(request.response_schema);validator.validate(body)
        native=review.decode_scan({'items':[{'item_id':k,**v} for k,v in body['items'].items()]})
        saved=review.validate_scan(step,native)
        assert all(i['overflow'] and not i['unresolved_context'] for i in saved)
        state['review']['scan_results'][str(index)]=saved
        assert review.forced_unclear(state['review'],{'scan_indices':[index]})==set(step['item_ids'])
        bad=deepcopy(body);bad['items'][step['item_ids'][0]]['item_id']=step['item_ids'][0]
        assert list(validator.iter_errors(bad))
    assert scans


def test_received_malformed_scan_names_stage_and_keeps_failure_usage_without_retry(repository,monkeypatch):
    case,flow,_,model,state=native_replay(repository,monkeypatch)
    while True:
        current=read_json(flow.database.fetch_one('select state_json from market_research where case_id=?',(case,))['state_json'])
        if current['pending'].get('review_stage')=='scan':break
        assert flow.step(case)['status']=='running'
    calls=[]
    def invalid(request):
        calls.append(request)
        raise ModelUnavailable('Authored extra-brace final JSON',attribution={'provider':'openai_compatible','model_id':model.model_id,'model_version':model.model_id,'provider_outcome':'response','http_status':200,'finish_reason':'stop','input_units':100,'output_units':50,'response_json_failed':True})
    model.complete=invalid
    result=flow.step(case);last=result['actions'][-1]
    assert result['status']=='failed' and 'source-scan answer was not valid JSON' in result['reason']
    assert last['charged_units']==150 and last['reserved_units']>=150
    assert last['usage_state']=='reported'
    call=flow.database.fetch_one('select * from model_calls where id=?',(last['model_call_id'],))
    assert (call['input_units'],call['output_units'],call['usage_state'])==(100,50,'reported')
    assert call['usage_receipt_sha256'] and call['request_fingerprint']
    assert call['finish_reason']=='stop' and call['provider_outcome']=='response'
    assert result['state']['deadline']==state['deadline'] and result['state']['limits']==state['limits']
    assert not result['state']['review_current']
    if result.get('report'):assert not result['report']['recommendation']['handover_available']
    assert flow.step(case) is None and len(calls)==1


@pytest.mark.parametrize('fault',['private','expired'])
def test_complete_context_never_releases_private_or_expired_evidence(repository,fault):
    case,flow,state=complete_context(repository)
    source=state['sources'][-1]
    if fault=='private':source['directory_record_id']='authored-private-record'
    else:source['valid_until']='2000-01-01T00:00:00+00:00'
    with pytest.raises((PermissionError,ValueError)):flow._begin_review(case,state)
