"""First titles use the existing language call; durable case facts stay untouched."""
import json
import pytest
from saqr.model_service.service import ModelResponse, ReplayModelService
from saqr.workflows.agent_conversation import converse

MESSAGE = 'i need 20 laptops 2 mouses and 2 keyboard'
TITLE = '20 laptops, 2 mice and 2 keyboards'


def new_task(repository, agent='brief', auto=True):
    return repository.create_case(title=MESSAGE, description=MESSAGE, category='Unclassified purchasing need',
        jurisdiction='Unconfirmed', language='en', mandate={'allowed_actions': [], 'purchase_authority': False},
        completion={}, requirements=[], unresolved=[], entry_agent=agent, auto_title=auto, data_label="development_fixture")


class TitleModel(ReplayModelService):
    def __init__(self, title=TITLE, hook=None):
        self.calls = []
        self.title, self.hook = title, hook

    def complete(self, request):
        self.calls.append(request)
        if self.hook:
            self.hook()
        body = {'reply': 'Which specifications do you need?', 'source_ids': []}
        if 'conversation_title' in request.response_schema['properties']:
            body['conversation_title'] = self.title
        return ModelResponse(body, 'development_replay', 'title-fixture', '1', 1)


@pytest.mark.parametrize('agent', ['brief', 'qualification', 'outreach', 'comparison'])
def test_first_success_titles_each_agent_once_without_an_extra_model_call(repository, agent):
    case = new_task(repository, agent)
    before = repository.get_case_view(case)
    model = TitleModel()
    payload = {'message': MESSAGE, 'request_key': 'first-title'}
    saved = converse(repository, model, case, agent, payload)
    assert saved['status'] == 'succeeded'
    assert len(model.calls) == 1
    request = model.calls[0]
    assert request.prompt_version == 'agent-conversation-v7-title-v1'
    assert 'Rephrase the intent rather than copying or truncating' in request.prompt
    assert 'Keep important quantities and product names accurate' in request.prompt
    assert json.loads(request.prompt.split('\n', 1)[1])['buyer_message'] == MESSAGE
    assert saved['model']['prompt_version'] == request.prompt_version
    after = repository.get_case_view(case)
    assert after['title'] == TITLE
    assert next(c for c in repository.list_cases() if c['id'] == case)['title'] == TITLE
    for key in ['description', 'requirements', 'mandate', 'completion', 'context_fingerprint']:
        assert after[key] == before[key]
    assert saved['message'] == MESSAGE
    assert converse(repository, model, case, agent, payload)['id'] == saved['id']
    assert len(model.calls) == 1
    converse(repository, model, case, agent, {'message': 'Actually make that thirty', 'request_key': 'later'})
    assert 'conversation_title' not in model.calls[-1].response_schema['properties']
    assert repository.require_case(case)['title'] == TITLE
    assert len(repository.database.fetch_all("SELECT id FROM audit_log WHERE case_id=? AND event_type='conversation_titled'", (case,))) == 1


@pytest.mark.parametrize('bad', [None, '', 'a', '<script>bad</script>', 'Title\nNew line', 'x' * 101])
def test_invalid_title_does_not_lose_a_valid_reply(repository, bad):
    case = new_task(repository)
    turn = converse(repository, TitleModel(bad), case, 'brief', {'message': MESSAGE, 'request_key': 'invalid-title'})
    assert turn['status'] == 'succeeded'
    assert repository.require_case(case)['title'] == MESSAGE
    assert repository.automatic_title_pending(case)


def test_legacy_explicit_and_concurrently_changed_titles_are_preserved(repository):
    explicit = new_task(repository, auto=False)
    model = TitleModel()
    converse(repository, model, explicit, 'brief', {'message': MESSAGE, 'request_key': 'explicit'})
    assert 'conversation_title' not in model.calls[0].response_schema['properties']
    assert repository.require_case(explicit)['title'] == MESSAGE
    pending = new_task(repository)
    model = TitleModel(hook=lambda: repository.database.execute('UPDATE cases SET title=? WHERE id=?', ('My chosen title', pending)))
    assert converse(repository, model, pending, 'brief', {'message': MESSAGE, 'request_key': 'changed'})['status'] == 'succeeded'
    assert repository.require_case(pending)['title'] == 'My chosen title'
    assert not repository.automatic_title_pending(pending)
    later = TitleModel()
    converse(repository, later, pending, 'brief', {'message': 'A later question', 'request_key': 'after-chosen-title'})
    assert 'conversation_title' not in later.calls[0].response_schema['properties']
    assert repository.require_case(pending)['title'] == 'My chosen title'
    other = new_task(repository)
    with pytest.raises(KeyError):
        repository.scoped({explicit}).save_automatic_title(other, TITLE, 'brief', MESSAGE)


