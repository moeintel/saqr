"""Minimal generic OpenAI-compatible provider, suitable for a K2 endpoint."""

from __future__ import annotations

import json
import re
import time
from jsonschema import Draft202012Validator, SchemaError, ValidationError as SchemaValidationError
from referencing import Registry
from referencing.exceptions import Unresolvable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
_DEFAULT_URLOPEN = urlopen
from saqr.model_service.providers.transport import bounded_urlopen, MAX_SUCCESS_BYTES

from saqr.model_service.service import ModelRequest, ModelResponse, ModelUnavailable


def _ifm_schema(value):
    """Equivalent JSON-schema dialect accepted by the configured IFM endpoint."""
    if isinstance(value,list):return [_ifm_schema(item) for item in value]
    if not isinstance(value,dict):return value
    result={key:_ifm_schema(item) for key,item in value.items()}
    if 'const' in result:
        literal=result.pop('const');result['enum']=[literal]
        kind=('null' if literal is None else 'boolean' if isinstance(literal,bool) else
              'string' if isinstance(literal,str) else 'integer' if isinstance(literal,int) else
              'number' if isinstance(literal,float) else 'array' if isinstance(literal,list) else 'object')
        result.setdefault('type',kind)
    return result


def _schema_vocabulary(value):
    if isinstance(value,list):return sum(_schema_vocabulary(item) for item in value)
    if not isinstance(value,dict):return 0
    return (sum(len(key) for key in value.get('properties',{}))+
            sum(len(key) for key in value.get('$defs',{}))+
            sum(len(item) for item in value.get('enum',[]) if isinstance(item,str))+
            sum(_schema_vocabulary(item) for item in value.values()))


def _local_response_schema(schema):
    """Check the frozen response contract without resolving external resources."""
    pending=[schema]
    while pending:
        value=pending.pop()
        if isinstance(value,list):pending.extend(value)
        elif isinstance(value,dict):
            for key in ('$ref','$dynamicRef','$recursiveRef'):
                ref=value.get(key)
                if isinstance(ref,str) and not ref.startswith('#'):
                    raise ValueError('Only local schema references are supported')
            pending.extend(value.values())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema,registry=Registry())


