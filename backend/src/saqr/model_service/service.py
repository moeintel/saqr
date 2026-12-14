"""One shared interface for runtime language-model access."""

from __future__ import annotations

import time
import os
import re
from dataclasses import dataclass, replace
from decimal import Decimal, InvalidOperation
from typing import Any
from saqr.model_service.images import ModelImage, validate_images, require_current_images


@dataclass(frozen=True)
class ModelRequest:
    task: str
    prompt: str
    response_schema: dict[str, Any]
    case_id: str | None = None
    prompt_version: str = "v1"
    timeout_seconds: int | None = None
    reasoning_effort: str | None = None
    max_output_tokens: int = 2048
    agent: str | None = None
    operation_key: str | None = None
    requested_by: str | None = None
    retry_of: str | None = None
    session_id: str | None = None
    capability: str | None = None
    role_contract_version: int = 2
    images: tuple[ModelImage, ...] = ()

    def __post_init__(self):
        validate_images(self.images)
        from saqr.contracts.roles import resolve, VERSION
        if self.role_contract_version != VERSION:
            raise ValueError('New requests require the current role contract')
        role, capability = resolve(self.agent, self.capability, task=self.task, allow_unassigned=True)
        object.__setattr__(self, 'agent', role)
        object.__setattr__(self, 'capability', capability)


@dataclass(frozen=True)
class ModelResponse:
    content: dict[str, Any]
    provider: str
    model_id: str
    model_version: str | None
    latency_ms: int
    input_units: int | None = None
    output_units: int | None = None
    cost: str | None = None
    budget_reservation_id: str | None = None
    cost_aed: str | None = None
    attempt_id: str | None = None
    finish_reason: str | None = None
    reasoning_units: int | None = None
    cached_input_units: int | None = None
    provider_total_units: int | None = None
    reasoning_accounting_anomaly: bool = False
    publication_permission: dict[str, str] | None = None
    image_inputs: tuple[dict, ...] = ()


class ModelUnavailable(RuntimeError):
    def __init__(self, message: str, *, attribution: dict[str, Any] | None = None):
        super().__init__(message)
        self.attribution = attribution or {}


class UnavailableModelService:
    """Honest default when no runtime model credential is configured."""

    def __init__(self, reason=None):
        self.reason=reason

    def complete(self, request: ModelRequest) -> ModelResponse:
        raise ModelUnavailable(
            self.reason or "No runtime model is configured. Set SAQR_MODEL_BASE_URL, SAQR_MODEL_API_KEY and SAQR_MODEL_ID."
        )


class ReplayModelService:
    """Deterministic test/replay provider; responses are never presented as live."""

    def __init__(self, responses: dict[str, dict[str, Any]]) -> None:
        self.responses = responses

    def complete(self, request: ModelRequest) -> ModelResponse:
        started = time.perf_counter()
        if request.task not in self.responses:
            raise ModelUnavailable(
                f"No development replay exists for task {request.task!r}"
            )
        return ModelResponse(
            content=self.responses[request.task],
            provider="development_replay",
            model_id="fixture",
            model_version="1",
            latency_ms=max(1, int((time.perf_counter() - started) * 1000)),
        )


def valid_usage_count(value: Any) -> bool:
    """Whether a reported count is a nonnegative integer, excluding Boolean values."""
    from saqr.storage.model_usage import valid_count
    return valid_count(value)



def terminal_model_usage(model,request,observed,*,received):
    """A received data-only Brief function is complete at its declared frame."""
    if observed.get('finish_reason') in {'stop','length'}:return True
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
    return bool(received and observed.get('finish_reason')=='tool_calls'
                and isinstance(model._provider,OpenAICompatibleProvider)
                and model._provider._brief_preparation_tool_request(request))


def incomplete_brief_tool_attempt(call):
    """Observed tool-response counts are not final without terminal completion."""
    from saqr.contracts.roles import capability_of
    return (call['provider']=='openai_compatible' and isinstance(call['model_id'],str)
        and (call['model_id'].casefold().startswith('ifm/k2-horizon') or call['model_id'] in {'gpt-6.1-sol','gpt-6-luna'}) and capability_of(call)=='brief'
        and call['task']=='intake' and call['prompt_version'] in {'goal-first-brief-v13','goal-first-brief-v14','goal-first-brief-v15', 'goal-first-brief-v22-exact-money','goal-first-brief-v16-passages','goal-first-brief-v17-order-delivery','goal-first-brief-v18-native-delivery','goal-first-brief-v19-text-spans','goal-first-brief-v20-native-budget','goal-first-brief-v21-numeric-spans', 'goal-first-brief-v23-exact-money-spans',
                                                               'document-brief-packet-v1','document-brief-packet-v2','document-brief-packet-v3','document-brief-packet-v4','document-brief-packet-v5','document-brief-packet-v6','document-brief-packet-v7','document-brief-packet-v8','document-brief-packet-v9','document-brief-packet-v10','document-brief-packet-v11', 'document-brief-packet-v12-exact-money', 'document-brief-packet-v13-exact-money-spans'}
        and call['provider_outcome']!='response')


