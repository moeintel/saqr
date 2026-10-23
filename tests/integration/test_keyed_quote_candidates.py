"""Authored exact-quote protocol challenges. No endpoint, private data or promotion."""
from copy import deepcopy
import json
import pytest
from saqr.model_service.providers.openai_compatible import _local_response_schema
from saqr.workflows.market_research import decode_candidate_quotes
from saqr.workflows.research_methods import evidence_reference, REPORT_REVIEW_POLICY
from test_ifm_draft_latency_flow import configured


def native():
 s={'id':'source_fixture','text':'Example Studio offers event photography. Exact limitations remain unknown.'}
 t={'id':'source_other','text':'Other Studio offers event photography. Exact limitations remain unknown.'}
 a=evidence_reference(s,s['text']);b=evidence_reference(t,t['text'])
 state={'sources':[s,t],'evidence_refs':{a:{'source_id':s['id'],'passage':s['text']},b:{'source_id':t['id'],'passage':t['text']}}}
 return state,a,b


def supplier(**kw):
 return {'name':'Example Studio','website':'','summary':'Possible lead, availability unknown.',**kw}


def contract(repository,mode='suppliers',empty=False):
 case,flow,state,provider=configured(repository)
 state.update(phase='research',pending=None,review=None,mode=mode)
 if empty:state.update(sources=[],findings=[],candidates=[],coverage=[],open_points=[],resolution_history=[])
 request=flow._model_request(case,state)
 schema={'type':'object','properties':{'candidates':request.response_schema['properties']['candidates']},
  'required':['candidates'],'additionalProperties':False,'$defs':request.response_schema['$defs']}
 return flow,state,request,_local_response_schema(schema)


def test_explicit_key_resolves_exact_native_source_without_mutating_answer_or_state():
 state,ref,_=native();body={ref:[supplier(claims=[{'claim_key':'event_photo','statement':'Event photography is stated.','source_id':'source_fixture','quote_ref':ref}])]}
 original=deepcopy((body,state));out=decode_candidate_quotes(body,state,keyed=True)
 assert (body,state)==original and len(out)==1
 assert out[0]['source_id']=='source_fixture' and out[0]['passage']==state['sources'][0]['text']
 assert out[0]['claims'][0]['passage']==out[0]['passage'] and 'quote_ref' not in out[0]['claims'][0]


def test_multiple_suppliers_may_share_one_quote_and_own_claim_may_use_another_source():
 state,ref,other=native();body={ref:[supplier(),supplier(name='Another Example',claims=[{'claim_key':'another','statement':'Own cited evidence.','source_id':'source_other','quote_ref':other}])]}
 out=decode_candidate_quotes(body,state,keyed=True)
 assert len(out)==2 and out[0]['passage']==out[1]['passage']
 assert out[1]['claims'][0]['source_id']=='source_other' and out[1]['claims'][0]['passage']==state['sources'][1]['text']


@pytest.mark.parametrize('body',[[],[supplier()],{'invented':[supplier()]},{'invented':[]},{'invented':'wrong'}])
def test_array_missing_unknown_or_empty_reference_group_is_rejected(body):
 state,_,_=native()
 with pytest.raises(ValueError):decode_candidate_quotes(body,state,keyed=True)


@pytest.mark.parametrize('field',['source_id','quote_ref','passage'])
def test_duplicate_lead_fields_cannot_override_selected_key(field):
 state,ref,_=native()
 with pytest.raises(ValueError):decode_candidate_quotes({ref:[supplier(**{field:'invented'})]},state,keyed=True)


@pytest.mark.parametrize('bad',['missing','wrong_source','tampered_source','tampered_quote','too_long','too_short','missing_source'])
def test_nested_claim_keeps_full_original_quote_and_source_checks(bad):
 state,ref,other=native();claim={'claim_key':'event','statement':'Possible service.','source_id':'source_fixture','quote_ref':ref}
 if bad=='missing':claim.pop('quote_ref')
 if bad=='wrong_source':claim['source_id']='source_other'
 if bad=='tampered_source':state['sources'][0]['text']+=' CHANGED'
 if bad=='tampered_quote':state['evidence_refs'][ref]['passage']='Fabricated source quotation.'
 if bad=='too_long':state['evidence_refs'][ref]['passage']='x'*1601
 if bad=='too_short':state['evidence_refs'][ref]['passage']='short'
 if bad=='missing_source':claim.pop('source_id')
 with pytest.raises(ValueError):decode_candidate_quotes({ref:[supplier(claims=[claim])]},state,keyed=True)


def test_eight_total_across_multiple_quote_groups_is_enforced_before_application():
 state,ref,other=native();assert len(decode_candidate_quotes({ref:[supplier()]*4,other:[supplier()]*4},state,keyed=True))==8
 with pytest.raises(ValueError,match='eight'):decode_candidate_quotes({ref:[supplier()]*5,other:[supplier()]*4},state,keyed=True)


def test_no_quote_no_supplier_and_no_legacy_inference():
 assert decode_candidate_quotes({}, {'sources':[],'evidence_refs':{}},keyed=True)==[]
 state,ref,_=native();old=[supplier(source_id='source_fixture',claims=[{'claim_key':'event','statement':'Saved service.','source_id':'source_fixture','quote_ref':ref}])]
 with pytest.raises(ValueError):decode_candidate_quotes(old,state,keyed=True)
 with pytest.raises(ValueError):decode_candidate_quotes(old,state,keyed=False)
 old[0]['quote_ref']=ref
 assert decode_candidate_quotes(old,state,keyed=False)[0]['passage']==state['sources'][0]['text']


def test_keyed_schema_requires_actual_ref_and_forbids_duplicate_inner_fields(repository):
 flow,state,request,validator=contract(repository)
 assert request.prompt_version=='market-research-structured-v5-draft-format'
 refs=list(state['evidence_refs']);assert refs
 value=supplier(questions=[]);validator.validate({'candidates':{refs[0]:[value]}})
 for wrong in ([value], {'unknown':[value]}, {refs[0]:[]}, {refs[0]:[{**value,'source_id':state['sources'][0]['id']}]}):
  assert list(validator.iter_errors({'candidates':wrong}))
 assert request.response_schema['properties']['candidates']['maxProperties']<=8
 assert 'source_id' not in request.response_schema['$defs']['ResearchCandidate']['properties']
 assert 'quote_ref' in request.response_schema['$defs']['ResearchClaim']['required']
 assert request.timeout_seconds==180 and request.max_output_tokens==32768
 assert len(request.prompt.encode())<=25000


def test_empty_source_contract_allows_only_empty_object(repository):
 flow,state,request,validator=contract(repository,empty=True)
 validator.validate({'candidates':{}})
 assert request.response_schema['properties']['candidates']['maxProperties']==0
 assert list(validator.iter_errors({'candidates':{'invented':[supplier()]}}))


@pytest.mark.parametrize('mode',['overview','company'])
def test_other_modes_keep_native_array_contract(repository,mode):
 _,_,request,_=contract(repository,mode)
 assert request.response_schema['properties']['candidates']['type']=='array'
 assert 'passage' in request.response_schema['$defs']['ResearchCandidate']['required']


def test_full_schema_still_requires_nested_claim_quote_reference(repository):
 _,state,request,validator=contract(repository);ref=next(iter(state['evidence_refs']));source=state['evidence_refs'][ref]['source_id']
 value=supplier(questions=[],claims=[{'claim_key':'event','statement':'Saved service.','source_id':source}])
 errors=list(validator.iter_errors({'candidates':{ref:[value]}}));assert any(e.validator=='required' and 'quote_ref' in e.message for e in errors)
