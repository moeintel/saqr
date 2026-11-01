"""Failure probes use isolated cases and synthetic supplier evidence."""
import pytest
import io
import zipfile


def test_conflicting_active_evidence_stays_unknown_even_in_the_same_second(client):
    case = client.post('/api/demo').json()
    base = f"/api/cases/{case['id']}"
    supplier = case['suppliers'][1]['id']
    requirements = case['requirements']['requirements'] + [
        {'key': 'licence', 'label': 'Required licence', 'value': True, 'mandatory': True, 'operator': 'true'},
    ]
    client.put(base + '/requirements', json={'requirements': requirements, 'correction_note': 'Require a supported licence'})
    for answer in [True, False]:
        response = client.post(base + '/evidence', json={
            'supplier_id': supplier, 'claim_key': 'licence', 'claim_type': 'licence',
            'value': answer, 'evidence_status': 'supported', 'source_label': 'Synthetic licence source', 'passage': str(answer),
        })
        assert response.status_code == 201
    # Force identical timestamps so the regression is independent of machine speed.
    client.app.state.repository.database.execute(
        "UPDATE evidence SET created_at='2026-10-09T00:00:00+00:00' WHERE case_id=? AND claim_key='licence'", (case['id'],),
    )
    evidence = [r for r in client.get(base).json()['evidence'] if r['claim_key'] == 'licence']
    assert [r['value'] for r in evidence] == [False, True]
    row = next(r for r in client.post(base + '/compare').json()['comparison'] if r['supplier_id'] == supplier)
    assert row['gates'][-1]['status'] == 'unknown'
    assert 'conflict' in row['gates'][-1]['explanation']
    assert len(row['gates'][-1]['evidence_ids']) == 2
    assert not row['eligible']


def test_open_buyer_question_prevents_a_ready_package(client):
    case = client.post('/api/demo').json(); base = f"/api/cases/{case['id']}"
    client.put(base + '/requirements', json={
        'requirements': case['requirements']['requirements'],
        'unresolved_questions': ['Confirm which event date is correct.'], 'correction_note': 'Buyer date remains unresolved',
    })
    decision = client.post(base + '/compare').json()
    assert decision['status'] == 'incomplete'
    assert decision['recommendation']['supplier_id'] is None
    assert all(not row['eligible'] for row in decision['comparison'])


def test_unreviewed_reply_blocks_its_supplier_and_review_invalidates_package(client):
    case = client.post('/api/demo').json(); base = f"/api/cases/{case['id']}"
    supplier = case['suppliers'][1]['id']
    client.post(base + '/events', json={
        'event_id': 'price-withdrawal', 'event_type': 'supplier_reply',
        'payload': {'supplier_id': supplier, 'body': 'The previous price is withdrawn. Review the revised terms.'},
    })
    decision = client.post(base + '/compare').json()
    assert decision['status'] == 'incomplete'
    blocked = next(row for row in decision['comparison'] if row['supplier_id'] == supplier)
    assert not blocked['eligible']
    assert any('reply needs buyer review' in unknown for unknown in blocked['unknowns'])
    before = client.get(base).json()
    message = next(m for m in before['messages'] if m['status'] == 'needs_review')
    reviewed = client.post(base + f"/messages/{message['id']}/review", json={
        'note': 'Read the reply; buyer must separately record any revised quotation.',
    })
    assert reviewed.status_code == 200
    after = reviewed.json()
    assert after['context_fingerprint'] != before['context_fingerprint']
    assert after['latest_decision_package']['is_stale']


@pytest.mark.parametrize('currency', ['$$$', 'a1d', 'ßßß'])
def test_malformed_currency_cannot_enter_a_quotation(client, currency):
    case = client.post('/api/demo').json(); base = f"/api/cases/{case['id']}"
    supplier = case['suppliers'][0]['id']
    source = next(e['id'] for e in case['evidence'] if e['supplier_id'] == supplier)
    response = client.post(base + '/quotations', json={'supplier_id': supplier, 'currency': currency, 'source_evidence_id': source})
    assert response.status_code == 422
    assert len(client.get(base).json()['quotations']) == 5


def test_flat_quotes_remain_goods_and_currency_is_normalized(client):
    case = client.post('/api/demo').json(); base = f"/api/cases/{case['id']}"
    # The reviewed Supplier B fixture has full terms; the remaining quotes are flat.
    assert sum(q['commercial'] is None for q in case['quotations']) == 4
    supplier = case['suppliers'][0]['id']
    source = next(e['id'] for e in case['evidence'] if e['supplier_id'] == supplier)
    result = client.post(base + '/quotations', json={'supplier_id': supplier, 'currency': 'aed', 'source_evidence_id': source})
    assert result.status_code == 201
    saved = next(q for q in result.json()['case']['quotations'] if q['id'] == result.json()['id'])
    assert saved['currency'] == 'AED'
    assert saved['commercial'] is None


