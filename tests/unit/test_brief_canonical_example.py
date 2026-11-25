from conftest import legacy_model_request
"""One explicit canonical JSON preparation; examples never become case evidence."""
import ast
from copy import deepcopy
from dataclasses import replace
from io import BytesIO
import json
from pathlib import Path
import runpy

import pytest

from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.service import AccountedModelService,ModelUnavailable
from saqr.storage.database import json_digest,json_text
from saqr.workflows import goal_first
from test_brief_preparation_json import provider,request,canonical

ROOT=Path(__file__).resolve().parents[2]
PHASE=ROOT/'docs/history/governance/implementation/brief-completion-2026-10-28/phase-canonical-example'


def req(**changes):
    return replace(request(),**({'prompt_version':'goal-first-brief-v15','reasoning_effort':'high','response_schema':goal_first.preparation_schema()}|changes))


class Response(BytesIO):
    status=200
    headers={'x-request-id':'authored-canonical-request'}


def envelope(answer=None,*,finish='stop',reported=True):
    result={'id':'authored-canonical-response','choices':[{'index':0,'finish_reason':finish,
        'message':{'content':json.dumps(canonical()) if answer is None else answer}}]}
    if reported:result['usage']={'prompt_tokens':63,'completion_tokens':41,'total_tokens':104,'completion_tokens_details':{'reasoning_tokens':7}}
    return result


def install(monkeypatch,body):
    sent=[]
    def exchange(request,*,timeout):
        sent.append((json.loads(request.data),timeout))
        return Response(json.dumps(body).encode())
    monkeypatch.setattr(module,'urlopen',exchange)
    return sent


def test_v15_explicitly_requests_buffered_canonical_json_and_keeps_full_schema_high_and_finite_bounds():
    body=provider().request_body(req())
    assert body['response_format']=={'type':'json_object'}
    assert not {'tools','tool_choice','stream','stream_options'}&body.keys()
    assert json.loads(body['messages'][0]['content'].split(': ',1)[1])==goal_first.preparation_schema()
    assert body['max_tokens']==32768 and req().timeout_seconds==120 and body['chat_template_kwargs']=={'reasoning_effort':'high'}
    assert provider().conversation_profile=={'max_output_tokens':32768,'timeout_seconds':120,'reasoning_effort':'high'}


def test_the_public_format_example_is_valid_canonical_proposed_data_without_case_authority():
    proposal=goal_first.PreparationProposal.model_validate(goal_first.FORMAT_EXAMPLE_PROPOSAL)
    assert len(proposal.facts)==2 and {f.value for f in proposal.facts}=={'reusable storage crates',7}
    for fact in proposal.facts:
        assert fact.state=='proposed' and fact.id is None
        assert fact.requirement.key==fact.key and fact.requirement.value==fact.value
        assert fact.requirement.mandatory and fact.sources[0].id=='format-example'
        assert fact.sources[0].passage==goal_first.FORMAT_EXAMPLE_SOURCE['passage']
    assert 'not case evidence' in goal_first.FORMAT_EXAMPLE_GUIDANCE and 'Never cite or append' in goal_first.FORMAT_EXAMPLE_GUIDANCE


@pytest.mark.parametrize('changes',[{'agent':'qualification'},{'task':'research_intake'},{'prompt_version':'goal-first-brief-v16'}])
def test_new_json_contract_is_exactly_provider_task_role_and_version_bound(changes):
    selected=provider()
    if 'agent' in changes or 'task' in changes:
        with pytest.raises(ValueError): req(**changes)
        return
    r=req(**changes);body=selected.request_body(r)
    assert not selected._buffered_brief_preparation_request(r) and not selected._brief_json_request(r)
    assert body['response_format']['type']=='json_schema' and 'stream' not in body


@pytest.mark.parametrize('reported',[False,True])
def test_one_complete_canonical_reply_keeps_reported_or_unknown_usage_without_an_extra_turn(monkeypatch,reported):
    sent=install(monkeypatch,envelope(reported=reported));observed=[]
    result=provider()._complete(req(),capture_usage=lambda value,**kwargs:observed.append(value))
    assert result.content==canonical() and result.finish_reason=='stop'
    assert result.input_units==(63 if reported else None) and result.output_units==(41 if reported else None)
    assert len(sent)==len(observed)==1 and observed[0]['provider_outcome']=='response'


