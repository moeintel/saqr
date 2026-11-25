"""Exercise the normal Brief endpoint using a constructed OpenAI response."""
from io import BytesIO
import json

import pytest
from jsonschema import Draft202012Validator

from saqr.model_service.providers import openai_compatible as transport
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.service import AccountedModelService
from saqr.workflows.goal_first import SHORT_BRIEF_VERSION
from test_goal_first_intake import enable, prepare


GOAL = ('R6 Scholar research robot arms for the University of Dubai lab. '
        'We need two fictional R6 Scholar arms, each with payload at least 5 kg, reach at least 900 mm, '
        'ROS 2 Jazzy SDK and 24 months of warranty. Deliver and commission in Abu Dhabi within 42 calendar days. '
        'Include freight, installation, operator training and VAT. Our all-in purchase budget is AED 160,000. '
        'I need two eligible offers and a recommendation for buyer approval. Do not contact suppliers or purchase.')


def setup(client, monkeypatch, respond, *, goal=GOAL):
    enable(client)
    case = client.post('/api/sourcing-tasks', json={'goal': goal, 'request_key': 'fresh-robot'}).json()
    repo = client.app.state.repository
    db = repo.database
    db.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?", (case['id'],))
    repo.revise_authority(case['id'], {**case['mandate'], 'operating_budget': '1'}, case['completion'],
                          'Offline fixture verification', case['active_authority_version'])
    for key in ('SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(key, '1')
    sent = []

    class Reply(BytesIO):
        status = 200
        headers = {'x-request-id': 'offline-short-brief'}

    def exchange(request, **options):
        body = json.loads(request.data)
        sent.append(body)
        schema = body['response_format']['json_schema']
        assert schema['strict'] and body['store'] is False
        packet = json.loads(body['messages'][1]['content'].rsplit('\n', 1)[1])
        content, finish = respond(packet, Draft202012Validator(schema['schema']))
        return Reply(json.dumps({'model': 'offline-robot-fixture', 'choices': [
            {'index': 0, 'message': {'content': json.dumps(content)}, 'finish_reason': finish}],
            'usage': {'prompt_tokens': 31, 'completion_tokens': 47, 'total_tokens': 78}}).encode())

    monkeypatch.setattr(transport, 'urlopen', exchange)
    client.app.state.flow.model = AccountedModelService(repo, OpenAIProvider(
        base_url='https://api.openai.com', api_key='offline'))
    return case['id'], db, sent


def select(packet, phrase, label, **changes):
    source = next(source for source in packet['source_passages'] if phrase in source['text'])
    from saqr.workflows.document_preparation import _TEXT_TOKEN
    tokens = list(_TEXT_TOKEN.finditer(source['text']))
    start = source['text'].index(phrase)
    first = next(index for index, token in enumerate(tokens, 1) if token.start() == start)
    last = next(index for index, token in enumerate(tokens, 1) if token.end() == start + len(phrase))
    return dict(start_ref=source['ref'], end_ref=source['ref'], label=label, role='mandatory_requirement',
                value_type='text', number=None, boolean=None, operator='contains', unit=None,
                question=None, text_start=first, text_end=last, context_key=None) | changes


def numeric(packet, phrase, label, operator):
    return select(packet, phrase, label, value_type='number', operator=operator)


@pytest.mark.parametrize('misclassified_quantity', [False, True])
def test_fresh_robot_brief_proposes_and_buyer_confirms_exact_source_bound_requirements(client, monkeypatch, misclassified_quantity):
    def respond(packet, schema):
        assert not packet['saved_facts'] and not packet['saved_questions']
        content = {'facts': [
            select(packet, 'R6 Scholar', 'Model'),
            numeric(packet, '5 kg', 'Payload', 'gte'),
            numeric(packet, '900 mm', 'Reach', 'gte'),
            select(packet, 'ROS 2 Jazzy SDK', 'SDK'),
            numeric(packet, '24 months', 'Warranty', 'gte'),
            select(packet, 'Deliver and commission in Abu Dhabi', 'Delivery and commissioning'),
            numeric(packet, '42 calendar days', 'Delivery time', 'lte'),
            *[select(packet, value, value) for value in ('freight', 'installation', 'operator training', 'VAT')],
        ]}
        if misclassified_quantity:
            content['facts'].append(numeric(packet, 'two', 'Quantity', 'equals') | {'role':'buyer_fact'})
            content['facts'].append(numeric(packet, '160,000', 'Spending ceiling', 'lte') | {'role':'buyer_fact'})
        schema.validate(content)
        invalid = {'facts': content['facts'] + [select(packet, 'University of Dubai lab', 'Research area',
                   role='buyer_fact', context_key='research_area')]}
        assert not schema.is_valid(invalid)
        assert not schema.is_valid({'facts': [numeric(packet, 'AED 160,000', 'Buyer budget', 'equals')
                                               | {'role':'buyer_fact', 'context_key':'purchase_budget'}]})
        assert not schema.is_valid({'facts': [numeric(packet, '5 kg', 'Payload', 'gte') | {'number':5, 'unit':'kg'}]})
        return content, 'stop'

    case, db, sent = setup(client, monkeypatch, respond)
    base = f'/api/cases/{case}/working-brief'
    assert prepare(client, case).json()['status'] == 'succeeded'
    state = client.get(base).json()
    facts = {f['label']: f for f in state['facts']}
    assert len(facts) == 14 and state['confirmed_requirement_version'] is None
    assert facts['Order quantity']['requirement']['value'] == 2
    assert facts['Order quantity']['requirement']['unit'] == 'arms'
    assert facts['Delivery time']['requirement']['operator'] == 'lte'
    assert [(facts[label]['requirement']['value'], facts[label]['requirement']['unit'])
            for label in ('Payload', 'Reach', 'Warranty', 'Delivery time')] == [(5, 'kg'), (900, 'mm'), (24, 'months'), (42, 'calendar days')]
    budget = facts['Purchase budget']
    assert (budget['key'], budget['role'], budget['value'], budget['requirement']) == ('purchase_budget', 'buyer_fact', '160000', None)
    assert budget['sources'][0]['passage'] == 'Our all-in purchase budget is AED 160,000.'
    assert facts['Delivery area']['value'] == 'Abu Dhabi'
    assert facts['Model']['value'] == 'R6 Scholar'
    assert facts['SDK']['value'] == 'ROS 2 Jazzy SDK'
    assert facts['operator training']['value'] == 'operator training'
    assert all(s['id'] == case and s['passage'] in GOAL for f in facts.values() for s in f['sources'])
    command = {'request_key': 'review-new-brief', 'expected_draft_version': state['draft_version'],
               'expected_confirmed_requirement_version': None,
               'expected_native_requirement_version': client.get(f'/api/cases/{case}').json()['active_requirement_version'],
               'selected_fact_ids': [f['id'] for f in facts.values() if f['requirement']]}
    review = client.post(base + '/decisions', json=command)
    assert review.status_code == 200, review.text
    decision = review.json()
    confirmed = client.post(base + '/confirm', json=command | {
        'request_key': 'confirm-new-brief', 'decision_id': decision['decision_id'],
        'expected_decision_version': decision['decision_version'], 'correction_note': 'Reviewed all fixture conditions.'})
    assert confirmed.status_code == 200, confirmed.text
    assert len(sent) == 1 and not db.fetch_all('SELECT * FROM outbox')
    call = db.fetch_one('SELECT prompt_version,usage_state FROM model_calls')
    assert (call['prompt_version'], call['usage_state']) == (SHORT_BRIEF_VERSION, 'reported')
    assert db.fetch_one('SELECT status FROM budget_reservations')['status'] == 'settled'


@pytest.mark.parametrize('phrase, operator', [('160,000', 'equals'), ('AED 160,000', 'lte')])
def test_short_brief_reports_invalid_aed_budget_separately(client, monkeypatch, phrase, operator):
    def respond(packet, schema):
        selection = numeric(packet, phrase, 'Buyer budget', operator)
        selection.update(role='buyer_fact', context_key='purchase_budget', value_type='money')
        content = {'facts': [selection]}
        schema.validate(content)
        return content, 'stop'

    case, db, sent = setup(client, monkeypatch, respond,
                           goal=GOAL.replace('Our all-in purchase budget is', 'We allocated'))
    assert prepare(client, case).json()['status'] == 'fallback'
    state = client.get(f'/api/cases/{case}/working-brief').json()
    assert 'Purchase budget must select the exact AED amount with an equals comparison.' in state['preparations'][-1]['error']
    assert 'Selection 1 "Buyer budget" (p5.' in state['preparations'][-1]['error']
    assert {fact['key'] for fact in state['facts']}.isdisjoint({'purchase_budget', 'research_area'})
    assert len(sent) == 1 and db.fetch_one('SELECT status FROM budget_reservations')['status'] == 'settled'


def test_numeric_span_error_identifies_selection_and_quotes_its_source(client, monkeypatch):
    def respond(packet, schema):
        content = {'facts': [numeric(packet, '5', 'Payload per arm', 'gte')]}
        schema.validate(content)
        return content, 'stop'

    case, db, sent = setup(client, monkeypatch, respond)
    assert prepare(client, case).json()['status'] == 'fallback'
    state = client.get(f'/api/cases/{case}/working-brief').json()
    error = state['preparations'][-1]['error']
    assert 'Selection 1 "Payload per arm" (p2.' in error
    assert 'cites “5”. A numeric supplier requirement needs its source unit' in error
    assert [fact['key'] for fact in state['facts']] == ['goal']
    assert len(sent) == 1 and db.fetch_one('SELECT status FROM budget_reservations')['status'] == 'settled'


@pytest.mark.parametrize('passage, expected', [
    ('Procurement budget: 160,000.25 AED.', '160000.25'),
    ('Our purchase budget is AED 160,00.', None),
    ('Our purchase budget is AED 160,000 before tax.', None),
    ('Our purchase budget is AED 160,000–170,000.', None),
    ('Our purchase budget is USD 160,000.', None),
    ('Our purchase budget is AED 160,000. My purchase budget is AED 170,000.', None),
])
def test_native_budget_only_uses_a_single_exact_original_aed_amount(passage, expected):
    from saqr.workflows.document_preparation import explicit_brief_selections, passage_units

    sources = [{'kind': 'goal', 'id': 'test', 'page': None, 'passage': passage},
               {'kind': 'statement', 'id': 'later', 'page': None, 'passage': 'Our purchase budget is AED 42.'}]
    units = passage_units({'sources': sources, 'start': 0, 'text': ''}, all_sources=True)
    budget = explicit_brief_selections(units)[2]
    if budget:
        from saqr.contracts.money import selected_amount
        actual=selected_amount(units[budget['start_ref']]['passage'])[0]
        assert budget['value_type']=='money' and budget['number'] is None
    else:actual=None
    assert actual == expected


@pytest.mark.parametrize('defect', [None, 'unknown_ref', 'out_of_range', 'reverse_span', 'missing_endpoint',
                                   'invented_literal', 'duplicate', 'reserved_question_flag', 'no_stop'])
def test_short_brief_retains_saved_facts_and_rejects_bad_selection_atomically(client, monkeypatch, defect):
    def respond(packet, schema):
        assert [fact['key'] for fact in packet['saved_facts']] == ['saved_product']
        fact = select(packet, 'operator training', 'Training')
        unknown = select(packet, 'within 42 calendar days', 'Delivery date', role='buyer_unknown',
                         text_start=None, text_end=None,
                         question={'text':'Which date starts the delivery window?',
                                   'reason':'Check the delivery schedule.', 'purpose':'availability'})
        content = {'facts': [fact, unknown]}
        schema.validate(content)
        if defect == 'unknown_ref':
            fact['start_ref'] = 'not-a-source'
        if defect == 'out_of_range':
            fact['text_end'] = 1800
        if defect == 'reverse_span':
            fact['text_start'], fact['text_end'] = fact['text_end'], fact['text_start']
        if defect == 'missing_endpoint':
            fact['text_end'] = None
        if defect == 'invented_literal':
            fact['literal'] = 'training invented'
        if defect == 'duplicate':
            content['facts'].append(fact | {'label':'Operator training included'})
        if defect == 'reserved_question_flag':
            unknown['question']['deferrable'] = True
        return content, None if defect == 'no_stop' else 'stop'

    case, db, sent = setup(client, monkeypatch, respond)
    base = f'/api/cases/{case}/working-brief'
    seeded = client.patch(base, json={'request_key': 'saved-before-prep', 'expected_draft_version': 1, 'facts': [
        {'key':'saved_product','label':'Already saved','role':'buyer_fact','value':'R6 Scholar','origin':'buyer_statement',
         'sources':[{'kind':'goal','id':case,'passage':'R6 Scholar research robot arms for the University of Dubai lab.'}]}]})
    assert seeded.status_code == 200, seeded.text
    before = client.get(base).json()
    result = prepare(client, case).json()
    after = client.get(base).json()
    assert after['facts'][0] == before['facts'][0]
    if defect is None:
        assert result['status'] == 'succeeded' and len(after['facts']) == 3
        question = after['questions'][0]
        assert question['deferrable'] is True and question['blocks'] == ['check_availability']
    else:
        assert result['status'] == 'fallback'
        assert after['draft_version'] == before['draft_version'] and after['facts'] == before['facts']
        if defect == 'duplicate':
            error = after['preparations'][-1]['error']
            assert error.startswith('Duplicate Brief fact.')
            assert 'Selection 1 "Training" (p4.6 to p4.7)' in error
            assert 'Selection 3 "Operator training included" (p4.6 to p4.7)' in error
    assert len(sent) == 1 and not db.fetch_all('SELECT * FROM outbox')
    assert db.fetch_one('SELECT status FROM budget_reservations')['status'] == ('uncertain' if defect == 'no_stop' else 'settled')


def test_short_brief_rejects_cross_source_ranges_and_keeps_saved_question(client, monkeypatch):
    def respond(packet, schema):
        assert [q['fact_key'] for q in packet['saved_questions']] == ['buyer_date']
        fact = select(packet, 'operator training', 'Training')
        end = next(source['ref'] for source in packet['source_passages'] if source['kind'] == 'statement')
        content = {'facts': [fact | {'end_ref': end}]}
        schema.validate(content)
        return content, 'stop'

    case, db, sent = setup(client, monkeypatch, respond)
    base = f'/api/cases/{case}/working-brief'
    stored = client.patch(base, json={'request_key':'save-date-question','expected_draft_version':1,
        'facts':[{'key':'buyer_date','label':'Delivery date','role':'buyer_unknown','value':None,'state':'unknown',
                  'origin':'buyer_statement','sources':[{'kind':'goal','id':case,'passage':'within 42 calendar days'}]}],
        'questions':[{'fact_key':'buyer_date','text':'When does the delivery window start?',
                      'reason':'Check delivery dates.','blocks':['check_availability'],'deferrable':True}]})
    assert stored.status_code == 200, stored.text
    statement = client.post(base + '/statements', json={'request_key':'second-source',
        'expected_draft_version':2,'message':'Please keep the existing delivery question.'})
    assert statement.status_code == 200, statement.text
    before = client.get(base).json()
    assert prepare(client, case).json()['status'] == 'fallback'
    after = client.get(base).json()
    assert after['facts'] == before['facts'] and after['questions'] == before['questions']
    assert len(sent) == 1 and not db.fetch_all('SELECT * FROM outbox')