def model_cost_aed(input_rate, output_rate, input_units, output_units):
    """Calculate exact AED cost; the caller owns rounding and settlement policy."""
    from saqr.controls.budget import model_charge
    return model_charge(input_rate,output_rate,input_units,output_units)


def configured_prices(*, research=False):
    """Unknown prices are a setup problem, never an invented free allowance."""
    from saqr.controls.budget import operating_amount
    try:
        return tuple(operating_amount(os.environ[key],common=not research) for key in ('SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION'))
    except (KeyError, ValueError, InvalidOperation):
        raise ValueError('AI input and output prices need setup. Ask the workspace administrator to record the current prices.') from None


def request_cost(request, prices):
    return model_cost_aed(*prices, request_input_bound(request), request.max_output_tokens)


def request_input_bound(request):
    from saqr.storage.database import json_text
    return (len(request.prompt.encode()) + len(json_text(request.response_schema).encode()) + 2048
            + sum(image.input_units_bound for image in request.images))


class AccountedModelService:
    """The only production model entry point; provider transport stays private."""
    def __init__(self, repository, provider):
        if repository is None:
            raise ModelUnavailable('A durable repository is required before model work')
        from saqr.model_service.receipts import UsageReceipts
        from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
        from saqr.storage.database import json_digest
        self.repository, self._provider = repository, provider
        self.receipts = UsageReceipts(repository)
        self.kind = ('replay' if isinstance(provider, ReplayModelService) else
                     'unavailable' if isinstance(provider, UnavailableModelService) else
                     'live' if isinstance(provider, OpenAICompatibleProvider) else 'unsupported')
        self.configured = self.kind != 'unavailable'
        self.model_id = getattr(provider, 'model_id', 'fixture' if self.kind == 'replay' else 'not_configured')
        self.timeout_seconds = getattr(provider, 'timeout_seconds', 60)
        self.binding_id = json_digest([type(provider).__module__, type(provider).__qualname__,
            getattr(provider, 'base_url', None), getattr(provider, 'model_id', None)])
        self._fault = None
        try:
            self.execution_owner_id
            self.receipts.recover()
        except Exception as exc:
            self._fault = exc

    @property
    def accounting_blocked(self):
        """A local fault or shared blocking marker; never a full archive audit."""
        try:
            return bool(self._fault) or (self.receipts.path / '.blocked').exists()
        except OSError:
            return True

    def operating_prices(self):
        return configured_prices()

    def execution_blocker(self, *, case_id=None, task=None):
        """Optional local execution restriction; ordinary case controls stay native.

        Bounded validation wrappers override this without contacting a provider.
        The final complete() guard must still enforce its original scope.
        """
        return None

    @property
    def reply_source_selection(self):
        return getattr(self._provider,'reply_source_selection',False) is True

    @property
    def research_protocol(self):
        """Measured provider protocol; workflows never inspect model-family IDs."""
        return dict(getattr(self._provider,'research_protocol',{})) if self.kind=='live' else {}

    @property
    def brief_preparation_passage_selection(self):
        """Provider opt-in to exact native passage selection; no guessed citations."""
        return self.kind == 'live' and getattr(self._provider, 'brief_preparation_passage_selection', False) is True

    @property
    def brief_preparation_output_tokens(self):
        """Finite provider bound for new Brief preparations; other work is unchanged."""
        return getattr(self._provider, 'brief_preparation_output_tokens', 4096) if self.kind == 'live' else 4096

    @property
    def brief_preparation_reasoning_effort(self):
        """Supported effort for new preparations; historical requests are unchanged."""
        return getattr(self._provider, 'brief_preparation_reasoning_effort', 'low') if self.kind == 'live' else 'low'

    @property
    def narrative_input_bytes(self):
        """Finite case-writing context; request pricing/admission still use actual bytes."""
        limit = getattr(self._provider, 'narrative_input_bytes', 48000) if self.kind == 'live' else 48000
        if type(limit) is not int or limit not in {48000, 128000}:
            raise ValueError('The declared narrative input bound is invalid')
        return limit

    @property
    def conversation_profile(self):
        """Finite language-help envelope; workflows do not inspect model families."""
        return dict(getattr(self._provider, 'conversation_profile', {})) if self.kind == 'live' else {}

    @property
    def lead_profile(self):
        """Finite decision/review envelope, priced before native admission."""
        from saqr.contracts.lead import MAX_OUTPUT_TOKENS, MAX_TIMEOUT_SECONDS
        defaults = {'max_output_tokens': MAX_OUTPUT_TOKENS,
                    'timeout_seconds': MAX_TIMEOUT_SECONDS, 'reasoning_effort': 'low'}
        return {**defaults, **(getattr(self._provider, 'lead_profile', {}) if self.kind == 'live' else {})}

    @property
    def commercial_source_selection(self):
        return getattr(self._provider,'commercial_source_selection',False) is True

    @property
    def image_input(self):
        return getattr(self._provider, 'image_input', False) is True

    def record_outcome(self, case_id, data, status, error=None, *, connection=None):
        """Retain a local accounting fault even if its durable marker cannot be saved."""
        from saqr.model_service.receipts import AccountingUnavailable
        from saqr.storage.model_usage import record_outcome
        try:
            return record_outcome(self.repository, case_id, data, status, error,connection=connection)
        except Exception as exc:
            self._fault = exc
            if isinstance(exc, AccountingUnavailable):
                raise
            raise AccountingUnavailable('Outcome accounting failed; model work is blocked') from exc

    @property
    def execution_owner_id(self):
        from saqr.model_service.lifecycle import execution_owner
        return execution_owner(self.repository.database.path)

    def recover(self):
        from saqr.model_service.receipts import AccountingUnavailable
        if self._fault:
            raise AccountingUnavailable('Durable accounting is unavailable; model work is blocked') from self._fault
        try:
            self.execution_owner_id
            return self.receipts.recover(pending_only=True)
        except Exception as exc:
            self._fault = exc
            raise AccountingUnavailable('Durable accounting is unavailable; model work is blocked') from exc

    def complete(self, request, *, operation_key, origin='case_assistance', reservation_id=None):
        unsent = self._validate(request, operation_key)
        if self.kind == 'live':
            from saqr.controls.operations import actor_for
            from saqr.controls.provider_data import ProviderDataPermissions
            try:
                actor = actor_for(self.repository,request.case_id,request.requested_by)
                request = replace(request,requested_by=actor)
                ProviderDataPermissions(self.repository).require(request,self.binding_id)
            except Exception as exc:
                raise ModelUnavailable(str(exc),attribution={**unsent,'input_units':0,'output_units':0,'cost':'0'}) from exc
        if origin not in {'case_assistance','market_research'}:
            raise ModelUnavailable('Unknown model-work origin', attribution=unsent)
        if origin == 'market_research':
            try:
                row = self.repository.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?', (reservation_id,))
                if self.kind not in {'replay','unavailable'} and (not row or row['case_id'] != request.case_id or row['operation_key'] != operation_key):
                    raise ModelUnavailable('Research requires its existing case reservation')
                if self.kind=='live':
                    from saqr.controls.budget import reservation_policy, policy_binding
                    from saqr.workflows.market_research import ACTIVE
                    from saqr.storage.database import read_json, utc_now
                    with self.repository.database.read_snapshot() as connection:
                        original=reservation_policy(connection,row)
                        action=connection.execute('SELECT * FROM research_actions WHERE id=? AND case_id=? AND budget_reservation_id=?',
                            (operation_key,request.case_id,reservation_id)).fetchone()
                        research=connection.execute('SELECT * FROM market_research WHERE case_id=?',(request.case_id,)).fetchone()
                        state=read_json(research['state_json']) if research else {}
                        if (not action or action['kind']!='model' or action['status']!='running'
                                or not research or research['status'] not in ACTIVE
                                or not research['lease_until'] or research['lease_until']<=utc_now()
                                or len(original['rates'])!=3 or original['rounding']!='research-ceiling-six'
                                or state.get('operating_policy')!=original
                                or policy_binding(state.get('price_rates') or (),rounding='research-ceiling-six')!=original):
                            raise ModelUnavailable('Research requires its original active action, policy and prices')
                    if row['status']!='reserved':raise ModelUnavailable('The original Research reservation is no longer available')
            except Exception as exc:
                exc.attribution = {**unsent, **getattr(exc, 'attribution', {})}
                raise
            return self._recorded(request, operation_key=operation_key, origin=origin, reservation=reservation_id)
        from saqr.workflows.specialist_chat import PROMPT_VERSION, LEGACY_PROMPT_VERSION, MAX_MESSAGE_COST_AED
        if request.prompt_version in {PROMPT_VERSION, LEGACY_PROMPT_VERSION}:
            if self.kind == 'live':
                try:
                    maximum = request_cost(request, self.operating_prices())
                except ValueError as exc:
                    raise ModelUnavailable(str(exc), attribution=unsent) from exc
                if maximum > MAX_MESSAGE_COST_AED:
                    raise ModelUnavailable('This reply exceeds the approved specialist chat limit', attribution=unsent)
            if request.case_id is None:
                return self._recorded(request, operation_key=operation_key, origin=origin)
        return _with_budget(self, request, repository=self.repository, operation_key=operation_key)

    def _validate(self, request, operation_key):
        from saqr.contracts.roles import validate_request
        from saqr.model_service.receipts import AccountingUnavailable
        attribution = dict(not_sent=True, agent=request.agent, capability=request.capability, role_contract_version=request.role_contract_version,
                           task=request.task, requested_by=request.requested_by, model_id=self.model_id,
                           provider=type(self).__name__, prompt_version=request.prompt_version)
        try:
            validate_request(request)
            if request.images:
                if (not self.image_input or request.task != 'commercial_extraction'
                        or request.prompt_version not in {'commercial-source-selection-v4-image-question-sources',
                                                          'commercial-review-verification-v4-image-match'}):
                    raise ValueError('This model or task does not support the selected original images; choose explicit fallback or another permitted review')
                require_current_images(self.repository, request.case_id, request.images)
        except ValueError as exc:
            raise ModelUnavailable(str(exc), attribution=attribution) from exc
        if self.kind == 'live' and not request.case_id and not request.requested_by:
            raise ModelUnavailable('A pre-case request owner is required before model work', attribution=attribution)
        if not operation_key:
            raise ModelUnavailable('An operation key is required before model work', attribution=attribution)
        try:
            self.recover()
        except Exception as exc:
            exc.attribution = attribution
            raise
        return attribution

    def _recorded(self, request, *, operation_key, origin='case_assistance', reservation=None, admitted_operation=None):
        from saqr.storage.database import json_text
        from saqr.storage.model_usage import validate_retry
        from saqr.controls.operations import RuntimeControl, actor_for, start_span, end_span
        validate_retry(self.repository,request)
        runtime=RuntimeControl(self.repository.database)
        if runtime.control()['state']!='accepting' and not admitted_operation:
            raise ModelUnavailable('Saqr is draining; new model dispatch is closed',attribution={'not_sent':True,'input_units':0,'output_units':0,'cost':'0'})
        if self.kind!='live':
            return self._provider_recorded(request,operation_key=operation_key,origin=origin,reservation=reservation)
        from saqr.controls.provider_data import ProviderDataPermissions
        permissions=ProviderDataPermissions(self.repository)
        unsent=self._validate(request,operation_key)
        operation=admitted_operation
        span=None
        response=None
        try:
            actor=actor_for(self.repository,request.case_id,request.requested_by)
            request=replace(request,requested_by=actor)
            permission=permissions.require(request,self.binding_id)
            units=request_input_bound(request)+request.max_output_tokens
            operation=operation or runtime.acquire(self.repository,kind='model',key=operation_key,case_id=request.case_id,actor=actor,units=units)
            span=start_span(self.repository,request.case_id,operation,'model') if request.case_id else None
        except Exception as exc:
            data={**unsent,'input_units':0,'output_units':0,'cost':'0'}
            if operation:
                try:runtime.finish(operation,state='failed',units=0)
                except Exception as cleanup:
                    from saqr.model_service.receipts import AccountingUnavailable
                    self._fault=cleanup
                    failure=AccountingUnavailable('Unsent operation settlement could not be saved')
                    failure.attribution=data
                    raise failure from cleanup
            raise ModelUnavailable(str(exc),attribution=data) from exc
        def guard():
            try:
                runtime.guard(self.repository,operation)
                require_current_images(self.repository, request.case_id, request.images)
                if permissions.require(request,self.binding_id,approval_id=permission['id'])!=permission:
                    raise PermissionError('Data-processing permission changed before dispatch')
                if request.images:runtime.guard(self.repository,operation)
            except Exception as exc:
                raise ModelUnavailable(str(exc), attribution={**unsent,'input_units':0,'output_units':0,'cost':'0'}) from exc
        try:
            response=self._provider_recorded(request,operation_key=operation_key,origin=origin,reservation=reservation,
                                             runtime_operation=operation,before_dispatch=guard)
            runtime.guard(self.repository,operation,publication=True)
            require_current_images(self.repository, request.case_id, request.images)
            try:
                if permissions.require(request,self.binding_id,approval_id=permission['id'])!=permission:
                    raise PermissionError('Case sources changed')
            except PermissionError as exc:
                raise ModelUnavailable('The original data-processing permission or case sources changed; output withheld',
                                       attribution={'publication_permission_failed':True}) from exc
            counts=(response.input_units,response.output_units)
            actual=sum(counts) if all(valid_usage_count(v) for v in counts) else None
            # A complete returned reply releases execution capacity. Missing
            # token counts still retain the full rolling allowance reservation.
            runtime.finish(operation,state='completed',units=actual)
            if span:end_span(self.repository,span)
            return replace(response, publication_permission={
                'id':permission['id'], 'source_digest':permission['source_digest'],
                'provider_binding':self.binding_id, 'task':request.task},
                image_inputs=tuple(image.metadata() for image in request.images))
        except BaseException as exc:
            data=dict(getattr(exc,'attribution',{}))
            if response is not None:
                data.update(model_attribution(response),provider_outcome='response')
            exc.attribution=data
            known=all(valid_usage_count(data.get(k)) for k in ('input_units','output_units'))
            actual=data['input_units']+data['output_units'] if known else 0 if data.get('not_sent') else None
            completed=response is not None or data.get('finish_reason') in {'stop','length'}
            from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
            tool_request=isinstance(self._provider,OpenAICompatibleProvider) and (self._provider._brief_preparation_tool_request(request) or self._provider._observed_brief_preparation_request(request))
            if tool_request and not data.get('not_sent'):
                if response is not None:data['provider_outcome']='response'
                # A usage fragment does not prove a finished tool stream.
                # Retain its observation without releasing the original hold.
                if data.get('provider_outcome')!='response':
                    actual=None;completed=False
                elif data.get('finish_reason')=='tool_calls':
                    completed=True
            try:
                if (request.case_id is None and request.task == 'agent_conversation'
                        and data.get('http_status') == 401 and not self.accounting_blocked):
                    from saqr.model_service.providers.openai import OpenAIProvider
                    if isinstance(self._provider, OpenAIProvider):
                        with self.repository.database.read_snapshot(fresh=True) as con:
                            current = con.execute("""SELECT * FROM runtime_operations
                                WHERE id=? AND state='running' AND attempt_id=? AND actor_id=? AND owner_id=?""",
                                (operation, data.get('attempt_id'), actor, self.execution_owner_id)).fetchone()
                            if current and self.receipts.chat_auth_rejection(con, current):
                                # The request ended at authentication. Keep all
                                # unknown costs and the full rolling reservation.
                                completed = True
                runtime.finish(operation,state='failed' if actual is not None or completed else 'uncertain',units=actual)
                if span:end_span(self.repository,span,'failed' if isinstance(exc,Exception) else 'interrupted')
            except Exception as cleanup:
                from saqr.model_service.receipts import AccountingUnavailable
                self._fault=cleanup
                if isinstance(exc,AccountingUnavailable):raise exc
                failure=AccountingUnavailable('Operation settlement storage failed; original usage attribution is retained')
                failure.attribution=data
                raise failure from cleanup
            raise

    def _provider_recorded(self, request, *, operation_key, origin='case_assistance', reservation=None,
                           runtime_operation=None, before_dispatch=None):
        from saqr.storage.model_usage import begin_attempt, finish_attempt
        from saqr.model_service.receipts import AccountingUnavailable
        from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
        from saqr.storage.database import json_digest
        unsent = self._validate(request, operation_key)
        try:
            body = self._provider.request_body(request) if type(self._provider).complete is OpenAICompatibleProvider.complete else dict(
                task=request.task, prompt=request.prompt, schema=request.response_schema,
                max_output_tokens=request.max_output_tokens, reasoning_effort=request.reasoning_effort,
                **({'image_inputs':[image.metadata() for image in request.images]} if request.images else {}))
            identity=[self.binding_id,body]
            if request.session_id is not None:identity.append(request.session_id)
            fingerprint = json_digest(identity)
            attempt_id = begin_attempt(self.repository, request, self, operation_key, origin=origin, reservation=reservation, fingerprint=fingerprint)
            if runtime_operation:
                from saqr.controls.operations import RuntimeControl
                RuntimeControl(self.repository.database).bind_attempt(runtime_operation,attempt_id)
        except Exception as exc:
            # No provider transport has started; preserve duplicate-operation provenance.
            exc.attribution = {**unsent, **getattr(exc, 'attribution', {})}
            raise
        started = time.perf_counter()
        captured = False
        def capture(data, *, failed=False):
            nonlocal captured
            receipt_saved = False
            try:
                receipt, digest = self.receipts.save(attempt_id, fingerprint, data, failed=failed)
                receipt_saved = True
                self.receipts.apply(receipt, digest)
                captured = True
            except Exception as exc:
                self._fault = exc
                # Preserve usage in the other store if receipt storage fails.
                try:
                    finish_attempt(self.repository, attempt_id, data, status='failed', error=exc)
                except Exception:
                    pass
                if not receipt_saved:
                    try:
                        self.receipts.block()
                    except Exception:
                        pass
                error = AccountingUnavailable('Usage accounting failed; further model work is blocked')
                error.attribution = dict(data, attempt_id=attempt_id, budget_reservation_id=reservation)
                raise error from exc
        try:
            transport_options = {}
            if getattr(self._provider, 'native_client_request_id', False) is True:
                # The content fingerprint stays unchanged. The existing native
                # attempt binds it to this unique, opaque transport ID. Prepared
                # identification never proves send, receipt or remote completion.
                try:
                    with self.repository.database.transaction() as con:
                        self.repository._audit(con, request.case_id, request.requested_by or 'system',
                            'model_request_identity_prepared', {'attempt_id': attempt_id,
                                'client_request_id': attempt_id, 'request_fingerprint': fingerprint})
                except Exception as exc:
                    raise ModelUnavailable('The provider request identity could not be recorded',
                        attribution={**unsent, 'input_units': 0, 'output_units': 0, 'cost': '0'}) from exc
                transport_options['attempt_id'] = attempt_id
            if before_dispatch:
                before_dispatch()
                if request.images:
                    transport_options['before_dispatch'] = before_dispatch
            if type(self._provider).complete is OpenAICompatibleProvider.complete:
                response = self._provider._complete(request, capture_usage=capture, **transport_options)
            else:
                response = self._provider.complete(request)
            # Only the shared native permission check can attest publication.
            response = replace(response, publication_permission=None)
            if request.images:
                response = replace(response, image_inputs=tuple(image.metadata() for image in request.images))
            if not captured:
                capture(model_attribution(response))
        except Exception as exc:
            data = dict(getattr(exc, 'attribution', {}))
            data.setdefault('provider', 'development_replay' if self.kind=='replay' else 'openai_compatible' if self.kind=='live' else type(self._provider).__name__)
            data.setdefault('model_id', self.model_id)
            data.setdefault('latency_ms', int((time.perf_counter()-started)*1000))
            data.update(attempt_id=attempt_id, budget_reservation_id=reservation)
            if not captured and not isinstance(exc, AccountingUnavailable):
                capture(data, failed=True)
            try:
                self.repository.database.execute("UPDATE model_calls SET status='failed',error=COALESCE(error,?),dispatch_state=CASE WHEN ? THEN 'not_sent' ELSE dispatch_state END WHERE id=?", (
                    'timeout' if 'timeout' in str(exc).casefold() or 'timed out' in str(exc).casefold() else
                    'output_limit' if data.get('finish_reason')=='length' else
                    'invalid_json' if data.get('response_json_failed') else
                    'response_schema' if data.get('response_schema_failed') else 'model_request_failed',data.get('not_sent') is True,attempt_id))
            except Exception:
                self._fault = exc
            exc.attribution = data
            exc.model_attribution = data
            raise
        return replace(response, attempt_id=attempt_id, budget_reservation_id=reservation or response.budget_reservation_id)


