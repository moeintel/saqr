"""Minimal generic OpenAI-compatible provider, suitable for a K2 endpoint."""

from __future__ import annotations

import json
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from saqr.model_service.service import ModelRequest, ModelResponse, ModelUnavailable


class OpenAICompatibleProvider:
    def __init__(
        self, *, base_url: str, api_key: str, model_id: str, timeout_seconds: int = 60
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model_id = model_id
        self.timeout_seconds = timeout_seconds

    def complete(self, request: ModelRequest) -> ModelResponse:
        started = time.perf_counter()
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
        http_request = Request(
            f"{self.base_url}/v1/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            timeout_seconds = request.timeout_seconds or self.timeout_seconds
            with urlopen(http_request, timeout=timeout_seconds) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise ModelUnavailable(f"Configured model request failed: {exc}") from exc
        try:
            content = json.loads(payload["choices"][0]["message"]["content"])
        except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
            raise ModelUnavailable(
                "Configured model returned malformed structured output"
            ) from exc
        usage = payload.get("usage", {})
        return ModelResponse(
            content=content,
            provider="openai_compatible",
            model_id=self.model_id,
            model_version=payload.get("model"),
            latency_ms=int((time.perf_counter() - started) * 1000),
            input_units=usage.get("prompt_tokens"),
            output_units=usage.get("completion_tokens"),
        )
