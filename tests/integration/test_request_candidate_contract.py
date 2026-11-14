"""Authored request-origin and reference-bound correction controls; no network."""
from copy import deepcopy
from dataclasses import replace
from datetime import datetime,UTC,timedelta
from types import SimpleNamespace
import json
import pytest
from saqr.contracts.research import ResearchDecision,ResearchIntake,SUPPLIER_CONFIRMATION_REASON
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.providers.openai_compatible import _local_response_schema
from saqr.model_service.service import ModelResponse
from saqr.storage.database import read_json,json_text
from saqr.workflows import research_order as order
from saqr.workflows.research_intake import apply_intake,intake_request
from saqr.workflows.research_methods import final_review_items,review_fingerprint
from saqr.workflows.research_privacy import public_state
from saqr.workflows.market_research import research_view
from test_draft_format_correction import format_flow,hybrid
from test_hybrid_retrieval import OWNER
from test_flat_draft_completion import lead
TEXT='Find five photography suppliers in Dubai. Event duration is five hours. Budget is not confirmed. Use saved sources only; no contact.'
def facts_state():
    details=[{'label':'Supplier count','value':'five','passage':'Find five photography suppliers in Dubai.','role':'buyer_fact'},
        {'label':'Duration','value':'five hours','passage':'Event duration is five hours.','role':'supplier_requirement'},
        {'label':'Budget','value':'not confirmed','passage':'Budget is not confirmed.','role':'buyer_unknown'},
        {'label':'Research control','value':'Use saved sources only; no contact.','passage':'Use saved sources only; no contact.','role':'research_instruction'}]
    return {'goal':TEXT,'location':'Dubai','target_supplier_count':5,'request_facts_policy':order.REQUEST_FACTS_POLICY,
        'conversation':[{'role':'buyer','text':TEXT}],'intake':{'goal':TEXT,'known_details':details},'sources':[],'candidates':[],
        'retrieval_assessment':None,'supplier_questions':[]}

def test_request_origin_is_explicit_quoted_and_separate_from_supplier_conditions():
    state=facts_state();facts=order.confirmed_request_facts(state);state['confirmed_request_facts']=facts
    repo=SimpleNamespace(requirement_versions=lambda case:[{'requirements':[]}])
    conditions=order.conditions(repo,'fixture',state)
    assert [c['text'] for c in conditions if c['key'].startswith('detail:')]==['Duration: five hours']
    assert len(facts)==3 and facts[1]['role']=='buyer_unknown' and facts[1]['value_state']=='unknown'
    assert all(f['origin']=='confirmed_buying_request' and f['value'] in f['passage'] for f in facts)
    items,evidence=final_review_items(state)
    assert len(items)==3 and {i['kind'] for i in items}=={'request_fact'} and not evidence
    assert all(not i['evidence_refs'] for i in items)
    old=review_fingerprint(state);state['confirmed_request_facts'][1]['value_state']='provided'
    assert review_fingerprint(state)!=old

@pytest.mark.parametrize('fault',['unclassified','invented_value','invented_passage'])
def test_unreviewed_or_unquoted_fact_cannot_be_confirmed(fault):
    state=facts_state();detail=state['intake']['known_details'][0]
    if fault=='unclassified':detail['role']='unclassified'
    elif fault=='invented_value':detail['value']='six'
    else:detail['passage']='Invented buyer sentence.'
    with pytest.raises(ValueError,match='fresh interpretation'):order.confirmed_request_facts(state)

def test_different_goal_does_not_inherit_old_facts_and_legacy_conditions_stay_exact():
    state=facts_state();state['goal']='A different buying need'
    assert order.confirmed_request_facts(state)==[]
    state=facts_state();state.pop('request_facts_policy')
    repo=SimpleNamespace(requirement_versions=lambda case:[{'requirements':[]}])
    assert len([c for c in order.conditions(repo,'fixture',state) if c['key'].startswith('detail:')])==4

