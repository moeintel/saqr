"""One shared interface for runtime language-model access."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class ModelRequest:
    task: str
    prompt: str
    response_schema: dict[str, Any]
    case_id: str | None = None
    prompt_version: str = "v1"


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
    pass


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
            raise ModelUnavailable(f"No development replay exists for task {request.task!r}")
        return ModelResponse(
            content=self.responses[request.task],
            provider="development_replay",
            model_id="fixture",
            model_version="1",
            latency_ms=max(1, int((time.perf_counter() - started) * 1000)),
        )