def _unique_object(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('Duplicate structured-output key')
        result[key]=value
    return result


def _invalid_constant(value):
    raise ValueError('Non-finite JSON constant')


class OpenAICompatibleProvider:
    def __init__(
        self, *, base_url: str, api_key: str, model_id: str, timeout_seconds: int = 60
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model_id = model_id
        self.timeout_seconds = timeout_seconds
        self.research_protocol=({'output_tokens':32768,'timeout_seconds':60,'draft_timeout_seconds':180,
            'units_per_request':48000,'reasoning_effort':'high','draft_reasoning_effort':'low',
            'review_reasoning_effort':'low','streaming':False,'session_routing':True,
            'response_format':'json_object','schema_validation':'local','constrained':True}
            if model_id.casefold().startswith('ifm/k2-horizon') else {})

    def complete(self, request: ModelRequest) -> ModelResponse:
        raise ModelUnavailable('Provider transport requires the accounted Model Service')

    def request_body(self, request):
        body = {
            "model": self.model_id,
            "messages": [
                {
                    "role": "system",
                    "content": "Return only valid JSON matching this schema: "
                    + json.dumps(request.response_schema),
                },
                {"role": "user", "content": request.prompt},
            ],
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "max_tokens": request.max_output_tokens,
        }
        if request.reasoning_effort:
            body["chat_template_kwargs"] = {
                "reasoning_effort": request.reasoning_effort
            }
        if self.model_id.casefold().startswith('ifm/k2-horizon'):
            # Publisher's inference recipe. Greedy sampling at zero repeatedly
            # exhausted the live reasoning budget without a final answer.
            body.update(temperature=1.0,top_p=.95)
            if request.session_id is not None and not re.fullmatch(r'[a-f0-9]{64}',request.session_id):
                raise ModelUnavailable('Invalid model routing identity',attribution={'not_sent':True})
            schema=_ifm_schema(request.response_schema)
            if _schema_vocabulary(schema)>5000:
                raise ModelUnavailable('The structured response exceeds the IFM schema vocabulary allowance; narrow the request before dispatch.',attribution={'not_sent':True})
            if request.task in {'research_plan','research_review'}:
                try:_local_response_schema(request.response_schema)
                except (SchemaError,ValueError) as exc:
                    raise ModelUnavailable('The local response contract is invalid; no model request was sent.',attribution={'not_sent':True}) from exc
                body['stream']=False
                body['response_format']={'type':'json_object'}
            else:
                body['response_format']={'type':'json_schema','json_schema':{
                    'name':'saqr_response','strict':True,'schema':schema}}
        return body

    def _complete(self, request: ModelRequest, *, capture_usage) -> ModelResponse:
        if not callable(capture_usage):
            raise ModelUnavailable('Usage capture is required before provider transport')
        started = time.perf_counter()
        payload = None
        http_status = None
        provider_request_id = None
        provider_outcome = "transport_error"

        def observed_usage():
            data = payload if isinstance(payload, dict) else {}
            usage = data.get('usage') if isinstance(data.get('usage'), dict) else {}
            details = usage.get('completion_tokens_details') if isinstance(usage.get('completion_tokens_details'), dict) else {}
            input_details = usage.get('prompt_tokens_details') if isinstance(usage.get('prompt_tokens_details'), dict) else {}
            choices = data.get('choices') or []
            choice = choices[0] if isinstance(choices, list) and choices and isinstance(choices[0], dict) else {}
            message = choice.get('message') if isinstance(choice.get('message'), dict) else {}
            return dict(input_units=usage.get('prompt_tokens'), output_units=usage.get('completion_tokens'),
                        provider_total_units=usage.get('total_tokens'), reasoning_units=details.get('reasoning_tokens'),
                        cached_input_units=input_details.get('cached_tokens'), finish_reason=choice.get('finish_reason'),
                        reasoning_accounting_anomaly=details.get('reasoning_tokens') == 0 and bool(message.get('reasoning') or message.get('reasoning_content')))

        def failure(message):
            data = payload if isinstance(payload, dict) else {}
            return ModelUnavailable(message, attribution={
                'provider':'openai_compatible', 'model_id':self.model_id,
                'model_version':data.get('model') if isinstance(data.get('model'),str) else None, 'latency_ms':int((time.perf_counter()-started)*1000),
                **observed_usage(), 'cost':None, 'http_status':http_status,
                'provider_request_id':provider_request_id, 'provider_response_id':data.get('id'),
                'provider_outcome':provider_outcome,
            })
        capture_started = False
        accounting_error = None
        def capture_observation(*, failed=False):
            nonlocal capture_started, accounting_error
            if capture_started:
                return
            capture_started = True
            try:
                capture_usage(failure('').attribution, failed=failed)
            except Exception as exc:
                accounting_error = exc
                raise

        body = self.request_body(request)
        http_request = Request(
            f"{self.base_url}/v1/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                **({"X-Session-ID":request.session_id} if request.session_id and self.research_protocol else {}),
            },
            method="POST",
        )
        try:
            timeout_seconds = request.timeout_seconds or self.timeout_seconds
            transport = bounded_urlopen if urlopen is _DEFAULT_URLOPEN else urlopen
            with transport(http_request, timeout=timeout_seconds) as response:
                http_status = getattr(response, 'status', None)
                provider_request_id = getattr(response, 'headers', {}).get('x-request-id')
                provider_outcome = 'response'
                raw = response.read(MAX_SUCCESS_BYTES + 1)
                if len(raw) > MAX_SUCCESS_BYTES:
                    raise ValueError("Model response exceeds byte limit")
                payload = json.loads(raw.decode("utf-8"),object_pairs_hook=_unique_object,parse_constant=_invalid_constant)
                capture_observation()  # Persist before response cleanup can fail.
        except HTTPError as exc:
            http_status, provider_outcome = exc.code, 'http_error'
            provider_request_id = exc.headers.get('x-request-id') if exc.headers else None
            try:
                try:
                    raw_error = exc.read(65537)
                    if len(raw_error) <= 65536:
                        payload = json.loads(raw_error.decode('utf-8'))
                except (OSError, UnicodeDecodeError, json.JSONDecodeError):
                    pass
                finally:
                    if isinstance(payload,dict) and isinstance(payload.get('error'),dict) and payload['error'].get('code')=='wrong_api_format':
                        provider_outcome='request_format_rejected'
                    capture_observation(failed=True)
            finally:
                try:
                    exc.close()
                except Exception as cleanup_error:
                    if accounting_error is not None:
                        raise accounting_error from cleanup_error
                    raise failure('Configured model request failed: HTTP cleanup error') from cleanup_error
            raise failure('Configured model request failed: HTTP error') from exc
        except Exception as exc:
            if accounting_error is not None:
                if exc is accounting_error:
                    raise
                raise accounting_error from exc
            progress=getattr(exc,'progress',{})
            if progress:
                payload=progress.get('partial_response');http_status=progress.get('http_status')
                provider_request_id=progress.get('provider_request_id')
                phase=progress.get('phase')
                provider_outcome=('timeout_'+phase if isinstance(exc,TimeoutError) and phase in {'waiting_headers','waiting_tokens','generating_reasoning','generating_answer'} else 'stream_incomplete')
            error = failure(f'Configured model request failed: {type(exc).__name__}')
            capture_observation(failed=True)
            raise error from exc

        try:
            choice = payload["choices"][0]
            if choice.get('finish_reason') == 'length':
                raise failure('Configured model output exceeded its response budget')
            message = choice["message"]
            raw = message.get("content")
            if self.model_id.casefold().startswith('ifm/k2-horizon'):
                # Accept a final answer only after one explicit IFM closing tag.
                # Never search reasoning for JSON or accept a length-truncated answer.
                if raw in (None, ''):
                    raw = message.get('reasoning_content') or message.get('reasoning')
                    require_boundary = True
                else:
                    require_boundary = False
                if isinstance(raw, str) and (require_boundary or not raw.lstrip().startswith('{')):
                    ends = ('</ifm|think>', '</ifm|think_fast>', '</ifm|think_faster>')
                    found = [tag for tag in ends for _ in range(raw.count(tag))]
                    if len(found)>1 or require_boundary and len(found)!=1:
                        raise ValueError('One explicit IFM final-answer boundary is required')
                    if found:raw = raw.partition(found[0])[2]
            if not isinstance(raw, str):
                raise TypeError('Response content must be text')
            fenced = re.fullmatch(r'\s*```(?:json)?\s*\n(.*?)\n```\s*', raw, re.S)
            content = json.loads(fenced[1] if fenced else raw,object_pairs_hook=_unique_object,parse_constant=_invalid_constant)
            if not isinstance(content, dict):
                raise TypeError('Structured response must be an object')
            if self.research_protocol and request.task in {'research_plan','research_review'}:
                _local_response_schema(request.response_schema).validate(content)
        except (SchemaValidationError,Unresolvable) as exc:
            error=failure('Configured model returned JSON that failed its complete local response schema')
            error.attribution['response_schema_failed']=True
            raise error from exc
        except (KeyError, IndexError, TypeError, AttributeError, ValueError) as exc:
            raise failure("Configured model returned malformed structured output") from exc
        return ModelResponse(
            content=content,
            provider="openai_compatible",
            model_id=self.model_id,
            model_version=payload.get("model") if isinstance(payload.get("model"),str) else None,
            latency_ms=int((time.perf_counter() - started) * 1000),
            **observed_usage(),
        )
