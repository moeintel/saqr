"""Authored v11 extraction round trips; not model quality or latency evidence."""
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
import json

import pytest
from jsonschema import Draft202012Validator
from pydantic import ValidationError

from saqr.model_service.service import AccountedModelService, ModelUnavailable
from saqr.storage.database import json_digest, json_text
from saqr.workflows.goal_first import (BriefRule, PreparationExtraction, PreparationFact, PreparationProposal,
    PreparationQuestion, PreparationRuleMetadata, expand_extraction, extraction_schema, preparation_schema)


def wire(proposal):
    """Authored fixture serialization, never an application response repair."""
    result=deepcopy(proposal)
    for fact in result['facts']:
        fact.pop('id',None);fact.pop('state',None)
        fact['value_json']=json.dumps(fact.pop('value'),allow_nan=False,separators=(',',':'))
        if fact.get('requirement'):
            fact['requirement'].pop('key',None);fact['requirement'].pop('value',None)
    for question in result.get('questions',[]):question.pop('id',None)
    return result


def fact(value='desks',**changes):
    return dict(key='product',label='Fact label',role='buyer_fact',value_json=json.dumps(value),origin='buyer_statement',
        sources=[dict(kind='goal',id='case-authored',passage='4 desks are requested',page=None)],**changes)


@pytest.mark.parametrize('value',[None,False,True,0,4,-1,2.5,'desks','zero 0',[],[False,0,{'quoted':'<exact> "text"'}],{}, {'a':[1,None,True]}])
def test_every_native_json_type_round_trips_without_value_or_authority_inference(value):
    body=fact(value)
    questions=[]
    if value is None:
        body['role']='buyer_unknown';questions=[dict(fact_key='product',text='Which product?',reason='Clarify the saved need.',blocks=['lookup_records'])]
    result=expand_extraction({'facts':[body],'questions':questions})
    saved=result.facts[0]
    assert saved.value==value and type(saved.value) is type(value)
    assert saved.state==('unknown' if value is None else 'proposed') and saved.id is None
    assert saved.role==body['role'] and saved.sources[0].model_dump(mode='json')==body['sources'][0]


def test_all_native_fields_and_distinct_rule_label_round_trip_through_canonical_validation():
    native=dict(facts=[dict(key='load',label='Fact capacity',role='supplier_requirement',value=80,origin='document_extraction',
        sources=[dict(kind='document',id='document-authored',page='2',passage='Each desk supports at least 80 kg')],
        requirement=dict(key='load',label='Distinct supplier condition',value=80,mandatory=False,operator='gte',unit='kg',
            weight=3.5,value_type='number',tolerance=0,source_evidence_id=None,source_note='Exact buyer note',valid_until='2026-11-30T12:00:00+00:00'))],
        questions=[dict(fact_key='load',text='Confirm this preference?',reason='Buyer review remains explicit.',kind='constraint_confirmation',
            blocks=['qualify_supplier'],deferrable=False)])
    assert expand_extraction(wire(native))==PreparationProposal.model_validate(native)
    assert set(PreparationRuleMetadata.model_fields)==set(BriefRule.model_fields)-{'key','value'}
    assert set(PreparationExtraction.model_fields)=={'facts','questions'}
    assert set(type(PreparationExtraction.model_validate(wire(native)).facts[0]).model_fields)==set(PreparationFact.model_fields)-{'id','state','value'}|{'value_json'}
    assert set(type(PreparationExtraction.model_validate(wire(native)).questions[0]).model_fields)==set(PreparationQuestion.model_fields)-{'id'}


@pytest.mark.parametrize('label',[None,'Distinct rule label'])
def test_only_explicit_label_default_uses_fact_label(label):
    body=fact(4);body['role']='supplier_requirement';body['requirement']={'label':label,'mandatory':True,'value_type':'number'}
    rule=expand_extraction({'facts':[body]}).facts[0].requirement
    assert rule.key=='product' and rule.value==4 and rule.label==(label if label is not None else 'Fact label')


@pytest.mark.parametrize('raw',['', 'not JSON','4 trailing','{"a":1,"a":2}','{"a":{"x":1,"x":2}}','NaN','Infinity','-Infinity','1e309'])
def test_invalid_duplicate_nonfinite_or_trailing_value_json_is_rejected(raw):
    body=fact();body['value_json']=raw
    with pytest.raises((ValueError,ValidationError)):expand_extraction({'facts':[body]})


@pytest.mark.parametrize('value',['a'*4000,[[[[[0]]]]],{'x':'a'*3995}])
def test_native_value_byte_and_depth_limits_remain_binding(value):
    with pytest.raises((ValueError,ValidationError)):expand_extraction({'facts':[fact(value)]})


