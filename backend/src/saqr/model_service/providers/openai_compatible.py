"""Minimal generic OpenAI-compatible provider, suitable for a K2 endpoint."""

from __future__ import annotations

import json
import hashlib
import re
import time
import math
from jsonschema import Draft202012Validator, SchemaError, ValidationError as SchemaValidationError
from referencing import Registry
from referencing.exceptions import Unresolvable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
_DEFAULT_URLOPEN = urlopen
from saqr.model_service.providers.transport import bounded_urlopen, MAX_SUCCESS_BYTES, BRIEF_PREPARATION_TOOL, failure_reason, DIAGNOSTIC_PHASES

from saqr.model_service.service import ModelRequest, ModelResponse, ModelUnavailable
from saqr.model_service.providers import draft_records, brief_records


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


def _finite_float(value):
    result=float(value)
    if not math.isfinite(result):raise ValueError('Non-finite JSON number')
    return result


REVIEW_LINES_KEY = 'x-saqr-review-wire'
REVIEW_LINES_VERSION = 'json-lines-v2'
REVIEW_ALIAS_VERSION = 'json-lines-v3-alias'
REVIEW_ALIAS_KEY = 'x-saqr-review-aliases'


def _review_line_properties(schema):
    items=schema.get('properties',{}).get('items',{})
    properties=items.get('properties',{})
    if (not isinstance(properties,dict) or not 1<=len(properties)<=6
            or items.get('additionalProperties') is not False
            or set(items.get('required',[]))!=set(properties)
            or any(set(value.get('properties',{}))!={'text_support','reason'} for value in properties.values())):
        raise ValueError('JSON Lines review requires its exact bounded native item schema')
    return properties


def _decode_review_lines(text,schema):
    """Decode an explicitly declared wire; never repair, omit or infer a row."""
    expected=_review_line_properties(schema);lines=text.strip().split('\n')
    if len(lines)!=len(expected):raise SchemaValidationError('Review row count differs from requested native items')
    items={}
    for line in lines:
        row=json.loads(line,object_pairs_hook=_unique_object,parse_constant=_invalid_constant)
        if isinstance(row,dict) and set(row)=={'item_id','text_support','reason'}:
            key=row['item_id'];verdict={'text_support':row['text_support'],'reason':row['reason']}
        elif isinstance(row,dict) and len(row)==1:
            key,verdict=next(iter(row.items()))
            if not isinstance(verdict,dict) or set(verdict)!={'text_support','reason'}:
                raise SchemaValidationError('Keyed review row fields differ from the declared wire')
        else:raise SchemaValidationError('Review row fields differ from the declared wire')
        if not isinstance(key,str) or key not in expected or key in items:
            raise SchemaValidationError('Review row has an unknown or duplicate native item ID')
        items[key]=verdict
    return {'items':items}


def _review_alias_wire(schema):
    native=_review_line_properties(schema);aliases=schema.get(REVIEW_ALIAS_KEY)
    if (not isinstance(aliases,dict) or list(aliases)!=[f'i{n+1}' for n in range(len(native))]
            or any(not isinstance(v,str) for v in aliases.values())
            or len(set(aliases.values()))!=len(native) or set(aliases.values())!=set(native)):
        raise ValueError('Review aliases require one frozen exact label per native item')
    short={'type':'object','properties':{'items':{'type':'object',
        'properties':{label:native[key] for label,key in aliases.items()},
        'required':list(aliases),'additionalProperties':False}},'required':['items'],'additionalProperties':False}
    return aliases,short


def _aliased_review_prompt(prompt,schema):
    aliases,_=_review_alias_wire(schema);inverse={v:k for k,v in aliases.items()}
    prefix,payload=prompt.rsplit('\n',1)
    context=json.loads(payload,object_pairs_hook=_unique_object,parse_constant=_invalid_constant)
    items=context.get('items') if isinstance(context,dict) else None
    if (not isinstance(items,list) or len(items)!=len(aliases) or any(not isinstance(i,dict) for i in items)
            or {i.get('item_id') for i in items}!=set(inverse)):
        raise ValueError('Review alias packet does not match its exact native schema')
    # Change typed labels only. Never replace strings in statements or evidence.
    for item in items:item['item_id']=inverse[item['item_id']]
    return prefix+'\n'+json.dumps(context,ensure_ascii=False,separators=(',',':'))


