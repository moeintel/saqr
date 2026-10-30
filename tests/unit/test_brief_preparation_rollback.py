from conftest import legacy_model_request, before_four_role
"""Restore known canonical preparation; retain formatting and historical wires."""
from dataclasses import replace
from pathlib import Path
import runpy

import pytest

from saqr.model_service.service import AccountedModelService
from saqr.workflows import goal_first


ROOT=Path(__file__).resolve().parents[2]
PHASE=ROOT/'docs/history/governance/implementation/brief-speed-format-2026-10-28/phase-rollback'


def test_previous_rollback_is_preserved_exactly_before_the_new_tool_candidate():
    before=ROOT/'docs/history/governance/implementation/brief-completion-2026-10-28/phase-preparation-tool/before'
    for name in ['backend/src/saqr/workflows/goal_first.py','backend/src/saqr/model_service/service.py']:
        assert (before/name).read_bytes()==(PHASE/'base-8f57cd5'/name).read_bytes()
    assert not hasattr(goal_first,'expand_extraction')
    assert not hasattr(AccountedModelService,'brief_preparation_format')
    assert before_four_role('backend/src/saqr/workflows/agent_conversation.py')==(
        PHASE/'before/backend/src/saqr/workflows/agent_conversation.py').read_bytes()


def test_current_canonical_v9_provider_body_and_profile_match_successful_base(repository):
    from test_brief_preparation_json import provider,request
    selected=provider()
    previous=runpy.run_path(str(PHASE/'base-8f57cd5/backend/src/saqr/model_service/providers/openai_compatible.py'))['OpenAICompatibleProvider'](
        base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    req=replace(request(),prompt_version='goal-first-brief-v9',reasoning_effort='medium',response_schema=goal_first.preparation_schema())
    assert selected.request_body(req)==previous.request_body(legacy_model_request(req))
    model=AccountedModelService(repository,selected)
    assert model.brief_preparation_reasoning_effort=='high' and model.brief_preparation_output_tokens==32768
    assert req.timeout_seconds==120 and selected.request_body(req)['response_format']=={'type':'json_object'}
    assert model.conversation_profile=={'max_output_tokens':32768,'timeout_seconds':120,'reasoning_effort':'high'}


@pytest.mark.parametrize('version,effort', [('goal-first-brief-v10','low'),('goal-first-brief-v11','medium'),('goal-first-brief-v12','high')])
def test_exact_failed_candidate_request_bodies_remain_inspectable_without_reactivation(version,effort):
    from test_brief_preparation_json import provider,request
    rejected=runpy.run_path(str(PHASE/'before/backend/src/saqr/model_service/providers/openai_compatible.py'))['OpenAICompatibleProvider'](
        base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    schema=goal_first.preparation_schema()
    if version!='goal-first-brief-v10':
        schema=runpy.run_path(str(PHASE/'before/backend/src/saqr/workflows/goal_first.py'))['extraction_schema']()
    req=replace(request(),prompt_version=version,reasoning_effort=effort,response_schema=schema)
    assert provider().request_body(req)==rejected.request_body(legacy_model_request(req))
    assert provider().request_body(req)['chat_template_kwargs']=={'reasoning_effort':effort}