@pytest.mark.parametrize('defect',['id','state','role','empty_label','missing_mandatory','injected_key','injected_value','evidence_pointer','unknown_question','deferral','rule_type','invalid_date'])
def test_no_native_fields_or_consistency_rule_can_be_bypassed(defect):
    body=fact(4);body['role']='supplier_requirement';body['requirement']={'mandatory':True,'operator':'equals','value_type':'number'};questions=[]
    if defect=='id':body['id']=None
    elif defect=='state':body['state']='confirmed'
    elif defect=='role':body['role']='confirmed_requirement'
    elif defect=='empty_label':body['requirement']['label']=''
    elif defect=='missing_mandatory':del body['requirement']['mandatory']
    elif defect=='injected_key':body['requirement']['key']='other'
    elif defect=='injected_value':body['requirement']['value']=5
    elif defect=='evidence_pointer':body['requirement']['source_evidence_id']='evidence-invented'
    elif defect=='unknown_question':body['value_json']='null'
    elif defect=='deferral':questions=[dict(fact_key='product',text='Question?',reason='Native deferral guard.',blocks=['qualify_supplier'],deferrable=True)]
    elif defect=='rule_type':body['requirement']['operator']='contains'
    elif defect=='invalid_date':body['requirement']['valid_until']='tomorrow'
    with pytest.raises((ValueError,ValidationError)):expand_extraction({'facts':[body],'questions':questions})


def test_schema_is_complete_closed_nonrecursive_and_does_not_change_the_canonical_contract():
    schema=extraction_schema();serialized=json.dumps(schema)
    assert '$ref' not in serialized and '$defs' not in schema
    validator=Draft202012Validator(schema)
    assert validator.is_valid({'facts':[fact(0)]})
    assert not validator.is_valid({'facts':[fact()] ,'confirm':True})
    assert not validator.is_valid({'facts':[fact()|{'value':4}]})
    assert not validator.is_valid({'facts':[fact()|{'requirement':{}}]})
    assert '$defs' in preparation_schema() and 'value' in PreparationFact.model_fields


@pytest.mark.parametrize('defect',[None,'duplicate','malformed','extra','wrong_type'])
def test_v11_hosted_and_complete_local_dto_schema_capture_terminal_usage_before_rejection(monkeypatch,defect):
    from test_brief_preparation_json import provider,request,stream_transport
    content=json.dumps({'facts':[fact(4)]})
    if defect=='duplicate':content='{"facts":[],"facts":[]}'
    elif defect=='malformed':content='{"facts":'
    elif defect=='extra':content=json.dumps({'facts':[fact(4)],'grant_authority':True})
    elif defect=='wrong_type':content=json.dumps({'facts':[fact(4)|{'value_json':4}]})
    req=replace(request(),prompt_version='goal-first-brief-v11',reasoning_effort='medium',response_schema=extraction_schema())
    sent,captured=stream_transport(monkeypatch,content)
    run=lambda:provider()._complete(req,capture_usage=lambda value,**kwargs:captured.append(value))
    if defect:
        with pytest.raises(ModelUnavailable) as failed:run()
        assert failed.value.attribution['input_units']==31 and failed.value.attribution['output_units']==47
    else:assert expand_extraction(run().content).facts[0].value==4
    assert len(sent)==len(captured)==1 and captured[0]['provider_total_units']==78
    body=sent[0][0]
    assert body['response_format']=={'type':'json_schema','json_schema':{'name':'saqr_response','strict':True,'schema':extraction_schema()}}
    assert body['stream'] and body['stream_options']=={'include_usage':True}
    assert body['max_tokens']==32768 and body['chat_template_kwargs']=={'reasoning_effort':'medium'}


def test_v10_low_canonical_wire_and_other_provider_replay_profiles_remain_exact(repository):
    from test_brief_preparation_json import provider,request
    selected=provider();old=replace(request(),prompt_version='goal-first-brief-v10',response_schema=preparation_schema(),reasoning_effort='low')
    old_body=selected.request_body(old)
    assert old_body['response_format']=={'type':'json_object'} and old_body['chat_template_kwargs']=={'reasoning_effort':'low'}
    assert AccountedModelService(repository,selected).brief_preparation_format=='compact_v1'
    other=AccountedModelService(repository,provider('other-model'))
    assert other.brief_preparation_format=='native' and other.brief_preparation_reasoning_effort=='low'
    assert other.brief_preparation_output_tokens==4096


