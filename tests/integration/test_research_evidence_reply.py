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


@pytest.mark.parametrize('question,purpose', [
    ('Which of these can provide two photographers tomorrow from 4 to 8 pm, and how much would it cost?', 'availability'),
    ('Which supplier is best for my event based on the pages you checked?', 'comparison'),
    ('Can they do all 12 next week?', 'availability'),
    ('Are any of these in stock and how much are they?', 'availability'),
    ('What are their rates?', 'price'),
    ('What if I can wait a month instead?', 'refinement'),
    ('Okay, adjustable armrests are optional. If I can wait two weeks instead, do we have any suitable options for the same 12 chairs?', 'refinement'),
    ('Are either available on Tuesday?', 'availability'),
])
def test_result_cards_are_context_before_any_comparison(client, monkeypatch, question, purpose):
    _, view, thread, sources = setup(client, monkeypatch)
    before = client.app.state.database.fetch_all('SELECT * FROM model_calls')
    result = chat(client, question, thread, case_id=view['id'], terms_confirmed=True, use_model=True).raise_for_status().json()
    assert result['provider'] == 'local' and result['shareable'] is False
    assert result['content']['purpose'] == purpose
    assert result['content']['context_turn_id'] is None
    assert len(result['content']['groups']) == 3
    if purpose == 'refinement':
        assert 'original brief is unchanged' in result['reply']
    assert client.app.state.database.fetch_all('SELECT * FROM model_calls') == before
    assert not client.app.state.database.fetch_all('SELECT * FROM outbox')


def test_partial_page_is_not_a_lead_and_must_still_match_its_snapshot(client, monkeypatch):
    _, view, thread, _ = setup(client, monkeypatch)
    fragment = {**source('branded pens','PrintShop'),'kind':'partial','may_review':False,
                'excerpts':['Steel pens with black ink','Branded gift packs available']}
    del fragment['comparison']
    monkeypatch.setattr(research_online, 'project', lambda *_: {'sources':[], 'partial_sources':[fragment]})
    result = chat(client,'Can they deliver next week?',thread,case_id=view['id']).raise_for_status().json()
    facts = result['content']['groups'][1]['sources'][0]['facts']
    assert facts['partial'] and facts['excerpts'] == fragment['excerpts']
    assert 'Partial match only' in result['reply']
    fragment['excerpts'] = ['A changed line of public evidence']
    next_reply = chat(client,'Which supplier is best?',thread,case_id=view['id']).raise_for_status().json()
    assert next_reply['content']['support_changed'] and not next_reply['content']['groups'][1]['sources']
    assert 'PrintShop' not in next_reply['reply']


@pytest.mark.parametrize('text', [
    'Compare two offers below. A AED 75 for 10, B AED 90 delivered. I need them on Friday. What will I pay?',
    'Can you review these bids? A is USD 500. B is USD 430 plus 10% VAT. Include their shipping.',
    'Here are two quotations. Check their prices including delivery. A £50, B £80.',
])
def test_supplied_figures_use_the_existing_chat_once_without_discovery(client, monkeypatch, text):
    enable(client)
    sent = offline_model(client,monkeypatch,intent='sourcing')
    response = chat(client,text,terms_confirmed=True,use_model=True).raise_for_status().json()
    assert response['intent']=='conversation' and response['provider']!='local'
    assert len(sent)==1 and response['conversation']['case_id'] is None
    for table in ('cases','index_jobs','outbox'):
        assert not client.app.state.database.fetch_all('SELECT * FROM '+table)


def test_complete_empty_check_keeps_first_followup_in_case(client, monkeypatch):
    _, view, thread, _ = setup(client, monkeypatch)
    monkeypatch.setattr(research_online, 'project', lambda *_: {'status':'completed', 'sources':[], 'checks':[]})
    answer = chat(client, 'What are their rates?', thread, case_id=view['id']).raise_for_status().json()
    assert answer['provider'] == 'local'
    assert 'no current page evidence' in answer['content']['intro']
    assert all(not group['sources'] for group in answer['content']['groups'])


