"""Live request contracts are inspected offline; no model/provider is called."""
import json
from saqr.model_service.service import ModelResponse,accounted_model
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.storage.database import read_json
from test_market_research_loop import start,Planner


def test_live_supplier_request_derives_plan_and_constrains_exact_native_vocabulary(repository):
    case,flow,_,_,_=start(repository)
    flow.step(case)
    state=read_json(repository.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
    old_limits=dict(state['limits']);flow.model=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
    request=flow._model_request(case,state);schema=request.response_schema
    assert state['plan']==['Supplier discovery · Abu Dhabi']
    assert state['limits']==old_limits  # Existing allowances never change implicitly.
    assert request.max_output_tokens==32768 and request.timeout_seconds==180 and request.reasoning_effort=='low'
    assert {'candidates','outcome','finding_updates','retrieval_assessment'}<=set(schema['required'])
    condition=schema['$defs']['RetrievalCondition']
    supported,supplier,unresolved=condition['anyOf']
    for branch in condition['anyOf']:
        assert 'source_refs' in branch['required']
        assert branch['properties']['area']['enum']==state['plan']
    assert supported['properties']['gap_owner']['enum']==['none']
    assert supported['properties']['source_refs']['minItems']==1
    assert supplier['properties']['gap_owner']['enum']==['supplier']
    assert 'none' not in unresolved['properties']['gap_owner']['enum']
    for branch in condition['anyOf']:
        assert branch['properties']['source_refs']['items']['enum']==[s['id'] for s in json.loads(request.prompt.split('\n',1)[1])['sources']]
    assert schema['$defs']['ResearchCoverage']['properties']['requirement_keys']['items']['enum']==['lead_time_days']
    assert 'passage' not in schema['$defs']['ResearchCandidate']['properties']
    assert schema['properties']['candidates']['type']=='object'
    assert list(schema['properties']['candidates']['properties'])==list(state['evidence_refs'])
    assert schema['properties']['candidates']['additionalProperties'] is False
    assert not {'quote_ref','source_id'} & set(schema['$defs']['ResearchCandidate']['properties'])
    assert all(10<=len(item['passage'])<=1600 for item in state['evidence_refs'].values())
    sources=json.loads(request.prompt.split('\n',1)[1])['sources']
    assert all(any(item['passage'] in source['text'] for source in sources) for item in state['evidence_refs'].values())
    assert 'anyOf' not in schema and 'url' not in schema['properties']
    read_branch=next(branch for branch in schema['properties']['action']['anyOf'] if branch['properties']['kind'].get('enum')==['read','map'])
    assert read_branch['required']==['kind','url'] and '' not in read_branch['properties']['url']['enum']


def test_replay_limits_remain_original(repository):
    _,flow,_,_,_=start(repository)
    assert (flow.model_output_tokens,flow.model_timeout_seconds,flow.model_units_per_request,flow.model_reasoning_effort)==(4096,30,18000,'low')


def test_live_review_requires_each_exact_material_item_key_once(repository):
    from test_research_review import drafted
    case,flow,_,_,state=drafted(repository)
    flow.model=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
    # This is a new review under the live protocol, not continuation of the
    # fixture model's frozen review. Runtime model changes must stay fenced.
    state['model_binding']=flow._model_binding()
    flow._begin_review(case,state)
    request=flow._review_request(case,state,0)
    entries=request.response_schema['properties']['items']
    assert request.prompt_version=='market-research-review-structured-v4'
    assert set(entries['required'])==set(state['review']['batches'][0])==set(entries['properties'])
    assert not entries['additionalProperties']
    for verdict in entries['properties'].values():
        assert 'item_id' not in verdict['properties'] and 'evidence_refs' in verdict['required']


def test_failed_schema_feedback_never_stores_rejected_input_or_reasoning(repository):
    class Invalid(Planner):
        def complete(self,request):
            return ModelResponse({'action':'finish','rationale':'Invalid fixture output for safe diagnostics.',
                'coverage':[{'area':'Supplier capabilities','status':'PRIVATE-REJECTED-VALUE','source_ids':[]}]},
                'development_replay','fixture','1',1,100,50)
    case,flow,_,_,_=start(repository);flow.model=accounted_model(Invalid(),repository)
    result=flow.drive(case)
    assert result['status']=='failed'
    assert result['state']['last_validation_error']==[{'path':'coverage.0.status','type':'literal_error'}]
    assert 'PRIVATE-REJECTED-VALUE' not in json.dumps(result)
    assert result['state']['candidates']==[]


def test_unsent_schema_preflight_charges_zero_without_replaying_work(repository,monkeypatch):
    from saqr.model_service.service import ModelUnavailable
    class NotSent(Planner):
        def complete(self,request):
            raise ModelUnavailable('Schema exceeds the endpoint allowance',attribution={'not_sent':True})
    case,flow,_,_,_=start(repository);flow.step(case)
    flow.model=accounted_model(NotSent(),repository)
    result=flow.step(case)
    action=repository.database.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='model'",(case,))
    assert result['status']=='failed' and result['reason'].startswith('No model request was sent.')
    assert action['charged_units']==0 and action['charged_credits']==0 and action['cost_aed']=='0'
    assert action['usage_state']=='reported'
    before=result['usage'];flow.step(case)
    assert flow.repository.database.fetch_one('SELECT count(*) AS n FROM research_actions WHERE case_id=?',(case,))['n']==before['requests']


def test_structured_quote_reference_resolves_exactly_and_rejects_unknown_reference(repository,monkeypatch):
    from conftest import create_case
    from test_market_research_loop import Tools
    from saqr.workflows.market_research import ResearchFlow
    from saqr.storage.database import json_text
    class Quoted(OpenAICompatibleProvider):
        wrong=False
        def complete(self,request):
            ctx=json.loads(request.prompt.split('\n',1)[1]);source=ctx['sources'][0]
            body={'action':{'kind':'finish'},'outcome':'diminishing_returns','plan':ctx['plan'],
                'rationale':'Offline protocol test; public evidence is incomplete.',
                'candidates':{'e_unknown' if self.wrong else source['quote_refs'][0]['ref']:[
                    {'name':'Example Studio','website':source['url'],
                     'summary':'Potential supplier; verification remains incomplete.','questions':[]}]},
                'finding_updates':[],
                'retrieval_assessment':{'retrieval_action_id':ctx['retrieval_receipt']['action_id'],
                    'conditions':[{'request_key':c['key'],'area':ctx['plan'][0],'status':'missing','source_refs':[],
                        'reason':'Fixture incomplete coverage.','gap_owner':'public_source'} for c in ctx['research_conditions']],
                    'next_step':'partial','reason':'Fixture incomplete coverage.'}}
            return ModelResponse(body,'openai_compatible',self.model_id,self.model_id,1,100,50)
    for key in ['SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION']:monkeypatch.setenv(key,'0')
    for wrong in [False,True]:
        case=create_case(repository)
        mandate=repository.require_case(case)['mandate'];mandate['operating_budget']='5'
        repository.database.execute('UPDATE cases SET mandate_json=? WHERE id=?',(json_text(mandate),case))
        model=Quoted(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B');model.wrong=wrong
        flow=ResearchFlow(repository,model,Tools())
        flow.start(case,{'goal':'Find photography suppliers in Abu Dhabi','location':'Abu Dhabi','depth':'quick','request_key':'exact-quotes','max_requests':12,'minutes':15})
        result=flow.drive(case)
        if wrong:
            assert result['status']=='failed' and not result['state']['candidates']
            assert 'Quote reference' in result['state']['last_validation_error'][0]['check']
        else:
            assert result['status']=='diminishing_returns'
            candidate=result['state']['candidates'][0]
            assert candidate['passage']=='Example Studio provides photography in Abu Dhabi.'
            assert 'quote_ref' not in candidate
