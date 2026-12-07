"""Killable, byte-bounded model HTTP transport; accounting stays in the parent."""
from io import BytesIO
import json
import subprocess
import sys
from time import monotonic
from urllib.error import HTTPError

MAX_SUCCESS_BYTES=2097152
MAX_STREAM_BYTES=16777216  # SSE envelopes; assembled content + reasoning stay at 2 MiB.
BRIEF_PREPARATION_TOOL='propose_sourcing_brief'
FAILURE_REASONS=frozenset({'byte_limit','invalid_json','invalid_utf8','duplicate_key','nonfinite',
    'unexpected_action','stream_identity','stream_usage','stream_choice','tool_contract','incomplete_terminal',
    'deadline_exceeded','transport_io','invalid_transport_envelope','validation_error','transport_error'})
DIAGNOSTIC_PHASES=frozenset({'waiting_headers','waiting_body','waiting_tokens','generating_reasoning','generating_answer','received_body'})


def failure_reason(exc):
    """Constant diagnostic categories only; never persist exception prose."""
    progress=getattr(exc,'progress',{})
    observed=progress.get('failure_reason') if isinstance(progress,dict) else None
    if isinstance(observed,str) and observed in FAILURE_REASONS:return observed
    for _ in range(4):
        if not isinstance(exc,ModelTransportError) or exc.__cause__ is None:break
        exc=exc.__cause__
    if isinstance(exc,TimeoutError):return 'deadline_exceeded'
    if isinstance(exc,UnicodeDecodeError):return 'invalid_utf8'
    if isinstance(exc,json.JSONDecodeError):return 'invalid_json'
    message=str(exc)
    if message in {'Model stream exceeds byte limit','Model stream event exceeds byte limit',
            'Assembled model response exceeds byte limit','Model response exceeds byte limit'}:return 'byte_limit'
    if message=='Duplicate model stream key':return 'duplicate_key'
    if message=='Non-finite model stream value':return 'nonfinite'
    if message=='Unexpected model stream action':return 'unexpected_action'
    if message=='Model stream identity changed':return 'stream_identity'
    if message=='Invalid stream usage':return 'stream_usage'
    if message in {'One model stream choice is required','Invalid stream choice identity'}:return 'stream_choice'
    if message=='Model stream did not complete':return 'incomplete_terminal'
    if message=='Invalid model transport response':return 'invalid_transport_envelope'
    if isinstance(exc,(ValueError,OverflowError)):return 'validation_error'
    if isinstance(exc,OSError):return 'transport_io'
    return 'transport_error'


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


