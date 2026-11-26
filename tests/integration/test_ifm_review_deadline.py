"""Review-specific deadline, complete closure and native publication controls."""
from copy import deepcopy
from datetime import datetime,UTC,timedelta
import json,pytest
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import accounted_model,ModelUnavailable
from saqr.workflows.research_methods import final_review_items
from test_research_review import drafted,save_state


def configured(repository,model_id='IFM/K2-Horizon-375B-A23B'):
 from unittest.mock import patch
 with patch.dict('os.environ',{'SAQR_MODEL_INPUT_AED_PER_MILLION':'0','SAQR_MODEL_OUTPUT_AED_PER_MILLION':'0'}):
  case,flow,_,_,state=drafted(repository)
 p=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id=model_id);flow.model=accounted_model(p,repository);state['model_binding']=flow._model_binding();flow._begin_review(case,state)
 return case,flow,state,p


def test_only_ifm_review_profile_changes_with_intake_and_draft_unchanged(repository):
 case,flow,state,p=configured(repository);assert flow.model_review_timeout_seconds==180 and flow.model_timeout_seconds==60 and flow.model_draft_timeout_seconds==180
 before=deepcopy(state);request=flow._review_request(case,state,0)
 assert request.timeout_seconds==180 and request.max_output_tokens==32768 and request.reasoning_effort=='low'
 assert state['sources']==before['sources'] and state['limits']==before['limits'] and state['deadline']==before['deadline']
 assert final_review_items(state)[0]==final_review_items(before)[0] and p.request_body(request)['stream'] is True
 assert 'response_format' not in p.request_body(request)


def test_generic_and_replay_review_keep_the_original_bound(repository):
 case,flow,_,_,state=drafted(repository);assert flow.model_review_timeout_seconds==flow.model_timeout_seconds==30
 case,flow,state,p=configured(repository,'other-model');assert p.research_protocol=={} and flow.model_review_timeout_seconds==flow.model_timeout_seconds==30


def test_ninety_seconds_cannot_admit_a_one_hundred_eighty_second_review(repository,monkeypatch):
 case,flow,state,p=configured(repository);state['deadline']=(datetime.now(UTC)+timedelta(seconds=90)).isoformat();state['remaining_seconds']=90;save_state(repository,case,state);calls=[]
 monkeypatch.setattr(p,'_complete',lambda *a,**k:calls.append(True))
 before=flow.database.fetch_all('select * from research_actions where case_id=? order by rowid',(case,));result=flow.step(case)
 assert result['status']=='limit' and not calls and flow.database.fetch_all('select * from research_actions where case_id=? order by rowid',(case,))==before
 assert result['state']['deadline']==state['deadline']


def test_body_wait_notice_does_not_claim_missing_headers_or_accept_an_answer(repository,monkeypatch):
 case,flow,state,p=configured(repository);state['deadline']=(datetime.now(UTC)+timedelta(seconds=900)).isoformat();state['remaining_seconds']=900
 # Authored replay began under the smaller replay-model reservation.
 state['limits']['max_model_units']=state['limits']['max_requests']*flow.model_units_per_request
 state['price_rates']=['0','0','0']
 monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','0');monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','0')
 save_state(repository,case,state)
 def timeout(*a,**k):raise ModelUnavailable('Authored body timeout',attribution={'provider_outcome':'timeout_waiting_body','http_status':200})
 monkeypatch.setattr(p,'_complete',timeout);result=flow.step(case)
 assert result['status']=='failed' and 'complete response body' in result['reason'] and 'before the server returned headers' not in result['reason']
 assert not result['state']['review']['complete'] and result['state']['deadline']==state['deadline']
 action=flow.database.fetch_all('select * from research_actions where case_id=? order by rowid',(case,))[-1];assert action['charged_units']>0


@pytest.mark.parametrize('remaining',[600,185])
def test_existing_coordinator_lease_covers_review_and_caps_original_deadline(repository,remaining):
 from saqr.workflows.unified_research import _coordinate
 case,flow,state,p=configured(repository)
 state['deadline']=(datetime.now(UTC)+timedelta(seconds=remaining)).isoformat();state['remaining_seconds']=remaining
 save_state(repository,case,state);before=datetime.now(UTC);token=_coordinate(flow,case)
 current=json.loads(flow.database.fetch_one('select state_json from market_research where case_id=?',(case,))['state_json'])
 until=datetime.fromisoformat(current['_unified_coordinator']['until'])
 assert token and until>=before+timedelta(seconds=180) and until<=datetime.fromisoformat(state['deadline'])
 assert until<=datetime.now(UTC)+timedelta(seconds=210) and current['limits']==state['limits'] and current['deadline']==state['deadline']
 assert _coordinate(flow,case) is None
 _coordinate(flow,case,token,release=True)