def test_new_intake_declares_roles_and_strict_literal_value_binding():
    state=facts_state();request=intake_request('fixture',state,{'jurisdiction':'Dubai'},categories=['Marketing & Media'])
    assert request.prompt_version=='research-intake-v5-fact-roles'
    detail=request.response_schema['properties']['known_details']['items']
    assert 'role' in detail['required']
    assert 'unclassified' not in detail['properties']['role']['enum']
    result=ResearchIntake(goal=TEXT,location='Dubai',category_group='Marketing & Media',specific_purchase='event photography',known_details=state['intake']['known_details'])
    apply_intake(state,result,categories=['Marketing & Media'],typed_facts=True)
    result.known_details[0].value='six'
    with pytest.raises(ValueError,match='exact quoted value'):apply_intake(state,result,categories=['Marketing & Media'],typed_facts=True)

def current_flow(hybrid,repository,monkeypatch):
    case,flow,calls=format_flow(hybrid,repository,monkeypatch,max_requests=40)
    flow.control(case,{'action':'pause'})
    flow.start(case,{'contract_version':'request-candidate-v1','goal':'Find event photography suppliers serving Dubai','location':'Dubai','mode':'suppliers','category_group':'Marketing & Media','specific_purchase':'event photography','target_supplier_count':5,'depth':'standard','source_mode':'public','automatic_public':False,'request_key':'current-request-candidates','max_requests':40,'minutes':15},principal_id=OWNER)
    state=read_json(flow.database.fetch_one('select state_json from market_research where case_id=?',(case,))['state_json'])
    state['remaining_seconds']=3600;state['deadline']=(datetime.now(UTC)+timedelta(seconds=3600)).isoformat()
    flow.database.execute('update market_research set state_json=? where case_id=?',(json_text(state),case))
    assert state['request_facts_policy']==order.REQUEST_FACTS_POLICY
    return case,flow,calls

def test_full_correction_updates_exact_suppliers_preserves_website_and_reviews_complete_successor(hybrid,repository,monkeypatch):
    case,flow,calls=current_flow(hybrid,repository,monkeypatch);provider=flow.model._provider;original=provider._complete
    challenged=[];repairs=[];first=[];reviews=[];draft=[]
    def answer(request,**kwargs):
        ctx=json.loads(request.prompt.rsplit('\n',1)[1])
        response=draft[0] if request.task=='research_plan' and ctx['phase']=='repair' else original(request,**kwargs)
        body=deepcopy(response.content)
        if request.task=='research_plan':
            if ctx['phase']=='repair':
                repairs.append(request);working=ctx['working_candidates'];assert len(working)==2
                body['candidates']=[lead(c['quote_ref'],name=c['name'],candidate_ref=c['candidate_ref'],summary='Corrected potential lead; supplier facts remain unconfirmed.',claims=[{**x,'statement':'Corrected service description remains supplier-stated.'} for x in c['claims']]) for c in working]
                invalid=deepcopy(body);invalid['candidates'].pop()
                assert list(_local_response_schema(request.response_schema).iter_errors(invalid))
            else:
                supplier=next(s for s in ctx['sources'] if s.get('supplier_name')=='Example Studio')
                directory=next(s for s in ctx['sources'] if 'Shutter Studio' in s['text'])
                body['candidates']=[lead(supplier['quote_refs'][0]['ref'],website=supplier['supplier_website'],candidate_ref='',claims=[{'claim_key':'service','statement':'Photography is supplier-stated.','source_id':supplier['id'],'quote_ref':supplier['quote_refs'][0]['ref']}]),lead(directory['quote_refs'][0]['ref'],name='Shutter Studio',candidate_ref='')]
                first.extend(body['candidates']);draft.append(response)
        else:
            reviews.append(request)
            assert 'public_selection_eligibility' in ctx and 'never supplier truth' in request.prompt
            assert ctx['public_candidate_selection']['count']==2 and len(set(ctx['public_candidate_selection']['candidate_refs']))==2
            assert ctx['public_candidate_selection']['origin']=='native_retained_public_proposals'
            reject=next((i for i in ctx['items'] if i['kind']=='candidate_summary'),None) if not challenged else None
            if reject:
                challenged.append(reject['item_id']);body['items'][reject['item_id']].update(text_support='unclear',reason='Authored wording challenge requires exact supplier correction.')
        _local_response_schema(request.response_schema).validate(body)
        return ModelResponse(body,response.provider,response.model_id,response.model_version,response.latency_ms,response.input_units,response.output_units)
    monkeypatch.setattr(provider,'_complete',answer)
    before=research_view(repository,case);result=flow.drive(case)
    assert result['status']=='diminishing_returns',result['reason']
    state=result['state'];assert state['review']['complete'] and state['review_current'] and state['repair_cycles']==1
    assert len(repairs)==1 and len(state['candidates'])==2 and len({c['candidate_ref'] for c in state['candidates']})==2
    repair = repairs[0]
    canonical = {key: value for key, value in repair.response_schema.items() if key != 'x-saqr-draft-wire'}
    openai = OpenAIProvider(base_url='https://api.openai.com', api_key='offline')
    request = replace(repair, session_id=None, prompt_version='market-research-correction-v5-flat-native', response_schema=canonical)
    wire = openai.request_body(request)['response_format']['json_schema']
    assert wire['strict'] is True
    assert 'allOf' not in wire['schema']['properties']['candidates']
    assert 'allOf' in request.response_schema['properties']['candidates']
    assert wire['schema']['properties']['rationale']['maxLength'] == 600
    assert 'rationale as one short sentence of at most 600 characters' in request.prompt.partition('\n')[0]
    assert wire['schema']['properties']['plan']['maxItems'] == len(state['plan'])
    branches = wire['schema']['$defs']['RetrievalCondition']['anyOf']
    needs_supplier = next(branch['properties'] for branch in branches if branch['properties']['status']['enum'] == ['needs_supplier'])
    assert needs_supplier['reason']['enum'] == [SUPPLIER_CONFIRMATION_REASON]
    assert state['candidates'][0]['website']==first[0]['website'] and first[0]['website']
    assert all(c['summary'].startswith('Corrected') for c in state['candidates'])
    assert state['candidates'][0]['claims'][0]['statement']=='Corrected service description remains supplier-stated.'
    assert len(state['candidate_history'])==2 and 'candidate_history' not in public_state(state)
    assert len(reviews)>=4 and state['deadline']==before['state']['deadline']
    assert not flow.database.fetch_all('select * from outbox') and not flow.database.fetch_all('select * from index_jobs')
    assert state['assessment_basis']['origin']=='native_selected_public_source_eligibility'
    assert all(s in {x['id'] for x in public_state(state)['sources']} for s in state['assessment_basis']['source_ids'])

