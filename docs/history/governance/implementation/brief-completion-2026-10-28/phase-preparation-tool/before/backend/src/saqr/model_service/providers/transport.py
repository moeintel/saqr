"""Killable, byte-bounded model HTTP transport; accounting stays in the parent."""
from io import BytesIO
import json
import subprocess
import sys
from time import monotonic
from urllib.error import HTTPError

MAX_SUCCESS_BYTES=2097152
MAX_STREAM_BYTES=16777216  # SSE envelopes; assembled content + reasoning stay at 2 MiB.


class ModelTransportError(OSError):
    def __init__(self,message,progress=None):
        super().__init__(message)
        self.progress=progress or {'phase':'waiting_headers'}


class ModelTransportTimeout(TimeoutError):
    def __init__(self,progress=None):
        super().__init__('Model total request deadline exceeded')
        self.progress=progress or {'phase':'waiting_headers'}


class Response(BytesIO):
    def __init__(self,result):
        super().__init__(result['body'].encode())
        self.status=result['status'];self.headers=result['headers'];self.cleanup_error=result.get('cleanup_error')
    def __enter__(self):return self
    def __exit__(self,*args):
        self.close()
        if self.cleanup_error:raise OSError('Model HTTP cleanup failed after response')


def _progress(out):
    progress={'phase':'waiting_headers'}
    for line in out.splitlines():
        try:record=json.loads(line)
        except (ValueError,UnicodeDecodeError):continue
        if isinstance(record,dict) and record.get('type')=='progress':progress=record['value']
    return progress


