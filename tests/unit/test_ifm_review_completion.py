"""Authored parser/privacy controls; these do not prove model quality."""
import json
from copy import deepcopy
import pytest
from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import ModelRequest,ModelUnavailable
from saqr.workflows.research_privacy import execution_facts,public_context

def test_ifm_review_profile_keeps_planning_and_original_hard_limits():
 protocol=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B').research_protocol
 assert protocol['review_reasoning_effort']=='low' and protocol['reasoning_effort']=='high'
 assert protocol['output_tokens']==32768 and protocol['timeout_seconds']==60 and protocol['units_per_request']==48000
 assert OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='unrelated-model').research_protocol=={}

@pytest.mark.parametrize('field',['content','reasoning_content','reasoning'])
@pytest.mark.parametrize('tag',['</ifm|think>','</ifm|think_fast>','</ifm|think_faster>'])
def test_only_delimited_final_answer_is_returned(monkeypatch,field,tag):
 message={'content':None,field:'PRIVATE_REASONING '+tag+'\n{"ok":true}'}
 class Response:
  status=200;headers={}
  def __enter__(self):return self
  def __exit__(self,*a):pass
  def read(self,*a):return json.dumps({'choices':[{'message':message,'finish_reason':'stop'}],'usage':{'prompt_tokens':5,'completion_tokens':10}}).encode()
 monkeypatch.setattr(module,'urlopen',lambda *a,**k:Response())
 p=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
 answer=p._complete(ModelRequest('research_review','Public fixture',{}),capture_usage=lambda *a,**k:None)
 assert answer.content=={'ok':True} and 'PRIVATE_REASONING' not in str(answer.content)

@pytest.mark.parametrize('text,finish',[('no delimiter {"ok":true}','stop'),('first </ifm|think>second </ifm|think_fast>{"ok":true}','stop'),('reason </ifm|think>not-json','stop'),('reason </ifm|think>{"ok":true,"ok":false}','stop'),('reason </ifm|think>{"ok":true}','length')])
def test_ambiguous_malformed_or_truncated_reasoning_is_never_an_answer(monkeypatch,text,finish):
 captured=[]
 class Response:
  status=200;headers={}
  def __enter__(self):return self
  def __exit__(self,*a):pass
  def read(self,*a):return json.dumps({'choices':[{'message':{'content':None,'reasoning_content':text},'finish_reason':finish}],'usage':{'prompt_tokens':5,'completion_tokens':32768,'completion_tokens_details':{'reasoning_tokens':32768}}}).encode()
 monkeypatch.setattr(module,'urlopen',lambda *a,**k:Response())
 p=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
 with pytest.raises(ModelUnavailable):p._complete(ModelRequest('research_review','Public fixture',{}),capture_usage=lambda x,**k:captured.append(x))
 assert len(captured)==1 and captured[0]['output_units']==32768

@pytest.mark.parametrize('mode',['saved','private','case'])
def test_saved_modes_report_no_fresh_collection_and_no_private_state(mode):
 state={'source_mode':mode,'private_name':'SECRET','source_case_id':'SECRET_CASE','unified':{'authorization':{'automatic_public':False}}}
 assert execution_facts(state)=={'source_mode':mode,'fresh_collection':'not_permitted','retrieval_cutoff_means':'bounded_result_not_exhaustion'}
 assert 'SECRET' not in str(execution_facts(state))

def test_retrieval_cutoff_is_not_an_acquisition_status():
 s={'source_mode':'saved','sources':[],'candidates':[],'unified':{'authorization':{'automatic_public':False}}}
 receipt={'pools':{'public_index':{'status':'results','cutoff':True,'records_returned':8,'actual_method':'hybrid','private_text':'SECRET'}}}
 c={'sources':[],'retrieval_receipt':{'receipt':deepcopy(receipt)}};result=public_context(c,s)
 pool=result['retrieval_receipt']['receipt']['pools']['public_index'];assert pool['result_limit_reached'] is True and 'cutoff' not in pool and 'SECRET' not in str(result)
 assert receipt['pools']['public_index']['cutoff'] is True and result['execution_facts']['fresh_collection']=='not_permitted'
