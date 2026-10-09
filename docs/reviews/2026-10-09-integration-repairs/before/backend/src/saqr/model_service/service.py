"""One shared interface for runtime language-model access."""

from __future__ import annotations

import time
import os
import re
from dataclasses import dataclass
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
        "label": "Development replay"
        if response.provider == "development_replay"
        else "Powered by K2"
        if is_k2
        else f"Model: {actual_id}",
    }
