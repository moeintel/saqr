"""Killable, byte-bounded model HTTP transport; accounting stays in the parent."""
from io import BytesIO
import json
import subprocess
import sys
from urllib.error import HTTPError

MAX_SUCCESS_BYTES=2097152


class Response(BytesIO):
    def __init__(self,result):
        super().__init__(result['body'].encode())
        self.status=result['status'];self.headers=result['headers'];self.cleanup_error=result.get('cleanup_error')
    def __enter__(self):return self
    def __exit__(self,*args):
        self.close()
        if self.cleanup_error:raise OSError('Model HTTP cleanup failed after response')


def bounded_urlopen(request,*,timeout):
    process=subprocess.Popen([sys.executable,'-m','saqr.model_service.providers.transport'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    data={'url':request.full_url,'headers':dict(request.header_items()),'body':request.data.decode(),'timeout':timeout}
    try:
        out,_=process.communicate(json.dumps(data).encode(),timeout=timeout)
    except subprocess.TimeoutExpired:
        process.kill();process.communicate();raise TimeoutError('Model total request deadline exceeded') from None
    result=json.loads(out)
    if result.get('error'):raise OSError(result['error'])
    if result['status']>=400:
        raise HTTPError(request.full_url,result['status'],'Model HTTP error',result['headers'],BytesIO(result['body'].encode()))
    return Response(result)


if __name__=='__main__':
    from urllib.request import Request,urlopen
    result={}
    try:
        data=json.loads(sys.stdin.buffer.read(1000000))
        request=Request(data['url'],data=data['body'].encode(),headers=data['headers'],method='POST')
        # The parent enforces the original total deadline and reaps late work.
        # A hidden five-second socket limit rejects normal model generations.
        try:response=urlopen(request,timeout=data['timeout'])
        except HTTPError as exc:response=exc
        try:
            raw=response.read((65536 if response.status>=400 else MAX_SUCCESS_BYTES)+1)
            if len(raw)>(65536 if response.status>=400 else MAX_SUCCESS_BYTES):raise ValueError('Model response exceeds byte limit')
            result={'status':response.status,'headers':{'x-request-id':response.headers.get('x-request-id')},'body':raw.decode()}
        finally:
            try:response.close()
            except Exception:result['cleanup_error']=True
    except Exception as exc:result={'error':type(exc).__name__}
    sys.stdout.write(json.dumps(result))
