"""Authored native controls for a single counted format regeneration."""
from datetime import datetime,UTC,timedelta
from copy import deepcopy
import json
import pytest
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider,_local_response_schema
from saqr.model_service.service import ModelResponse,ModelUnavailable
from saqr.storage.database import read_json,json_text
from saqr.workflows.market_research import research_view
from saqr.workflows.unified_research import advance
from saqr.workflows import research_correction as correction
from saqr.workflows.research_privacy import public_state
from test_evidence_correction import setup_flow
from test_hybrid_retrieval import hybrid,OWNER
from saqr.storage.supplier_index import SupplierIndex
from test_supplier_index import document


def format_flow(hybrid,repository,monkeypatch,behaviour='valid',max_requests=30):
 monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','0');monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','0')
 case,flow,_=setup_flow(hybrid,repository,max_requests=max_requests)
 provider=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
 flow.model=provider;calls=[]
 row=flow.database.fetch_one('select state_json from market_research where case_id=?',(case,));state=read_json(row['state_json']);state['limits']['max_model_units']=max_requests*48000;state['remaining_seconds']=900;state['deadline']=(datetime.now(UTC)+timedelta(seconds=900)).isoformat();state['price_rates']=['0','0','0'];flow.database.execute('update market_research set state_json=? where case_id=?',(json_text(state),case))
 monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','0');monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','0')
 def complete(request,**kwargs):
  context=json.loads(request.prompt.split('\n',1)[1]);calls.append((request,context))
  draft=sum(q.task=='research_plan' for q,_ in calls)
  if request.task=='research_plan' and (draft==1 or behaviour=='invalid'):
   raise ModelUnavailable('Authored bad final answer',attribution={'provider':'openai_compatible','model_id':provider.model_id,'model_version':'fixture','provider_outcome':'response','http_status':200,'finish_reason':'stop','input_units':100,'output_units':50,'response_json_failed':True})
  if request.task=='research_plan' and behaviour=='timeout':raise ModelUnavailable('Authored timeout',attribution={'provider_outcome':'timeout_waiting_body','http_status':200})
  if request.task=='research_plan' and behaviour=='crash':raise SystemExit('authored dispatch uncertainty')
  if request.task=='research_plan':
   area=context['plan'][0]
   body={'action':{'kind':'finish'},'rationale':'Saved evidence does not establish a complete supplier shortlist.','plan':context['plan'],'outcome':'diminishing_returns','finding_updates':[],'candidates':{},
    'retrieval_assessment':{'retrieval_action_id':context['retrieval_receipt']['action_id'],'conditions':[{'request_key':x['key'],'area':area,'status':'missing','source_refs':[],'reason':'Current supplier facts remain unconfirmed.','gap_owner':'public_source'} for x in context['research_conditions']],'next_step':'partial','reason':'Keep unresolved supplier facts visible.'}}
  else:
   native=request.prompt_version in {'market-research-review-structured-v6-native-basis','market-research-review-structured-v7-native-basis','market-research-review-structured-v8-complete-context'}
   body={'items':{i['item_id']:{'text_support':'supported',**({} if native else {'evidence_refs':i['evidence_refs']}),'reason':'Authored fixture verdict for engineering controls only.'} for i in context['items']}}
  if request.task=='research_plan' and 'outcome' not in request.response_schema['properties']:
   body.pop('outcome');body['candidates']=[]
  if request.task=='research_plan' and behaviour=='tool':body['action']={'kind':'search','query':'unapproved further supplier search'}
  else:_local_response_schema(request.response_schema).validate(body)
  return ModelResponse(body,'openai_compatible',provider.model_id,'fixture',1,100,50)
 monkeypatch.setattr(provider,'_complete',complete)
 return case,flow,calls


def until_pending(flow,case):
 for _ in range(30):
  advance(flow,case);v=research_view(flow.repository,case)
  if (v['state'].get('draft_format_correction') or {}).get('status')=='pending':return v
  assert v['status'] in {'queued','running'},v['reason']
 pytest.fail('No pending counted format correction')


def test_one_format_action_and_complete_review_of_honest_partial(hybrid,repository,monkeypatch):
 case,flow,calls=format_flow(hybrid,repository,monkeypatch);before=research_view(repository,case);v=flow.drive(case)
 assert v['status']=='diminishing_returns',v['reason']
 assert v['state']['review_current'] and v['state']['review']['complete']
 assert v['state']['draft_format_correction']['status']=='validated'
 assert v['state']['deadline']==before['state']['deadline'] and not v['report']['recommendation']['handover_available']
 models=[a for a in v['actions'] if a['kind']=='model'];drafts=[a for a in models if a['input']['task']=='research_plan']
 assert len(drafts)==2 and [a['status'] for a in drafts]==['failed','completed']
 assert drafts[1]['input']['draft_format_correction_of']==drafts[0]['id']
 assert drafts[0]['result']['validation_stage']=='invalid_json' and 'valid JSON' in drafts[0]['result']['notice']
 assert 'connection' not in drafts[0]['result']['notice'].casefold()
 assert calls[1][1]['public_draft_format_feedback']['code']=='invalid_json'
 branches=calls[1][0].response_schema['properties']['action']['anyOf']
 assert len(branches)==1 and branches[0]['properties']['kind']['enum']==['finish','clarify']
 assert set(calls[1][1]['public_draft_format_feedback'])=={'version','code','instruction'}
 assert v['usage']['requests']==2+len(models) and drafts[0]['charged_units']>0
 assert flow.database.fetch_one('select error from model_calls where id=?',(drafts[0]['model_call_id'],))['error']=='invalid_json'
 assert not flow.database.fetch_all('select * from index_jobs') and not flow.database.fetch_all('select * from outbox')
 assert 'draft_format_correction' not in public_state(v['state'])