def bounded_urlopen(request,*,timeout,expected_tool=None,diagnostics=False):
    if expected_tool is not None:
        _check_tool_request(json.loads(request.data),expected_tool)
    data={'url':request.full_url,'headers':dict(request.header_items()),'body':request.data.decode(),'timeout':timeout,'expected_tool':expected_tool,'diagnostics':diagnostics is True}
    encoded = json.dumps(data).encode()
    if len(encoded) > 1000000:
        raise ValueError('The complete provider request exceeds the existing one MB transport bound')
    process=subprocess.Popen([sys.executable,'-m','saqr.model_service.providers.transport'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        out,_=process.communicate(encoded,timeout=timeout)
    except subprocess.TimeoutExpired:
        process.kill();out,_=process.communicate()
        progress=_progress(out)
        if diagnostics is True:progress['failure_reason']='deadline_exceeded'
        raise ModelTransportTimeout(progress) from None
    try:result=json.loads(out.splitlines()[-1])
    except (ValueError,IndexError,UnicodeDecodeError):raise ModelTransportError('Invalid model transport response',_progress(out)) from None
    progress=result.get('progress') or _progress(out)
    if diagnostics is True and result.get('error'):
        progress=dict(progress);reason=result.get('failure_reason')
        progress['failure_reason']=reason if isinstance(reason,str) and reason in FAILURE_REASONS else 'transport_error'
    if result.get('error')=='TimeoutError':raise ModelTransportTimeout(progress)
    if result.get('error'):raise ModelTransportError(result['error'],progress)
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


def _check_tool_request(body,expected_tool):
    tools=body.get('tools')
    if (expected_tool!=BRIEF_PREPARATION_TOOL or not isinstance(tools,list) or len(tools)!=1
            or not isinstance(tools[0],dict) or tools[0].get('type')!='function'
            or not isinstance(tools[0].get('function'),dict) or tools[0]['function'].get('name')!=expected_tool
            or body.get('tool_choice')!={'type':'function','function':{'name':expected_tool}}
            or not body.get('stream') or 'response_format' in body):
        raise ValueError('Invalid declared data-only function response')


def read_stream(response,emit,*,expected_tool=None):
    """Buffer a single complete IFM choice; never publish a partial answer."""
    if expected_tool not in (None,BRIEF_PREPARATION_TOOL):raise ValueError('Unknown data-only function response')
    started=monotonic();wire_bytes=0;text_bytes=0;content=[];reasoning=[];data=[]
    tool={'id':None,'type':None,'name':[],'arguments':[]};tool_seen=False;tool_error=None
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
            if not isinstance(delta,dict) or delta.get('function_call'):raise ValueError('Unexpected model stream action')
            if delta.get('tool_calls'):
                if expected_tool is None:raise ValueError('Unexpected model stream action')
                try:
                    calls=delta['tool_calls']
                    if (not isinstance(calls,list) or len(calls)!=1 or not isinstance(calls[0],dict)
                            or type(calls[0].get('index')) is not int or calls[0]['index']!=0
                            or set(calls[0])-{'index','id','type','function'}):
                        raise ValueError('One exact function response is required')
                    call=calls[0];tool_seen=True
                    if payload['choices'][0]['finish_reason'] is not None:raise ValueError('Function response continued after finish')
                    for key in ('id','type'):
                        if key not in call:continue
                        value=call[key]
                        if not isinstance(value,str) or not value or len(value)>256 or tool[key] not in (None,value):
                            raise ValueError('Function response identity changed')
                        tool[key]=value
                    function=call.get('function',{})
                    if not isinstance(function,dict) or set(function)-{'name','arguments'}:
                        raise ValueError('Invalid function response fields')
                    for key in ('name','arguments'):
                        if key not in function:continue
                        value=function[key]
                        if not isinstance(value,str):raise ValueError('Function response must contain text')
                        text_bytes+=len(value.encode())
                        if text_bytes>MAX_SUCCESS_BYTES:raise OverflowError('Assembled model response exceeds byte limit')
                        tool[key].append(value)
                    if 'answer' not in seen:
                        seen.add('answer');checkpoint('generating_answer')
                except ValueError as exc:
                    # Drain a syntactically framed terminal stream so its usage
                    # is retained before rejecting an invalid function envelope.
                    tool_error=tool_error or str(exc)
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
        if not done or finish not in ({'stop','length','tool_calls'} if expected_tool else {'stop','length'}):raise ValueError('Model stream did not complete')
        if expected_tool:
            progress['response_complete']=True;checkpoint(progress['phase'])
            if finish!='length' and (tool_error or finish!='tool_calls' or not tool_seen or tool['type']!='function'
                    or not tool['id'] or ''.join(tool['name'])!=expected_tool or ''.join(content)):
                raise ValueError(tool_error or 'One complete named function response is required')
        payload['choices'][0]['message']={'content':''.join(content),'reasoning_content':''.join(reasoning)}
        if expected_tool:
            payload['choices'][0]['message']['tool_calls']=[{'id':tool['id'],'type':tool['type'],
                'function':{'name':''.join(tool['name']),'arguments':''.join(tool['arguments'])}}]
        return payload
    except Exception as exc:
        raise ModelTransportError(type(exc).__name__,progress) from exc


if __name__=='__main__':
    from urllib.request import Request,urlopen
    result={};data={}
    try:
        data=json.loads(sys.stdin.buffer.read(1000000))
        if data.get('expected_tool') is not None:_check_tool_request(json.loads(data['body']),data['expected_tool'])
        request=Request(data['url'],data=data['body'].encode(),headers=data['headers'],method='POST')
        try:response=urlopen(request,timeout=data['timeout'])
        except HTTPError as exc:response=exc
        try:
            if response.status<400 and json.loads(data['body']).get('stream'):
                def emit(value):
                    sys.stdout.write(json.dumps({'type':'progress','value':value})+'\n');sys.stdout.flush()
                raw=json.dumps(read_stream(response,emit,expected_tool=data.get('expected_tool'))).encode()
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
    except Exception as exc:
        result={'error':type(exc).__name__,'progress':getattr(exc,'progress',None)}
        if data.get('diagnostics') is True:result['failure_reason']=failure_reason(exc)
    sys.stdout.write(json.dumps(result))