def test_research_first_intake_titles_once_and_keeps_the_original_request(client):
    model = TitleModel()
    def research_reply(request):
        model.calls.append(request)
        assert request.task == 'research_intake'
        content = {'goal': 'Find 20 laptops, 2 mice and 2 keyboards', 'known_details': [], 'questions': ['Which city?'], 'unknowns': ['City']}
        if 'conversation_title' in request.response_schema['properties']:
            content['conversation_title'] = TITLE
        return ModelResponse(content, 'development_replay', 'title-fixture', '1', 1)
    model.complete = research_reply
    client.app.state.flow.model = model
    payload = {'title': MESSAGE, 'description': MESSAGE, 'entry_agent': 'research', 'auto_title': True,
        'category': 'Unclassified purchasing need', 'jurisdiction': 'Unconfirmed', 'requirements': [],
        'mandate': {'allowed_actions': [], 'purchase_authority': False}, 'completion': {}}
    created = client.post('/api/cases', json=payload)
    assert created.status_code == 201, created.text
    case = created.json()['id']
    base = f'/api/cases/{case}'
    result = client.post(base+'/agents/research/prepare', json={'message': MESSAGE, 'request_key': 'research-title'})
    assert result.status_code == 200, result.text
    assert result.json()['status'] == 'needs_detail'
    saved = client.get(base).json()
    assert saved['title'] == TITLE
    assert saved['description'] == MESSAGE
    assert saved['research']['state']['conversation'][0]['text'] == MESSAGE
    assert saved['requirements'] == created.json()['requirements']
    assert len(model.calls) == 1
    assert model.calls[0].prompt_version == 'research-intake-v5-fact-roles-title-v1'
    duplicate = client.post(base+'/agents/research/prepare', json={'message': MESSAGE, 'request_key': 'research-title'})
    assert duplicate.status_code == 200
    assert len(model.calls) == 1


def test_failed_first_reply_keeps_the_title_until_a_valid_reply_is_saved(repository):
    case = new_task(repository)
    failed = converse(repository, ReplayModelService({'agent_conversation': {
        'reply': 'An unsupported reply', 'source_ids': ['not-in-this-case'], 'conversation_title': TITLE,
    }}), case, 'brief', {'message': MESSAGE, 'request_key': 'failed-first'})
    assert failed['status'] == 'failed'
    assert repository.require_case(case)['title'] == MESSAGE
    assert repository.automatic_title_pending(case)
    model = TitleModel()
    saved = converse(repository, model, case, 'brief', {'message': MESSAGE, 'request_key': 'valid-second'})
    assert saved['status'] == 'succeeded'
    assert repository.require_case(case)['title'] == TITLE
    assert len(model.calls) == 1


def test_simultaneous_first_replies_cannot_overwrite_each_others_saved_title(repository):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    case = new_task(repository)
    both_started = Barrier(2)
    def request(agent, title):
        model = TitleModel(title, hook=lambda: both_started.wait(timeout=5))
        return converse(repository, model, case, agent, {'message': MESSAGE, 'request_key': agent+'-first'})
    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(request, 'brief', TITLE)
        second = pool.submit(request, 'outreach', 'Laptop and accessory sourcing')
        assert first.result()['status'] == second.result()['status'] == 'succeeded'
    events = repository.database.fetch_all("SELECT detail_json FROM audit_log WHERE case_id=? AND event_type='conversation_titled'", (case,))
    assert len(events) == 1
    assert repository.require_case(case)['title'] == json.loads(events[0]['detail_json'])['after']
