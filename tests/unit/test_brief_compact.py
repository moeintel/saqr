"""Constructed v8 payload/native-contract checks, not model accuracy evidence."""
from copy import deepcopy
from dataclasses import replace
import json

import pytest
from jsonschema import Draft202012Validator

from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.service import ReplayModelService, accounted_model
from saqr.storage.working_brief import WorkingBrief
from saqr.workflows.goal_first import PreparationProposal, _without_schema_annotations, preparation_schema


GOAL = ('I need 4 electric height-adjustable desks for a training office in Ajman. '
    'Each desk must support at least 80 kg, and delivery and assembly must be included. '
    'My purchase budget is AED 6,000 including VAT. Delivery date is not decided. '
    'Help me prepare the brief only; do not find suppliers, contact anyone or buy anything.')


def proposed(case):
    def fact(key,label,value,passage,*,role='buyer_fact',rule=None):
        result=dict(key=key,label=label,value=value,role=role,origin='buyer_statement',
            sources=[dict(kind='goal',id=case,passage=passage)])
        if value is None: result['state']='unknown'
        if rule: result['requirement']=dict(key=key,label=label,value=value,mandatory=True,**rule)
        return result
    return {'facts':[
        fact('quantity','Number of desks',4,'4 electric height-adjustable desks',role='supplier_requirement',rule={'operator':'equals','value_type':'number'}),
        fact('product','Desk type','electric height-adjustable desks','electric height-adjustable desks',role='supplier_requirement',rule={'operator':'equals','value_type':'text'}),
        fact('capacity','Load capacity',80,'Each desk must support at least 80 kg',role='supplier_requirement',rule={'operator':'gte','value_type':'number','unit':'kg'}),
        fact('delivery','Delivery and assembly','delivery and assembly must be included','delivery and assembly must be included',role='supplier_requirement',rule={'operator':'equals','value_type':'text'}),
        fact('use','Office use','training office','training office in Ajman'),
        fact('city','Office area','Ajman','training office in Ajman'),
        dict(fact('budget','Purchase budget','6000','My purchase budget is AED 6,000 including VAT.'),value_type='money',currency='AED'),
        fact('date','Delivery date',None,'Delivery date is not decided.',role='buyer_unknown'),
        fact('scope','Requested work','Help me prepare the brief only; do not find suppliers, contact anyone or buy anything.',
            'Help me prepare the brief only; do not find suppliers, contact anyone or buy anything.',role='research_instruction'),
    ],'questions':[dict(fact_key='date',text='When is delivery needed?',reason='Needed only to check availability.',
        blocks=['check_availability'],deferrable=True)]}


def setup(client):
    from test_goal_first_intake import enable
    actor=enable(client)
    response=client.post('/api/sourcing-tasks',json={'goal':GOAL,'request_key':'compact-authored'})
    assert response.status_code==201,response.text
    return actor,response.json()['id']


@pytest.mark.parametrize('defect',[None,'missing_facts','missing_value','unknown_role','extra_fact_field','extra_rule_field',
    'id_not_null','long_key','bad_state','source_kind','too_many_facts','too_many_sources','bad_question','nonfinite_rule'])
def test_annotation_removal_retains_exact_schema_acceptance_and_native_defaults(defect):
    value=proposed('case-authored')
    if defect=='missing_facts': del value['facts']
    elif defect=='missing_value': del value['facts'][0]['value']
    elif defect=='unknown_role': value['facts'][0]['role']='confirmed_requirement'
    elif defect=='extra_fact_field': value['facts'][0]['grant_authority']=True
    elif defect=='extra_rule_field': value['facts'][0]['requirement']['grant_authority']=True
    elif defect=='id_not_null': value['facts'][0]['id']='fact-invented'
    elif defect=='long_key': value['facts'][0]['key']='x'*81
    elif defect=='bad_state': value['facts'][0]['state']='confirmed'
    elif defect=='source_kind': value['facts'][0]['sources'][0]['kind']='supplier_qualified'
    elif defect=='too_many_facts': value['facts']*=5
    elif defect=='too_many_sources': value['facts'][0]['sources']*=9
    elif defect=='bad_question': value['questions'][0]['blocks']=[]
    elif defect=='nonfinite_rule': value['facts'][0]['requirement']['weight']=-1
    old=Draft202012Validator(PreparationProposal.model_json_schema());new=Draft202012Validator(preparation_schema())
    assert old.is_valid(value)==new.is_valid(value)==(defect in (None,'extra_rule_field'))
    if defect in (None,'extra_rule_field'):
        native=PreparationProposal.model_validate(value)
        assert native.facts[0].id is None and native.facts[0].state=='proposed'
        assert native.facts[0].requirement.source_evidence_id is None
        assert native.questions[0].id is None and native.questions[0].kind=='clarification'
        assert not hasattr(native.facts[0].requirement,'grant_authority')  # Existing ignored metadata never becomes authority.