def test_pasted_offers_discard_model_search_hints_before_any_public_query(client, monkeypatch):
    enable(client)
    sent = offline_model(client, monkeypatch, intent='sourcing', search_subject='towels',
                         search_items=['towels'], item_kinds=['product'])
    result = chat(client, 'Compare these quotes for towels. A AED 45 each, B AED 50 including delivery.',
                  terms_confirmed=True, use_model=True).raise_for_status().json()
    assert result['intent'] == 'conversation' and result['search_subject'] is None
    assert not result['search_items'] and 'item_kinds' not in result
    assert len(sent) == 1 and not result['conversation']['case_id']


def test_request_for_new_offers_is_not_supplied_arithmetic():
    from saqr.workflows.research_evidence_reply import supplied_offer
    assert not supplied_offer('Can you find and compare new offers for 12 boxes under AED 300?')
    assert not supplied_offer('I need to compare offers for 12 tables.')


def test_only_explicit_saved_page_request_expands_an_existing_answer(client, monkeypatch):
    _, view, thread, sources = setup(client, monkeypatch)
    earlier = chat(client,'Compare these suppliers',thread,case_id=view['id']).raise_for_status().json()
    saved = {**source('branded pens','OlderPage',price='AED 53'),'saved_page':True}
    monkeypatch.setattr(research_online,'saved_pages',lambda *_:[saved])
    sources.append(source('branded pens','LaterPage'))
    ordinary = chat(client,'What are their prices?',thread,case_id=view['id']).raise_for_status().json()
    assert 'OlderPage' not in ordinary['reply'] and 'LaterPage' not in ordinary['reply']
    result = chat(client,'Include the saved pages. What are their prices?',thread,case_id=view['id']).raise_for_status().json()
    assert 'AED 53' in result['reply'] and 'LaterPage' not in result['reply']
    assert earlier['content']==result['conversation']['turns'][-3]['content']
    next_turn = chat(client,'Can they deliver?',thread,case_id=view['id']).raise_for_status().json()
    assert 'OlderPage' in next_turn['reply'] and 'LaterPage' not in next_turn['reply']


@pytest.mark.parametrize('question', [
    'What do they say about warranty and how much memory does each one have?',
    'Do any of them actually list the pack size I asked for, or are these just directory listings?',
    'How much space does each one have?',
])
def test_specification_is_not_a_price_or_buyer_revision(client, monkeypatch, question):
    _, view, thread, _ = setup(client, monkeypatch)
    answer = chat(client, question, thread, case_id=view['id']).raise_for_status().json()
    assert answer['provider'] == 'local' and answer['content']['purpose'] == 'specification'
    assert 'unconfirmed' in answer['reply'] and 'branded pens' in answer['reply']


def test_saved_refresh_keeps_pinned_pronouns_across_private_recap(client, monkeypatch):
    _, view, thread, sources = setup(client, monkeypatch)
    def ask(message):
        return chat(client, message, thread, case_id=view['id']).raise_for_status().json()
    ask('Compare these suppliers')
    saved = {**source('branded pens','SavedStationer',price='AED 65'),'saved_page':True}
    monkeypatch.setattr(research_online,'saved_pages',lambda *_:[saved])
    sources.append(source('branded pens','Unrelated'))
    assert ask('Quick recap of my request')['content']['purpose']=='request'
    assert 'Unrelated' not in ask('What are their rates?')['reply']
    fresh = ask('Which supplier would you recommend?')
    assert 'SavedStationer' in fresh['reply'] and 'Unrelated' not in fresh['reply']


def test_revision_numbers_need_an_exact_target_and_pack_totals_need_unit_evidence():
    from saqr.workflows.research_memory import current_request, calculate, check_sizes
    def row(text):
        return {'message':text, 'created_at':'2026-12-15T18:00:00+00:00', 'intent':'conversation'}
    initial = row('We need 8 stools and 4 benches in Dubai.')
    assert current_request([initial, row('Make it 7 stools and 9 benches instead.')]) == (
        'We need 7 stools and 9 benches in Dubai.', [])
    for correction in ('Make that 15 instead.', 'Change my budget to AED 75.', 'Change it to 10 or 20.'):
        text, notes = current_request([initial, row(correction)])
        assert text == initial['message'] and notes
    assert calculate('We need 4 trays of cakes and 2 trays of bread. 12 pieces per tray.') is None
    assert '1.6 kg' in calculate('I need 5 boxes, 8 bars per box, 40 g each.')
    target = 'I need 4 cases of juice, 10 bottles per case, 200 ml each.'
    assert 'No single' in check_sizes(target, [('juice', [source('juice','A',offering='10 bottles'),
                                                       source('juice','B',offering='200 ml')])])
    assert 'A mentions' in check_sizes(target, [('juice', [source('juice','A',offering='10 bottles of juice, 200 ml')])])


