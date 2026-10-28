"""V12 changes current effort only; no provider or native-runtime request."""
from dataclasses import replace
from pathlib import Path
import runpy

from saqr.workflows.goal_first import extraction_schema, extraction_prompt


BEFORE=Path(__file__).resolve().parents[2]/'docs/history/governance/implementation/brief-speed-format-2026-10-28/phase-v12/before'


def test_v12_keeps_every_v11_workflow_byte_except_its_current_version():
    old=BEFORE/'backend/src/saqr/workflows/goal_first.py'
    current=Path(__file__).resolve().parents[2]/'backend/src/saqr/workflows/goal_first.py'
    assert old.read_text().replace("prompt_version='goal-first-brief-v11'","prompt_version='goal-first-brief-v12'")==current.read_text()
    previous=runpy.run_path(str(old))
    assert previous['extraction_schema']()==extraction_schema()
    context={'sources':[{'kind':'goal','id':'case-authored','passage':'4 desks','page':None}],'working_facts':[]}
    assert previous['extraction_prompt'](context)==extraction_prompt(context)


def test_current_high_body_changes_only_effort_and_preserves_historical_v11_medium_v10_low():
    from test_brief_preparation_json import provider,request
    selected=provider()
    old_provider=runpy.run_path(str(BEFORE/'backend/src/saqr/model_service/providers/openai_compatible.py'))['OpenAICompatibleProvider'](
        base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    old=replace(request(),prompt_version='goal-first-brief-v11',reasoning_effort='medium',response_schema=extraction_schema())
    current=replace(old,prompt_version='goal-first-brief-v12',reasoning_effort='high')
    before=old_provider.request_body(old);after=selected.request_body(current)
    assert selected.brief_preparation_reasoning_effort=='high'
    assert selected.request_body(old)==before
    assert before|{'chat_template_kwargs':{'reasoning_effort':'high'}}==after
    assert after['response_format']['type']=='json_schema' and after['stream_options']=={'include_usage':True}
    assert current.max_output_tokens==old.max_output_tokens==32768 and current.timeout_seconds==old.timeout_seconds==120
    legacy=replace(request(),prompt_version='goal-first-brief-v10',reasoning_effort='low')
    assert selected.request_body(legacy)==old_provider.request_body(legacy)