def bounded_urlopen(request,*,timeout):
    process=subprocess.Popen([sys.executable,'-m','saqr.model_service.providers.transport'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    data={'url':request.full_url,'headers':dict(request.header_items()),'body':request.data.decode(),'timeout':timeout}
    try:
        out,_=process.communicate(json.dumps(data).encode(),timeout=timeout)
    except subprocess.TimeoutExpired:
        process.kill();out,_=process.communicate()
        raise ModelTransportTimeout(_progress(out)) from None
    try:result=json.loads(out.splitlines()[-1])
    except (ValueError,IndexError,UnicodeDecodeError):raise ModelTransportError('Invalid model transport response',_progress(out)) from None
    if result.get('error')=='TimeoutError':raise ModelTransportTimeout(result.get('progress') or _progress(out))
    if result.get('error'):raise ModelTransportError(result['error'],result.get('progress') or _progress(out))
    if result['status']>=400:
        raise HTTPError(request.full_url,result['status'],'Model HTTP error',result['headers'],BytesIO(result['body'].encode()))
    return Response(result)


def _unique(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('Duplicate model stream key')
        result[key]=value
    return result


def _nonfinite(value):raise ValueError('Non-finite model stream value')


def read_stream(response,emit):
    """Buffer a single complete IFM choice; never publish a partial answer."""
    started=monotonic();wire_bytes=0;text_bytes=0;content=[];reasoning=[];data=[]
    payload={'choices':[{'message':{},'finish_reason':None}]};progress={'phase':'waiting_tokens','http_status':response.status,
        'provider_request_id':response.headers.get('x-request-id')};seen=set();done=False
    def checkpoint(phase):
        progress.update(phase=phase,response_seconds=round(monotonic()-started,3),wire_bytes=wire_bytes,text_bytes=text_bytes)
        progress['partial_response']={k:v for k,v in payload.items() if k!='choices'}
        progress['partial_response']['choices']=[{'message':{},'finish_reason':payload['choices'][0]['finish_reason']}]
        emit(dict(progress))
    checkpoint('waiting_tokens')
    try:
        while True:
            line=response.readline(MAX_SUCCESS_BYTES+1)
            if not line:break
            wire_bytes+=len(line)
            if wire_bytes>MAX_STREAM_BYTES or len(line)>MAX_SUCCESS_BYTES:raise ValueError('Model stream exceeds byte limit')
            line=line.decode('utf-8').rstrip('\r\n')
            if line.startswith('data:'):
                data.append(line[5:].lstrip(' '))
                if sum(len(part.encode()) for part in data)>MAX_SUCCESS_BYTES:raise ValueError('Model stream event exceeds byte limit')
                continue
            if line or not data:continue
            event='\n'.join(data);data=[]
            if event=='[DONE]':done=True;break
            chunk=json.loads(event,object_pairs_hook=_unique,parse_constant=_nonfinite)
            if not isinstance(chunk,dict) or chunk.get('error'):raise ValueError('Invalid model stream event')
            for key in ('id','model'):
                if key in chunk:
                    if key in payload and payload[key]!=chunk[key]:raise ValueError('Model stream identity changed')
                    payload[key]=chunk[key]
            if chunk.get('usage') is not None:
                if not isinstance(chunk['usage'],dict):raise ValueError('Invalid stream usage')
                payload['usage']=chunk['usage'];checkpoint(progress['phase'])
            choices=chunk.get('choices',[])
            if not isinstance(choices,list) or len(choices)>1:raise ValueError('One model stream choice is required')
            if not choices:continue
            choice=choices[0]
            if not isinstance(choice,dict) or choice.get('index',0)!=0:raise ValueError('Invalid stream choice identity')
            delta=choice.get('delta') or {}
            if not isinstance(delta,dict) or delta.get('tool_calls') or delta.get('function_call'):raise ValueError('Unexpected model stream action')
            first=delta.get('reasoning_content');alias=delta.get('reasoning')
            if first and alias and first!=alias:raise ValueError('Ambiguous model reasoning channels')
            for field,value,target in [('reasoning',first or alias,reasoning),('answer',delta.get('content'),content)]:
                if value is None:continue
                if not isinstance(value,str):raise ValueError('Model stream content must be text')
                if value and payload['choices'][0]['finish_reason'] is not None:raise ValueError('Model stream continued after finish')
                text_bytes+=len(value.encode())
                if text_bytes>MAX_SUCCESS_BYTES:raise ValueError('Assembled model response exceeds byte limit')
                target.append(value)
                if value and field not in seen:
                    seen.add(field);checkpoint('generating_'+field)
            finish=choice.get('finish_reason')
            if finish is not None:
                if payload['choices'][0]['finish_reason'] is not None:raise ValueError('Duplicate stream finish')
                payload['choices'][0]['finish_reason']=finish;checkpoint(progress['phase'])
        finish=payload['choices'][0]['finish_reason']
        if not done or finish not in {'stop','length'}:raise ValueError('Model stream did not complete')
        payload['choices'][0]['message']={'content':''.join(content),'reasoning_content':''.join(reasoning)}
        return payload
    except Exception as exc:
        raise ModelTransportError(type(exc).__name__,progress) from exc


if __name__=='__main__':
    from urllib.request import Request,urlopen
    result={}
    try:
        data=json.loads(sys.stdin.buffer.read(1000000))
        request=Request(data['url'],data=data['body'].encode(),headers=data['headers'],method='POST')
        try:response=urlopen(request,timeout=data['timeout'])
        except HTTPError as exc:response=exc
        try:
            if response.status<400 and json.loads(data['body']).get('stream'):
                def emit(value):
                    sys.stdout.write(json.dumps({'type':'progress','value':value})+'\n');sys.stdout.flush()
                raw=json.dumps(read_stream(response,emit)).encode()
                if len(raw)>MAX_SUCCESS_BYTES:raise ValueError('Model response exceeds byte limit')
            else:
                # Buffered responses report headers before waiting for the body.
                # No prompt, partial answer, reasoning or credentials are emitted.
                sys.stdout.write(json.dumps({'type':'progress','value':{
                    'phase':'waiting_body','http_status':response.status,
                    'provider_request_id':response.headers.get('x-request-id')}})+'\n')
                sys.stdout.flush()
                raw=response.read((65536 if response.status>=400 else MAX_SUCCESS_BYTES)+1)
                if len(raw)>(65536 if response.status>=400 else MAX_SUCCESS_BYTES):raise ValueError('Model response exceeds byte limit')
            result={'status':response.status,'headers':{'x-request-id':response.headers.get('x-request-id')},'body':raw.decode()}
        finally:
            try:response.close()
            except Exception:result['cleanup_error']=True
    except Exception as exc:result={'error':type(exc).__name__,'progress':getattr(exc,'progress',None)}
    sys.stdout.write(json.dumps(result))
