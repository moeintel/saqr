"""Minimal generic OpenAI-compatible provider, suitable for a K2 endpoint."""

from __future__ import annotations

import json
import re
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
_DEFAULT_URLOPEN = urlopen
from saqr.model_service.providers.transport import bounded_urlopen, MAX_SUCCESS_BYTES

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
                payload = json.loads(raw.decode("utf-8"))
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
            error = failure(f'Configured model request failed: {type(exc).__name__}')
            capture_observation(failed=True)
            raise error from exc

        try:
            choice = payload["choices"][0]
            if choice.get('finish_reason') == 'length':
                raise failure('Configured model output exceeded its response budget')
            raw = choice["message"]["content"]
            if not isinstance(raw, str):
                raise TypeError('Response content must be text')
            # This K2 endpoint can return reasoning and the final answer in one
            # content field. Keep only the explicitly delimited final answer.
            # Never search arbitrary prose for a plausible JSON fragment.
            if (self.model_id.casefold().startswith('ifm/k2-horizon')
                    and not raw.lstrip().startswith('{') and raw.count('</ifm|think>') == 1):
                raw = raw.partition('</ifm|think>')[2]
            fenced = re.fullmatch(r'\s*```(?:json)?\s*\n(.*?)\n```\s*', raw, re.S)
            content = json.loads(fenced[1] if fenced else raw)
            if not isinstance(content, dict):
                raise TypeError('Structured response must be an object')
        except (KeyError, IndexError, TypeError, AttributeError, json.JSONDecodeError) as exc:
            raise failure("Configured model returned malformed structured output") from exc
        return ModelResponse(
            content=content,
            provider="openai_compatible",
            model_id=self.model_id,
            model_version=payload.get("model") if isinstance(payload.get("model"),str) else None,
            latency_ms=int((time.perf_counter() - started) * 1000),
            **observed_usage(),
        )
