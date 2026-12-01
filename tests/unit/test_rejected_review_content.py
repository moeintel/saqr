"""Complete rejected JSON stays separate from successful output and receipts."""
from io import BytesIO
import json
import pytest
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.providers import openai_compatible as transport
from saqr.model_service.service import ModelRequest, ModelUnavailable


def test_schema_rejection_preserves_ephemeral_json_without_metadata_prose(monkeypatch):
    raw={'kind':'unsupported-kind','private_marker':'PRIVATE-SCHEMA-DRAFT'}
    class Reply(BytesIO):
        status=200;headers={}
    def exchange(*args,**kwargs):
        return Reply(json.dumps({'choices':[{'message':{'content':json.dumps(raw)},'finish_reason':'stop'}],
            'usage':{'prompt_tokens':13,'completion_tokens':7,'total_tokens':20}}).encode())
    monkeypatch.setattr(transport,'urlopen',exchange)
    schema={'type':'object','properties':{'kind':{'enum':['other']},'private_marker':{'type':'string'}},
        'required':['kind','private_marker'],'additionalProperties':False}
    request=ModelRequest('commercial_extraction','Fictional source',schema)
    provider=OpenAIProvider(base_url='https://api.openai.com',api_key='offline')
    usage=[]
    with pytest.raises(ModelUnavailable) as caught:
        provider._complete(request,capture_usage=lambda value,**kwargs:usage.append(value))
    assert caught.value.rejected_content==raw
    assert caught.value.attribution['response_schema_failed']
    assert 'PRIVATE-SCHEMA-DRAFT' not in str(caught.value)
    assert 'PRIVATE-SCHEMA-DRAFT' not in json.dumps(usage+ [caught.value.attribution])