def _decode_review_aliases(text,schema):
    aliases,short=_review_alias_wire(schema)
    wire=_decode_review_lines(text,short)
    return {'items':{aliases[label]:verdict for label,verdict in wire['items'].items()}}


class OpenAICompatibleProvider:
    def __init__(
        self, *, base_url: str, api_key: str, model_id: str, timeout_seconds: int = 60
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model_id = model_id
        self.timeout_seconds = timeout_seconds
        self.brief_preparation_output_tokens = 32768 if model_id.casefold().startswith('ifm/k2-horizon') else 4096
        self.brief_preparation_reasoning_effort = 'high' if model_id.casefold().startswith('ifm/k2-horizon') else 'low'
        self.conversation_profile = ({'max_output_tokens': 32768, 'timeout_seconds': 120, 'reasoning_effort': 'high'}
            if model_id.casefold().startswith('ifm/k2-horizon') else {})
        self.lead_profile = dict(self.conversation_profile)
        self.narrative_input_bytes = 128000 if model_id.casefold().startswith('ifm/k2-horizon') else 48000
        self.research_protocol=({'output_tokens':32768,'timeout_seconds':60,'draft_timeout_seconds':180,'review_timeout_seconds':180,'direct_review_prompt_bytes':64000,'draft_prompt_bytes':128000,
            'units_per_request':48000,'reasoning_effort':'high','intake_reasoning_effort':'high','draft_reasoning_effort':'low',
            'review_reasoning_effort':'low','streaming':True,'session_routing':True,
            'response_format':'none','saved_plan_format':'json-object-v1','response_usage_protocol':'terminal-v1','schema_validation':'local','draft_wire_format':draft_records.VERSION,'review_wire_format':REVIEW_ALIAS_VERSION,'constrained':True}
            if model_id.casefold().startswith('ifm/k2-horizon') else {})

    def complete(self, request: ModelRequest) -> ModelResponse:
        raise ModelUnavailable('Provider transport requires the accounted Model Service')

    def _local_schema_request(self, request):
        # These full contracts use JSON values/recursive definitions that the
        # hosted decoder can reject. Keep the complete schema and validation
        # local, using the same bounded stream transport as research.
        return self._lead_request(request) or bool(self.research_protocol) and (
            request.task in {'research_plan','research_review'} or
            self._research_intake_json_request(request) or
            self._research_intake_schema_request(request) or
            self._brief_preparation_schema_request(request) or
            self._brief_preparation_tool_request(request) or
            self._buffered_brief_preparation_request(request) or
            self._document_packet_request(request) or
            self._generic_advisory_json_request(request) or
            self._narrative_json_request(request) or
            request.capability == 'brief' and (
                request.task == 'intake' and request.prompt_version in {'goal-first-brief-v1','goal-first-brief-v2','goal-first-brief-v3','goal-first-brief-v4','goal-first-brief-v5','goal-first-brief-v6','goal-first-brief-v7','goal-first-brief-v8','goal-first-brief-v9','goal-first-brief-v10'} or
                request.task == 'agent_conversation' and request.prompt_version in {'goal-first-brief-conversation-v1','goal-first-brief-conversation-v2','goal-first-brief-conversation-v3','goal-first-brief-conversation-v3-title-v1','goal-first-brief-conversation-v4','goal-first-brief-conversation-v4-title-v1','goal-first-brief-conversation-v5','goal-first-brief-conversation-v5-title-v1','goal-first-brief-conversation-v6','goal-first-brief-conversation-v6-title-v1','goal-first-brief-conversation-v7','goal-first-brief-conversation-v7-title-v1','goal-first-brief-conversation-v8','goal-first-brief-conversation-v8-title-v1'}))

    def _brief_preparation_schema_request(self, request):
        return bool(self.research_protocol) and request.task == 'intake' and request.capability == 'brief' and request.prompt_version in {'goal-first-brief-v11', 'goal-first-brief-v12'}

    def _brief_preparation_tool_request(self, request):
        return bool(getattr(self,'research_protocol',{})) and request.task=='intake' and request.capability=='brief' and request.prompt_version in {'goal-first-brief-v13','goal-first-brief-v14'}

    def _buffered_brief_preparation_request(self, request):
        return bool(getattr(self,'research_protocol',{})) and request.task=='intake' and request.capability=='brief' and request.prompt_version in {'goal-first-brief-v14','goal-first-brief-v15', 'goal-first-brief-v22-exact-money','document-brief-packet-v1'}

    def _document_packet_request(self, request):
        return request.task=='intake' and request.capability=='brief' and request.prompt_version in {'document-brief-packet-v2','document-brief-packet-v3','document-brief-packet-v4','document-brief-packet-v5','document-brief-packet-v6','document-brief-packet-v7','document-brief-packet-v8','document-brief-packet-v9','document-brief-packet-v10','document-brief-packet-v11', 'document-brief-packet-v12-exact-money', 'document-brief-packet-v13-exact-money-spans'} and bool(getattr(self,'research_protocol',{}))

    def _observed_brief_preparation_request(self, request):
        return self._buffered_brief_preparation_request(request) or self._document_packet_request(request)

    def _research_intake_json_request(self, request):
        return bool(self.research_protocol) and request.task == 'research_intake' and request.capability == 'research' and request.prompt_version in {
            'research-intake-v3-fact-roles', 'research-intake-v3-fact-roles-title-v1'}

    def _research_intake_schema_request(self, request):
        return bool(self.research_protocol) and request.task == 'research_intake' and request.capability == 'research' and request.prompt_version in {
            'research-intake-v4-fact-roles', 'research-intake-v4-fact-roles-title-v1',
            'research-intake-v5-fact-roles', 'research-intake-v5-fact-roles-title-v1'}

    def _generic_advisory_json_request(self, request):
        return bool(self.research_protocol) and request.task == 'agent_conversation' and request.capability in {
            'brief', 'qualification', 'outreach', 'comparison'} and request.prompt_version in {
            'agent-conversation-v5', 'agent-conversation-v5-title-v1', 'agent-conversation-v6', 'agent-conversation-v6-title-v1',
            'agent-conversation-v7', 'agent-conversation-v7-title-v1'}

    def _narrative_json_request(self, request):
        return bool(self.research_protocol) and request.task in {
            'brief', 'rfq', 'assessment', 'clarification', 'decision'} and request.prompt_version == 'sourcing-narrative-v4-json'

    def _saved_plan_json_request(self, request):
        return bool(self.research_protocol) and request.task == 'research_plan' and request.prompt_version == 'market-research-structured-v6-json'

    def _brief_json_request(self, request):
        return bool(self.research_protocol) and request.capability == 'brief' and (
            request.task == 'intake' and request.prompt_version in {'goal-first-brief-v3','goal-first-brief-v6','goal-first-brief-v7','goal-first-brief-v8','goal-first-brief-v9','goal-first-brief-v10','goal-first-brief-v15', 'goal-first-brief-v22-exact-money','document-brief-packet-v1','document-brief-packet-v2','document-brief-packet-v3','document-brief-packet-v4','document-brief-packet-v5','document-brief-packet-v6','document-brief-packet-v7','document-brief-packet-v8','document-brief-packet-v9','document-brief-packet-v10','document-brief-packet-v11', 'document-brief-packet-v12-exact-money', 'document-brief-packet-v13-exact-money-spans'} or
            request.task == 'agent_conversation' and request.prompt_version in {'goal-first-brief-conversation-v2','goal-first-brief-conversation-v4','goal-first-brief-conversation-v4-title-v1','goal-first-brief-conversation-v5','goal-first-brief-conversation-v5-title-v1','goal-first-brief-conversation-v6','goal-first-brief-conversation-v6-title-v1','goal-first-brief-conversation-v7','goal-first-brief-conversation-v7-title-v1','goal-first-brief-conversation-v8','goal-first-brief-conversation-v8-title-v1'})

    def _brief_records_request(self, request):
        return bool(self.research_protocol) and request.capability == 'brief' and (
            request.task == 'intake' and request.prompt_version in {'goal-first-brief-v4','goal-first-brief-v5'} or
            request.task == 'agent_conversation' and request.prompt_version in {'goal-first-brief-conversation-v3','goal-first-brief-conversation-v3-title-v1'})

    @staticmethod
    def _lead_request(request):
        return request.task in {'lead_decision', 'lead_review'}

    def request_body(self, request):
        if request.images:
            raise ModelUnavailable('The selected compatible provider has no reviewed image transport', attribution={'not_sent':True})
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
        if self._lead_request(request):
            from saqr.contracts.lead import PROMPT_VERSION, REVIEW_PROMPT_VERSION, MAX_OUTPUT_TOKENS, MAX_TIMEOUT_SECONDS
            from saqr.contracts.roles import validate_request
            validate_request(request)
            expected_prompt = REVIEW_PROMPT_VERSION if request.task == 'lead_review' else PROMPT_VERSION
            output_limit = self.lead_profile.get('max_output_tokens', MAX_OUTPUT_TOKENS)
            timeout_limit = self.lead_profile.get('timeout_seconds', MAX_TIMEOUT_SECONDS)
            if (request.prompt_version != expected_prompt or type(request.max_output_tokens) is not int
                    or not 1 <= request.max_output_tokens <= output_limit
                    or type(request.timeout_seconds) not in (int, float)
                    or not 0 < request.timeout_seconds <= timeout_limit
                    or request.session_id is not None):
                raise ModelUnavailable('Invalid bounded Lead request', attribution={'not_sent': True})
            try:
                _local_response_schema(request.response_schema)
            except (SchemaError, ValueError) as exc:
                raise ModelUnavailable('Invalid local Lead schema', attribution={'not_sent': True}) from exc
            if request.reasoning_effort:
                body['chat_template_kwargs'] = {'reasoning_effort': request.reasoning_effort}
            if self.model_id.casefold().startswith('ifm/k2-horizon'):
                body.update(temperature=1.0, top_p=.95)
            return body  # One buffered JSON object. No tools, stream or hosted schema.
        wire=request.response_schema.get(REVIEW_LINES_KEY)
        if wire is not None:
            if (wire not in {REVIEW_LINES_VERSION,REVIEW_ALIAS_VERSION} or request.task!='research_review'
                    or not self.model_id.casefold().startswith('ifm/k2-horizon')):
                raise ModelUnavailable('Unsupported declared model response wire; no request was sent.',attribution={'not_sent':True})
            try:
                _review_line_properties(request.response_schema)
                review_schema=request.response_schema
                if wire==REVIEW_ALIAS_VERSION:
                    _,review_schema=_review_alias_wire(request.response_schema)
                    body['messages'][1]['content']=_aliased_review_prompt(request.prompt,request.response_schema)
            except (ValueError,KeyError,TypeError) as exc:raise ModelUnavailable('Invalid native review wire; no request was sent.',attribution={'not_sent':True}) from exc
            body['messages'][0]['content']=(
                'Return exactly ONE compact JSON object PER LINE for each supplied native item_id. '
                'Each line is either a single exact requested item_id as the key mapping to text_support and reason, '
                'or an object with exactly item_id, text_support and reason. Both are declared row forms; no other fields. '
                'Judge every requested item; do not assume support. '
                'Use supported, unsupported, contradicted or unclear for text_support, with a concise reason. '
                'Do not emit an outer object or array, an items wrapper, Markdown or explanation. '
                'Close each line object completely. Never escape the whole line as a JSON string. '
                'Saqr assembles the rows as {items:{item_id:{text_support,reason}}}; that canonical object MUST satisfy '
                'this complete schema. The canonical wrapper is for local validation only; NEVER emit it: '
                +json.dumps(review_schema))
            if wire==REVIEW_ALIAS_VERSION:
                mapping=request.response_schema[REVIEW_ALIAS_KEY]
                digest=hashlib.sha256(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode()).hexdigest()
                body['messages'][0]['content']=('Use only the supplied short item labels i1..i6 in your rows. '
                    'They map exactly to native review items locally; do not generate internal hashes. '
                    +body['messages'][0]['content']+' Packet binding metadata (never emit): '+digest)
        draft_wire=request.response_schema.get(draft_records.KEY)
        if draft_wire is not None:
            if (draft_wire!=draft_records.VERSION or request.task!='research_plan'
                    or not self.model_id.casefold().startswith('ifm/k2-horizon')
                    or wire is not None):
                raise ModelUnavailable('Unsupported declared draft wire; no request was sent.',attribution={'not_sent':True})
            try:rows=draft_records.wire_schema(request.response_schema)
            except (ValueError,KeyError,TypeError) as exc:
                raise ModelUnavailable('Invalid native draft wire; no request was sent.',attribution={'not_sent':True}) from exc
            instruction=draft_records.INSTRUCTION+json.dumps(rows,separators=(',',':'))
            if len(instruction.encode())>len(json.dumps(request.response_schema,separators=(',',':')).encode())+1792:
                raise ModelUnavailable('Draft wire exceeds its reserved input envelope; no request was sent.',attribution={'not_sent':True})
            body['messages'][0]['content']=instruction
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
            if self._local_schema_request(request):
                try:_local_response_schema(request.response_schema)
                except (SchemaError,ValueError) as exc:
                    raise ModelUnavailable('The local response contract is invalid; no model request was sent.',attribution={'not_sent':True}) from exc
                body['stream']=True
                if self._brief_preparation_tool_request(request):
                    # A data envelope for buyer review, never an action or loop.
                    body['messages'][0]['content']=(
                        'Return the complete proposed sourcing brief as arguments of exactly one '
                        +BRIEF_PREPARATION_TOOL+' function call. The function only returns proposal data for buyer review; '
                        'it performs no sourcing action. Do not emit assistant content or call another function. '
                        'The requested JSON object belongs in function arguments, not assistant content. '
                        'Keep all supplied source and native proposal constraints. No tool result or second turn follows.')
                    body['tools']=[{'type':'function','function':{
                        'name':BRIEF_PREPARATION_TOOL,
                        'description':'Return proposed working brief data for explicit buyer review; perform no action.',
                        'parameters':request.response_schema}}]
                    body['tool_choice']={'type':'function','function':{'name':BRIEF_PREPARATION_TOOL}}
                    body['stream_options']={'include_usage':True}
                    body.pop('response_format')
                    if self._buffered_brief_preparation_request(request):
                        body.pop('stream');body.pop('stream_options')
                    from saqr.storage.database import json_text
                    envelope=json.dumps({'messages':body['messages'],'tools':body['tools'],'tool_choice':body['tool_choice']},ensure_ascii=False).encode()
                    if len(envelope)>len(request.prompt.encode())+len(json_text(request.response_schema).encode())+2048:
                        raise ModelUnavailable('The function response exceeds its reserved input envelope; no request was sent.',attribution={'not_sent':True})
                elif self._brief_records_request(request):
                    try:
                        body['messages'][0]['content']=brief_records.instruction(request.response_schema)+json.dumps(brief_records.wire_schema(request.response_schema),separators=(',',':'))
                    except (ValueError,KeyError,TypeError) as exc:
                        raise ModelUnavailable('Invalid native Brief record contract; no request was sent.',attribution={'not_sent':True}) from exc
                    body['stream_options']={'include_usage':True}
                    body.pop('response_format')
                elif self._research_intake_schema_request(request) or self._brief_preparation_schema_request(request):
                    body['response_format']={'type':'json_schema','json_schema':{
                        'name':'saqr_response','strict':True,'schema':schema}}
                    body['stream_options']={'include_usage':True}
                elif self._brief_json_request(request) or self._research_intake_json_request(request) or self._generic_advisory_json_request(request) or self._narrative_json_request(request) or self._saved_plan_json_request(request):
                    # Constrain final-answer syntax, not the recursive native
                    # schema or reasoning channel. Request the terminal usage
                    # event explicitly; absent totals still remain unknown.
                    body['response_format']={'type':'json_object'}
                    body['stream_options']={'include_usage':True}
                    if self._buffered_brief_preparation_request(request):
                        body.pop('stream');body.pop('stream_options')
                    if self._generic_advisory_json_request(request) and request.prompt_version in {
                            'agent-conversation-v5','agent-conversation-v5-title-v1',
                            'agent-conversation-v6','agent-conversation-v6-title-v1'}:
                        # Preserve the exact predecessor wire; new requests
                        # already bind their supported effort before admission.
                        body['chat_template_kwargs']={'reasoning_effort':'low'}
                else:
                    body.pop('response_format')
            else:
                body['response_format']={'type':'json_schema','json_schema':{
                    'name':'saqr_response','strict':True,'schema':schema}}
        usage_wire = request.response_schema.get('x-saqr-response-usage')
        if usage_wire is not None:
            if (usage_wire != 'terminal-v1' or request.task not in {'research_plan','research_review'}
                    or not self.research_protocol or body.get('stream') is not True):
                raise ModelUnavailable('Invalid declared research usage protocol', attribution={'not_sent':True})
            body['stream_options'] = {'include_usage':True}
        return body

    def _complete(self, request: ModelRequest, *, capture_usage, attempt_id=None, before_dispatch=None) -> ModelResponse:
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
        client_request_header = {}
        if getattr(self, 'native_client_request_id', False) is True and attempt_id is not None:
            if not isinstance(attempt_id, str) or not re.fullmatch(r'model_[0-9a-f]{16}', attempt_id):
                raise ModelUnavailable('Invalid native request identity', attribution={'not_sent': True})
            client_request_header['X-Client-Request-Id'] = attempt_id
        http_request = Request(
            f"{self.base_url}/v1/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                **client_request_header,
                **({"X-Session-ID":request.session_id} if request.session_id and self.research_protocol else {}),
            },
            method="POST",
        )
        if before_dispatch is not None:
            before_dispatch()
        try:
            timeout_seconds = request.timeout_seconds or self.timeout_seconds
            transport = bounded_urlopen if urlopen is _DEFAULT_URLOPEN else urlopen
            options={'timeout':timeout_seconds}
            if transport is bounded_urlopen:
                if self._observed_brief_preparation_request(request):options['diagnostics']=True
                elif self._brief_preparation_tool_request(request):options['expected_tool']=BRIEF_PREPARATION_TOOL
            with transport(http_request, **options) as response:
                http_status = getattr(response, 'status', None)
                provider_request_id = getattr(response, 'headers', {}).get('x-request-id')
                provider_outcome = 'response'
                raw = response.read(MAX_SUCCESS_BYTES + 1)
                if len(raw) > MAX_SUCCESS_BYTES:
                    raise ValueError("Model response exceeds byte limit")
                payload = json.loads(raw.decode("utf-8"),object_pairs_hook=_unique_object,parse_constant=_invalid_constant)
                if self._observed_brief_preparation_request(request):
                    choices=payload.get('choices') if isinstance(payload,dict) else None
                    if (not isinstance(choices,list) or len(choices)!=1 or not isinstance(choices[0],dict)
                            or choices[0].get('finish_reason') not in {'stop','length','tool_calls'}):
                        provider_outcome='incomplete:received_body:incomplete_terminal'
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
            label = getattr(self, 'http_error_message', None)
            raise failure(label(exc.code, payload) if callable(label) else 'Configured model request failed: HTTP error') from exc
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
                provider_outcome=('response' if progress.get('response_complete') is True else
                    'timeout_'+phase if isinstance(exc,TimeoutError) and phase in {'waiting_headers','waiting_body','waiting_tokens','generating_reasoning','generating_answer'} else 'stream_incomplete')
            if self._observed_brief_preparation_request(request):
                reason=failure_reason(exc)
                phase=progress.get('phase')
                if phase not in DIAGNOSTIC_PHASES:phase='received_body' if http_status is not None else 'waiting_headers'
                if provider_outcome!='response' or payload is None:provider_outcome=f'incomplete:{phase}:{reason}'
                label='Configured model request timed out' if isinstance(exc,TimeoutError) else 'Configured model request failed'
                error=failure(f'{label}: {reason} ({phase})')
            else:error = failure(f'Configured model request failed: {type(exc).__name__}')
            capture_observation(failed=True)
            raise error from exc

        content = None
        try:
            choice = payload["choices"][0]
            if (self._observed_brief_preparation_request(request) or self._lead_request(request)) and (len(payload['choices'])!=1
                    or type(choice.get('index',0)) is not int or choice.get('index',0)!=0):
                raise ValueError('One exact response choice is required')
            if choice.get('finish_reason') == 'length':
                raise failure('Configured model output exceeded its response budget')
            if self._observed_brief_preparation_request(request) and not self._brief_preparation_tool_request(request) and choice.get('finish_reason')!='stop':
                raise ValueError('A complete stop response is required')
            if self._lead_request(request) and choice.get('finish_reason') != 'stop':
                raise ValueError('A complete Lead stop response is required')
            message = choice["message"]
            if self._brief_preparation_tool_request(request):
                calls=message.get('tool_calls')
                if (choice.get('finish_reason')!='tool_calls' or message.get('content') not in (None,'') or message.get('function_call')
                        or not isinstance(calls,list) or len(calls)!=1 or not isinstance(calls[0],dict)
                        or set(calls[0])!={'id','type','function'} or calls[0].get('type')!='function'
                        or not isinstance(calls[0].get('id'),str) or not 1<=len(calls[0]['id'])<=256
                        or not isinstance(calls[0].get('function'),dict)
                        or set(calls[0]['function'])!={'name','arguments'}
                        or calls[0]['function'].get('name')!=BRIEF_PREPARATION_TOOL):
                    raise ValueError('One exact named function response is required')
                raw=calls[0]['function']['arguments']
            else:
                if message.get('tool_calls') or message.get('function_call'):
                    raise ValueError('Unexpected model response action')
                raw = message.get("content")
            if self.model_id.casefold().startswith('ifm/k2-horizon') and not self._brief_preparation_tool_request(request):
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
                    if found:
                        raw = raw.partition(found[0])[2]
                        # Explicit records-v1 envelope observed at the IFM final
                        # boundary. Strip no body prose, Markdown or JSON bytes.
                        if (request.response_schema.get(draft_records.KEY)==draft_records.VERSION or self._brief_records_request(request)) and raw.startswith(' **\n\n'):
                            raw=raw[len(' **\n\n'):]
            if not isinstance(raw, str):
                raise TypeError('Response content must be text')
            if self._brief_records_request(request):
                content=brief_records.decode_records(raw,request.response_schema,loads=lambda line:json.loads(line,object_pairs_hook=_unique_object,parse_constant=_invalid_constant))
            elif request.response_schema.get(draft_records.KEY)==draft_records.VERSION:
                content=draft_records.decode_records(raw,request.response_schema,
                    loads=lambda line:json.loads(line,object_pairs_hook=_unique_object,parse_constant=_invalid_constant))
            elif request.response_schema.get(REVIEW_LINES_KEY)==REVIEW_ALIAS_VERSION:
                content=_decode_review_aliases(raw,request.response_schema)
            elif request.response_schema.get(REVIEW_LINES_KEY)==REVIEW_LINES_VERSION:
                content=_decode_review_lines(raw,request.response_schema)
            else:
                strict_json = self._brief_preparation_tool_request(request) or self._observed_brief_preparation_request(request) or self._lead_request(request) or getattr(self,'strict_json_responses',False)
                fenced = None if strict_json else re.fullmatch(r'\s*```(?:json)?\s*\n(.*?)\n```\s*', raw, re.S)
                options={'parse_float':_finite_float} if strict_json else {}
                content = json.loads(fenced[1] if fenced else raw,object_pairs_hook=_unique_object,parse_constant=_invalid_constant,**options)
            if not isinstance(content, dict):
                raise TypeError('Structured response must be an object')
            if self._local_schema_request(request):
                schema, substantive = request.response_schema, content
                if self._generic_advisory_json_request(request) and 'conversation_title' in schema.get('properties', {}):
                    # Requested display metadata retains its dedicated native fallback.
                    schema = {**schema, 'properties': {k: v for k, v in schema['properties'].items() if k != 'conversation_title'},
                              'required': [k for k in schema.get('required', []) if k != 'conversation_title']}
                    substantive = {k: v for k, v in content.items() if k != 'conversation_title'}
                _local_response_schema(schema).validate(substantive)
        except json.JSONDecodeError as exc:
            if self._local_schema_request(request):
                error=failure('Configured model returned invalid JSON in its final answer')
                error.attribution['response_json_failed']=True
                raise error from exc
            raise failure('Configured model returned malformed structured output') from exc
        except (SchemaValidationError,Unresolvable) as exc:
            error=failure('Configured model returned JSON that failed its complete local response schema')
            error.attribution['response_schema_failed']=True
            from saqr.model_service.validation import schema_diagnostic
            error.attribution['validation_detail']=schema_diagnostic(exc)
            # Ephemeral structured evidence, never accounting attribution or a
            # successful response. Only an opted-in case workflow may retain it.
            if request.task in {'commercial_extraction','commercial_review'} and isinstance(content,dict):
                error.rejected_content=content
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
