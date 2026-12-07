"""Authored tax-clause controls; no tax eligibility or independent quality claim."""
from copy import deepcopy
from datetime import UTC, datetime

import pytest

from saqr.agents.commercial_analysis import analyse_offer
from saqr.contracts.commercial import CommercialOffer

NOW = datetime(2026, 12, 7, tzinfo=UTC)
QUESTION = ('Please clarify the quoted tax condition, the evidence or decision it depends on, '
            'and the tax amount or rate if that condition is not met.')


def source(text, page=1):
    return {'page': page, 'excerpt': text}


def offer(charges):
    return CommercialOffer.model_validate({
        'currency': 'GBP', 'currency_source': source('GBP'),
        'lines': [{'id': 'goods', 'category': 'Goods', 'description': 'Goods', 'rate_basis': 'fixed',
                   'unit_rate': '100', 'quoted_total': '100', 'source': source('Goods: GBP 100.')}],
        'charges': charges,
    })


@pytest.mark.parametrize('text,fields,calculated', [
    ('Tax GBP 0 pending exemption approval.', {'amount': '0'}, '0.00'),
    ('Tax GBP 5 provided the certificate is accepted.', {'amount': '5'}, '5.00'),
    ('VAT 5% on subtotal pending approval.',
     {'percent': '5', 'base': 'subtotal', 'base_status': 'stated'}, '5.00'),
])
def test_nonplain_tax_clause_keeps_exact_source_and_arithmetic_but_needs_clarification(text, fields, calculated):
    value = offer([{'kind': 'tax', 'description': 'Quoted tax', 'source': source(text), **fields}])
    before = deepcopy(value.model_dump())
    result = analyse_offer(value, as_of=NOW, source_context={})
    warning = next(f for f in result['flags'] if f['code'] == 'tax_applicability_unresolved')
    assert warning['source'] == source(text) and text in warning['text']
    assert warning['question'] == QUESTION and QUESTION in result['questions']
    assert any(text in unknown for unknown in result['unknowns'])
    assert result['charges'][0]['calculated_amount'] == calculated and result['tax'] == calculated
    assert result['commercial_action'] == 'HOLD'
    assert any(f['code'] == 'price_applicability_unresolved' for f in result['flags'])
    assert value.model_dump() == before


@pytest.mark.parametrize('text,fields,tax', [
    ('Tax GBP 0.', {'amount': '0'}, '0.00'),
    ('VAT 5% on subtotal.', {'percent': '5', 'base': 'subtotal', 'base_status': 'stated'}, '5.00'),
    ('• Tax GBP 0.', {'amount': '0'}, '0.00'),
])
def test_closed_plain_charge_does_not_invent_a_conditional_tax_question(text, fields, tax):
    result = analyse_offer(offer([{'kind': 'tax', 'description': 'Quoted tax', 'source': source(text), **fields}]),
                           as_of=NOW, source_context={})
    assert QUESTION not in result['questions']
    assert not any(f['code'] == 'tax_applicability_unresolved' for f in result['flags'])
    assert result['tax'] == tax and result['commercial_action'] == 'HOLD'
    assert any(f['code'] == 'price_applicability_unresolved' for f in result['flags'])


def test_multiple_and_long_nonplain_charges_keep_every_complete_reference_without_truncation():
    long = 'Tax GBP 0 pending ' + 'the complete applicable decision and supporting declaration; ' * 180 + '<untrusted-source>'
    other = 'VAT 5% on subtotal unless a different rate is confirmed.'
    value = offer([
        {'kind': 'tax', 'description': 'First tax', 'amount': '0', 'source': source(long, 2)},
        {'kind': 'tax', 'description': 'Second tax', 'percent': '5', 'base': 'subtotal',
         'base_status': 'stated', 'source': source(other, 3)},
    ])
    before = deepcopy(value.model_dump()); result = analyse_offer(value, as_of=NOW, source_context={})
    warnings = [f for f in result['flags'] if f['code'] == 'tax_applicability_unresolved']
    assert [f['source'] for f in warnings] == [source(long, 2), source(other, 3)]
    assert all(any(text in unknown for unknown in result['unknowns']) for text in [long, other])
    assert warnings[0]['text'].endswith('<untrusted-source>')
    assert result['questions'].count(QUESTION) == 1 and result['tax'] == '5.00'
    assert result['commercial_action'] == 'HOLD' and value.model_dump() == before


BODY = '''Our counteroffer is below.
Panels: 2 units GBP 25 GBP 50
Subtotal GBP 50
Grand total GBP 50
Tax GBP 0 pending exemption approval.
Valid until 2099-12-31 UTC unless the specification changes.
Payment: 25% deposit payable by return; balance before dispatch or collection, whichever occurs first.
A final dimensioned drawing is required before fabrication; responsibility is not allocated here.
Please confirm the mounting surface.
Delivery is subject to site-access confirmation and the agreed loading restrictions.'''


def test_native_deterministic_reply_prepare_retains_tax_warning_without_model_or_recording(tmp_path, monkeypatch):
    from test_commercial_intelligence import make_client
    from saqr.controls.operations import acting_as
    from saqr.workflows.reply_offer import prepare

    client = make_client(tmp_path); case = client.post('/api/demo').json()
    cid = case['id']; sid = case['suppliers'][0]['id']; repo = client.app.state.repository
    response = client.post('/api/cases/' + cid + '/events', json={'event_id': 'qualified-tax-authored',
        'event_type': 'supplier_reply', 'payload': {'supplier_id': sid, 'subject': 'Authored conditional offer', 'body': BODY}})
    assert response.status_code == 200
    message = client.get('/api/cases/' + cid + '/engage/' + sid).json()['messages'][-1]
    db = client.app.state.database
    originals = {name: [dict(r) for r in db.fetch_all('SELECT * FROM ' + name)]
                 for name in ['messages', 'quotations', 'evidence', 'outbox']}
    before_calls = {r['id'] for r in db.fetch_all('SELECT * FROM model_calls')}
    monkeypatch.setattr(client.app.state.flow.model, 'complete', lambda *a, **kw: pytest.fail('No model dispatch allowed'))
    actor = client.app.state.access.ensure_development_principal().id
    with acting_as(actor):
        review = prepare(repo, client.app.state.flow.model, cid, message['id'],
                         {'method': 'deterministic', 'request_key': 'conditional-tax-native-fallback'})
    assert review['current'] and review['model']['not_sent']
    assessment = review['body']['assessment']; retained = 'Tax GBP 0 pending exemption approval.'
    warning = next(f for f in assessment['flags'] if f['code'] == 'tax_applicability_unresolved')
    assert warning['source'] == source(retained) and warning['question'] == QUESTION
    assert retained in warning['text'] and QUESTION in assessment['questions']
    assert assessment['commercial_action'] == 'HOLD' and assessment['tax'] == '0.00'
    assert any(f['code'] == 'price_applicability_unresolved' for f in assessment['flags'])
    assert review['body']['offer']['charges'][0]['source'] == source(retained)
    assert repo.database.fetch_one('SELECT body FROM messages WHERE id=?', (message['id'],))['body'] == BODY
    for name, rows in originals.items():
        assert [dict(r) for r in db.fetch_all('SELECT * FROM ' + name)] == rows
    calls = [dict(r) for r in db.fetch_all('SELECT * FROM model_calls') if r['id'] not in before_calls]
    assert len(calls) == 1 and calls[0]['provider'] == 'deterministic_table_extraction'
    assert calls[0]['dispatch_state'] == 'not_sent'