def test_request_memory_distinguishes_buyer_language_from_supplier_questions():
    from saqr.workflows.research_memory import current_request, question
    for message in ('What are my current requirements?', 'What did we change?', 'Did I ask for a warranty?',
                    'How many are we ordering now?', 'When is it due?', 'What is my budget?'):
        assert question(message) == 'recap'
    for message in ('Summarize their prices', 'How many can they supply?', 'Send my order details to them',
                    'Which of these actually meet my requirements, and what are their prices?',
                    'Do those options meet my requirements?'):
        assert question(message) is None
    def row(text):
        return {'message':text, 'created_at':'2026-12-15T18:00:00+00:00', 'intent':'conversation'}
    request = row('I need 15 boxes in Dubai.')
    text, notes = current_request([request, row('Make it 12 instead, ideally with handles.')])
    assert '12 boxes' in text and 'handles' in notes[0]
    text, notes = current_request([request, row('Add 5 boxes.')])
    assert '15 boxes' in text and notes


def buyer_rows(*messages):
    return [dict(message=message, created_at='2026-12-15T18:00:00+00:00',
                 intent='sourcing' if i == 0 else 'conversation') for i, message in enumerate(messages)]


@pytest.mark.parametrize('goal,changes,expected,obsolete', [
    ('We need 8 boxes of branded cupcakes, 12 cupcakes per box, all vanilla with our logo.',
     ['Actually, make that 10 boxes instead. We’ve switched from vanilla to chocolate. Keep the logo and the morning delivery time.',
      'No, remove vanilla. I want chocolate only. Everything else stays the same.'],
     ['10 boxes', '12 cupcakes', 'chocolate', 'our logo'], ['vanilla', '8 boxes']),
    ('We need 40 branded shirts and 60 branded lanyards by 10 March 2027. The shirts must be navy.',
     ['Our headcount changed. Make it 55 shirts and 75 lanyards instead. Same colours, clips and destination.',
      'The warehouse opening got pushed back a week. Move our delivery deadline back by one week too, please.'],
     ['55 branded shirts', '75 branded lanyards', '17 March 2027', 'navy'], ['40 branded', '60 branded', '10 March']),
    ('We need 40 branded shirts and 60 branded lanyards by 10 March 2027.',
     ['Let me clarify. Replace the old quantities with 55 branded shirts and 75 branded lanyards. The new delivery date is 17 March 2027.'],
     ['55 branded shirts', '75 branded lanyards', '17 March 2027'], ['40 branded', '60 branded']),
    ('I need 10 steel brackets and 11 steel hooks in Ajman by 2 January 2028.',
     ['Switch from steel brackets to brass brackets.', 'Make it 20 hooks and 12 brackets instead.',
      'Bring the deadline forward by 3 days.'], ['12 brass brackets', '20 steel hooks', '30 December 2027'], ['10 steel', '11 steel']),
    ('We need 2 blue chairs and 3 red chairs delivered to Dubai.',
     ['Make that 5 red chairs and 8 blue chairs.'], ['8 blue chairs', '5 red chairs'], ['2 blue', '3 red']),
    ('We need 14 keyboards in Dubai. The finish must be matte.',
     ['Use gloss instead of matte.', 'Replace gloss with satin.'], ['14 keyboards', 'satin'], ['matte', 'gloss']),
    ('We need 6 cases of water, 10 bottles per case, 250 ml each by 28 February 2028.',
     ['Change that to 7 cases. Move the deadline back by 1 day.', 'Switch from 250 ml to 330 ml.'],
     ['7 cases', '10 bottles', '330 ml', '29 February 2028'], ['250 ml', '28 February']),
])
def test_item_specific_successive_corrections(goal, changes, expected, obsolete):
    from saqr.workflows.research_memory import current_request
    text, notes = current_request(buyer_rows(goal, *changes))
    assert not notes and all(value in text for value in expected), (text, notes)
    assert not any(value in text for value in obsolete)


