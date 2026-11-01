"""Real loopback transport and exact packet accounting; no hosted inference."""
from dataclasses import replace
import json

import pytest

from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import AccountedModelService, ModelRequest, ModelUnavailable, incomplete_brief_tool_attempt
from saqr.workflows.document_preparation import PacketProposal
from saqr.workflows.goal_first import _without_schema_annotations
from test_ifm_stream_delivery import endpoint


def request(**changes):
    return replace(ModelRequest('intake', 'Authored packet, never provider instructions',
        _without_schema_annotations(PacketProposal.model_json_schema()), agent='lead', capability='brief',
        prompt_version='document-brief-packet-v3', max_output_tokens=32768,
        timeout_seconds=120, reasoning_effort='high'), **changes)


def provider(base='https://offline.invalid', model='IFM/K2-Horizon-375B-A23B'):
    return OpenAICompatibleProvider(base_url=base, api_key='loopback-only', model_id=model)


def test_packet_uses_existing_brief_profile_and_only_new_wire_streams(repository):
    selected=provider(); model=AccountedModelService(repository, selected)
    assert model.brief_preparation_reasoning_effort=='high' and model.brief_preparation_output_tokens==32768
    body=selected.request_body(request())
    assert body['stream'] is True and body['stream_options']=={'include_usage':True}
    assert body['chat_template_kwargs']=={'reasoning_effort':'high'}
    assert body['response_format']=={'type':'json_object'} and 'tools' not in body
    assert json.loads(body['messages'][0]['content'].split(': ',1)[1])==request().response_schema
    old=selected.request_body(request(prompt_version='document-brief-packet-v1',reasoning_effort='high'))
    assert 'stream' not in old and old['chat_template_kwargs']=={'reasoning_effort':'high'}
    generic=AccountedModelService(repository,provider(model='other'))
    assert generic.brief_preparation_reasoning_effort=='low' and generic.brief_preparation_output_tokens==4096
    assert 'stream' not in provider(model='other').request_body(request())


def test_complete_packet_stream_assembles_once_and_retains_terminal_receipt():
    usage=[]
    content={'facts':[],'questions':[],'reviewed_segments':['authored-segment']}
    with endpoint(json.dumps(content)) as (base,received):
        result=provider(base)._complete(request(timeout_seconds=3),capture_usage=lambda value,**kw:usage.append(value))
    assert result.content==content and result.finish_reason=='stop'
    assert len(usage)==len(received)==1
    assert usage[0]['provider_request_id']=='loopback-public-request'
    assert result.input_units==11 and result.output_units==7


@pytest.mark.parametrize('answer,finish,done',[
    ('{"facts":[],"reviewed_segments":["authored"],"silently_approve":true}', 'stop', True),
    ('{"facts":[],"facts":[],"reviewed_segments":["authored"]}', 'stop', True),
    ('{"facts":[],"reviewed_segments":["authored"]}', 'length', True),
    ('{"facts":[],"reviewed_segments":["authored"]}', 'stop', False),
])
def test_incomplete_or_invalid_stream_never_returns_partial_packet(answer,finish,done):
    usage=[]
    with endpoint(answer,finish=finish,done=done) as (base,received):
        with pytest.raises(ModelUnavailable):
            provider(base)._complete(request(timeout_seconds=3),capture_usage=lambda value,**kw:usage.append(value))
    assert len(received)==len(usage)==1
    assert usage[0]['input_units']==11 and usage[0]['output_units']==7


def test_stalled_packet_keeps_safe_phase_and_never_calls_again():
    usage=[]
    with endpoint(stall=True) as (base,received):
        with pytest.raises(ModelUnavailable,match=r'deadline_exceeded \(waiting_tokens\)') as caught:
            provider(base)._complete(request(timeout_seconds=.4),capture_usage=lambda value,**kw:usage.append(value))
    assert len(received)==len(usage)==1
    assert caught.value.attribution['provider_outcome']=='incomplete:waiting_tokens:deadline_exceeded'
    assert usage[0]['provider_request_id']=='loopback-public-request'
    assert usage[0]['input_units']==11  # Observation is not final settlement.


@pytest.mark.parametrize('version',['document-brief-packet-v1','document-brief-packet-v2','document-brief-packet-v3','document-brief-packet-v4','document-brief-packet-v5','document-brief-packet-v6','document-brief-packet-v7','document-brief-packet-v8','document-brief-packet-v9','document-brief-packet-v10'])
def test_both_packet_editions_require_exact_completion_proof_for_recovery(version):
    call=dict(provider='openai_compatible',model_id='IFM/K2-Horizon-375B-A23B',agent='lead',capability='brief',role_contract_version=2,
              task='intake',prompt_version=version,provider_outcome='incomplete:waiting_tokens:deadline_exceeded')
    assert incomplete_brief_tool_attempt(call)
    assert not incomplete_brief_tool_attempt(call|{'provider_outcome':'response'})