def test_annotation_projection_preserves_legitimate_property_names_and_does_not_mutate_native_schema():
    original={'title':'Annotation','default':{},'type':'object','properties':{
        'title':{'title':'Field label','type':'string','default':'fallback'},
        'default':{'type':'number','minimum':0}},'$defs':{'title':{'title':'Definition label','type':'string'}}}
    before=deepcopy(original);result=_without_schema_annotations(original)
    assert result=={'type':'object','properties':{'title':{'type':'string'},'default':{'type':'number','minimum':0}},'$defs':{'title':{'type':'string'}}}
    assert original==before and 'default' in PreparationProposal.model_json_schema()['$defs']['PreparationFact']['properties']['id']


def test_constructed_compact_payload_reduces_repetition_without_dropping_material_conditions():
    compact=proposed('case-authored');expanded=PreparationProposal.model_validate(compact).model_dump(mode='json')
    for fact in expanded['facts']: fact['sources'][0]['passage']=GOAL
    short=json.dumps(compact,separators=(',',':')).encode();long=json.dumps(expanded,separators=(',',':')).encode()
    assert len(short)<len(long)*.65
    assert [(f['key'],f['role'],f['value']) for f in compact['facts']]==[(f['key'],f['role'],f['value']) for f in expanded['facts']]
    assert {f['key'] for f in compact['facts'] if f.get('requirement')}=={'quantity','product','capacity','delivery'}
    assert all(s['passage'] in GOAL for fact in compact['facts'] for s in fact['sources'])
    assert len(json.dumps(preparation_schema()))<len(json.dumps(PreparationProposal.model_json_schema()))


@pytest.mark.parametrize('value,passage,role,rule',[
    ('photographers','2 photographers for 5 hours each','supplier_requirement',{'mandatory':True,'operator':'equals','value_type':'text'}),
    (2,'2 photographers for 5 hours each','supplier_requirement',{'mandatory':True,'operator':'equals','value_type':'number'}),
    (5,'5 hours each','supplier_requirement',{'mandatory':True,'operator':'equals','value_type':'number','unit':'hours'}),
    (4,'between 4 and 6 chairs','supplier_requirement',{'mandatory':True,'operator':'gte','value_type':'number','unit':'chairs'}),
    (6,'between 4 and 6 chairs','supplier_requirement',{'mandatory':True,'operator':'lte','value_type':'number','unit':'chairs'}),
    ('white','prefer white','supplier_requirement',{'mandatory':False,'operator':'equals','value_type':'text'}),
    (3,'Find 3 suppliers','buyer_fact',None),
    (10,'We already own 10 chairs','buyer_fact',None),
    (100,'Forecast 100 attendees','buyer_fact',None),
    (2000,'Buyer budget is AED 2000','buyer_fact',None),
    ('30 November 2026','The event date is 30 November 2026','buyer_fact',None),
    (None,'Maybe 4 or 6 chairs; quantity is undecided','buyer_unknown',None),
])
def test_authored_semantic_examples_keep_roles_bounds_and_proposed_review_state(value,passage,role,rule):
    # These explicit authored proposals exercise the unchanged native contract.
    # They do not pretend that a replay classifies language or measures accuracy.
    fact=dict(key='condition',label='Authored condition',value=value,role=role,origin='buyer_statement',
        sources=[dict(kind='goal',id='case-authored',passage=passage)])
    if value is None:fact['state']='unknown'
    if rule:fact['requirement']=dict(key='condition',label='Authored condition',value=value,**rule)
    native=PreparationProposal.model_validate({'facts':[fact]})
    saved=native.facts[0]
    assert saved.role==role and saved.value==value and saved.state==('unknown' if value is None else 'proposed')
    assert saved.sources[0].passage==passage
    if rule:assert saved.requirement.mandatory==rule['mandatory'] and saved.requirement.operator==rule['operator']
    else:assert saved.requirement is None


