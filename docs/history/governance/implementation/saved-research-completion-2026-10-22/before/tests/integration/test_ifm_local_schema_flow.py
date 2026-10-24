from datetime import datetime,UTC,timedelta
from copy import deepcopy
from io import BytesIO
import json
from test_ifm_draft_latency_flow import configured
from test_research_review import save_state


def test_received_schema_failure_keeps_native_usage_sources_and_deadline(repository,monkeypatch):
 case,flow,state,provider=configured(repository)
 state['phase']='research';state['pending']=None;state['review']=None;state['price_rates']=['0','0','0'];state['deadline']=(datetime.now(UTC)+timedelta(minutes=15)).isoformat();state['remaining_seconds']=900
 state['limits'].update(max_requests=40,max_model_units=2000000,max_tool_credits=80)
 save_state(repository,case,state);before=deepcopy(state);seen=[]
 monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','0');monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','0')
 class Response(BytesIO):status=200;headers={}
 def reply(request,**kw):
  seen.append(json.loads(request.data));return Response(json.dumps({'choices':[{'message':{'content':'{}'},'finish_reason':'stop'}],'usage':{'prompt_tokens':17,'completion_tokens':19,'total_tokens':36}}).encode())
 monkeypatch.setattr('saqr.model_service.providers.openai_compatible.urlopen',reply)
 result=flow.step(case)
 assert len(seen)==1 and seen[0]['stream'] is False
 assert result['status']=='failed' and 'schema' in result['reason'] and 'connection' not in result['reason']
 assert result['state']['deadline']==before['deadline'] and result['state']['limits']==before['limits']
 assert result['state']['sources']==before['sources'] and result['state']['candidates']==before['candidates']
 assert not result['state'].get('review_current')
 call=repository.database.fetch_one('select * from model_calls order by rowid desc limit 1')
 assert call['input_units']==17 and call['output_units']==19 and call['usage_state']=='reported' and call['status']=='failed'
 action=repository.database.fetch_one('select * from research_actions order by rowid desc limit 1');data=json.loads(action['result_json'])
 assert data['operational_block']=='model_schema' and data['received_response'] and data['validation_stage']=='response_schema'
