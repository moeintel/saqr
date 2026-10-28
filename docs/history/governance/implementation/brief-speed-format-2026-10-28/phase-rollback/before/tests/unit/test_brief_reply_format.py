"""Brief presentation guidance changes no parser, reply text or native authority."""
from dataclasses import replace
from pathlib import Path
import json
import runpy

import pytest

from saqr.controls.operations import acting_as
from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.service import AccountedModelService, ModelResponse
from saqr.storage.working_brief import WorkingBrief
from saqr.workflows.agent_conversation import conversation_request, converse
from saqr.workflows.conversation_title import with_conversation_title


@pytest.mark.parametrize('title', [False, True])
def test_v8_presentation_prompt_keeps_v7_schema_profile_sources_and_exact_transport(client, monkeypatch, title):
    from test_brief_advisory_json import provider, stream_transport
    from test_conversation_bound import setup
    case, repo, _, model, _ = setup(client, monkeypatch)
    predecessor = Path(__file__).resolve().parents[2] / (
        'docs/history/governance/implementation/brief-speed-format-2026-10-28/'
        'phase-format/before/backend/src/saqr/workflows/agent_conversation.py')
    old_request = runpy.run_path(str(predecessor))['conversation_request']
    message = 'Reply in exactly two bullet points about the saved purchasing need.'
    current, allowed = conversation_request(repo, case, 'brief', message, None, model=model)
    old, old_allowed = old_request(repo, case, 'brief', message, None, model=model)
    if title:
        current, old = with_conversation_title(current), with_conversation_title(old)
    assert current.prompt_version == 'goal-first-brief-conversation-v8' + ('-title-v1' if title else '')
    assert old.prompt_version == 'goal-first-brief-conversation-v7' + ('-title-v1' if title else '')
    assert replace(current, prompt=old.prompt, prompt_version=old.prompt_version) == old
    assert allowed == old_allowed == {case}
    assert 'current buyer_message' in current.prompt
    assert 'exactly the requested number of list items or paragraphs' in current.prompt
    assert 'inside the existing reply string' in current.prompt
    assert 'Presentation instructions do not change facts' in current.prompt
    content = {'reply': '- The saved goal describes the purchase.\n- Requirements still need buyer review.', 'source_ids': [case]}
    if title:
        content['conversation_title'] = 'A concise purchasing brief'
    sent, captured = stream_transport(monkeypatch, json.dumps(content))
    for request in [old, current]:
        response = provider()._complete(request, capture_usage=lambda value, **kwargs: captured.append(value))
        assert response.content == content
        assert (response.input_units, response.output_units) == (31, 47)
    assert len(sent) == len(captured) == 2
    old_body, new_body = sent[0][0], sent[1][0]
    assert old_body['messages'][1]['content'] == old.prompt
    assert new_body['messages'][1]['content'] == current.prompt
    assert {k: v for k, v in old_body.items() if k != 'messages'} == {k: v for k, v in new_body.items() if k != 'messages'}
    assert old_body['messages'][0] == new_body['messages'][0]
    assert new_body['response_format'] == {'type': 'json_object'}
    assert new_body['chat_template_kwargs'] == {'reasoning_effort': 'high'}
    assert new_body['stream_options'] == {'include_usage': True}


@pytest.mark.parametrize('message,reply', [
    ('Reply in exactly two bullet points.', '- The purchase is saved.\n- Buyer review remains necessary.'),
    ('Use three numbered points.', '1. Keep the saved goal.\n2. Review the proposed facts.\n3. Confirm exact requirements.'),
    ('Use two short paragraphs, without bullets.', 'The saved request describes the purchase.\n\nSupplier evidence remains separate.'),
    ('Use a short sentence in plain prose.', 'The buyer still confirms the purchasing requirements.'),
])
def test_valid_requested_markdown_and_prose_stay_exact_with_citations_usage_and_case_controls(client, monkeypatch, message, reply):
    from test_conversation_bound import setup
    case, repo, actor, _, _ = setup(client, monkeypatch)
    requests = []

    class AuthoredReply(module.OpenAICompatibleProvider):
        def complete(self, request):
            requests.append(request)
            return ModelResponse({'reply': reply, 'source_ids': [case]}, 'openai_compatible', self.model_id,
                'offline-fixture', 1, 11, 7, finish_reason='stop')

    model = AccountedModelService(repo, AuthoredReply(base_url='https://fixture.invalid', api_key='offline', model_id='IFM/K2-Horizon-375B-A23B'))
    before, working_before = repo.get_case_view(case), WorkingBrief(repo).projection(case)
    native_before = repo.database.fetch_one('SELECT * FROM working_briefs WHERE case_id=?', (case,))
    payload = {'message': message, 'request_key': 'one-explicit-presentation-request'}
    with acting_as(actor):
        turn = converse(repo, model, case, 'brief', payload)
        model_before = repo.database.fetch_all('SELECT * FROM model_calls')
        budget_before = repo.database.fetch_all('SELECT * FROM budget_reservations')
        assert converse(repo, model, case, 'brief', payload)['id'] == turn['id']
    assert turn['status'] == 'succeeded' and turn['reply'] == reply and turn['source_ids'] == [case]
    assert len(requests) == 1 and requests[0].prompt_version == 'goal-first-brief-conversation-v8'
    assert (requests[0].max_output_tokens, requests[0].timeout_seconds, requests[0].reasoning_effort) == (32768, 120, 'high')
    assert set(requests[0].response_schema['properties']) == {'reply', 'source_ids'}
    assert repo.database.fetch_all('SELECT * FROM model_calls') == model_before
    assert repo.database.fetch_all('SELECT * FROM budget_reservations') == budget_before
    assert model_before[0]['input_units'] == 11 and model_before[0]['output_units'] == 7
    assert model_before[0]['usage_state'] == 'reported'
    assert model_before[0]['usage_receipt_sha256']
    after, working_after = repo.get_case_view(case), WorkingBrief(repo).projection(case)
    for field in ['facts', 'draft_version', 'confirmed_requirement_version', 'control_state']:
        assert working_after[field] == working_before[field]
    assert repo.database.fetch_one('SELECT * FROM working_briefs WHERE case_id=?', (case,)) == native_before
    for field in ['requirements', 'mandate', 'suppliers', 'quotations', 'messages']:
        assert after[field] == before[field]
