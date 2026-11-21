"""Saved Research comparisons stay native, current, private and non-ranking."""
from copy import deepcopy

import pytest

from saqr.controls.access import AccessService
from saqr.storage.database import json_text
from saqr.workflows import research_online
from saqr.workflows.research_evidence_reply import reply
from test_goal_first_intake import enable
from test_research_per_item import buying_case
from test_specialist_continuity import chat, offline_model
from test_specialist_continuity import case as single_case


def source(item, name, **facts):
    return {'id': name, 'document_id': 'document-' + name, 'kind': 'supplier',
            'name': name, 'item': item, 'url': f'https://{name}.example/product',
            'checked_at': '2026-11-21T12:00:00+00:00',
            'comparison': {'offering': item, **facts}}


def setup(client, monkeypatch):
    actor = enable(client)
    view = buying_case(client, monkeypatch)
    thread = view['specialist_chats']['research']['id']
    sources = [source('branded cupcakes', 'Bakery', area='Dubai', delivery='Across UAE',
                      price='AED 30.00 (listed offer)'),
               source('branded pens', 'Printer', area='Ajman', delivery='Nationwide delivery'),
               source('branded pens', 'Stationer', area='Dubai'),
               source('branded shirts', 'Apparel', area='Dubai')]
    monkeypatch.setattr(research_online, 'project', lambda *_: {'basis': 'current', 'sources': sources})
    return actor, view, thread, sources


