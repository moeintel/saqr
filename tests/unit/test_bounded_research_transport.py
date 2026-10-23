import json
from urllib.request import Request
import pytest
from saqr.integrations.search.reader import ControlledPageReader
from saqr.model_service.providers.transport import bounded_urlopen
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider,MAX_SUCCESS_BYTES
from saqr.model_service.service import ModelRequest,ModelUnavailable


class HungProcess:
    def __init__(self,*args,**kwargs):self.killed=False
    def communicate(self,*args,**kwargs):
        import subprocess
        if not self.killed:raise subprocess.TimeoutExpired('fixture process',kwargs.get('timeout',1))
        return b'',b''
    def kill(self):self.killed=True


def test_reader_kills_hung_dns_or_transport(monkeypatch):
    process=HungProcess();monkeypatch.setattr('subprocess.Popen',lambda *a,**k:process)
    with pytest.raises(ValueError,match='total reading time'):ControlledPageReader().execute('read',url='https://example.com')
    assert process.killed


def test_model_kills_transport_and_never_returns_late_result(monkeypatch):
    process=HungProcess();monkeypatch.setattr('subprocess.Popen',lambda *a,**k:process)
    with pytest.raises(TimeoutError,match='deadline'):bounded_urlopen(Request('https://example.com',data=b'{}'),timeout=1)
    assert process.killed


def test_model_success_byte_limit_preserves_failure_accounting(monkeypatch):
    class Response:
        headers={};status=200
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def read(self,size):
            assert size==MAX_SUCCESS_BYTES+1
            return b'x'*size
    monkeypatch.setattr('saqr.model_service.providers.openai_compatible.urlopen',lambda *a,**k:Response())
    captured=[]
    provider=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='fixture')
    with pytest.raises(ModelUnavailable):provider._complete(ModelRequest('extract','text',{}),capture_usage=lambda data,**kw:captured.append((data,kw)))
    assert captured and captured[0][1]['failed'] and captured[0][0]['input_units'] is None


def test_real_model_child_is_reaped_at_total_deadline(monkeypatch):
    import subprocess,sys
    from time import monotonic
    real_popen=subprocess.Popen
    children=[]
    def sleeping_child(*args,**kwargs):
        child=real_popen([sys.executable,'-c','import time; time.sleep(60)'],**kwargs)
        children.append(child)
        return child
    monkeypatch.setattr(subprocess,'Popen',sleeping_child)
    started=monotonic()
    with pytest.raises(TimeoutError):bounded_urlopen(Request('https://example.com',data=b'{}'),timeout=.2)
    assert monotonic()-started<3 and children[0].poll() is not None


def test_model_child_uses_requested_socket_deadline_without_hidden_five_second_cap(monkeypatch):
    import io,runpy,sys
    seen=[]
    class Input:
        buffer=io.BytesIO(json.dumps({'url':'https://fixture.example.com/v1/chat/completions','body':'{}','headers':{},'timeout':30}).encode())
    class Reply:
        status=200;headers={}
        def read(self,n):return b'{}'
        def close(self):pass
    def opened(request,*,timeout):seen.append(timeout);return Reply()
    monkeypatch.setattr('urllib.request.urlopen',opened)
    monkeypatch.setattr(sys,'stdin',Input())
    output=io.StringIO();monkeypatch.setattr(sys,'stdout',output)
    runpy.run_module('saqr.model_service.providers.transport',run_name='__main__')
    records=[json.loads(line) for line in output.getvalue().splitlines()]
    assert seen==[30] and records[-1]['status']==200
    assert records[0]=={'type':'progress','value':{'phase':'waiting_body','http_status':200,'provider_request_id':None}}
