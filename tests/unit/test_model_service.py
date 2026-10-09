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


@pytest.mark.parametrize('content,finish_reason', [('not json','stop'), ('{}','length'), ([], 'stop')])
def test_failed_response_retains_configured_identity_and_observed_usage(monkeypatch, content, finish_reason):
    class Response:
        def __enter__(self): return self
        def __exit__(self, *_args): pass
        def read(self):
            return json.dumps({'model':'resolved-model', 'choices':[{'message':{'content':content},'finish_reason':finish_reason}],
                               'usage':{'prompt_tokens':120,'completion_tokens':45}}).encode()
    monkeypatch.setattr('saqr.model_service.providers.openai_compatible.urlopen', lambda *_args, **_kwargs: Response())
    provider = OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='private-test-key', model_id='configured-model')
    with pytest.raises(ModelUnavailable) as failure:
        provider.complete(ModelRequest('extract','text',{}))
    data = failure.value.attribution
    assert (data['model_id'], data['model_version'], data['input_units'], data['output_units']) == ('configured-model','resolved-model',120,45)
    assert data['finish_reason'] == finish_reason
    assert data['latency_ms'] >= 0 and data['cost'] is None
    assert 'private-test-key' not in str(failure.value)


def test_complete_json_fence_is_parsed_without_repairing_bad_json(monkeypatch):
    class Response:
        def __enter__(self): return self
        def __exit__(self, *_args): pass
        def read(self): return json.dumps({'choices':[{'message':{'content':'```json\n{"observations": []}\n```'}}]}).encode()
    monkeypatch.setattr('saqr.model_service.providers.openai_compatible.urlopen', lambda *_args, **_kwargs: Response())
    provider = OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='fixture', model_id='fixture')
    assert provider.complete(ModelRequest('review','text',{})).content == {'observations': []}


def test_timeout_preserves_attempt_identity_without_fabricating_usage(monkeypatch):
    def timeout(*_args, **_kwargs): raise TimeoutError('test timeout')
    monkeypatch.setattr('saqr.model_service.providers.openai_compatible.urlopen', timeout)
    provider = OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='fixture', model_id='configured-model')
    with pytest.raises(ModelUnavailable) as failure:
        provider.complete(ModelRequest('review','text',{}))
    assert failure.value.attribution['model_id'] == 'configured-model'
    assert failure.value.attribution['input_units'] is None


@pytest.mark.parametrize('model,content,accepted', [
    ('IFM/K2-Horizon-fixture','private reasoning\n</ifm|think>\n{"observations":[]}',True),
    ('IFM/K2-Horizon-fixture','reasoning\n</ifm|think>\nnot json',False),
    ('other-model','reasoning\n</ifm|think>\n{}',False),
    ('IFM/K2-Horizon-fixture','{"literal":"</ifm|think>"}',True),
])
def test_only_explicit_k2_final_boundary_is_normalized(monkeypatch, model, content, accepted):
    class Response:
        def __enter__(self): return self
        def __exit__(self, *_args): pass
        def read(self): return json.dumps({'choices':[{'message':{'content':content},'finish_reason':'stop'}]}).encode()
    monkeypatch.setattr('saqr.model_service.providers.openai_compatible.urlopen', lambda *_args, **_kwargs: Response())
    provider = OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='fixture', model_id=model)
    if accepted:
        result=provider.complete(ModelRequest('review','text',{}))
        assert result.content in [{'observations':[]}, {'literal':'</ifm|think>'}]
        assert 'private reasoning' not in json.dumps(result.content)
    else:
        with pytest.raises(ModelUnavailable): provider.complete(ModelRequest('review','text',{}))
