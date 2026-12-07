"""Authored software cases; no real supplier or independent quality labels."""
from copy import deepcopy
import pytest
from saqr.language.extraction.offer_selection import assemble,catalogue,selection_schema,OfferSelection
from saqr.agents.commercial_analysis import analyse_offer

TEXT='AED\nFurniture: 2 units AED 100 AED 200\nDelivery fee AED 20\nSubtotal AED 200\nGrand total AED 220\nVAT 0% on subtotal\nValid until 2099-12-31 UTC.\nInstallation excluded.'

def data(text=TEXT):
    pages=[{'page':1,'text':text,'rows':[]}]
    refs=catalogue(pages)
    raw={'lines':[dict(source=1,description_source=None,description_cell=None,parent_source=None,quantity=0,duration=None,rate=1,total=2)],
         'conditions':[],'subtotal_source':3,'total_source':4,'observations':[]}
    return pages,refs,raw


def test_selected_facts_copy_exact_source_and_never_promote_missing_native_authority():
    pages,refs,raw=data();offer=assemble(raw,pages,refs)
    assert offer.currency=='AED'
    assert offer.lines[0].quantity=='2' and offer.lines[0].unit_rate=='100' and offer.lines[0].quoted_total=='200'
    assert offer.lines[0].source.excerpt==TEXT.splitlines()[1]
    assert len(offer.charges)==2
    assert any('Installation excluded' in c.text for c in offer.conditions)
    assert analyse_offer(offer,source_context={})['commercial_action']=='HOLD'
    assert selection_schema(refs)['$defs']['PriceSelection']['properties']['source']['maximum']==len(refs)-1


@pytest.mark.parametrize('field,value', [('source',999),('quantity',999),('rate',0),('total',1),('source',True),('parent_source',999),('description_cell',0)])
def test_unbound_slots_skus_allocations_or_cells_fail(field,value):
    pages,refs,raw=data();raw['lines'][0][field]=value
    with pytest.raises(ValueError):assemble(raw,pages,refs)


def test_duplicate_occurrences_or_extra_fields_fail():
    pages,refs,raw=data();raw['lines'].append(deepcopy(raw['lines'][0]))
    with pytest.raises(ValueError,match='more than once'):assemble(raw,pages,refs)
    raw['lines'].pop();raw['currency']='USD'
    with pytest.raises(ValueError):OfferSelection.model_validate(raw)


def test_missing_priced_row_cannot_hide_as_a_condition():
    pages,refs,raw=data(TEXT+'\nChairs AED 90')
    raw['conditions']=[{'first':8,'last':8}]
    with pytest.raises(ValueError,match='price occurrence'):assemble(raw,pages,refs)


def test_insurance_limit_is_preserved_but_real_premium_cannot_disappear():
    pages,refs,raw=data(TEXT+'\nPublic liability insurance limit AED 5000000.')
    offer=assemble(raw,pages,refs)
    assert any('5000000' in c.text for c in offer.conditions)
    pages,refs,raw=data(TEXT+'\nInsurance premium GBP 50.')
    with pytest.raises(ValueError):assemble(raw,pages,refs)


@pytest.mark.parametrize('expiry,status', [
    ('Valid until 2099-12-31 UTC.', 'valid'),
    ('Valid until 2099-12-31 UTC unless the specification changes.', 'unresolved'),
    ('Valid until 2099-12-31 UTC. Valid until 2098-12-31 UTC.', 'unresolved'),
])
def test_background_context_cannot_replace_the_complete_classified_validity_clause(expiry,status):
    background='Public liability insurance limit AED 5000000.'
    pages,refs,raw=data(TEXT.replace('Valid until 2099-12-31 UTC.',expiry)+'\n'+background)
    original=deepcopy(pages)
    result=assemble(raw,pages,refs)
    assessment=analyse_offer(result,source_context={})
    assert assessment['validity']['status']==status
    assert ('Please confirm the quotation validity and expiry.' in assessment['questions'])==(status!='valid')
    assert any(background in c.text for c in result.conditions)
    assert not any(background in c.text and 'Valid until' in c.text for c in result.conditions)
    assert result.lines[0].quoted_total=='200' and result.quoted_grand_total=='220'
    assert assessment['commercial_action']=='HOLD' and pages==original


@pytest.mark.parametrize('expiry,status', [
    ('Valid until 2099-12-31 UTC.', 'valid'),
    ('Valid until 2099-12-31 UTC unless the specification changes.', 'unresolved'),
])
def test_selected_range_of_independent_native_terms_does_not_relabel_scope_as_expiry(expiry,status):
    text=TEXT.replace('Valid until 2099-12-31 UTC.',expiry)+'\nDelivery requires site-access confirmation; responsibility is not assigned here.'
    pages,refs,raw=data(text)
    raw['conditions']=[{'first':6,'last':len(refs)-1}]
    result=assemble(raw,pages,refs);assessment=analyse_offer(result,source_context={})
    assert assessment['validity']['status']==status
    assert ('Please confirm the quotation validity and expiry.' in assessment['questions'])==(status!='valid')
    assert any('Installation excluded.' in c.text for c in result.conditions)
    assert any('responsibility is not assigned here.' in c.text for c in result.conditions)
    assert assessment['commercial_action']=='HOLD'