def accounted_model(model, repository):
    if repository is None:
        raise ModelUnavailable('A durable repository is required before model work')
    if isinstance(model, AccountedModelService):
        if model.repository.database.path != repository.database.path:
            raise ValueError('Model Service belongs to another database')
        return model
    return AccountedModelService(repository, model)


def complete_recorded(model, request, *, repository=None, operation_key=None,
                      origin='case_assistance', reservation=None):
    """Compatibility entry point; recording is mandatory, including fixtures."""
    return accounted_model(model, repository)._recorded(request, operation_key=operation_key or request.operation_key,
                                                       origin=origin, reservation=reservation)


def _with_budget(model: AccountedModelService, request: ModelRequest, *, repository=None, operation_key=None) -> ModelResponse:
    """Use explicit free replay or reserve the priced case request before calling.

    Intake has no confirmed case or budget, so it retains the free fallback.
    Unknown adapters and unpriced configured providers remain blocked.
    """
    if model.kind in {'replay','unavailable'}:
        try:
            return complete_recorded(model, request, repository=repository, operation_key=operation_key)
        except ModelUnavailable as exc:
            if model.kind == 'replay':
                exc.attribution.setdefault('provider', 'development_replay')
                exc.attribution.setdefault('model_id', 'fixture')
                exc.attribution.setdefault('cost', '0')
            raise
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
    from saqr.controls.budget import reserve, settle, policy_binding, OperatingAccountingError, budget_view
    from saqr.storage.database import json_text
    try:
        if repository and request.retry_of:
            from saqr.storage.model_usage import validate_retry
            validate_retry(repository, request)
        if model.kind != 'live' or not repository or not request.case_id or not operation_key:
            raise ValueError('A case, operation key and supported provider are required')
        try:
            prices = model.operating_prices()
        except ValueError as exc:
            raise ModelUnavailable(str(exc), attribution={'not_sent': True, 'input_units': 0, 'output_units': 0, 'cost': '0',
                'model_id': model.model_id, 'agent': request.agent, 'capability': request.capability, 'task': request.task,
                'requested_by': request.requested_by}) from exc
        # UTF-8 bytes plus schema and envelope overhead deliberately overestimate
        # tokenized input. Output is bounded by the actual provider request.
        input_bound = request_input_bound(request)
        maximum = request_cost(request, prices)
        binding=policy_binding(prices)
        from saqr.controls.operations import RuntimeControl
        with repository.database.transaction() as connection:
            if budget_view(connection,request.case_id)['accounting_status']!='supported':
                raise OperatingAccountingError('original_case_accounting_unavailable')
            reservation = reserve(connection, request.case_id, operation_key, request.task, maximum,binding=binding)
            operation = RuntimeControl(repository.database).acquire(repository,kind='model',key=operation_key,
                case_id=request.case_id,actor=request.requested_by,units=input_bound+request.max_output_tokens,connection=connection)
    except (ValueError, KeyError, InvalidOperation) as exc:
        raise ModelUnavailable(
            f"Paid model work is blocked by the case operating budget: {exc}. Use the direct tools or a local development replay.",
            attribution={"provider": type(model).__name__,
                         "model_id": getattr(model, "model_id", "not_configured"),
                         "input_units": 0, "output_units": 0, "cost": "0", "not_sent": True,
                         "agent": request.agent, "capability": request.capability, "task": request.task, "requested_by": request.requested_by},
        ) from exc
    except Exception as exc:
        # Reservation failed before entering the accounted provider transport.
        exc.attribution = {"provider":type(model).__name__, "model_id":model.model_id,
            "not_sent":True, "agent":request.agent, "capability":request.capability,
            "task":request.task, "requested_by":request.requested_by,
            "prompt_version":request.prompt_version, **getattr(exc, 'attribution', {})}
        raise
    response = None
    try:
        response = model._recorded(request, operation_key=operation_key, reservation=reservation, admitted_operation=operation)
        units = (response.input_units, response.output_units)
        known = all(valid_usage_count(n) for n in units) and terminal_model_usage(model,request,vars(response),received=True)
        accounting_error=None
        try:actual = model_cost_aed(prices[0], prices[1], *units) if known else None
        except OperatingAccountingError as exc:actual=None;accounting_error=exc.code
        with repository.database.transaction() as connection:
            settle(connection, reservation, actual,binding=binding,error=accounting_error)
        if accounting_error:
            raise ModelUnavailable('The returned usage is retained but its exact charge is unsupported; the reservation remains held')
        if known and (units[0] > input_bound or units[1] > request.max_output_tokens):
            repository.database.execute("UPDATE budget_reservations SET status='overrun' WHERE id=?", (reservation,))
            raise ModelUnavailable('Reported model usage exceeded its reserved bound; review provider configuration before continuing')
        return replace(response, budget_reservation_id=reservation, cost_aed=str(actual) if actual is not None else None)
    except Exception as exc:
        attribution = model_attribution(response) if response else dict(getattr(exc, 'attribution', {}))
        attribution.setdefault('provider', type(model).__name__)
        attribution.setdefault('model_id', getattr(model, 'model_id', 'not_configured'))
        attribution.update(budget_reservation_id=reservation)
        from saqr.model_service.receipts import AccountingUnavailable
        try:
            with repository.database.transaction() as connection:
                observed=(attribution.get('input_units'),attribution.get('output_units'))
                not_sent=(attribution.get('not_sent') is True and all(v in (None,0) and not isinstance(v,bool) for v in observed)
                    and not any(attribution.get(k) for k in ('provider_request_id','provider_response_id')))
                terminal=attribution.get('provider_outcome')=='response' and terminal_model_usage(model,request,attribution,received=True)
                accounting_error=None
                try:actual=Decimal('0') if not_sent else model_cost_aed(prices[0],prices[1],*observed) if terminal and all(valid_usage_count(n) for n in observed) else None
                except OperatingAccountingError as error:actual=None;accounting_error=error.code
                if (isinstance(model._provider,OpenAICompatibleProvider) and (model._provider._brief_preparation_tool_request(request) or model._provider._observed_brief_preparation_request(request)) and not attribution.get('not_sent')
                        and attribution.get('provider_outcome')!='response'):
                    actual=None
                if isinstance(exc,AccountingUnavailable) or model.accounting_blocked:
                    actual=None
                settle(connection, reservation, actual,binding=binding,error=accounting_error)
            if not_sent:
                from saqr.controls.operations import RuntimeControl
                RuntimeControl(repository.database).finish(operation,state='failed',units=0)
        except Exception as settlement_error:
            model._fault = settlement_error
            failure = AccountingUnavailable('Settlement storage failed; model work is blocked')
            failure.attribution = attribution
            raise failure from settlement_error
        if isinstance(exc, AccountingUnavailable):
            exc.attribution = attribution
            raise
        failure = ModelUnavailable(str(exc), attribution=attribution)
        if isinstance(exc, ModelUnavailable) and hasattr(exc, 'rejected_content'):
            failure.rejected_content = exc.rejected_content
        raise failure from exc