@pytest.mark.parametrize('defect',['tool_finish','tool_message','legacy_action','multiple_choices','missing_finish','fenced','prose','duplicate','nonfinite','infinite_float','extra_field'])
def test_canonical_content_has_no_tool_or_json_repair_fallback_and_retains_terminal_usage(monkeypatch,defect):
    body=envelope();choice=body['choices'][0];message=choice['message']
    if defect=='tool_finish':choice['finish_reason']='tool_calls'
    elif defect=='tool_message':message['tool_calls']=[{'id':'bad','type':'function','function':{'name':'propose_sourcing_brief','arguments':'{}'}}]
    elif defect=='legacy_action':message['function_call']={'name':'propose_sourcing_brief','arguments':'{}'}
    elif defect=='multiple_choices':body['choices'].append(deepcopy(choice))
    elif defect=='missing_finish':choice['finish_reason']=None
    elif defect=='fenced':message['content']='```json\n'+message['content']+'\n```'
    elif defect=='prose':message['content']='Here is the brief: '+message['content']
    elif defect=='duplicate':message['content']='{"facts":[],"facts":[],"questions":[]}'
    elif defect=='nonfinite':message['content']='{"facts":NaN,"questions":[]}'
    elif defect=='infinite_float':message['content']='{"facts":[{"key":"x","label":"X","role":"buyer_fact","value":1e309,"origin":"buyer_statement","sources":[]}],"questions":[]}'
    elif defect=='extra_field':message['content']='{"facts":[],"questions":[],"approve":true}'
    sent=install(monkeypatch,body);observed=[]
    with pytest.raises(ModelUnavailable) as caught:provider()._complete(req(),capture_usage=lambda value,**kwargs:observed.append(value))
    assert len(sent)==len(observed)==1 and caught.value.attribution['input_units']==63 and caught.value.attribution['output_units']==41


@pytest.mark.parametrize('boundary',[None,'</ifm|think>','</ifm|think></ifm|think>'])
def test_only_the_existing_single_explicit_ifm_boundary_can_delimit_a_canonical_final(monkeypatch,boundary):
    body=envelope();body['choices'][0]['message']={'content':None,'reasoning_content':'Authored scratch'+(boundary or '')+json.dumps(canonical())}
    sent=install(monkeypatch,body);observed=[]
    run=lambda:provider()._complete(req(),capture_usage=lambda value,**kwargs:observed.append(value))
    if boundary=='</ifm|think>':assert run().content==canonical()
    else:
        with pytest.raises(ModelUnavailable):run()
    assert len(sent)==len(observed)==1