@pytest.mark.parametrize('change', [
    'Make it 12 chairs.', 'Make it 14 instead.', 'Make it 9 blue chairs and 7 stools.',
    'Change it to 11 or 13 red chairs.', 'Maybe move delivery back by a week.',
    'Change the budget to AED 350.', 'Change the delivery date to 31 February 2027.',
    'Make it 11 red chairs and 12 red chairs.', 'Switch from red to blue or green.',
])
def test_unresolved_corrections_do_not_overwrite_the_request(change):
    from saqr.workflows.research_memory import current_request
    goal = 'We need 2 blue chairs and 3 red chairs by 10 March 2027.'
    text, notes = current_request(buyer_rows(goal, change))
    assert text == goal and notes


def test_history_distinguishes_delivery_from_the_buyers_location():
    from saqr.workflows.research_memory import reply
    rows = buyer_rows('Our call centre in Abu Dhabi is too noisy. I need 3 acoustic pods installed by 18 February 2027.',
                      'Change of plan. Make that 5 instead and move delivery to Dubai. Same deadline. Can they manage that?')
    class Store:
        def fetch_all(self, *_):
            return rows
    def ask(message):
        return reply(Store(), {'id':'thread', 'case_id':'case'}, message)
    current = ask('What are my latest requirements?')
    assert '5 acoustic pods' in current and 'Dubai' in current and 'call centre in Dubai' not in current
    history = ask('And can you remind me which city we started with and what changed?')
    assert all(s in history for s in ('Abu Dhabi', 'Dubai', '3 acoustic pods', '5 acoustic pods'))


@pytest.mark.parametrize('question,focus,other', [
    ('Does the pen supplier specifically mention a breakaway clip?', 'branded pens', 'Bakery'),
    ('What do the listings actually say about the shirts and their fabric?', 'branded shirts', 'Stationer'),
    ('Which of those suppliers actually mention installation in Dubai?', 'installed in Dubai', None),
    ('Can a single supplier cover both items or should we split the order?', 'one supplier', None),
])
def test_direct_evidence_question_is_local_and_specific(client, monkeypatch, question, focus, other):
    _, view, thread, sources = setup(client, monkeypatch)
    sources[1]['comparison']['area'] = 'Supplied and installed in Dubai'
    result = chat(client, question, thread, case_id=view['id'], terms_confirmed=True, use_model=True).raise_for_status().json()
    assert result['provider'] == 'local' and result['content']['type'] == 'research_evidence'
    assert focus in result['reply'] and (not other or other not in result['reply'])
    if 'clip' in question:
        assert 'breakaway clip' in result['content']['intro'] and 'unconfirmed' in result['content']['intro']
    assert not client.app.state.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(view['id'],))


def test_long_thread_reordered_lines_and_duplicate_wording():
    from itertools import permutations
    from saqr.workflows.research_memory import current_request
    for names in (('valves','motors','seals'), ('interpreters','guides','drivers'), ('coats','gloves','boots')):
        goal = 'We need ' + ' and '.join(f'{i+1} new {name}' for i, name in enumerate(names)) + ' by 7 May 2027.'
        for order in permutations(names):
            changes = []
            for n in range(10, 40):
                changes.append('Change the order to ' + ' and '.join(f'{n+names.index(item)} {item}' for item in order) + '.')
                changes.append('Does the supplier have 900 units available instead?')
            current, notes = current_request(buyer_rows(goal, *changes))
            assert not notes and '7 May 2027' in current
            assert all(f'{39+i} new {name}' in current for i, name in enumerate(names))


def test_unsupported_changes_and_source_questions_cannot_silently_change_buyer_facts():
    from saqr.workflows.research_memory import current_request
    goal = 'We need 6 medical trolleys in Sharjah by 5 May 2027.'
    for question in ('Can they deliver 12 in Ajman instead?', 'Does this supplier have 8 trolleys?',
                     'Which of these include installation in Dubai?', 'What did we originally ask for?'):
        assert current_request(buyer_rows(goal, question)) == (goal, [])
    for change in ('Move the deadline back by two days or three weeks.',
                   'Push it back by 2 days and bring it forward by 3 days.', 'Make it -4 instead.'):
        text, notes = current_request(buyer_rows(goal, change))
        assert text == goal and notes