def configured_model(repository) -> AccountedModelService:
    """Use one endpoint, or an explicit unavailable service. Never silently replay."""
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider

    base_url, api_key, model_id = (
        os.getenv(name)
        for name in ("SAQR_MODEL_BASE_URL", "SAQR_MODEL_API_KEY", "SAQR_MODEL_ID")
    )
    if not all((base_url, api_key, model_id)):
        return AccountedModelService(repository, UnavailableModelService())
    if model_id in {'gpt-6.1-sol','gpt-6-luna'}:
        from saqr.model_service.providers.openai import OpenAIProvider
        return AccountedModelService(repository, OpenAIProvider(base_url=base_url,api_key=api_key,model_id=model_id))
    return AccountedModelService(repository, OpenAICompatibleProvider(
        base_url=base_url, api_key=api_key, model_id=model_id
    ))


def model_attribution(response: ModelResponse) -> dict[str, Any]:
    actual_id = response.model_version or response.model_id
    is_k2 = response.provider != "development_replay" and bool(
        re.search(r"k2[\s_/-]*horizon|horizon[\s_/-]*k2", actual_id, re.I)
    )
    return {
        "provider": response.provider,
        "model_id": response.model_id,
        "model_version": response.model_version,
        "latency_ms": response.latency_ms,
        "input_units": response.input_units,
        "output_units": response.output_units,
        "cost": response.cost,
        "cost_aed": response.cost_aed,
        "budget_reservation_id": response.budget_reservation_id,
        "attempt_id": response.attempt_id,
        "finish_reason": response.finish_reason,
        "reasoning_units": response.reasoning_units,
        "cached_input_units": response.cached_input_units,
        "provider_total_units": response.provider_total_units,
        "reasoning_accounting_anomaly": response.reasoning_accounting_anomaly,
        **({'publication_permission':dict(response.publication_permission)} if response.publication_permission is not None else {}),
        **({'image_inputs':list(response.image_inputs)} if response.image_inputs else {}),
        "label": "Development replay"
        if response.provider == "development_replay"
        else "Powered by K2"
        if is_k2
        else f"Model: {actual_id}",
    }
