"""Authored source selections; interpretation cannot become authority."""
from copy import deepcopy
import pytest
from saqr.language.extraction.reply import ReplySelection,assemble_reply,VERSION
from saqr.language.extraction.offer_selection import catalogue,selection_schema
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.service import ModelRequest

TEXT='We cannot meet the requested delivery date.\nWe can deliver in 20 days instead.\nPlease confirm whether you can accept that schedule.'
def data(kind='counteroffer'):
    pages=[{'page':1,'text':TEXT,'rows':[]}]
    return pages,catalogue(pages),{'kind':kind,'basis':{'first':0,'last':1},'changed_terms':[{'category':'delivery','first':1,'last':1}],
        'buyer_requests':[],'prerequisites':[],'questions':[{'source':1,'dimension':'terms','question':'Can you confirm the exact delivery date?'}],'offer':None}

@pytest.mark.parametrize('kind',['acknowledgement','decline','clarification','quotation','revised_offer','counteroffer','other'])
def test_every_reply_kind_is_advisory_and_copies_source_terms_without_scalar_inference(kind):
    pages,refs,raw=data(kind);result,offer=assemble_reply(raw,pages,refs)
    assert result['kind']==kind and result['status']=='buyer_review_required'
    assert result['changed_terms'][0]['text']==TEXT.splitlines()[1]
    assert result['basis']['excerpt']=='\n'.join(TEXT.splitlines()[:2])
    assert offer is None and not {'approved','supplier_qualified','action','requirements'}&set(result)

@pytest.mark.parametrize('change',['unknown_source','reverse_span','duplicate','extra_action','cross_page'])
def test_invalid_ranges_duplicates_and_action_fields_never_publish(change):
    pages,refs,raw=data()
    if change=='unknown_source':raw['basis']['first']=999
    elif change=='reverse_span':raw['basis']={'first':2,'last':0}
    elif change=='duplicate':raw['changed_terms']*=2
    elif change=='extra_action':raw['send_message']=True
    else:refs[1]['page']=2;pages.append({'page':2,'text':'Other source','rows':[]})
    with pytest.raises(ValueError):assemble_reply(raw,pages,refs)

def test_reply_wire_uses_existing_engagement_role_and_strict_native_selection_schema():
    pages,refs,raw=data();schema=selection_schema(refs,ReplySelection.model_json_schema());before=deepcopy(schema)
    request=ModelRequest('clarification','Complete saved reply',schema,agent='supplier_engagement',capability='outreach',prompt_version=VERSION,max_output_tokens=8192)
    body=OpenAIProvider(base_url='https://api.openai.com',api_key='offline').request_body(request)
    assert body['response_format']['type']=='json_schema' and body['response_format']['json_schema']['strict'] is True
    assert schema==before and body['store'] is False

def test_priced_counteroffer_copies_native_numbers_but_still_grants_no_action():
    text='Revised offer.\nChair: 2 units GBP 100 GBP 200\nSubtotal GBP 200\nGrand total GBP 200\nTax GBP 0.\nValid until 2099-12-31 UTC.'
    pages=[{'page':1,'text':text,'rows':[]}];refs=catalogue(pages)
    packet={'lines':[dict(source=1,description_source=None,description_cell=None,parent_source=None,quantity=0,duration=None,rate=1,total=2)],
        'conditions':[],'subtotal_source':2,'total_source':3,'observations':[]}
    raw={'kind':'counteroffer','basis':{'first':0,'last':1},'changed_terms':[{'category':'price','first':1,'last':1}],
        'buyer_requests':[],'prerequisites':[],'questions':[],'offer':packet}
    interpretation,offer=assemble_reply(raw,pages,refs)
    assert offer.lines[0].quantity=='2' and offer.lines[0].unit_rate=='100' and offer.quoted_grand_total=='200'
    assert interpretation['status']=='buyer_review_required'
    raw['kind']='acknowledgement'
    with pytest.raises(ValueError,match='non-offer'):assemble_reply(raw,pages,refs)