@pytest.mark.parametrize('refs',[[None],['unknown'],['same','same'],[]])
def test_native_guard_rejects_missing_unknown_duplicate_and_omitted_refs_before_mutation(hybrid,repository,monkeypatch,refs):
    case,flow,_=current_flow(hybrid,repository,monkeypatch);state=deepcopy(research_view(repository,case)['state'])
    source={'id':'public','text':'Example Studio photography services in Dubai.','source_profile_id':'profile','url':'https://example.com','type':'page'}
    candidate={'candidate_ref':'same','name':'Example Studio','website':'','source_id':'public','passage':source['text'],'summary':'Potential supplier only.','claims':[],'questions':[]}
    state.update(sources=[source],candidates=[candidate],phase='repair');before=deepcopy(state)
    decision=ResearchDecision(action='finish',rationale='Authored invalid reference guard.',candidates=[{k:v for k,v in candidate.items() if k!='candidate_ref'} for _ in refs])
    with pytest.raises(ValueError,match='candidate_ref|explicitly address'):flow._apply_decision(case,state,decision,derive_outcome=True,candidate_refs=refs)
    assert state==before

@pytest.mark.parametrize('fault',['private_source','private_claim'])
def test_private_candidates_never_enter_model_correction(hybrid,repository,monkeypatch,fault):
    case,flow,_=current_flow(hybrid,repository,monkeypatch);state=deepcopy(research_view(repository,case)['state'])
    state['sources']=[{'id':'private','text':'Private record','directory_record_id':'private'}]
    state['candidates']=[{'candidate_ref':'same','source_id':'private','claims':[]}]
    if fault=='private_claim':
        state['sources'].append({'id':'public','text':'Public record','source_profile_id':'profile','url':'https://example.com'})
        state['candidates'][0].update(source_id='public',claims=[{'source_id':'private'}])
    with pytest.raises(PermissionError,match='Private suppliers'):flow._apply_decision(case,state,ResearchDecision(action='finish',rationale='Authored privacy guard.'),derive_outcome=True,candidate_refs=[])

