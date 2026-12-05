"""Reply direction is advisory; buyer requests copy native supplier words only."""
from copy import deepcopy
import pytest
from saqr.language.extraction.reply import ReplySelection,assemble_reply,VERSION
from saqr.language.extraction.offer_selection import catalogue,selection_schema
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.service import ModelRequest

TEXT='Please confirm artwork size.\nWe need the final drawing before quoting.\nWe can deliver in 20 days.'


def data():
    pages=[dict(page=1,text=TEXT,rows=[])]
    raw=dict(kind='clarification',basis=dict(first=0,last=1),changed_terms=[],
        buyer_requests=[dict(first=0,last=1)],prerequisites=[],questions=[dict(source=2,dimension='terms',question='Can you confirm your earliest delivery date?')],offer=None)
    return pages,catalogue(pages),raw


def test_supplier_requests_to_buyer_are_copied_separately_from_questions_for_supplier():
    pages,refs,raw=data();before=deepcopy((pages,raw));body,offer=assemble_reply(raw,pages,refs)
    assert body['buyer_requests']==[dict(text='\n'.join(TEXT.splitlines()[:2]),source=dict(page=1,excerpt='\n'.join(TEXT.splitlines()[:2])))]
    assert body['questions'][0]['question']=='Can you confirm your earliest delivery date?'
    assert body['questions'][0]['source']['excerpt']==TEXT.splitlines()[2]
    assert offer is None and body['status']=='buyer_review_required'
    assert (pages,raw)==before and not {'action','requirements','approved'}&set(body)


@pytest.mark.parametrize('change',['missing','unknown','reversed','duplicate','overlapping_requests','question_overlap','cross_page','extra_text','boolean','too_many'])
def test_unknown_or_ambiguous_direction_sources_never_publish(change):
    pages,refs,raw=data()
    if change=='missing':raw.pop('buyer_requests')
    elif change=='unknown':raw['buyer_requests']=[dict(first=999,last=999)]
    elif change=='reversed':raw['buyer_requests']=[dict(first=1,last=0)]
    elif change=='duplicate':raw['buyer_requests']*=2
    elif change=='overlapping_requests':raw['buyer_requests'].append(dict(first=1,last=1))
    elif change=='question_overlap':raw['questions'][0]['source']=1
    elif change=='cross_page':refs[1]['page']=2;pages.append(dict(page=2,text='Other reply page',rows=[]))
    elif change=='extra_text':raw['buyer_requests'][0]['text']='Model-generated supplier request'
    elif change=='boolean':raw['buyer_requests'][0]['first']=True
    else:raw['buyer_requests']=[dict(first=0,last=0)]*31
    with pytest.raises(ValueError):assemble_reply(raw,pages,refs)


def test_new_native_wire_requires_buyer_requests_and_keeps_strict_source_schema():
    pages,refs,raw=data();schema=selection_schema(refs,ReplySelection.model_json_schema());before=deepcopy(schema)
    assert 'buyer_requests' in schema['required'] and schema['properties']['buyer_requests']['maxItems']==30
    request=ModelRequest('clarification','Authored saved supplier reply',schema,agent='supplier_engagement',capability='outreach',prompt_version=VERSION,max_output_tokens=8192)
    body=OpenAIProvider(base_url='https://api.openai.com',api_key='offline').request_body(request)
    assert VERSION=='reply-understanding-v4-prerequisites'
    assert body['response_format']['type']=='json_schema' and body['response_format']['json_schema']['strict'] is True
    assert 'buyer_requests' in body['response_format']['json_schema']['schema']['required']
    assert schema==before
