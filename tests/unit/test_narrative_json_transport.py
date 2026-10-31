"""Current narratives use supported JSON transport without weakening native schema checks."""
from dataclasses import replace
import pytest
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import ModelRequest

@pytest.mark.parametrize('surface,capability', [('rfq','outreach'),('clarification','outreach'),('brief','brief'),('assessment','qualification'),('decision','comparison')])
def test_version_bound_narrative_uses_json_and_local_validation(surface,capability):
    provider=OpenAICompatibleProvider(base_url='https://offline.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    request=ModelRequest(surface,'Synthetic narrative',{'type':'object','required':['text','source_ids'],
        'properties':{'text':{'type':'string'},'source_ids':{'type':'array','items':{'type':'string'}}},'additionalProperties':False},
        agent=capability,prompt_version='sourcing-narrative-v4-json',**provider.conversation_profile)
    body=provider.request_body(request)
    assert body['response_format']=={'type':'json_object'}
    assert body['stream_options']=={'include_usage':True} and body['stream'] is True
    assert provider._local_schema_request(request)
    assert not provider._local_schema_request(replace(request,prompt_version='sourcing-narrative-v2-bounded'))
    other=OpenAICompatibleProvider(base_url='https://offline.invalid',api_key='offline',model_id='other')
    assert other.request_body(request)['response_format']=={'type':'json_object'}