@pytest.mark.parametrize('fault',['blank_duplicate','case_duplicate','website_alias','renamed_bound','source_switch','website_switch'])
def test_ambiguous_duplicates_and_bound_identity_switches_are_rejected(hybrid,repository,monkeypatch,fault):
    case,flow,_=current_flow(hybrid,repository,monkeypatch);state=deepcopy(research_view(repository,case)['state'])
    text='Example Studio and Another Brand provide photography services in Dubai.'
    source={'id':'public','text':text,'title':'Photography suppliers','url':'https://example.com','source_profile_id':'profile','type':'page','source_family':'supplier'}
    old={'candidate_ref':'same','name':'Example Studio','website':'https://example.com/','source_id':'public','passage':text,'summary':'Existing potential lead.','claims':[],'questions':[]}
    state.update(sources=[source,{**source,'id':'other'}],candidates=[old],plan=['Evidence review'],phase='research')
    c={k:v for k,v in old.items() if k!='candidate_ref'};ref='same' if fault.endswith('_bound') or fault.endswith('_switch') else ''
    if fault=='blank_duplicate':c['website']=''
    elif fault=='case_duplicate':c.update(name=' example studio ',website='')
    elif fault=='website_alias':c['name']='Another Brand'
    elif fault=='renamed_bound':c['name']='Another Brand'
    elif fault=='source_switch':c['source_id']='other'
    else:c['website']='https://example.com/new-location'
    with pytest.raises(ValueError,match='candidate_ref|bound name or source|established website'):
        flow._apply_decision(case,state,ResearchDecision(action='finish',rationale='Authored duplicate guard.',candidates=[c]),derive_outcome=True,candidate_refs=[ref])

@pytest.mark.parametrize('keys',[[],['service','service']])
def test_correction_cannot_omit_or_duplicate_an_existing_supplier_claim(hybrid,repository,monkeypatch,keys):
    case,flow,_=current_flow(hybrid,repository,monkeypatch);state=deepcopy(research_view(repository,case)['state'])
    text='Example Studio offers event photography services in Dubai.'
    source={'id':'public','text':text,'title':'Example Studio','url':'https://example.com','source_profile_id':'profile','type':'page','source_family':'supplier'}
    claim={'claim_key':'service','statement':'Event photography is stated.','source_id':'public','passage':text}
    candidate={'candidate_ref':'same','name':'Example Studio','website':'','source_id':'public','passage':text,'summary':'Potential supplier only.','claims':[claim],'questions':[]}
    state.update(sources=[source],candidates=[candidate],phase='repair',plan=['Evidence review']);proposal={k:v for k,v in candidate.items() if k!='candidate_ref'};proposal['claims']=[{**claim,'claim_key':k} for k in keys]
    with pytest.raises(ValueError,match='claim_key'):
        flow._apply_decision(case,state,ResearchDecision(action='finish',rationale='Authored claim correction guard.',candidates=[proposal]),derive_outcome=True,candidate_refs=['same'])

def test_title_intake_successor_keeps_the_explicit_fact_schema():
    request=intake_request('fixture',facts_state(),{'jurisdiction':'Dubai'},categories=['Marketing & Media'],auto_title=True)
    assert request.prompt_version=='research-intake-v5-fact-roles-title-v1'
    assert 'role' in request.response_schema['properties']['known_details']['items']['required']
    assert 'exact substring' in request.prompt

