"""Controlled transport metadata; no external endpoint or supplier input."""
import io,json,runpy,sys
from urllib.request import Request
import pytest
from saqr.model_service.providers import transport as module
from saqr.model_service.providers import openai_compatible as provider
from saqr.model_service.service import ModelRequest,ModelUnavailable

@pytest.mark.parametrize('failure',[False,True])
def test_buffered_headers_are_observed_before_body_without_text_or_credentials(monkeypatch,failure):
 class Input:
  buffer=io.BytesIO(json.dumps({'url':'https://fixture.invalid/fixture','body':'{"stream":false}', 'headers':{},'timeout':180}).encode())
 class Reply:
  status=200;headers={'x-request-id':'public-fixture-id'}
  def read(self,n):
   assert n==module.MAX_SUCCESS_BYTES+1
   if failure:raise TimeoutError('Authored buffered-body wait')
   return b'{"private_final":"not in progress"}'
  def close(self):pass
 monkeypatch.setattr('urllib.request.urlopen',lambda *a,**kw:Reply());monkeypatch.setattr(sys,'stdin',Input());out=io.StringIO();monkeypatch.setattr(sys,'stdout',out)
 monkeypatch.delitem(sys.modules,'saqr.model_service.providers.transport',raising=False)
 runpy.run_module('saqr.model_service.providers.transport',run_name='__main__')
 records=[json.loads(line) for line in out.getvalue().splitlines()];progress=records[0]
 assert progress=={'type':'progress','value':{'phase':'waiting_body','http_status':200,'provider_request_id':'public-fixture-id'}}
 assert 'private_final' not in json.dumps(progress) and 'Authorization' not in json.dumps(progress)
 assert module._progress(out.getvalue().encode())['phase']=='waiting_body'
 assert records[-1].get('error')=='TimeoutError' if failure else records[-1]['body']=='{"private_final":"not in progress"}'


def test_body_timeout_preserves_observed_http_metadata_once_without_accepting_text(monkeypatch):
 calls=[];observed=[]
 def timeout(request,*,timeout):
  calls.append(timeout);raise module.ModelTransportTimeout({'phase':'waiting_body','http_status':200,'provider_request_id':'public-fixture-id'})
 monkeypatch.setattr(provider,'urlopen',timeout)
 p=provider.OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
 with pytest.raises(ModelUnavailable):p._complete(ModelRequest('research_review','Public fixture',{'type':'object'},timeout_seconds=180),capture_usage=lambda d,**k:observed.append(d))
 assert calls==[180] and len(observed)==1
 assert observed[0]['provider_outcome']=='timeout_waiting_body' and observed[0]['http_status']==200
 assert observed[0]['provider_request_id']=='public-fixture-id' and observed[0]['input_units'] is None and observed[0]['output_units'] is None


def test_no_header_checkpoint_remains_observation_not_server_fact():
 assert module._progress(b'')['phase']=='waiting_headers'


@pytest.mark.parametrize('phase',['waiting_headers','waiting_body'])
def test_child_socket_timeout_keeps_timeout_type_and_observed_phase(monkeypatch,phase):
 progress={'phase':phase,'http_status':200 if phase=='waiting_body' else None}
 class Child:
  def communicate(self,*a,**kw):
   return ('\n'.join(json.dumps(x) for x in [{'type':'progress','value':progress},{'error':'TimeoutError','progress':None}])).encode(),b''
 monkeypatch.setattr(module.subprocess,'Popen',lambda *a,**kw:Child())
 with pytest.raises(module.ModelTransportTimeout) as caught:module.bounded_urlopen(Request('https://fixture.invalid',data=b'{}'),timeout=180)
 assert caught.value.progress==progress