def test_direct_scope_reply_and_item_change_remain_independent(client, monkeypatch):
    _, view, thread, sources = setup(client, monkeypatch)
    def ask(question):
        return chat(client, question, thread, case_id=view['id'], terms_confirmed=True, use_model=True).raise_for_status().json()
    assert 'research_setup' not in ask('Which suppliers mention installation in Dubai?')
    assert ask('Ajman')['research_setup']['area'] == 'Ajman'
    assert 'Bakery' in ask('Does the cupcake supplier mention chocolate?')['reply']
    assert 'Printer' in ask('Does the pen supplier mention a warranty?')['reply']
    assert 'Bakery' not in ask('What are their prices?')['reply']


@pytest.mark.parametrize('changes,expected', [
    (['Make it 10 baskets. Change the colour from navy to sand.'], '10 sand baskets'),
    (['Change from 3 to 6 baskets.'], '6 navy baskets'),
    (['I meant 5 baskets.'], '5 navy baskets'),
    (['I want 4 baskets instead and change navy to red.'], '4 red baskets'),
    (['Actually, we need 5 baskets, not 3.'], '5 navy baskets'),
    (['I want it red instead of navy.'], '3 red baskets'),
    (['Switch from navy to green.','Use red instead of green.','Switch from red to navy.'], '3 navy baskets'),
])
def test_corrections_in_conversational_phrasing(changes, expected):
    from saqr.workflows.research_memory import current_request
    text, notes = current_request(buyer_rows('We need 3 navy baskets in Dubai by 18 March 2027.', *changes))
    assert not notes and text == f'We need {expected} in Dubai by 18 March 2027.'


@pytest.mark.parametrize('question,purpose', [
    ('Does it have a safety clip?', 'specification'), ('Do any mention installation?', 'delivery'),
    ('What about delivery?', 'delivery'), ('Any minimum order?', 'availability'),
    ('What about local installation?', 'delivery'), ('What is the new colour?', 'recap'),
])
def test_terse_followups_before_allowance(question, purpose):
    from saqr.workflows import research_memory, research_evidence_reply
    assert (research_memory.question(question) or research_evidence_reply._purpose(question)) == purpose


def test_explicit_resolution_retires_only_the_matching_ambiguity():
    from saqr.workflows.research_memory import current_request
    text, notes = current_request(buyer_rows('We need 2 blue chairs and 3 red chairs by 10 March 2027.',
        'Change our budget to AED 93.', 'Make that 7 instead.', 'I meant 7 red chairs.'))
    assert text == 'We need 2 blue chairs and 7 red chairs by 10 March 2027.'
    assert notes == ['Change our budget to AED 93.']


def test_multiple_features_keep_separate_evidence_and_unknowns(client, monkeypatch):
    _, view, thread, sources = setup(client, monkeypatch)
    sources[1]['comparison']['offering'] = 'Includes ventilation. Supplied and installed in Dubai.'
    question = 'Which of these have both ventilation and power sockets? And do they include installation?'
    result = chat(client, question, thread, case_id=view['id'], terms_confirmed=True, use_model=True).raise_for_status().json()
    answer = result['content']['intro']
    assert '“ventilation” is mentioned by Printer' in answer and '“installation” is mentioned by Printer' in answer
    assert '“power sockets” unconfirmed' in answer
    assert not result['shareable']
    sources[0]['comparison']['offering'] = 'Cupcakes with company logo'
    other = chat(client, 'Can they print our logo and deliver before breakfast?', thread, case_id=view['id']).raise_for_status().json()
    assert other['content']['support_changed'] and 'Bakery' not in other['reply']


def test_updated_deadline_and_dispatch_location_are_changes_not_history_questions():
    from saqr.workflows.research_memory import current_request
    goal = 'Our shop is in Abu Dhabi. We need 4 fans, 12 cm each by 4 March 2027.'
    text, notes = current_request(buyer_rows(goal, 'The new deadline is 25 March 2027.',
        'The new quantity is 7.', 'Move delivery from Abu Dhabi to Dubai.', 'Change delivery to Ajman.'))
    assert not notes
    assert text == 'Our shop is in Abu Dhabi. We need 7 fans, 12 cm each by 25 March 2027. Delivery to Ajman.'
    text, notes = current_request(buyer_rows(goal, 'Switch from 4 to 7.'))
    assert not notes and '7 fans' in text and '4 March' in text
    text, notes = current_request(buyer_rows(goal, 'Change it to 6. The colour should be blue.'))
    assert '6 fans' in text and 'blue' in notes[0]


