"""One-variable local research profile; no provider call or quality claim."""
import ast
from copy import deepcopy
from dataclasses import replace
from pathlib import Path

from saqr.model_service.service import AccountedModelService
from saqr.storage.database import json_digest
from saqr.workflows import goal_first


def test_v11_native_path_retains_exact_v10_v9_v8_canonical_prompt_and_schema():
    root=Path(__file__).resolve().parents[2]
    old=ast.parse((root/'docs/history/governance/implementation/brief-compact-2026-10-28/phase-v9/before/backend/src/saqr/workflows/goal_first.py').read_text())
    new=ast.parse((root/'backend/src/saqr/workflows/goal_first.py').read_text())
    def parts(tree):
        helpers={node.name:ast.dump(node,include_attributes=False) for node in tree.body
            if isinstance(node,ast.FunctionDef) and node.name in {'_without_schema_annotations','preparation_schema'}}
        for node in ast.walk(tree):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=='ModelRequest':
                values={keyword.arg:keyword.value for keyword in node.keywords}
                return helpers,values['prompt'].left.value,ast.dump(values['response_schema'],include_attributes=False)
    previous=ast.parse((root/'docs/history/governance/implementation/brief-speed-format-2026-10-28/phase-preparation/before/backend/src/saqr/workflows/goal_first.py').read_text())
    assert parts(old)==parts(previous)==parts(new)


def test_historical_v8_high_v9_medium_v10_low_differ_only_in_effort_wire():
    from test_brief_preparation_json import provider,request
    from saqr.workflows.goal_first import preparation_schema
    selected=provider()
    old=replace(request(),prompt_version='goal-first-brief-v8',response_schema=preparation_schema(),reasoning_effort='high')
    previous=replace(old,prompt_version='goal-first-brief-v9',reasoning_effort='medium')
    current=replace(old,prompt_version='goal-first-brief-v10',reasoning_effort='low')
    assert selected.brief_preparation_reasoning_effort=='medium'
    before=selected.request_body(old);middle=selected.request_body(previous);after=selected.request_body(current)
    assert before['chat_template_kwargs']=={'reasoning_effort':'high'}
    assert middle['chat_template_kwargs']=={'reasoning_effort':'medium'}
    assert after['chat_template_kwargs']=={'reasoning_effort':'low'}
    assert before|{'chat_template_kwargs':after['chat_template_kwargs']}==middle|{'chat_template_kwargs':after['chat_template_kwargs']}==after
    assert old.max_output_tokens==previous.max_output_tokens==current.max_output_tokens==32768
    assert old.timeout_seconds==previous.timeout_seconds==current.timeout_seconds==120
    assert after['response_format']=={'type':'json_object'} and after['stream_options']=={'include_usage':True}


def test_candidate_does_not_promote_other_profiles_or_non_ifm_defaults(repository):
    from test_brief_preparation_json import provider
    selected=provider();model=AccountedModelService(repository,selected)
    assert model.brief_preparation_reasoning_effort=='medium'
    assert model.conversation_profile=={'max_output_tokens':32768,'timeout_seconds':120,'reasoning_effort':'high'}
    assert model.research_protocol['intake_reasoning_effort']==model.research_protocol['reasoning_effort']=='high'
    assert model.research_protocol['draft_reasoning_effort']==model.research_protocol['review_reasoning_effort']=='low'
    assert AccountedModelService(repository,provider('other-model')).brief_preparation_reasoning_effort=='low'
    assert AccountedModelService(repository,provider('other-model')).brief_preparation_output_tokens==4096


def test_native_v11_preflight_permission_and_receipt_fingerprint_bind_medium_once(client,monkeypatch):
    from test_brief_preparation_bound import setup_preparation
    from test_goal_first_intake import prepare
    case,repo,sent=setup_preparation(client,monkeypatch,'IFM/K2-Horizon-375B-A23B')
    checked=[];check=goal_first.require_assistance
    def observed(*args,**kwargs):
        checked.append(kwargs['request']);return check(*args,**kwargs)
    monkeypatch.setattr(goal_first,'require_assistance',observed)
    result=prepare(client,case['id']);assert result.json()['status']=='succeeded',result.text
    assert len(sent)==len(checked)==1
    request=checked[0];body,timeout=sent[0]
    assert request.prompt_version=='goal-first-brief-v11' and request.reasoning_effort=='medium'
    assert body['chat_template_kwargs']=={'reasoning_effort':'medium'} and body['max_tokens']==32768 and timeout==120
    model=client.app.state.flow.model;row=repo.database.fetch_one('SELECT * FROM model_calls')
    assert row['prompt_version']=='goal-first-brief-v11' and row['usage_state']=='reported' and row['usage_receipt_sha256']
    assert row['request_fingerprint']==json_digest([model.binding_id,body])
    for effort in ['low','high']:
        predecessor=deepcopy(body);predecessor['chat_template_kwargs']={'reasoning_effort':effort}
        assert row['request_fingerprint']!=json_digest([model.binding_id,predecessor])
    budget=repo.database.fetch_one('SELECT * FROM budget_reservations')
    assert budget['status']=='settled'
    again=client.post(f"/api/cases/{case['id']}/working-brief/prepare",json={
        'request_key':'prepare-one','expected_draft_version':1,'expected_input_version':1})
    assert again.status_code==200 and again.json()['id']==result.json()['id'] and len(sent)==1
    assert repo.database.fetch_one('SELECT * FROM model_calls')==row
