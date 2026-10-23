from pathlib import Path
from copy import deepcopy
import importlib.util,json
import pytest
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import ModelRequest
P=Path(__file__).parents[2]/"docs/governance/implementation/saved-research-completion-2026-10-22"

@pytest.mark.parametrize("task",["research_plan","research_review"])
def test_stream_delivery_and_omitted_hosted_format_preserve_full_schema_wire(task):
 spec=importlib.util.spec_from_file_location("reviewed_predecessor",P/"before/backend/src/saqr/model_service/providers/openai_compatible.py")
 previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
 saved=json.loads((Path(__file__).parents[2]/"docs/governance/implementation/ifm-local-json-schema-2026-10-22/fixtures/SAVED_PUBLIC_REQUEST.json").read_text())
 request=ModelRequest(task,"Authored saved-public-source wire parity fixture.",deepcopy(saved["response_schema"]),reasoning_effort="low",max_output_tokens=32768,timeout_seconds=180 if task=="research_plan" else 60,session_id="a"*64)
 args=dict(base_url="https://offline.invalid",api_key="offline",model_id="IFM/K2-Horizon-375B-A23B")
 before=previous.OpenAICompatibleProvider(**args).request_body(request)
 after=OpenAICompatibleProvider(**args).request_body(request)
 assert before.pop("response_format")=={"type":"json_object"}
 assert before.pop("stream") is False and after.pop("stream") is True
 assert "response_format" not in after and after==before
 protocol=OpenAICompatibleProvider(**args).research_protocol
 assert protocol["schema_validation"]=="local" and protocol["constrained"] is True
 assert protocol["output_tokens"]==32768 and protocol["draft_timeout_seconds"]==180 and protocol["timeout_seconds"]==60
