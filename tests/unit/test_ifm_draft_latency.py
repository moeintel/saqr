"""Authored request controls; real endpoint timings are recorded separately."""
import json
import pytest
from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import ModelRequest,ModelUnavailable
from saqr.workflows.research_methods import REPORT_REVIEW_POLICY,report_review_enabled


def test_ifm_draft_profile_is_separate_from_review_and_other_providers():
    p=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
    assert p.research_protocol['draft_timeout_seconds']==180
    assert p.research_protocol['timeout_seconds']==60
    assert p.research_protocol['output_tokens']==32768
    assert p.research_protocol['reasoning_effort']=='high'
    assert p.research_protocol['review_reasoning_effort']=='low'
    assert OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='other').research_protocol=={}


@pytest.mark.parametrize(('task','seconds'),[('research_plan',180),('research_review',60),('research_intake',60)])
def test_transport_uses_exact_request_deadline_and_never_replays_timeout(monkeypatch,task,seconds):
    calls=[];captured=[]
    def timeout(request,*,timeout):
        calls.append((json.loads(request.data),timeout))
        raise TimeoutError('Authored total request timeout')
    monkeypatch.setattr(module,'urlopen',timeout)
    p=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
    with pytest.raises(ModelUnavailable):
        p._complete(ModelRequest(task,'Public authored fixture',{'type':'object'},timeout_seconds=seconds,max_output_tokens=32768),capture_usage=lambda data,**kw:captured.append(data))
    assert len(calls)==len(captured)==1 and calls[0][1]==seconds
    assert calls[0][0]['max_tokens']==32768
    assert captured[0]['input_units'] is None and captured[0]['output_units'] is None
    assert 'continue_final_message' not in calls[0][0]
    assert calls[0][0].get('stream',False) is (task in {'research_plan','research_review'})


def test_predecessor_authority_cannot_inherit_new_draft_protocol():
    assert REPORT_REVIEW_POLICY=='complete-report-review-v17-native-completion'
    assert not report_review_enabled({'unified':{'authorization':{'report_review':'complete-report-review-v7-answer-phase'}}})
    assert not report_review_enabled({'unified':{'authorization':{'report_review':'complete-report-review-v16-complete-source-first'}}})
    assert report_review_enabled({'unified':{'authorization':{'report_review':REPORT_REVIEW_POLICY}}})
