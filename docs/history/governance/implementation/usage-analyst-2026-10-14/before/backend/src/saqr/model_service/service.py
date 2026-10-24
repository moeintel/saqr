"""One shared interface for runtime language-model access."""

from __future__ import annotations

import time
import os
import re
from dataclasses import dataclass, replace
from decimal import InvalidOperation
from typing import Any, Protocol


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


class ModelService(Protocol):
    def complete(self, request: ModelRequest) -> ModelResponse: ...


class ModelUnavailable(RuntimeError):
    def __init__(self, message: str, *, attribution: dict[str, Any] | None = None):
        super().__init__(message)
        self.attribution = attribution or {}


class UnavailableModelService:
    """Honest default when no runtime model credential is configured."""

    def complete(self, request: ModelRequest) -> ModelResponse:
        raise ModelUnavailable(
            "No runtime model is configured. Set SAQR_MODEL_BASE_URL, SAQR_MODEL_API_KEY and SAQR_MODEL_ID."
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
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def model_cost_aed(input_rate, output_rate, input_units, output_units):
    """Calculate exact AED cost; the caller owns rounding and settlement policy."""
    return (input_rate * input_units + output_rate * output_units) / 1_000_000


def complete_with_budget(model: ModelService, request: ModelRequest, *, repository=None, operation_key=None) -> ModelResponse:
    """Use explicit free replay or reserve the priced case request before calling.

    Intake has no confirmed case or budget, so it retains the free fallback.
    Unknown adapters and unpriced configured providers remain blocked.
    """
    if isinstance(model, (ReplayModelService, UnavailableModelService)):
        try:
            return model.complete(request)
        except ModelUnavailable as exc:
            if isinstance(model, ReplayModelService):
                exc.attribution.setdefault('provider', 'development_replay')
                exc.attribution.setdefault('model_id', 'fixture')
                exc.attribution.setdefault('cost', '0')
            raise
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
    from saqr.controls.budget import amount, reserve, settle
    from saqr.storage.database import json_text
    try:
        if not isinstance(model, OpenAICompatibleProvider) or not repository or not request.case_id or not operation_key:
            raise ValueError('A case, operation key and supported provider are required')
        prices = [amount(os.environ[key]) for key in ('SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION')]
        # UTF-8 bytes plus schema and envelope overhead deliberately overestimate
        # tokenized input. Output is bounded by the actual provider request.
        input_bound = len(request.prompt.encode()) + len(json_text(request.response_schema).encode()) + 2048
        maximum = model_cost_aed(prices[0], prices[1], input_bound, request.max_output_tokens)
        with repository.database.transaction() as connection:
            reservation = reserve(connection, request.case_id, operation_key, request.task, maximum)
    except (ValueError, KeyError, InvalidOperation) as exc:
        raise ModelUnavailable(
            f"Paid model work is blocked by the case operating budget: {exc}. Use the direct tools or a local development replay.",
            attribution={"provider": type(model).__name__,
                         "model_id": getattr(model, "model_id", "not_configured"),
                         "input_units": 0, "output_units": 0, "cost": "0"},
        ) from exc
    response = None
    try:
        response = model.complete(request)
        units = (response.input_units, response.output_units)
        known = all(valid_usage_count(n) for n in units)
        actual = model_cost_aed(prices[0], prices[1], *units) if known else None
        with repository.database.transaction() as connection:
            settle(connection, reservation, actual)
        if known and (units[0] > input_bound or units[1] > request.max_output_tokens):
            repository.database.execute("UPDATE budget_reservations SET status='overrun' WHERE id=?", (reservation,))
            raise ModelUnavailable('Reported model usage exceeded its reserved bound; review provider configuration before continuing')
        return replace(response, budget_reservation_id=reservation, cost_aed=str(actual) if actual is not None else None)
    except Exception as exc:
        with repository.database.transaction() as connection:
            settle(connection, reservation)
        attribution = model_attribution(response) if response else dict(getattr(exc, 'attribution', {}))
        attribution.setdefault('provider', type(model).__name__)
        attribution.setdefault('model_id', getattr(model, 'model_id', 'not_configured'))
        attribution.update(budget_reservation_id=reservation)
        raise ModelUnavailable(str(exc), attribution=attribution) from exc


def configured_model() -> ModelService:
    """Use one endpoint, or an explicit unavailable service. Never silently replay."""
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider

    base_url, api_key, model_id = (
        os.getenv(name)
        for name in ("SAQR_MODEL_BASE_URL", "SAQR_MODEL_API_KEY", "SAQR_MODEL_ID")
    )
    if not all((base_url, api_key, model_id)):
        return UnavailableModelService()
    return OpenAICompatibleProvider(
        base_url=base_url, api_key=api_key, model_id=model_id
    )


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
        "label": "Development replay"
        if response.provider == "development_replay"
        else "Powered by K2"
        if is_k2
        else f"Model: {actual_id}",
    }
