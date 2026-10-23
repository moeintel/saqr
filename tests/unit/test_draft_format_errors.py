"""Invalid final JSON stays rejected, typed and accounted; no real model calls."""
import json
from copy import deepcopy
import pytest
from test_ifm_local_schema import send
from saqr.model_service.service import ModelUnavailable

SCHEMA={'type':'object','properties':{'candidates':{'type':'object','additionalProperties':False},'assessment':{'const':'known'}},'required':['candidates','assessment'],'additionalProperties':False}

@pytest.mark.parametrize('body',['{"candidates":{},"assessment":','{"candidates":{"assessment":"known"}'])
def test_received_invalid_json_is_typed_without_repair_or_extra_dispatch(monkeypatch,body):
 with pytest.raises(ModelUnavailable) as caught:send(monkeypatch,body,SCHEMA)
 a=caught.value.attribution;seen,usage=caught.value.observed
 assert a['response_json_failed'] is True and a['provider_outcome']=='response' and a['http_status']==200
 assert a['finish_reason']=='stop' and a['input_units']==13 and a['output_units']==21
 assert len(seen)==len(usage)==1 and body not in str(caught.value)
 assert 'response_schema_failed' not in a


def test_valid_json_wrong_structure_remains_schema_error(monkeypatch):
 with pytest.raises(ModelUnavailable) as caught:send(monkeypatch,json.dumps({'candidates':{'assessment':'known'}}),SCHEMA)
 assert caught.value.attribution['response_schema_failed'] and 'response_json_failed' not in caught.value.attribution
 assert len(caught.value.observed[0])==1


@pytest.mark.parametrize('body',['{"candidates":{},"assessment":"known","assessment":"known"}','{"candidates":{},"assessment":NaN}','[]','</ifm|think>{}</ifm|think>'])
def test_ambiguous_duplicate_nonfinite_or_wrong_root_cannot_trigger_syntax_recovery(monkeypatch,body):
 with pytest.raises(ModelUnavailable) as caught:send(monkeypatch,body,SCHEMA)
 assert 'response_json_failed' not in caught.value.attribution
 assert len(caught.value.observed[0])==1


def test_length_is_not_an_admitted_format_failure(monkeypatch):
 with pytest.raises(ModelUnavailable) as caught:send(monkeypatch,'{"candidates":',SCHEMA,finish='length')
 assert caught.value.attribution['finish_reason']=='length' and 'response_json_failed' not in caught.value.attribution


def test_generic_provider_preserves_its_original_error_and_wire(monkeypatch):
 import test_ifm_local_schema as helper
 original=helper.provider;monkeypatch.setattr(helper,'provider',lambda:original('fixture'))
 with pytest.raises(ModelUnavailable,match='malformed structured output') as caught:send(monkeypatch,'not json',SCHEMA)
 seen,usage=caught.value.observed
 assert 'response_json_failed' not in caught.value.attribution and 'response_schema_failed' not in caught.value.attribution
 assert len(seen)==len(usage)==1 and seen[0][0]['response_format']=={'type':'json_object'}
