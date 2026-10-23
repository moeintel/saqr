"""Real child-process/HTTP controls; no hosted model or supplier network."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import time

import pytest

from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import ModelRequest, ModelUnavailable


@contextmanager
def endpoint(answer='{"ok":true}', *, finish='stop', done=True, stall=False):
    received = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            pass

        def do_POST(self):
            received.append(json.loads(self.rfile.read(int(self.headers['Content-Length']))))
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('x-request-id', 'loopback-public-request')
            self.end_headers()

            def event(value):
                self.wfile.write(('data: ' + json.dumps(value) + '\n\n').encode())
                self.wfile.flush()

            try:
                event({'choices': [], 'usage': {'prompt_tokens': 11, 'completion_tokens': 0}})
                if stall:
                    time.sleep(.8)
                    return
                event({'choices': [{'index': 0, 'delta': {'content': answer}, 'finish_reason': finish}]})
                event({'choices': [], 'usage': {'prompt_tokens': 11, 'completion_tokens': 7, 'total_tokens': 18}})
                if done:
                    self.wfile.write(b'data: [DONE]\n\n')
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                pass

    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    server.daemon_threads = True
    thread = threading.Thread(target=lambda: server.serve_forever(poll_interval=.01), daemon=True)
    thread.start()
    try:
        yield f'http://127.0.0.1:{server.server_port}', received
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=1)


def call(base, usage, *, timeout=3):
    provider = OpenAICompatibleProvider(base_url=base, api_key='loopback-only', model_id='IFM/K2-Horizon-375B-A23B')
    schema = {'type': 'object', 'properties': {'ok': {'const': True}}, 'required': ['ok'], 'additionalProperties': False}
    request = ModelRequest('research_plan', 'Authored public transport fixture', schema,
                           max_output_tokens=32768, timeout_seconds=timeout, reasoning_effort='low', session_id='a'*64)
    return provider._complete(request, capture_usage=lambda value, **_kw: usage.append(value))


def test_real_stream_child_requires_complete_answer_and_retains_exact_usage():
    usage = []
    with endpoint() as (base, received):
        response = call(base, usage)
    assert response.content == {'ok': True}
    assert len(received) == len(usage) == 1
    assert received[0]['stream'] is True and 'response_format' not in received[0]
    assert response.input_units == 11 and response.output_units == 7
    assert response.finish_reason == 'stop'


@pytest.mark.parametrize('answer,finish,done', [
    ('{"ok":false}', 'stop', True),
    ('{"ok":true,"extra":1}', 'stop', True),
    ('{"ok":true,"ok":false}', 'stop', True),
    ('{"ok":NaN}', 'stop', True),
    ('{"ok":true}', 'length', True),
    ('{"ok":true}', 'stop', False),
])
def test_stream_cannot_relax_schema_json_output_or_completion_guards(answer, finish, done):
    usage = []
    with endpoint(answer, finish=finish, done=done) as (base, received):
        with pytest.raises(ModelUnavailable):
            call(base, usage)
    assert len(received) == len(usage) == 1
    assert usage[0]['input_units'] == 11 and usage[0]['output_units'] == 7


def test_stalled_stream_preserves_headers_known_usage_and_original_total_deadline():
    usage = []
    with endpoint(stall=True) as (base, received):
        started = time.monotonic()
        with pytest.raises(ModelUnavailable) as caught:
            call(base, usage, timeout=.4)
        elapsed = time.monotonic() - started
    assert .35 <= elapsed < 1
    assert len(received) == len(usage) == 1
    assert caught.value.attribution['provider_outcome'] == 'timeout_waiting_tokens'
    assert usage[0]['http_status'] == 200
    assert usage[0]['provider_request_id'] == 'loopback-public-request'
    assert usage[0]['input_units'] == 11 and usage[0]['output_units'] == 0
