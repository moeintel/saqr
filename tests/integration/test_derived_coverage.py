"""Authored request-contract regressions; no live model or private data."""
from copy import deepcopy
import json
import pytest
from saqr.model_service.providers.openai_compatible import _local_response_schema
from saqr.workflows.research_methods import REPORT_REVIEW_POLICY
from test_ifm_draft_latency_flow import configured
from test_market_correction_packing import repair_state
from test_research_review import verdict


@pytest.mark.parametrize('unified',[False,True])
@pytest.mark.parametrize('mode',['suppliers','overview','company'])
def test_summary_has_one_authority_only_for_unified_supplier_research(repository,unified,mode):
 case,flow,state,_=configured(repository)
 state.update(phase='research',pending=None,review=None,mode=mode)
 if unified:state['unified']={'authorization':{'automatic_public':False,'report_review':REPORT_REVIEW_POLICY}}
 before=deepcopy(state)
 request=flow._model_request(case,state)
 for field in ('coverage','coverage_updates'):
  assert request.response_schema['properties'][field]['maxItems']==(0 if unified and mode=='suppliers' else 5)
 assert ('Leave coverage and coverage_updates empty.' in request.prompt)==(unified and mode=='suppliers')
 assert state['sources']==before['sources'] and state['limits']==before['limits'] and state['deadline']==before['deadline']
 assert request.timeout_seconds==180 and request.max_output_tokens==32768


@pytest.mark.parametrize('field',['coverage','coverage_updates'])
def test_current_summary_contract_rejects_a_second_model_summary(repository,field):
 case,flow,state,_=configured(repository)
 state.update(phase='research',pending=None,review=None,unified={'authorization':{'automatic_public':False,'report_review':REPORT_REVIEW_POLICY}})
 request=flow._model_request(case,state)
 contract={'type':'object','properties':{field:request.response_schema['properties'][field]},'$defs':request.response_schema['$defs']}
 _local_response_schema(contract).validate({field:[]})
 payload={field:[{'area':state['plan'][0],'status':'needs_supplier','source_ids':[]}]}
 assert any(e.validator=='maxItems' for e in _local_response_schema(contract).iter_errors(payload))


def test_nonunified_native_empty_source_guard_is_preserved(repository):
 from saqr.contracts.research import ResearchDecision
 case,flow,state,_=configured(repository)
 state.update(phase='research',pending=None,review=None)
 decision=ResearchDecision.model_validate({'action':'finish','rationale':'Authored invalid coverage fixture.',
   'coverage_updates':[{'area':state['plan'][0],'status':'needs_supplier','source_ids':[],'requirement_keys':state['coverage'][0]['requirement_keys']}]})
 with pytest.raises(ValueError,match='Investigated coverage needs saved sources'):
  flow._apply_decision(case,state,decision)


def test_short_correction_request_retains_the_single_authority_rule(repository):
 from saqr.workflows.research_privacy import CORRECTION_PROMPT
 case,flow,state=repair_state(repository)
 state['unified']={'authorization':{'automatic_public':False,'report_review':REPORT_REVIEW_POLICY}}
 # New authored review under the same complete native review mechanism.
 state['phase']='research';state['review']=None;state['repair_cycles']=0
 flow._begin_review(case,state)
 for _ in state['review']['batches']:flow._apply_review(case,state,verdict(state,'unsupported'))
 assert state['phase']=='repair'
 before=deepcopy(state);request=flow._model_request(case,state)
 assert request.prompt.startswith(CORRECTION_PROMPT)
 context=json.loads(request.prompt.rsplit('\n',1)[-1])
 assert context.get('public_review_feedback') and context.get('phase')=='repair'
 assert all(request.response_schema['properties'][field]['maxItems']==0 for field in ('coverage','coverage_updates'))
 assert len(request.prompt.encode())<=25000 and state['sources']==before['sources']
 assert state['limits']==before['limits'] and state['deadline']==before['deadline']
 assert not flow.database.fetch_all('SELECT * FROM outbox')