@pytest.mark.parametrize('defect',[None,'page','source','text_value','numeric_value','unknown_question'])
def test_native_v11_exact_context_usage_reservation_and_idempotency_stay_binding(client,monkeypatch,defect):
    from test_brief_preparation_bound import setup_preparation
    from test_goal_first_intake import prepare
    from saqr.storage.working_brief import WorkingBrief
    case,repo,sent=setup_preparation(client,monkeypatch,'IFM/K2-Horizon-375B-A23B',proposal_defect=defect)
    before=repo.get_case_view(case['id']);working_before=WorkingBrief(repo).projection(case['id'])
    result=prepare(client,case['id'])
    expected='succeeded' if defect is None else 'stale' if defect in {'text_value','numeric_value','unknown_question'} else 'fallback'
    assert result.json()['status']==expected,result.text
    if defect is not None:
        error=repo.database.fetch_one('SELECT error FROM sourcing_preparations')['error']
        assert error=={'page':'Proposal cited a source outside the supplied preparation context',
            'source':'Proposal cited a source outside the supplied preparation context',
            'text_value':'A text value must occur in its exact source passage',
            'numeric_value':'A numeric fact must preserve its exact source value',
            'unknown_question':'Every unknown fact needs a question'}[defect]
    assert len(sent)==1
    body,timeout=sent[0];row=repo.database.fetch_one('SELECT * FROM model_calls')
    assert row['prompt_version']=='goal-first-brief-v11' and row['usage_state']=='reported' and row['usage_receipt_sha256']
    assert row['request_fingerprint']==json_digest([client.app.state.flow.model.binding_id,body])
    assert timeout==120 and body['max_tokens']==32768 and body['chat_template_kwargs']=={'reasoning_effort':'medium'}
    op=repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model'")
    assert sum(len(m['content'].encode()) for m in body['messages'])<=op['reserved_units']-32768
    assert op['actual_units']=='50'
    again=client.post(f"/api/cases/{case['id']}/working-brief/prepare",json={'request_key':'prepare-one','expected_draft_version':1,'expected_input_version':1})
    assert again.json()['id']==result.json()['id'] and len(sent)==1 and repo.database.fetch_one('SELECT * FROM model_calls')==row
    state=WorkingBrief(repo).projection(case['id']);after=repo.get_case_view(case['id'])
    assert state['confirmed_requirement_version'] is None and after['requirements']==before['requirements'] and after['mandate']==before['mandate']
    if defect is None:
        assert state['facts'][0]['role']=='supplier_requirement' and all(f['state']=='proposed' for f in state['facts'])
    elif expected=='stale':
        assert state['facts']==working_before['facts'] and state['draft_version']==working_before['draft_version']
    else:
        assert state['facts'][0]['key']=='goal' and state['facts'][0]['role']=='buyer_fact'


@pytest.mark.parametrize('task,agent,version,effort',[
    ('intake','brief','goal-first-brief-v8','high'),
    ('intake','brief','goal-first-brief-v9','medium'),
    ('intake','brief','goal-first-brief-v10','low'),
    ('agent_conversation','brief','goal-first-brief-conversation-v8','high'),
    ('agent_conversation','qualification','agent-conversation-v7','high'),
    ('research_intake','research','research-intake-v5-fact-roles','high'),
])
def test_all_previous_exact_request_bodies_match_preserved_provider(task,agent,version,effort):
    import runpy
    from test_brief_preparation_json import provider,request
    previous=Path(__file__).resolve().parents[2]/'docs/history/governance/implementation/brief-speed-format-2026-10-28/phase-v11/before/backend/src/saqr/model_service/providers/openai_compatible.py'
    old=runpy.run_path(str(previous))['OpenAICompatibleProvider'](base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    schema=preparation_schema() if task=='intake' else {'type':'object','properties':{},'required':[],'additionalProperties':False}
    req=replace(request(),task=task,agent=agent,prompt_version=version,reasoning_effort=effort,response_schema=schema)
    assert provider().request_body(req)==old.request_body(req)


def test_native_rule_strings_preserve_whitespace_and_padded_invalid_dates_stay_invalid():
    native=dict(facts=[dict(key='capacity',label='Fact capacity',role='supplier_requirement',value=80,origin='buyer_statement',
        sources=[dict(kind='goal',id='case-authored',passage='at least 80 kg')],
        requirement=dict(key='capacity',label='  Exact rule label  ',value=80,mandatory=True,operator='gte',
            unit=' kg ',value_type='number',source_note='  Exact note  '))],questions=[])
    actual=expand_extraction(wire(native));expected=PreparationProposal.model_validate(native)
    assert actual==expected
    rule=actual.facts[0].requirement
    assert (rule.label,rule.unit,rule.source_note)==('  Exact rule label  ',' kg ','  Exact note  ')
    native['facts'][0]['requirement']['valid_until']=' 2026-11-30T12:00:00+00:00 '
    with pytest.raises(ValidationError):PreparationProposal.model_validate(native)
    with pytest.raises(ValidationError):expand_extraction(wire(native))