@pytest.mark.parametrize('unit,pack,containers', [('cupcakes','box','boxes'),('bolts','bag','bags'),('tiles','crate','crates')])
def test_pack_correction_binds_the_container_and_replays_combined_recap(unit, pack, containers):
    from saqr.workflows.research_memory import current_request, reply
    goal = f'We need 10 {containers}, 12 {unit} per {pack}, all grey by 25 February 2027.'
    first = f'HR revised our plan. Change the pack size from 12 {unit} to 15 {unit} per {pack} and use black instead of grey. Keep the number of {containers} the same.'
    second = f'Let me be precise. Change from 12 {unit} to 15 {unit} per {pack}. Use black instead of grey. Can you recap it?'
    expected = f'We need 10 {containers}, 15 {unit} per {pack}, all black by 25 February 2027.'
    class DB:
        def fetch_all(self, *_):
            return buyer_rows(goal, first, second)
    for turns in ([first], [second], [first,second]):
        assert current_request(buyer_rows(goal,*turns)) == (expected, [])
    assert reply(DB(), {'case_id':'c','id':'t'}, f'How many {unit} do we now need altogether?') == f'10 × 15 = 150 {unit}.'
    for wrong in ('differentunit', 'othercontainer'):
        change = first.replace('15 '+unit, '15 '+wrong) if wrong=='differentunit' else first.replace('per '+pack, 'per '+wrong)
        text, notes = current_request(buyer_rows(goal, change))
        assert text == goal and notes


@pytest.mark.parametrize('change', [
    'Change the shirts to 25 and hoodies to 35.',
    'Please increase the hoodies to 35 and the shirts to 25.',
    'Make it 25 shirts and 35 hoodies.',
    'Change from 20 shirts to 25 shirts. Change from 30 hoodies to 35 hoodies.',
])
def test_item_quantity_accepts_both_word_orders(change):
    from saqr.workflows.research_memory import current_request
    goal = 'We need 20 white shirts and 30 black hoodies by 9 April 2027.'
    expected = 'We need 25 white shirts and 35 black hoodies by 9 April 2027.'
    assert current_request(buyer_rows(goal,change)) == (expected,[])


def test_named_target_never_falls_back_to_an_unrelated_count():
    from saqr.workflows.research_memory import current_request
    goal = 'We need 20 white shirts and 30 black hoodies by 9 April 2027.'
    for change in ('Can you change the shirts to 25?', 'Make that 25 for the shirts.'):
        assert current_request(buyer_rows(goal, change)) == (goal.replace('20 white','25 white'), [])
    for original, change in [
        (goal, 'Change the shirts to 25 and shirts to 40.'),
        (goal, 'Change the shirts to 25 and socks to 40.'),
        (goal, 'Change from 19 shirts to 25 shirts.'),
        ('We need 20 white shirts and 15 black shirts.', 'Change the shirts to 25.'),
        ('We need 20 white shirts.', 'Change the hoodies to 30.'),
        ('We need 20 white shirts.', 'Change the deadline to 25.'),
    ]:
        request, notes = current_request(buyer_rows(original, change))
        assert request == original and notes
    assert current_request(buyer_rows(goal, 'Can the supplier change the shirts to 30?')) == (goal, [])


def recall_example(original, change):
    from saqr.workflows.research_memory import current_request
    return current_request([
        {'message': original, 'created_at': '2026-12-15T09:00:00+00:00', 'intent': 'sourcing'},
        {'message': change, 'created_at': '2026-12-15T09:01:00+00:00', 'intent': 'conversation'},
    ])


@pytest.mark.parametrize('change', [
    'Reduce by 3 boxes.', 'Increase the order by 3 boxes.', 'Make it 2-4 boxes instead.',
    'What if we only need 4 boxes instead?', 'Maybe move it to Ajman.',
    'Make that -5 boxes.', 'Make it 2.5 boxes instead.',
])
def test_uncertain_or_relative_edits_require_confirmation(change):
    original = 'We need 12 boxes in Dubai.'
    request, notes = recall_example(original, change)
    assert request == original and change in notes


@pytest.mark.parametrize('change', [
    'Could they supply 8 boxes instead?', 'The supplier can only supply 7 boxes instead.',
    'Can the vendor deliver to Ajman instead?', 'They can deliver two weeks later instead.',
])
def test_supplier_wording_cannot_revise_the_buyer_request(change):
    original = 'We need 12 boxes in Dubai by 10 January 2027.'
    assert recall_example(original, change) == (original, [])


