"""Local saved-reply AI is source-bound; no general engagement admission."""
import json
from dataclasses import replace

import pytest

from saqr.contracts.agent_analysis import ReplyOfferReviewInput
from saqr.controls.local_workspace import ACTOR
from saqr.controls.operations import acting_as
from saqr.language.extraction.reply import VERSION
from saqr.model_service.local_workspace import BuyerModel
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.service import AccountedModelService, ModelRequest, ModelResponse, ModelUnavailable, ReplayModelService
from saqr.storage.database import utc_now
from saqr.workflows.reply_offer import prepare
from test_goal_first_intake import create, enable


TEXT = 'We cannot meet the requested delivery date.\nWe can deliver in 20 days instead.'
PACKET = {'kind': 'counteroffer', 'basis': {'first': 0, 'last': 1},
    'changed_terms': [{'category': 'delivery', 'first': 1, 'last': 1}], 'buyer_requests': [], 'prerequisites': [], 'questions': [], 'offer': None}


@pytest.fixture(autouse=True)
def current_native_actor():
    with acting_as(ACTOR):
        yield


def saved_reply(client):
    enable(client)
    case = create(client)['id']
    repo = client.app.state.repository
    supplier = client.post(f'/api/cases/{case}/suppliers', json={'name': 'Authored reply supplier'}).json()['id']
    message_id = 'message_1234567890abcdef'
    repo.database.execute('''INSERT INTO messages(id,case_id,supplier_id,direction,subject,body,status,dedupe_key,created_at)
        VALUES (?,?,?,'inbound','Authored saved reply',?,'needs_review','authored-local-review',?)''',
        (message_id, case, supplier, TEXT, utc_now()))
    model = BuyerModel(repo, OpenAIProvider(base_url='https://api.openai.com', api_key='offline-test'))
    return repo, case, message_id, model


def test_local_saved_reply_reaches_shared_service_with_complete_source_and_buyer_context(client, monkeypatch):
    repo, case, message_id, model = saved_reply(client)
    # This check isolates local routing and prompt context. The separate paid
    # offline fixtures exercise real native admission and publication proof.
    class RoutingReplay(ReplayModelService):
        reply_source_selection = True
    model = BuyerModel(repo, RoutingReplay({}))
    requirements = [{'key': 'delivery_days', 'label': 'Maximum delivery days', 'value': 14,
                     'mandatory': True, 'operator': 'lte'}]
    repo.revise_requirements(case, requirements, ['Can the drawing be finalized this week?'],
                             'Authored buyer context for saved-reply software test.')
    requests = []
    def response(self, request, **kwargs):
        requests.append((request, kwargs))
        return ModelResponse(PACKET, 'development_replay', 'fixture', '1', 1)
    monkeypatch.setattr(AccountedModelService, 'complete', response)
    result = prepare(repo, model, case, message_id, ReplyOfferReviewInput(request_key='native-reply').model_dump())
    assert result['body']['interpretation']['kind'] == 'counteroffer'
    assert result['body']['interpretation']['status'] == 'buyer_review_required'
    assert result['body']['offer'] is None
    assert len(requests) == 1
    request, options = requests[0]
    assert request.task == 'clarification' and request.prompt_version == VERSION
    inputs = json.JSONDecoder().raw_decode(request.prompt[request.prompt.index('{"source_pages"'):])[0]
    assert inputs['source_pages'] == [{'page': 1, 'text': TEXT, 'rows': []}]
    assert inputs['buyer_requirements'] == repo.get_case_view(case)['requirements']['requirements'] == requirements
    assert inputs['open_buyer_questions'] == [q['question'] for q in repo.get_case_view(case)['questions']
        if q['status'] == 'open' and not q['supplier_id']]
    assert inputs['open_buyer_questions'] == ['Can the drawing be finalized this week?']
    assert options['operation_key'] == 'reply-offer:native-reply'
    assert repo.database.fetch_all('SELECT * FROM outbox') == []
    assert repo.latest_quotations(case) == []
    assert model.execution_blocker(case_id=case, task='clarification') == 'session_inputs_changed'


@pytest.mark.parametrize('mutation', ['no_pending', 'wrong_key', 'old_version', 'wrong_origin',
    'changed_source', 'changed_context', 'reviewed', 'stopped', 'wrong_method', 'revoked'])
def test_saved_reply_exception_rejects_changed_or_unbound_requests_before_provider(client, monkeypatch, mutation):
    repo, case, message_id, model = saved_reply(client)
    captured = []
    # Freeze the exact native pending request before any provider dispatch.
    original = model.complete
    def capture(request, **kwargs):
        captured.append((request, kwargs))
        raise ModelUnavailable('Authored interception before provider', attribution={'not_sent': True})
    monkeypatch.setattr(model, 'complete', capture)
    prepare(repo, model, case, message_id, {'request_key': 'bound-review', 'method': 'ai'})
    request, options = captured[0]
    repo.database.execute("UPDATE reply_offer_reviews SET status='pending' WHERE case_id=?", (case,))
    if mutation == 'no_pending': repo.database.execute('DELETE FROM reply_offer_reviews WHERE case_id=?', (case,))
    elif mutation == 'wrong_key': options['operation_key'] = 'reply-offer:another-review'
    elif mutation == 'old_version': request = replace(request, prompt_version='reply-understanding-v1-source-selection')
    elif mutation == 'wrong_origin': options['origin'] = 'autonomous_conversation'
    elif mutation == 'changed_source': repo.database.execute('UPDATE messages SET body=? WHERE id=?', ('Replaced source.', message_id))
    elif mutation == 'changed_context': repo.database.execute("UPDATE reply_offer_reviews SET context_fingerprint='stale' WHERE case_id=?", (case,))
    elif mutation == 'reviewed': repo.database.execute("UPDATE messages SET status='reviewed' WHERE id=?", (message_id,))
    elif mutation == 'stopped': repo.database.execute("UPDATE cases SET status='stopped' WHERE id=?", (case,))
    elif mutation == 'wrong_method': repo.database.execute("UPDATE reply_offer_reviews SET input_fingerprint='different-method' WHERE case_id=?", (case,))
    else: client.app.state.access.revoke_case(ACTOR, case)
    monkeypatch.setattr(AccountedModelService, 'complete', lambda *a, **kw: pytest.fail('No provider dispatch permitted'))
    with pytest.raises((ModelUnavailable, PermissionError)):
        original(request, **options)


def test_unbound_clarification_remains_blocked_even_with_current_version(client, monkeypatch):
    repo, case, message_id, model = saved_reply(client)
    monkeypatch.setattr(AccountedModelService, 'complete', lambda *a, **kw: pytest.fail('No general clarification dispatch'))
    request = ModelRequest('clarification', TEXT, {}, case_id=case, prompt_version=VERSION,
        agent='supplier_engagement', capability='outreach', requested_by=ACTOR)
    with pytest.raises(ModelUnavailable): model.complete(request, operation_key='autonomous-clarification')