def test_comparison_obeys_the_current_buyer_mandate(client):
    case = client.post('/api/demo').json(); base = f"/api/cases/{case['id']}"
    response = client.put(base + '/authority', json={
        'mandate': {**case['mandate'], 'allowed_actions': []}, 'completion': case['completion'],
        'reason': 'Pause all delegated actions', 'expected_version': case['active_authority_version'],
    })
    assert response.status_code == 200
    assert client.post(base + '/compare').status_code == 403
    assert len(client.get(base).json()['decision_packages']) == 1


def test_document_cannot_be_used_as_evidence_for_another_supplier(client):
    case = client.post('/api/demo').json(); base = f"/api/cases/{case['id']}"
    owner, other = [s['id'] for s in case['suppliers'][:2]]
    doc = client.post(base + '/documents', params={'supplier_id': owner}, files={'file': ('terms.txt', b'Owner terms', 'text/plain')}).json()
    response = client.post(base + '/evidence', json={
        'supplier_id': other, 'document_id': doc['id'], 'claim_key': 'licence', 'claim_type': 'licence',
        'value': True, 'evidence_status': 'supported', 'source_label': 'Wrong owner', 'passage': 'Owner terms',
    })
    assert response.status_code == 403
    assert len(client.get(base).json()['evidence']) == 8


@pytest.mark.parametrize('extension', ['docx', 'xlsx'])
def test_incomplete_office_archive_is_retained_as_unreadable(client, extension):
    case = client.post('/api/demo').json(); base = f"/api/cases/{case['id']}"
    data = io.BytesIO()
    with zipfile.ZipFile(data, 'w') as archive:
        archive.writestr('unrelated.xml', '<example/>')
    response = client.post(base + '/documents', files={'file': (f'broken.{extension}', data.getvalue(), 'application/octet-stream')})
    assert response.status_code == 201
    assert response.json()['extraction_status'].startswith('unreadable:')
    assert client.get(base + '/documents/' + response.json()['id']).json()['pages'] == []


def test_qualification_does_not_require_a_complete_commercial_total(client):
    case = client.post('/api/demo').json(); base = f"/api/cases/{case['id']}"
    # Supplier C passes the three mandatory gates but delivery charge is missing.
    supplier = case['suppliers'][2]['id']
    client.post(base + '/compare')
    view = client.get(base).json()
    assert next(s for s in view['suppliers'] if s['id'] == supplier)['qualification_status'] == 'qualified'
    assert not next(r for r in view['latest_decision_package']['comparison'] if r['supplier_id'] == supplier)['eligible']


@pytest.mark.parametrize('status,expiry', [('superseded', None), ('contradicted', None), ('supported', '2020-01-01T00:00:00+00:00')])
def test_invalidated_quotation_source_cannot_support_a_recommendation(client, status, expiry):
    case = client.post('/api/demo').json(); base = f"/api/cases/{case['id']}"
    supplier = case['suppliers'][1]['id']
    quote = next(q for q in case['quotations'] if q['supplier_id'] == supplier and q['revision'] == 2)
    client.app.state.repository.database.execute(
        'UPDATE evidence SET evidence_status=?,valid_until=? WHERE id=?', (status, expiry, quote['source_evidence_id']),
    )
    row = next(r for r in client.post(base + '/compare').json()['comparison'] if r['supplier_id'] == supplier)
    assert not row['eligible']
    assert any('Quotation source' in u for u in row['unknowns'])
    assert next(g for g in row['gates'] if g['key'] == 'lead_time_days')['status'] == 'unknown'
    assert next(g for g in row['gates'] if g['key'] == 'lead_time_days')['evidence_id'] == quote['source_evidence_id']


def test_saved_package_from_older_controls_requires_refresh(client):
    case = client.post('/api/demo').json(); base = f"/api/cases/{case['id']}"
    repository = client.app.state.repository
    repository.database.execute('UPDATE decision_packages SET context_fingerprint=? WHERE case_id=?', ('older-commercial-controls', case['id']))
    assert client.get(base).json()['latest_decision_package']['is_stale']
    assert client.post(base + '/compare').status_code == 200
    assert not client.get(base).json()['latest_decision_package']['is_stale']


def test_legacy_quotation_without_source_stays_on_hold(client):
    case = client.post('/api/demo').json(); base = f"/api/cases/{case['id']}"
    supplier = case['suppliers'][1]['id']
    quote = next(q for q in case['quotations'] if q['supplier_id'] == supplier and q['revision'] == 2)
    # A legacy row can exist even though the current quotation API requires a link.
    client.app.state.repository.database.execute(
        'UPDATE quotations SET source_evidence_id=NULL WHERE id=?', (quote['id'],),
    )
    decision = client.post(base + '/compare').json()
    row = next(r for r in decision['comparison'] if r['supplier_id'] == supplier)
    assert row['eligible'] is False
    assert row['commercial_action'] == 'HOLD'
    assert any('Quotation source' in unknown for unknown in row['unknowns'])
    assert next(g for g in row['gates'] if g['key'] == 'lead_time_days')['status'] == 'unknown'
    assert decision['recommendation']['supplier_id'] is None