@pytest.mark.parametrize('behaviour',['invalid','timeout'])
def test_second_failure_stops_and_resume_does_not_replay(hybrid,repository,monkeypatch,behaviour):
 case,flow,calls=format_flow(hybrid,repository,monkeypatch,behaviour);v=flow.drive(case)
 assert v['status']=='failed' and v['state']['draft_format_correction']['status']=='blocked'
 assert 'single draft-format correction failed' in v['reason']
 assert len(calls)==2
 flow.control(case,{'action':'resume'});flow.drive(case);assert len(calls)==2


@pytest.mark.parametrize('change',['source','brief','deadline','model','access','pause','stop','quote','authority'])
def test_current_guards_stop_pending_correction_without_dispatch(hybrid,repository,monkeypatch,change):
 case,flow,calls=format_flow(hybrid,repository,monkeypatch);v=until_pending(flow,case);s=v['state'];db=flow.database
 if change=='source':SupplierIndex(db).publish('photo-hub',document(text='Example Studio changed its native photography source.'))
 elif change=='brief':db.execute('update cases set active_requirement_version=2 where id=?',(case,))
 elif change=='access':db.execute('delete from case_access where case_id=? and principal_id=?',(case,OWNER))
 elif change=='model':flow.model=OpenAICompatibleProvider(base_url='https://other.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
 elif change in {'pause','stop'}:flow.control(case,{'action':change})
 else:
  if change=='deadline':s['deadline']=(datetime.now(UTC)-timedelta(seconds=1)).isoformat()
  elif change=='quote':s['evidence_refs']={}
  else:s['unified']['authorization']['report_review']='old-policy'
  db.execute('update market_research set state_json=? where case_id=?',(json_text(s),case))
 flow.drive(case);assert len(calls)==1


def test_uncertain_dispatched_correction_is_never_replayed(hybrid,repository,monkeypatch):
 case,flow,calls=format_flow(hybrid,repository,monkeypatch,'crash')
 with pytest.raises(SystemExit):flow.drive(case)
 s=read_json(flow.database.fetch_one('select state_json from market_research where case_id=?',(case,))['state_json']);assert s['draft_format_correction']['status']=='dispatched'
 flow.database.execute('update market_research set lease_until=? where case_id=?',((datetime.now(UTC)-timedelta(seconds=1)).isoformat(),case))
 flow.step(case);flow.control(case,{'action':'resume'});flow.drive(case);assert len(calls)==2


def test_insufficient_complete_review_time_stops_before_correction(hybrid,repository,monkeypatch):
 case,flow,calls=format_flow(hybrid,repository,monkeypatch);v=until_pending(flow,case);s=v['state'];s['deadline']=(datetime.now(UTC)+timedelta(seconds=185)).isoformat();s['draft_format_correction']['deadline']=s['deadline'];s['remaining_seconds']=185;flow.database.execute('update market_research set state_json=? where case_id=?',(json_text(s),case));flow.drive(case);assert len(calls)==1


@pytest.mark.parametrize('field,value',[('provider_outcome','timeout_waiting_body'),('finish_reason','length'),('http_status',503),('not_sent',True),('input_units',None)])
def test_unknown_or_incomplete_response_is_never_format_retry_authority(field,value):
 a={'provider_outcome':'response','http_status':200,'finish_reason':'stop','attempt_id':'native','input_units':1,'output_units':2,'response_json_failed':True};a[field]=value
 s={'phase':'research','unified':{'authorization':{'report_review':'complete-report-review-v16-complete-source-first'}}}
 assert correction.queue_format(None,s,'action',a,'binding',constrained=True) is False


@pytest.mark.parametrize('field,value',[('error','model_request_failed'),('usage_state','estimated'),('finish_reason','length'),('http_status',503)])
def test_tampered_parent_receipt_cannot_authorize_format_dispatch(hybrid,repository,monkeypatch,field,value):
 case,flow,calls=format_flow(hybrid,repository,monkeypatch);v=until_pending(flow,case);record=v['state']['draft_format_correction']
 flow.database.execute('update model_calls set '+field+'=? where id=?',(value,record['attempt_id']))
 flow.drive(case);assert len(calls)==1


@pytest.mark.parametrize('phase,constrained,private,existing',[('repair',True,False,False),('review',True,False,False),('research',False,False,False),('research',True,True,False),('research',True,False,True)])
def test_format_queue_excludes_later_repairs_unapproved_models_and_private_sources(phase,constrained,private,existing):
 source={'id':'source','url':'https://fixture.example/services','source_profile_id':'reviewed'}
 if private:source['directory_record_id']='private-native-record'
 s={'phase':phase,'unified':{'authorization':{'report_review':'complete-report-review-v16-complete-source-first'}},'selected_source_ids':['source'],'sources':[source]}
 if existing:s['draft_format_correction']={'status':'blocked'}
 a={'provider_outcome':'response','http_status':200,'finish_reason':'stop','attempt_id':'native','input_units':1,'output_units':2,'response_json_failed':True}
 assert correction.queue_format(None,s,'action',a,'binding',constrained=constrained) is False



def test_native_backstop_rejects_search_even_if_a_provider_skips_local_schema(hybrid,repository,monkeypatch):
 case,flow,calls=format_flow(hybrid,repository,monkeypatch,'tool');v=flow.drive(case)
 assert len(calls)==2 and v['status']=='failed' and v['state']['draft_format_correction']['status']=='blocked'
 assert len([a for a in v['actions'] if a['kind']=='search'])==2
 assert not flow.database.fetch_all('select * from index_jobs') and not flow.database.fetch_all('select * from index_requests')