def test_native_prompt_keeps_all_prior_instructions_and_an_unchanged_actual_source_packet(client):
    from test_goal_first_intake import enable,create,model_proposal,prepare
    from saqr.model_service.service import ReplayModelService,accounted_model
    enable(client);case=create(client);captured=[]
    class Replay(ReplayModelService):
        def complete(self,r):captured.append(r);return super().complete(r)
    client.app.state.flow.model=accounted_model(Replay({'intake':model_proposal(case['id'])}),client.app.state.repository)
    assert prepare(client,case['id']).json()['status']=='succeeded'
    tree=ast.parse((PHASE/'before/backend/src/saqr/workflows/goal_first.py').read_text())
    previous=next(k.value.left.value for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)
        and n.func.id=='ModelRequest' for k in n.keywords if k.arg=='prompt')
    r=captured[0];prefix,packet=r.prompt.rsplit('\n',1)
    assert r.prompt_version=='goal-first-brief-v22-exact-money' and prefix.replace('Represent monetary amounts as value_type money, exact plain decimal strings and explicit currency, with literal unit/basis. Never use JSON numbers for money. Unknown currency remains unresolved. ', '')==previous.rstrip('\n')+' '+goal_first.FORMAT_EXAMPLE_GUIDANCE
    context=json.loads(packet);assert set(context)=={'sources','working_facts'}
    assert context['sources']==[{'kind':'goal','id':case['id'],'passage':case['description'],'page':None}]
    assert 'format-example' not in packet and 'reusable storage crates' not in packet
    assert (r.max_output_tokens,r.timeout_seconds,r.reasoning_effort)==(4096,120,'low')
    current_tree=ast.parse((ROOT/'backend/src/saqr/workflows/goal_first.py').read_text())
    for name in ['_without_schema_annotations','preparation_schema']:
        old=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
        new=next(n for n in current_tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
        assert ast.dump(old,include_attributes=False)==ast.dump(new,include_attributes=False)


@pytest.mark.parametrize('defect',[None,'example_source','native_value','missing_finish'])
def test_current_native_canonical_proposal_requires_actual_provenance_and_preserves_all_accounting(client,monkeypatch,defect):
    from test_goal_first_intake import enable,create,model_proposal,prepare
    from saqr.storage.working_brief import WorkingBrief
    enable(client);case=create(client);repo=client.app.state.repository
    repo.database.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?",(case['id'],))
    for name in ('SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION'):monkeypatch.setenv(name,'0')
    proposal=deepcopy(goal_first.FORMAT_EXAMPLE_PROPOSAL) if defect=='example_source' else model_proposal(case['id'])
    if defect=='native_value':proposal['facts'][0]['value']='CPUs';proposal['facts'][0]['requirement']['value']='CPUs'
    body=envelope(json.dumps(proposal),finish=None if defect=='missing_finish' else 'stop');sent=install(monkeypatch,body)
    model=AccountedModelService(repo,provider());client.app.state.flow.model=model
    checked=[];original=goal_first.require_assistance
    def check(*args,**kwargs):checked.append(kwargs['request']);return original(*args,**kwargs)
    monkeypatch.setattr(goal_first,'require_assistance',check)
    result=prepare(client,case['id']);assert result.status_code==200
    assert (result.json()['status']=='succeeded')==(defect is None),result.text
    assert len(sent)==len(checked)==1 and checked[0].reasoning_effort=='high'
    row=repo.database.fetch_one('SELECT * FROM model_calls');op=repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model'");budget=repo.database.fetch_one('SELECT * FROM budget_reservations')
    assert row['prompt_version']=='goal-first-brief-v22-exact-money' and row['input_units']==63 and row['output_units']==41
    assert row['usage_state']=='reported' and row['usage_receipt_sha256']
    assert row['request_fingerprint']==json_digest([model.binding_id,sent[0][0]])
    assert op['reserved_units']==len(checked[0].prompt.encode())+len(json_text(checked[0].response_schema).encode())+2048+32768
    if defect=='missing_finish':assert op['state']=='uncertain' and op['actual_units'] is None and budget['status']=='uncertain'
    else:assert op['actual_units']=='104' and budget['status']=='settled'
    state=WorkingBrief(repo).projection(case['id']);assert state['confirmed_requirement_version'] is None
    assert not any(s['id']=='format-example' for f in state['facts'] for s in f['sources'])
    assert not any(f['value']=='reusable storage crates' for f in state['facts'])
    repeated=client.post(f"/api/cases/{case['id']}/working-brief/prepare",json={'request_key':'prepare-one','expected_draft_version':1,'expected_input_version':1})
    assert repeated.json()['id']==result.json()['id'] and len(sent)==1 and repo.database.fetch_one('SELECT * FROM model_calls')==row


def test_every_previous_request_body_including_rejected_tools_remains_exact():
    previous=runpy.run_path(str(PHASE/'before/backend/src/saqr/model_service/providers/openai_compatible.py'))['OpenAICompatibleProvider'](
        base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    for version,effort in [('v9','medium'),('v10','low'),('v11','medium'),('v12','high'),('v13','high'),('v14','high')]:
        r=req(prompt_version='goal-first-brief-'+version,reasoning_effort=effort)
        assert previous.request_body(legacy_model_request(r))==provider().request_body(r)