def test_grouped_digits_and_qualifiers_survive_a_recap():
    original = 'We need 1,200 boxes in Dubai.'
    assert recall_example(original, 'Make it 8 instead.') == ('We need 8 boxes in Dubai.', [])
    original = 'We need 12 boxes in Dubai.'
    updated, notes = recall_example(original, 'Make it 6 boxes instead. Keep the lids red.')
    assert '6 boxes' in updated and 'Keep the lids red' in ' '.join(notes)
    updated, notes = recall_example(original, 'Make it 6 boxes instead and keep the lids red.')
    assert '6 boxes' in updated and 'keep the lids red' in ' '.join(notes)
    assert recall_example(original, 'Reduce to 3 boxes.') == ('We need 3 boxes in Dubai.', [])
    updated, notes = recall_example(original, 'Move to Abu Dhabi and change the colour to red.')
    assert 'Abu Dhabi' in updated and 'colour to red' in ' '.join(notes)


@pytest.mark.parametrize('request_text', [
    'We need 2-4 boxes, 8 bars per box, 40 g each.',
    'We need 2 boxes, 2.5 bars per box, 40 g each.',
    'We need 2 boxes, 2–5 bars per box, 40 g each.',
    'We need 2 boxes, 2 to 5 bars per box, 40 g each.',
    'We need 2 boxes, -5 bars per box, 40 g each.',
    'We need about 4 boxes, 8 bars per box.',
    'We need 2 boxes, 0 bars per box.',
])
def test_unsupported_pack_numbers_do_not_produce_a_point_total(request_text):
    from saqr.workflows.research_memory import calculate
    assert calculate(request_text) is None


def test_grouped_pack_counts_and_exact_measurements():
    from saqr.workflows.research_memory import calculate, check_sizes
    assert '2400 clips' in calculate('I need 2 boxes, 1,200 clips per box.')
    assert '2.4 litres' in calculate('I need 2 cases, 6 bottles per case, 0.2 litres each.')
    target = 'We need 2 cases, 12 bottles per case, 200 ml each.'
    for text in ['12 bottles of 1,200 ml', '1,012 bottles of 200 ml', '12 bottles of 200.5 ml']:
        assert 'No single' in check_sizes(target, [('juice', [source('juice', 'A', offering=text)])])


@pytest.mark.parametrize('hours', ['4 pm to 8 pm', '16:00 to 20:00', '9:30 AM to 11:15 AM'])
def test_one_date_with_hours_survives_setup_shift_and_repeated_clarification(hours):
    from saqr.workflows.research_memory import current_request
    from saqr.workflows.research_event import exact_date
    goal = 'We need two event photographers.'
    day = 'Abu Dhabi on 20 March 2027.'
    timing = f'From {hours}. We need candid shots.'
    assert exact_date(day + ' ' + timing) == '20 March 2027'
    rows = buyer_rows(goal, day, timing)
    for row in rows[1:]:
        row.update(intent='sourcing', setup_answer=True)
    for change in ('Move the event two days later.',
                   'Change the event date from 20 March 2027 to 22 March 2027.',
                   'Change the date to 22 March 2027.'):
        rows.append(buyer_rows('', change)[1])
        assert current_request(rows) == (f'{goal} Abu Dhabi on 22 March 2027. {timing}', [])


def test_corrected_date_requires_one_matching_original_and_does_not_guess_between_dates():
    from saqr.workflows.research_memory import current_request
    from saqr.workflows.research_event import exact_date
    old = 'Service in Dubai on 10 May 2027, 8 am to 10 am.'
    change = 'Change the date from 10 May 2027 to 12 May 2027.'
    assert current_request(buyer_rows(old, change)) == (old.replace('10 May', '12 May'), [])
    mismatch = change.replace('10 May', '9 May')
    assert current_request(buyer_rows(old, mismatch)) == (old, [mismatch])
    for ending in ('or 11 May 2027', 'or 11', 'through 12', 'and 13', 'to 15'):
        unclear = 'Service on 10 May 2027 ' + ending + ' from 4 pm to 8 pm.'
        assert exact_date(unclear) is None
        assert current_request(buyer_rows(unclear, change)) == (unclear, [change])
