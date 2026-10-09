import json

import pytest

from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import ModelRequest, ModelUnavailable, UnavailableModelService


def test_missing_runtime_model_fails_honestly() -> None:
    with pytest.raises(ModelUnavailable, match="No runtime model is configured"):
        UnavailableModelService().complete(ModelRequest("extract", "text", {}))


def test_malformed_provider_output_becomes_recoverable_model_failure(monkeypatch) -> None:
    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def read(self) -> bytes:
            return b'{"choices":[{"message":{"content":"not json"}}]}'

    monkeypatch.setattr("saqr.model_service.providers.openai_compatible.urlopen", lambda *_args, **_kwargs: Response())
    provider = OpenAICompatibleProvider(base_url="https://fixture.invalid", api_key="fixture", model_id="fixture")
    with pytest.raises(ModelUnavailable, match="malformed structured output"):
        provider.complete(ModelRequest("extract", "text", {"type": "object"}))


def test_request_timeout_overrides_provider_default(monkeypatch) -> None:
    seen = {}

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def read(self) -> bytes:
            return b'{"choices":[{"message":{"content":"{}"}}]}'

    def fake_urlopen(request, *, timeout):
        seen["timeout"] = timeout
        seen["body"] = json.loads(request.data.decode("utf-8"))
        return Response()

    monkeypatch.setattr(
        "saqr.model_service.providers.openai_compatible.urlopen", fake_urlopen
    )
    provider = OpenAICompatibleProvider(
        base_url="https://fixture.invalid",
        api_key="fixture",
        model_id="fixture",
        timeout_seconds=60,
    )

    provider.complete(
        ModelRequest(
            "intake",
            "text",
            {"type": "object"},
            timeout_seconds=30,
            reasoning_effort="low",
        )
    )

    assert seen["timeout"] == 30
    assert seen["body"]["response_format"] == {"type": "json_object"}
    assert seen["body"]["max_tokens"] == 2048
    assert seen["body"]["chat_template_kwargs"] == {"reasoning_effort": "low"}
