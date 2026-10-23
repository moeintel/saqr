"""Authored transport controls, not real model or sourcing-quality evidence."""
from copy import deepcopy
from pathlib import Path
from urllib.error import HTTPError
from io import BytesIO
import importlib.util
import json
import pytest

from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import ModelRequest, ModelUnavailable
from saqr.workflows.research_methods import REPORT_REVIEW_POLICY, report_review_enabled

P = Path(__file__).resolve().parents[2] / 'docs/governance/implementation/ifm-answer-phase-2026-10-22'

def provider(model='IFM/K2-Horizon-375B-A23B'):
    return OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='fixture', model_id=model)

def request(task='research_review'):
    return ModelRequest(task, 'Public fixture', {'type':'object'}, reasoning_effort='low', max_output_tokens=32768, timeout_seconds=60)

def predecessor():
    spec = importlib.util.spec_from_file_location('previous_ifm_provider', P/'before/backend/src/saqr/model_service/providers/openai_compatible.py')
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value.OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='fixture', model_id='IFM/K2-Horizon-375B-A23B')

def test_review_gateway_stream_changes_only_supported_wire_not_request_or_schema():
    req = request()
    schema = deepcopy(req.response_schema)
    old = predecessor().request_body(req)
    new = provider().request_body(req)
    assert new['messages'] == old['messages']
    assert 'add_generation_prompt' not in new and 'continue_final_message' not in new
    assert new.pop('stream') is True
    assert 'response_format' not in new
    assert old.pop('response_format')['type']=='json_schema'
    assert new == old
    assert req.response_schema == schema
    assert req.max_output_tokens == 32768 and req.timeout_seconds == 60

@pytest.mark.parametrize('task', ['research_intake','commercial_analysis','case_assistance'])
def test_other_tasks_remain_byte_equivalent_to_the_predecessor(task):
    req = request(task)
    assert provider().request_body(req) == predecessor().request_body(req)

@pytest.mark.parametrize('model', ['unrelated-model','K2-other','ifm/not-horizon'])
def test_other_models_receive_no_prefill_extension(model):
    body = provider(model).request_body(request())
    assert len(body['messages']) == 2
    assert not {'continue_final_message','add_generation_prompt'} & body.keys()


def test_old_policy_cannot_be_reused_as_current_review_authority():
    assert REPORT_REVIEW_POLICY == 'complete-report-review-v17-native-completion'
    assert not report_review_enabled({'unified':{'authorization':{'report_review':'complete-report-review-v7-answer-phase'}}})
    assert not report_review_enabled({'unified':{'authorization':{'report_review':'complete-report-review-v6-evidence-roles'}}})
    assert not report_review_enabled({'unified':{'authorization':{'report_review':'complete-report-review-v16-complete-source-first'}}})
    assert report_review_enabled({'unified':{'authorization':{'report_review':REPORT_REVIEW_POLICY}}})

@pytest.mark.parametrize('kind', ['length','duplicate','nonfinite','valid'])
def test_real_transport_uses_gateway_stream_and_keeps_strict_final_answer_rejection(monkeypatch,kind):
    calls, usage = [], []
    text = '{"ok":true}' if kind in ('valid','length') else '{"ok":true,"ok":false}' if kind=='duplicate' else '{"ok":NaN}'
    class Response:
        status=200
        headers={}
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def read(self,*args):
            return json.dumps({'choices':[{'message':{'content':text},'finish_reason':'length' if kind=='length' else 'stop'}], 'usage':{'prompt_tokens':10,'completion_tokens':20}}).encode()
    def load(req,**kwargs):
        calls.append(json.loads(req.data))
        return Response()
    monkeypatch.setattr(module,'urlopen',load)
    if kind=='valid':
        assert provider()._complete(request(),capture_usage=lambda x,**kw:usage.append(x)).content == {'ok':True}
    else:
        with pytest.raises(ModelUnavailable):
            provider()._complete(request(),capture_usage=lambda x,**kw:usage.append(x))
    assert len(calls)==len(usage)==1
    assert calls[0]['stream'] is True
    assert 'continue_final_message' not in calls[0] and 'add_generation_prompt' not in calls[0]

def test_endpoint_rejection_never_retries_or_weakens_the_gateway_request(monkeypatch):
    calls, usage = [], []
    def reject(req,**kwargs):
        calls.append(json.loads(req.data))
        raise HTTPError(req.full_url,400,'Fixture rejection',{},BytesIO(b'{"error":"unsupported field"}'))
    monkeypatch.setattr(module,'urlopen',reject)
    with pytest.raises(ModelUnavailable):
        provider()._complete(request(),capture_usage=lambda x,**kw:usage.append(x))
    assert len(calls)==len(usage)==1
    assert calls[0]['stream'] is True
    assert 'continue_final_message' not in calls[0]