def test_model_selected_dependent_continuation_is_kept_with_its_expiry():
    pages,refs,raw=data(TEXT+'\nUnless delivery availability changes.')
    raw['conditions']=[{'first':6,'last':len(refs)-1}]
    result=assemble(raw,pages,refs);assessment=analyse_offer(result,source_context={})
    assert assessment['validity']['status']=='unresolved'
    assert 'Please confirm the quotation validity and expiry.' in assessment['questions']
    assert any('Valid until' in c.text and 'Unless delivery availability changes.' in c.text for c in result.conditions)


def test_section_subtotals_and_conditional_discount_never_become_whole_offer_price():
    text='Furniture AED 200\nSubtotal AED 200\nOther subtotal AED 150\nPrompt payment offer AED 300\nTax not stated.'
    pages=[{'page':1,'text':text,'rows':[]}];refs=catalogue(pages)
    raw={'lines':[dict(source=0,description_source=None,description_cell=None,parent_source=None,quantity=None,duration=None,rate=None,total=0)],
         'conditions':[],'subtotal_source':1,'total_source':3,'observations':[]}
    offer=assemble(raw,pages,refs)
    assert offer.quoted_subtotal is None and offer.quoted_grand_total is None
    assert offer.lines[0].rate_basis=='unknown' and offer.currency=='AED'
    assert any('Prompt payment offer' in c.text for c in offer.conditions)


def test_components_use_exact_native_cell_and_never_allocate_package_price():
    text='Play set Bike | Package GBP 300'
    pages=[{'page':1,'text':text,'rows':[{'text':text,'cells':[{'text':'Play set Bike'},{'text':'Package GBP 300'}]}]}]
    refs=catalogue(pages)
    parent=dict(source=0,description_source=None,description_cell=None,parent_source=None,quantity=None,duration=None,rate=None,total=0)
    child={**parent,'parent_source':0,'description_cell':0,'total':None}
    raw={'lines':[parent,child],'conditions':[],'subtotal_source':None,'total_source':None,'observations':[]}
    result=assemble(raw,pages,refs)
    assert result.lines[1].parent_id==result.lines[0].id
    assert result.lines[1].description=='Play set Bike' and result.lines[1].quoted_total is None
    raw['lines'][1]['total']=0
    with pytest.raises(ValueError,match='allocate'):assemble(raw,pages,refs)


def test_source_offsets_distinguish_repeated_identical_occurrences():
    pages=[{'page':1,'text':'Chair GBP 40\nChair GBP 40','rows':[]}]
    refs=catalogue(pages)
    assert [r['start'] for r in refs]==[0,13]
    assert [r['numbers'] for r in refs]==[['40'],['40']]


def test_currency_code_and_unit_are_never_inferred_from_symbols_or_product_name():
    pages=[{'page':1,'text':'Motor unit model 2 | £100','rows':[]}];refs=catalogue(pages)
    raw={'lines':[dict(source=0,description_source=None,description_cell=None,parent_source=None,quantity=None,duration=None,rate=None,total=1)],
         'conditions':[],'subtotal_source':None,'total_source':None,'observations':[]}
    result=assemble(raw,pages,refs)
    assert result.currency is None and result.lines[0].unit is None
    assert result.lines[0].quantity is None and result.lines[0].rate_basis=='unknown'


def test_openai_selection_uses_strict_schema_once_and_preserves_original_request():
    from saqr.model_service.providers.openai import OpenAIProvider
    from saqr.model_service.service import ModelRequest
    from saqr.language.extraction.offer_selection import VERSION
    pages,refs,raw=data();schema=selection_schema(refs);before=deepcopy(schema)
    request=ModelRequest('commercial_extraction','Full authored source',schema,agent='commercial_intelligence',capability='comparison',prompt_version=VERSION,max_output_tokens=8192,reasoning_effort='low')
    body=OpenAIProvider(base_url='https://api.openai.com',api_key='offline').request_body(request)
    assert body['response_format']['type']=='json_schema'
    assert body['response_format']['json_schema']['strict'] is True
    assert schema==before and body['store'] is False
    assert len(body['messages'])==2 and body['messages'][1]['content']==request.prompt
    def check(node):
        if isinstance(node,dict):
            if 'properties' in node:assert set(node['required'])==set(node['properties']) and node['additionalProperties'] is False
            for child in node.values():check(child)
        elif isinstance(node,list):
            for child in node:check(child)
    check(body['response_format']['json_schema']['schema'])


