"""Native controls for the approved completion repair; offline verdicts are authored."""
from copy import deepcopy
import json
import pytest
from saqr.model_service.service import ReplayModelService,ModelUnavailable,accounted_model
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.workflows.research_methods import final_review_items,review_is_current
from saqr.workflows.research_privacy import CORRECTION_PROMPT
from test_research_review import drafted,save_state,verdict
from test_long_source_review import long_draft
from test_market_correction_packing import repair_state


def test_review_effort_and_public_execution_observations_reach_all_three_stages(repository):
 case,flow,_,_,state=long_draft(repository)
 original=deepcopy(state['sources']);deadline=state['deadline'];limits=deepcopy(state['limits'])
 provider=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='unused-offline-fixture',model_id='IFM/K2-Horizon-375B-A23B')
 flow.model=accounted_model(provider,repository);state['model_binding']=flow._model_binding();state['source_mode']='saved'
 state['private_note']='PRIVATE_EXECUTION_CANARY';flow._begin_review(case,state);stages=set()
 for n,step in enumerate(state['review']['plan']['steps']):
  req=flow._review_request(case,deepcopy(state),n,capacity=True);ctx=json.loads(req.prompt.rsplit('\n',1)[-1]);stages.add(step['stage'])
  assert req.reasoning_effort=='low' and req.max_output_tokens==32768 and req.timeout_seconds==180
  assert ctx['execution_facts']['fresh_collection']=='not_permitted'
  assert 'PRIVATE_EXECUTION_CANARY' not in req.prompt and len(req.prompt.encode())<=25000
 assert stages=={'direct','scan','adjudicate'} and state['sources']==original and state['deadline']==deadline and state['limits']==limits
 assert not repository.database.fetch_all('SELECT * FROM model_calls WHERE case_id=? AND dispatch_state=?',(case,'attempted'))


@pytest.mark.parametrize('finish_reason',['length',None])
def test_output_limit_has_distinct_notice_keeps_usage_and_never_retries(repository,finish_reason):
 class FailedReview(ReplayModelService):
  def __init__(self):super().__init__({});self.calls=[]
  def complete(self,request):
   self.calls.append(request)
   raise ModelUnavailable('PRIVATE_PROVIDER_ERROR',attribution={'finish_reason':finish_reason,'input_units':10,'output_units':4096,'reasoning_units':4096})
 case,flow,_,_,state=drafted(repository);model=FailedReview();flow.model=accounted_model(model,repository);state['model_binding']=flow._model_binding();flow._begin_review(case,state)
 before=len(repository.database.fetch_all('SELECT * FROM research_actions WHERE case_id=?',(case,)));deadline=state['deadline'];save_state(repository,case,state)
 result=flow.step(case);action=repository.database.fetch_one('SELECT * FROM research_actions WHERE case_id=? ORDER BY rowid DESC LIMIT 1',(case,));saved=json.loads(action['result_json'])
 assert result['status']=='failed' and not review_is_current(result['state'])
 if finish_reason=='length':
  assert 'output limit' in result['reason'] and 'connection' not in result['reason']
  assert saved['operational_block']=='model_output_limit'
 else:assert 'output limit' not in result['reason'] and saved.get('operational_block')!='model_output_limit'
 assert 'PRIVATE_PROVIDER_ERROR' not in result['reason']
 assert action['status']=='failed' and action['charged_units']>0
 assert result['state']['deadline']==deadline and result['state']['remaining_seconds']<=state['remaining_seconds']
 flow.drive(case);assert len(model.calls)==1
 assert len(repository.database.fetch_all('SELECT * FROM research_actions WHERE case_id=?',(case,)))==before+1
 assert not repository.database.fetch_all('SELECT * FROM outbox') and not repository.database.fetch_all('SELECT * FROM index_requests')


def test_every_condition_keeps_its_request_key_origin_and_own_exact_dependencies(repository):
 _,_,_,_,state=drafted(repository);items,packets=final_review_items(state)
 expected={c['request_key']:c for c in state['retrieval_assessment']['conditions']}
 conditions=[i for i in items if i['kind']=='retrieval_condition'];assert len(conditions)==len(expected)
 for item in conditions:
  saved=item['conditions'];condition=expected[saved['request_key']]
  assert saved['request_origin']=='confirmed_buying_request'
  assert saved['status']==condition['status'] and saved['owner']==condition['gap_owner']
  assert {packets[ref]['source_id'] for ref in item['evidence_refs']}==set(condition['source_refs'])


def test_correction_retains_execution_observations_all_failed_items_and_source_bounds(repository):
 case,flow,state=repair_state(repository);state['private_processing']='local-only-v2';state['source_mode']='saved';state['private_note']='PRIVATE_CORRECTION_CANARY';state['repair_cycles']=0
 flow._begin_review(case,state)
 for _ in state['review']['batches']:flow._apply_review(case,state,verdict(state,'unclear'))
 old=deepcopy(state['review']);request=flow._model_request(case,deepcopy(state));ctx=json.loads(request.prompt.rsplit('\n',1)[-1])
 assert request.prompt.startswith(CORRECTION_PROMPT) and len(request.prompt.encode())<=25000 and len(ctx['sources'])<=5
 assert ctx['execution_facts']['fresh_collection']=='not_permitted' and 'PRIVATE_CORRECTION_CANARY' not in request.prompt
 assert set(old['results'])=={i['item_id'] for i in ctx['public_review_feedback']['issues']}
 assert state['review']==old and not review_is_current(state)