@pytest.mark.parametrize('fault',['none','changed_fact'])
def test_rejected_buyer_fact_feedback_carries_only_its_exact_public_native_reference(fault):
    from saqr.workflows.research_privacy import review_feedback,PrivateContextRequired
    state=facts_state();state['confirmed_request_facts']=order.confirmed_request_facts(state);state.update(phase='repair',findings=[],coverage=[],open_points=[],resolution_history=[])
    items,_=final_review_items(state);state['review']={'complete':True,'fingerprint':review_fingerprint(state),'results':{i['item_id']:{'text_support':'unclear' if n==0 else 'supported','reason':'RAW REVIEWER TEXT MUST NOT BE SHARED'} for n,i in enumerate(items)}}
    public=public_state(state)
    if fault=='changed_fact':
        public['confirmed_request_facts'][0]['fact_ref']='wrong'
        with pytest.raises(PrivateContextRequired):review_feedback(state,public)
    else:
        packet=review_feedback(state,public);issue=packet['issues'][0]
        assert issue['fact_ref']==state['confirmed_request_facts'][0]['fact_ref'] and not issue['source_ids'] and 'statement' not in issue
        assert 'RAW REVIEWER' not in json.dumps(packet)

@pytest.mark.parametrize('kind',['search','model','handoff'])
def test_historical_real_investigations_cannot_dispatch_or_hand_over_under_the_new_contract(hybrid,repository,monkeypatch,kind):
    case,flow,_=current_flow(hybrid,repository,monkeypatch);state=deepcopy(research_view(repository,case)['state'])
    state.pop('request_facts_policy');state['order']['confirmed_scope_hash']=order.scope_hash(repository,case,state)
    repo=SimpleNamespace(require_case=lambda case:{**repository.require_case(case),'data_label':'user_supplied'},requirement_versions=repository.requirement_versions)
    state['order']['confirmed_scope_hash']=order.scope_hash(repo,case,state)
    with pytest.raises(ValueError,match='supplier-correction and buyer-fact policy'):order.execution_guard(repo,case,state,kind)
    state['pending']={'action':'intake'};order.execution_guard(repo,case,state,kind)

def test_complete_current_plan_is_schema_pinned_and_rationale_is_reviewed(hybrid,repository,monkeypatch):
    case,flow,calls=current_flow(hybrid,repository,monkeypatch);result=flow.drive(case)
    assert result['state']['review_current'] and result['state']['review']['complete']
    request,ctx=next((q,c) for q,c in calls if q.task=='research_plan')
    assert request.response_schema['properties']['plan']['const']==ctx['plan']
    received=next(a['result']['decision'] for a in result['actions'] if a['kind']=='model' and a['input']['task']=='research_plan' and a['status']=='completed')
    native=result['state'];items,_=final_review_items(native);rationale=next(x for x in items if x['kind']=='completion_rationale')
    assert rationale['statement']==native['completion_proposal']['rationale'] and not rationale['evidence_refs']
    before=review_fingerprint(native);native['completion_proposal']['rationale']='Changed unreviewed completion explanation.'
    assert review_fingerprint(native)!=before
    bad={'type':'object','properties':{'plan':request.response_schema['properties']['plan']},'required':['plan']}
    with pytest.raises(Exception):_local_response_schema(bad).validate({'plan':[*ctx['plan'],'Unrequested stage']})
    _local_response_schema(bad).validate({'plan':ctx['plan']})

@pytest.mark.parametrize(('status','owner'),[('needs_supplier','supplier'),('missing','buyer')])
def test_count_target_cannot_become_a_supplier_question_or_unknown_buyer_fact(hybrid,repository,monkeypatch,status,owner):
    case,flow,_=current_flow(hybrid,repository,monkeypatch);state=deepcopy(research_view(repository,case)['state']);state['plan']=['Evidence review'];state['order']['retrieval_action_id']='fixture_action'
    conditions=[{'request_key':c['key'],'area':'Evidence review','status':'missing','gap_owner':'public_source','reason':'More evidence remains needed.'} for c in state['research_conditions']]
    next(c for c in conditions if c['request_key']=='supplier_target').update(status=status,gap_owner=owner)
    decision=ResearchDecision(action='finish',rationale='Authored wrong target owner.',retrieval_assessment={'retrieval_action_id':'fixture_action','conditions':conditions,'next_step':'partial','reason':'The requested count is not met.'})
    with pytest.raises(ValueError,match='supplier-count target is research coverage'):order.apply_assessment(repository,case,state,decision)
    assert not state.get('retrieval_assessment')