def test_subtotal_and_grand_total_in_one_source_block_copy_their_own_labelled_amounts():
    pages,refs,raw=data(TEXT.replace('Subtotal AED 200\nGrand total AED 220','Subtotal AED 200 Grand total AED 220'))
    raw['total_source']=3
    result=assemble(raw,pages,refs)
    assert result.quoted_subtotal=='200' and result.quoted_grand_total=='220'
    assert result.total_source.excerpt=='Subtotal AED 200 Grand total AED 220'


def test_identical_section_subtotals_on_different_pages_are_not_whole_offer_totals():
    pages=[{'page':1,'text':'Furniture AED 200\nSubtotal AED 200','rows':[]},
           {'page':2,'text':'Chairs AED 200\nSubtotal AED 200','rows':[]}];refs=catalogue(pages)
    def line(source):return dict(source=source,description_source=None,description_cell=None,parent_source=None,quantity=None,duration=None,rate=None,total=0)
    raw={'lines':[line(0),line(2)],'conditions':[],'subtotal_source':1,'total_source':None,'observations':[]}
    result=assemble(raw,pages,refs)
    assert result.quoted_subtotal is None
    assert {c.source.page for c in result.conditions if c.text=='Subtotal AED 200'}=={1,2}


def test_original_cell_separators_in_labelled_totals_are_retained_without_guessing_currency():
    pages=[{'page':1,'text':'Chair $100\nNotes: | Sub Total: | $100\nTotal | $100','rows':[]}];refs=catalogue(pages)
    raw={'lines':[dict(source=0,description_source=None,description_cell=None,parent_source=None,quantity=None,duration=None,rate=None,total=0)],
         'conditions':[],'subtotal_source':1,'total_source':2,'observations':[]}
    result=assemble(raw,pages,refs)
    assert result.quoted_subtotal=='100' and result.quoted_grand_total=='100' and result.currency is None
    pages[0]['text']=pages[0]['text'].replace('Chair $100','Chair $-100')
    with pytest.raises(ValueError,match='Signed|non-negative'):assemble(raw,pages,catalogue(pages))


def test_model_cannot_relabel_a_spaced_subtotal_as_a_grand_total():
    pages,refs,raw=data(TEXT.replace('Subtotal AED 200','Sub Total AED 200'))
    raw['total_source']=3
    with pytest.raises(ValueError,match='subtotal is not'):assemble(raw,pages,refs)


def test_model_selected_heading_never_renames_the_priced_item():
    pages,refs,raw=data();raw['lines'][0]['description_source']=0
    result=assemble(raw,pages,refs)
    assert result.lines[0].description==TEXT.splitlines()[1]


def test_image_question_schema_excludes_ambiguous_OCR_without_removing_full_context(monkeypatch):
    import json
    from integration.test_commercial_image_inputs import image_request
    from saqr.language.extraction import offer_selection as selection
    from saqr.language.extraction.commercial import question_citation_eligible
    from saqr.model_service import service
    pages=[{'page':1,'text':'Delivery deadline needs clarification.','rows':[]},
           {'page':2,'text':'Drawing diameter has competing OCR readings.','rows':[],
            'reading':{'method':'local_ocr','alternate_readings':[{'text':'ambiguous symbol'}]}}]
    before=deepcopy(pages)
    class Captured(Exception):pass
    class Probe:
        def complete(self,request,**kwargs):self.request=request;raise Captured()
    probe=Probe();monkeypatch.setattr(service,'accounted_model',lambda *args:probe)
    with pytest.raises(Captured):selection.extract(probe,pages,'case_authored',repository=None,
        operation_key='authored-first-request',images=image_request().images)
    request=probe.request;packet=json.loads(request.prompt.rsplit('\n',1)[1])
    assert packet['source_pages']==pages==before
    assert len(packet['source_refs'])==2 and packet['eligible_question_source_ids']==[0]
    assert request.response_schema['$defs']['QuestionSelection']['properties']['source']['enum']==[0]
    assert question_citation_eligible(pages[0]) and not question_citation_eligible(pages[1])
    assert 'cannot supply an exact question citation' in request.prompt


def test_no_eligible_question_source_forces_empty_batch_and_never_changes_financial_bounds():
    from saqr.language.extraction.commercial_images import ImageOfferSelection
    refs=catalogue([{'page':1,'text':'Authored source block.','rows':[]}])
    schema=selection_schema(refs,ImageOfferSelection.model_json_schema(),question_sources=[])
    assert schema['properties']['observations']['maxItems']==0
    assert schema['$defs']['PriceSelection']['properties']['source']['maximum']==0
    with pytest.raises(ValueError):selection_schema(refs,question_sources=[True])
    with pytest.raises(ValueError):selection_schema(refs,question_sources=[1])