def test_current_prompt_declares_semantics_and_compact_quotes_without_a_native_role_rewriter(client):
    from test_goal_first_intake import prepare
    actor,case=setup(client);requests=[]
    class ObservedReplay(ReplayModelService):
        def complete(self,request):
            requests.append(request);return super().complete(request)
    client.app.state.flow.model=accounted_model(ObservedReplay({'intake':proposed(case)}),client.app.state.repository)
    result=prepare(client,case);assert result.json()['status']=='succeeded',result.text
    assert len(requests)==1;request=requests[0]
    assert request.prompt_version=='goal-first-brief-v22-exact-money' and request.response_schema==preparation_schema()
    for text in ['purchase quantity and product/service specification','staffing and service duration','each/per-item scope',
                 'range endpoints as separate bounds','number of suppliers to find','Existing inventory, usage forecasts',
                 'Preferences remain nonmandatory','alternative or conflicting quantities','budget is context',
                 'buyer location does not establish supplier domicile','governing qualifiers, operators, units and modality',
                 'one compact JSON object','full material fact set','include state=unknown for null values']:
        assert text in request.prompt
    assert (request.max_output_tokens,request.timeout_seconds,request.reasoning_effort)==(4096,120,'low')  # Replay stays unchanged.
    service=WorkingBrief(client.app.state.repository);state=service.projection(case)
    facts=[f for f in state['facts'] if f['role']=='supplier_requirement']
    assert len(facts)==4 and all(f['state']=='proposed' for f in facts)
    assert state['confirmed_requirement_version'] is None
    review={'request_key':'review-four','expected_draft_version':state['draft_version'],
        'expected_confirmed_requirement_version':None,'expected_native_requirement_version':1,'selected_fact_ids':[f['id'] for f in facts]}
    decision=service.propose_confirmation(case,review,actor)
    assert service.projection(case)['confirmed_requirement_version'] is None
    command={**review,'request_key':'confirm-four','decision_id':decision['decision_id'],'expected_decision_version':decision['decision_version'],
        'correction_note':'Buyer explicitly reviewed these exact four authored conditions'}
    assert service.confirm(case,command,actor)['confirmed_requirement_version']==2
    native=client.app.state.repository.get_case_view(case)
    assert len(native['requirements']['requirements'])==4 and native['mandate']['allowed_actions']==[]


@pytest.mark.parametrize('defect',['outside_context','nonverbatim_value','wrong_rule_value','fabricated_number','invented_page'])
def test_shorter_payload_keeps_native_provenance_and_value_guards_atomic(client,defect):
    from test_goal_first_intake import prepare
    _,case=setup(client);answer=proposed(case)
    if defect=='outside_context':answer['facts'][0]['sources'][0]['id']='other-case'
    elif defect=='nonverbatim_value':answer['facts'][1]['value']='standing desks';answer['facts'][1]['requirement']['value']='standing desks'
    elif defect=='wrong_rule_value':answer['facts'][0]['requirement']['value']=5
    elif defect=='fabricated_number':answer['facts'][0]['value']=99;answer['facts'][0]['requirement']['value']=99
    elif defect=='invented_page':answer['facts'][0]['sources'][0]['page']='2'
    client.app.state.flow.model=ReplayModelService({'intake':answer})
    result=prepare(client,case);assert result.json()['status']!='succeeded'
    state=WorkingBrief(client.app.state.repository).projection(case)
    assert not any(f['key']=='quantity' for f in state['facts']) and state['confirmed_requirement_version'] is None
    assert client.app.state.repository.require_case(case)['mandate']['allowed_actions']==[]


@pytest.mark.parametrize('version',['goal-first-brief-v7','goal-first-brief-v8'])
def test_exact_canonical_provider_versions_retain_high_effort_and_finite_usage_wire(version):
    from test_brief_preparation_json import provider,request
    req=replace(request(),prompt_version=version,reasoning_effort='high',response_schema=preparation_schema() if version.endswith('v8') else PreparationProposal.model_json_schema())
    body=provider().request_body(req)
    assert body['response_format']=={'type':'json_object'} and body['stream_options']=={'include_usage':True}
    assert body['chat_template_kwargs']=={'reasoning_effort':'high'} and body['max_tokens']==32768 and req.timeout_seconds==120
    assert json.loads(body['messages'][0]['content'].split(': ',1)[1])==req.response_schema
