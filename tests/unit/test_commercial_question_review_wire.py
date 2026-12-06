"""The new stages use existing direct-provider task/schema/usage boundaries."""
from copy import deepcopy
from dataclasses import replace

import pytest

from saqr.contracts.commercial import CommercialReview
from saqr.language.extraction.commercial import REVIEW_VERSION,QUESTION_REVIEW_VERSION,question_review_request
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.service import ModelRequest


@pytest.mark.parametrize('task',['commercial_review','commercial_extraction'])
def test_current_review_wire_keeps_original_task_model_stream_usage_and_local_schema(task):
    inputs={'source_pages':[{'page':1,'text':'Complete authored source.','rows':[]}],
        'buyer_requirements':[],'source_passages':[{'source_id':'source_1','page':1,'excerpt':'Complete authored source.'}]}
    review=CommercialReview.model_validate({'observations':[{'dimension':'terms','question':'What current supplier fact remains unconfirmed?', 'source_ids':['source_1']}]})
    original=deepcopy(inputs);request=question_review_request('case_authored',inputs,review,task=task)
    provider=OpenAIProvider(base_url='https://api.openai.com',api_key='offline-unused')
    wire=provider.request_body(request)
    assert request.task==task and request.prompt_version==QUESTION_REVIEW_VERSION and request.retry_of is None
    assert wire['model']=='gpt-6-luna' and wire['store'] is False and wire['stream_options']=={'include_usage':True}
    assert wire['response_format']=={'type':'json_object'} and wire['max_completion_tokens']==1024
    assert wire['messages'][1]['content']==request.prompt and inputs==original
    assert request.response_schema['properties']['items']['required']==['q1']
    assert request.response_schema['properties']['items']['additionalProperties'] is False


def test_generation_version_change_does_not_change_existing_provider_route_or_parameters():
    provider=OpenAIProvider(base_url='https://api.openai.com',api_key='offline-unused')
    prior=ModelRequest('commercial_review','Exact authored source and instructions',CommercialReview.model_json_schema(),
        agent='commercial_intelligence',capability='comparison',prompt_version='commercial-review-v10-uncertain-item-association',max_output_tokens=4096)
    assert provider.request_body(prior)==provider.request_body(replace(prior,prompt_version=REVIEW_VERSION))