@pytest.mark.parametrize('question', [
    'which supplier is best for each item?', 'Which vendor would you recommend?',
    'Which of these suppliers should I choose?', 'Compare these suppliers for each product.',
    'How do those options compare?', 'Who would you recommend for these items?',
    'Which supplier is cheapest?', 'Which supplier is fastest for the request?',
])
def test_saved_comparison_at_zero_paid_budget_preserves_items_unknowns_and_authority(client, monkeypatch, question):
    _, view, thread, _ = setup(client, monkeypatch)
    database = client.app.state.database
    before = database.fetch_all('SELECT * FROM model_calls')
    for key in ('SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(key, '1')
    result = chat(client, question, thread, case_id=view['id'], terms_confirmed=True, use_model=True)
    assert result.status_code == 200, result.text
    body = result.json(); text = body['reply']
    assert body['provider'] == 'local' and body['shareable'] is False
    assert body['conversation']['id'] == thread and body['conversation']['case_id'] == view['id']
    assert body['conversation']['turns'][-1]['status'] == 'local'
    for item in ('branded cupcakes', 'branded pens', 'branded shirts'):
        assert f'**{item}**' in text
    assert text.index('**Bakery**') < text.index('**branded pens**')
    assert text.index('**Printer**') < text.index('**Stationer**') < text.index('**branded shirts**')
    assert 'AED 30.00 (listed offer)' in text and 'AED 30.00 / piece' not in text
    assert 'Delivery: Not established by the checked page' in text
    assert 'Listed price: Not listed on the checked page' in text
    assert 'not a proven best supplier' in text and 'no supplier comparison establishes a winner' in text
    assert 'Source: https://Bakery.example/product · checked 2026-11-21T12:00:00+00:00' in text
    assert database.fetch_all('SELECT * FROM model_calls') == before
    assert len(database.fetch_all('SELECT * FROM cases')) == 1
    assert not database.fetch_all('SELECT * FROM index_jobs')
    assert not database.fetch_all('SELECT * FROM outbox')


def test_evidence_reply_needs_no_model_data_approval_and_stays_out_of_later_model_history(client, monkeypatch):
    _, view, thread, _ = setup(client, monkeypatch)
    result = chat(client, 'Compare these suppliers', thread, case_id=view['id'])
    assert result.status_code == 200, result.text
    assert 'https://Printer.example/product' in result.json()['reply']
    sent = offline_model(client, monkeypatch)
    followup = chat(client, 'Thanks, explain what a quotation is', thread,
                    case_id=view['id'], terms_confirmed=True, use_model=True)
    assert followup.status_code == 200, followup.text
    prompt = sent[-1]['messages'][1]['content']
    for private in ('Printer.example', '**Bakery**', 'AED 30.00', 'Nationwide delivery'):
        assert private not in prompt


@pytest.mark.parametrize('change', ['removed', 'replaced_identity', 'changed_price'])
def test_changed_evidence_is_withheld_before_publication(client, monkeypatch, change):
    _, view, thread, sources = setup(client, monkeypatch)
    changed = deepcopy(sources)
    if change == 'removed':
        changed = []
    elif change == 'replaced_identity':
        changed[0]['document_id'] = 'different-document-same-visible-wording'
    else:
        changed[0]['comparison']['price'] = 'AED 999 (listed offer)'
    projections = iter([{'sources': sources}, {'sources': changed}])
    monkeypatch.setattr(research_online, 'project', lambda *_: next(projections))
    result = chat(client, 'which supplier is best for each item?', thread, case_id=view['id'])
    assert result.status_code == 409, result.text
    turn = result.json()['conversation']['turns'][-1]
    assert turn['status'] == 'failed' and turn['reply'] is None
    assert 'https://Bakery.example/product' not in result.text


def test_late_case_operating_revocation_withholds_native_evidence(client, monkeypatch):
    actor, view, thread, sources = setup(client, monkeypatch)
    database = client.app.state.database
    def revoke(*_):
        AccessService(database).grant_case(actor, view['id'], 'view', granted_by=actor)
        return {'sources': sources}
    monkeypatch.setattr(research_online, 'project', revoke)
    result = chat(client, 'Compare those suppliers', thread, case_id=view['id'])
    assert result.status_code == 403, result.text
    assert database.fetch_one('SELECT status FROM specialist_chat_turns ORDER BY rowid DESC LIMIT 1')['status'] == 'failed'
    assert 'https://Bakery.example/product' not in result.text


def test_unreviewed_links_unbound_items_and_missing_pages_never_become_recommendations(client, monkeypatch):
    _, view, thread, _ = setup(client, monkeypatch)
    sources = [source('branded pens', 'OnlyPrinter'), source('mugs', 'WrongItem'),
               source(None, 'Unbound'), {**source('branded shirts', 'Unreviewed'), 'checked_at': None},
               {**source('branded cupcakes', 'Registry'), 'kind': 'register'}]
    monkeypatch.setattr(research_online, 'project', lambda *_: {'sources': sources})
    response = chat(client, 'which supplier is best for each item?', thread, case_id=view['id'])
    assert response.status_code == 200, response.text
    text = response.json()['reply']
    assert text.count('No current checked supplier page for this item') == 2
    assert 'OnlyPrinter' in text
    for name in ('WrongItem', 'Unbound', 'Unreviewed', 'Registry'):
        assert name not in text


@pytest.mark.parametrize('message', ['hey', 'What is the best way to choose suppliers?',
    'I need the best suppliers for laptops', 'Which supplier is best for laptops?',
    'Send a message to the best supplier', 'Which movie is best?', 'Compare new suppliers for mugs'])
def test_other_advice_new_requests_and_actions_are_not_hijacked(message):
    assert reply(None, None, {'capability': 'research', 'case_id': 'unused'}, message) is None


def test_no_case_or_other_specialist_cannot_reuse_a_research_shortlist():
    question = 'which supplier is best for each item?'
    assert reply(None, None, {'capability': 'comparison', 'case_id': 'unused'}, question) is None
    assert 'Open the suppliers’ saved Research case' in reply(None, None,
        {'capability': 'research', 'case_id': None}, question)['reply']


def test_older_single_scope_uses_its_native_bound_scope_without_guessing_an_item(client, monkeypatch):
    enable(client)
    view, _ = single_case(client)
    thread = view['specialist_chats']['research']['id']
    monkeypatch.setattr(research_online, 'project', lambda *_: {'scope': 'Branded flags',
        'sources': [source('branded flags', 'FlagPrinter', area='Abu Dhabi'),
                    source('unrelated mugs', 'NotForThisScope')]})
    answer = chat(client, 'Which supplier would you recommend?', thread, case_id=view['id'])
    assert answer.status_code == 200, answer.text
    assert '**Branded flags**' in answer.json()['reply'] and 'FlagPrinter' in answer.json()['reply']
    assert 'NotForThisScope' not in answer.json()['reply']


@pytest.mark.parametrize('question,purpose', [
    ('why those suppliers?', 'rationale'), ('What evidence supports them?', 'rationale'),
    ('Why did you include these options?', 'rationale'), ('what are their prices?', 'price'),
    ('where do they deliver?', 'delivery'), ('whats their contact', 'contacts'),
    ('How do those options compare?', 'comparison'),
])
def test_contextual_evidence_questions_keep_exact_thread_sources_and_zero_external_work(client, monkeypatch, question, purpose):
    _, view, thread, sources = setup(client, monkeypatch)
    first = chat(client, 'which supplier is best for each item?', thread, case_id=view['id']).raise_for_status().json()
    prior = first['conversation']['turns'][-1]
    database = client.app.state.database
    before = {table: database.fetch_all('SELECT * FROM ' + table) for table in ('model_calls','index_jobs','outbox','cases')}
    # A newer page not in the preceding answer cannot silently enter its follow-up.
    sources.append(source('branded pens', 'NewNotReferenced', price='AED 999'))
    response = chat(client, question, thread, case_id=view['id'], use_model=True, terms_confirmed=True)
    assert response.status_code == 200, response.text
    result = response.json(); turn = result['conversation']['turns'][-1]
    assert result['provider'] == 'local' and result['shareable'] is False
    assert result['conversation']['id'] == thread and result['conversation']['case_id'] == view['id']
    assert turn['content']['purpose'] == purpose and turn['content']['context_turn_id'] == prior['id']
    assert turn['content']['case_id'] == view['id'] and not turn['content']['support_changed']
    assert 'NewNotReferenced' not in result['reply']
    names = [row['name'] for group in turn['content']['groups'] for row in group['sources']]
    assert names == ['Bakery','Printer','Stationer','Apparel']
    assert all(database.fetch_all('SELECT * FROM ' + table) == rows for table, rows in before.items())
    assert database.fetch_one('SELECT reply_content_json FROM specialist_chat_turns WHERE id=?', (turn['id'],))['reply_content_json'] == json_text(turn['content'])


@pytest.mark.parametrize('change', ['removed','identity','price','item'])
def test_followup_withholds_changed_support_without_replacement(client, monkeypatch, change):
    _, view, thread, sources = setup(client, monkeypatch)
    chat(client, 'Compare these suppliers', thread, case_id=view['id']).raise_for_status()
    if change == 'removed':
        sources.pop(0)
    elif change == 'identity':
        sources[0]['document_id'] = 'replacement-document'
    elif change == 'item':
        sources[0]['item'] = 'branded pens'
    else:
        sources[0]['comparison']['price'] = 'AED 999'
    sources.append(source('branded cupcakes', 'Replacement'))
    response = chat(client, 'why those suppliers?', thread, case_id=view['id']).raise_for_status().json()
    content = response['conversation']['turns'][-1]['content']
    assert content['support_changed'] is True
    assert content['groups'][0]['sources'] == []
    assert 'Some support from the earlier answer changed' in response['reply']
    for name in ('Bakery','Replacement','AED 999'):
        assert name not in response['reply']


def test_legacy_comparison_uses_exact_saved_url_and_check_time(client, monkeypatch):
    _, view, thread, sources = setup(client, monkeypatch)
    first = chat(client, 'Compare these suppliers', thread, case_id=view['id']).raise_for_status().json()
    database = client.app.state.database
    database.execute("UPDATE specialist_chat_turns SET reply_content_json='{}' WHERE id=?", (first['conversation']['turns'][-1]['id'],))
    sources.append(source('branded shirts','LaterPage'))
    answer = chat(client, 'why those suppliers?', thread, case_id=view['id']).raise_for_status().json()
    assert 'LaterPage' not in answer['reply'] and 'Bakery' in answer['reply']


@pytest.mark.parametrize('content', [
    {'type':'research_evidence','version':1,'case_id':'foreign','groups':[]},
    {'type':'research_evidence','version':1,'groups':[{'sources':[{'id':'Bakery'}]}]},
])
def test_invalid_saved_context_fails_closed(client, monkeypatch, content):
    _, view, thread, _ = setup(client, monkeypatch)
    first = chat(client, 'Compare these suppliers', thread, case_id=view['id']).raise_for_status().json()
    if 'case_id' not in content: content = {**content,'case_id':view['id']}
    client.app.state.database.execute('UPDATE specialist_chat_turns SET reply_content_json=? WHERE id=?',
        (json_text(content), first['conversation']['turns'][-1]['id']))
    response = chat(client, 'why those suppliers?', thread, case_id=view['id'])
    assert response.status_code == 409, response.text
    assert response.json()['conversation']['turns'][-1]['reply'] is None


def test_bare_pronoun_after_unrelated_model_reply_has_no_native_referent(client, monkeypatch):
    actor, view, thread, _ = setup(client, monkeypatch)
    offline_model(client, monkeypatch)
    chat(client, 'Tell me about films', thread, case_id=view['id'], use_model=True, terms_confirmed=True).raise_for_status()
    assert reply(client.app.state.repository, actor, {'id':thread,'case_id':view['id'],'capability':'research'}, 'why those?') is None
