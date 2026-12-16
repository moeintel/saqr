"""Authored counterexamples for the approved integrity repairs, not quality labels."""
from copy import deepcopy

from saqr.storage.database import utc_now
import pytest


def requirement(value=80, **changes):
    return dict(key='capacity', label='Required capacity', value=value,
                value_type='number', mandatory=True, operator='gte', **changes)


def sourcing_case(client, requirements=None):
    repo = client.app.state.repository
    case_id = repo.create_case(
        title='Authored integrity case', description='Synthetic controlled evidence',
        category='test', jurisdiction='UAE', language='en',
        mandate={'allowed_actions': ['compare_offers'], 'purchase_authority': False},
        completion={'minimum_qualified_suppliers': 1, 'minimum_comparable_quotes': 1},
        requirements=requirements or [requirement()], unresolved=[], data_label='development_fixture')
    base = '/api/cases/' + case_id
    supplier = client.post(base + '/suppliers', json={'name': 'Authored supplier'}).json()['id']
    return repo, case_id, base, supplier


def fact(repo, case_id, supplier, value=80, **changes):
    record = dict(
        supplier_id=supplier, claim_key='capacity', claim_type='capability', value=value,
        evidence_status='supported', source_label='Authored source', passage=f'Capacity {value}', observed_at=utc_now(),
        scope='case')
    record.update(changes)
    return repo.add_evidence(case_id, record)


@pytest.mark.parametrize('action', ['qualify', 'compare'])
def test_input_amendment_cannot_certify_an_old_requirement(client, monkeypatch, action):
    repo, case_id, base, supplier = sourcing_case(client)
    fact(repo, case_id, supplier)
    original = repo.requirement_versions
    changed = False

    def interleave(cid):
        nonlocal changed
        rows = original(cid)
        if not changed:
            changed = True
            repo.revise_requirements(case_id, [requirement(160)], None, 'Concurrent buyer amendment', 1)
        return rows

    monkeypatch.setattr(repo, 'requirement_versions', interleave)
    response = client.post(base + '/' + action)
    assert response.status_code == 409, response.text
    assert repo.require_case(case_id)['active_requirement_version'] == 2
    assert not repo.suppliers(case_id)[0]['qualification_checked_at']
    assert repo.database.fetch_one('SELECT count(*) AS n FROM decision_packages WHERE case_id=?', (case_id,))['n'] == 0


def test_package_and_condition_failure_roll_back_together(client, monkeypatch):
    case = client.post('/api/demo').json()
    repo, flow = client.app.state.repository, client.app.state.flow
    before = repo.get_case_view(case['id'])
    original = flow._persist_conditions

    def fail_after_conditions(*args, **kwargs):
        original(*args, **kwargs)
        raise ValueError('Injected failure after writing conditions')

    monkeypatch.setattr(flow, '_persist_conditions', fail_after_conditions)
    response = client.post('/api/cases/' + case['id'] + '/compare')
    assert response.status_code == 409
    after = repo.get_case_view(case['id'])
    for field in ('decision_packages', 'conditions', 'suppliers', 'activity', 'status'):
        assert after[field] == before[field], field


def test_writer_binding_sees_fresh_inputs_and_does_not_own_transaction(repository):
    db = repository.database
    with db.read_snapshot():
        before = db.fetch_one('SELECT count(*) AS n FROM principals')['n']
        with db.transaction() as connection:
            connection.execute("INSERT INTO principals(id,issuer,subject,display_name,status,created_at,updated_at) VALUES ('binding-test','test','test','Test','active','2026','2026')")
            with db.bind_reads(connection):
                assert db.fetch_one('SELECT count(*) AS n FROM principals')['n'] == before + 1
            assert connection.in_transaction
        assert db.fetch_one('SELECT count(*) AS n FROM principals')['n'] == before
    assert db.fetch_one('SELECT count(*) AS n FROM principals')['n'] == before + 1


def structured_offer(quantity=4, clause=None):
    line = f'{quantity} units 100 rate {quantity * 100} total'
    total = f'Grand total {quantity * 100} including tax'
    location = lambda text: {'page': 1, 'excerpt': text}
    text = 'AED\n' + line + '\nTax 0% on subtotal\n' + total
    raw = dict(currency='AED', currency_source=location('AED'),
        lines=[dict(id='item', category='Goods', description='Authored units', quantity=str(quantity),
                    unit='Unit', rate_basis='quantity', unit_rate='100', quoted_total=str(quantity * 100), source=location(line))],
        charges=[dict(kind='tax', description='Tax', percent='0', base='subtotal', base_status='stated', source=location('Tax 0% on subtotal'))],
        quoted_grand_total=str(quantity * 100), quoted_total_basis='including_tax', total_source=location(total), conditions=[])
    if clause:
        text += '\n' + clause
        raw['conditions'] = [dict(kind='validity', text=clause, source=location(clause))]
    return raw, text


def record_offer(repo, cid, sid, raw, text, **terms):
    # Positive publication fixtures retain an actual original, just as uploads
    # do. A standalone caller-entered evidence passage grants no source authority.
    from hashlib import sha256
    from saqr.storage.repository import new_id
    from saqr.storage.database import json_text, utc_now
    from saqr.contracts.roles import OWNERS, VERSION
    doc = new_id('document')
    folder = repo.database.path.parent / 'fixture-documents' / cid
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (doc+'-quotation.txt')
    path.write_text(text)
    repo.database.execute('''INSERT INTO documents
        (id,case_id,filename,media_type,storage_path,sha256,extracted_text,extraction_status,created_at,pages_json,agent,supplier_id,role_contract_version,capability)
        VALUES (?,?,?,?,?,?,?,'extracted',?,?,?,?,?,?)''',
        (doc,cid,'quotation.txt','text/plain',str(path),sha256(path.read_bytes()).hexdigest(),text,utc_now(),
         json_text([{'page':1,'text':text}]),OWNERS['comparison'],sid,VERSION,'comparison'))
    source = repo.add_evidence(cid, dict(supplier_id=sid, document_id=doc, claim_key='quotation', claim_type='commercial_terms',
        value={}, evidence_status='supplier_stated', source_label='Authored offer', passage=text, scope='quotation'))
    return repo.add_quotation(cid, dict(supplier_id=sid, currency='AED', commercial=raw, source_evidence_id=source, **terms))


def test_structured_quantity_is_used_and_conflicting_flat_quantity_is_rejected(client):
    repo, cid, base, sid = sourcing_case(client, [requirement(4, unit='units') | {'key': 'quantity'}])
    raw, text = structured_offer(4)
    record_offer(repo, cid, sid, raw, text)
    result = client.post(base + '/compare').json()
    assert result['status'] == 'decision_ready'
    gate = result['comparison'][0]['gates'][0]
    assert gate['status'] == 'pass' and gate['source_line_ids'] == ['item']
    raw, text = structured_offer(1)
    with pytest.raises(ValueError, match='quantities conflict'):
        record_offer(repo, cid, sid, raw, text, quantity=4)
    assert len(repo.quotations(cid)) == 1


def test_structured_upload_record_path_does_not_need_duplicate_flat_quantity(client):
    from saqr.model_service.service import ReplayModelService
    repo, cid, base, sid = sourcing_case(client, [requirement(4, unit='units') | {'key': 'quantity'}])
    raw, text = structured_offer(4)
    client.app.state.flow.model = ReplayModelService({'commercial_extraction': raw})
    doc = client.post(base + '/documents', params={'agent': 'comparison', 'supplier_id': sid},
                      files={'file': ('authored.txt', text.encode(), 'text/plain')})
    assert doc.status_code == 201, doc.text
    analysis = client.post(base + '/agents/comparison/analyses', json=dict(
        document_id=doc.json()['id'], supplier_id=sid, request_key='authored-quantity'))
    assert analysis.status_code == 201, analysis.text
    saved = client.post(base + '/agent-analyses/' + analysis.json()['id'] + '/record',
                        json={'offer': raw, 'review_note': 'Authored source and quantity checked'})
    assert saved.status_code == 201, saved.text
    assert repo.latest_quotations(cid)[0]['quantity'] is None
    assert saved.json()['case']['latest_decision_package']['comparison'][0]['gates'][0]['status'] == 'pass'


def test_scope_conflict_equivalence_and_explicit_supersession(client):
    repo, cid, base, sid = sourcing_case(client, [requirement(80, unit='kg per desk')])
    aggregate = fact(repo, cid, sid, 80, scope='combined lot of four desks')
    assert client.post(base + '/qualify').json()['assessments'][0]['gates'][0]['status'] == 'unknown'
    def bound(value):
        return dict(value=value, unit='kg per desk', subject_kind='case', subject_ref=sid, case_id=cid, requirement_version=1)
    low = fact(repo, cid, sid, bound(20), supersedes_id=aggregate)
    high = fact(repo, cid, sid, bound(80))
    gate = client.post(base + '/qualify').json()['assessments'][0]['gates'][0]
    assert gate['status'] == 'unknown' and set(gate['evidence_ids']) == {low, high}
    revised = fact(repo, cid, sid, bound(80), supersedes_id=low)
    gate = client.post(base + '/qualify').json()['assessments'][0]['gates'][0]
    assert gate['status'] == 'pass' and set(gate['evidence_ids']) == {high, revised}
    assert len(repo.evidence(cid)) == 4


@pytest.mark.parametrize('clause', ['Valid until 2000-01-01.', 'Valid until 2000-01-01T23:59:59+00:00.', 'Valid for 30 days.'])
def test_expired_or_ambiguous_source_validity_cannot_create_ready(client, clause):
    repo, cid, base, sid = sourcing_case(client)
    fact(repo, cid, sid)
    raw, text = structured_offer(clause=clause)
    record_offer(repo, cid, sid, raw, text)
    result = client.post(base + '/compare').json()
    assert result['status'] == 'incomplete' and not result['comparison'][0]['eligible']
    assert result['comparison'][0]['unknowns']
    assert client.post(base + '/qualify').json()['assessments'][0]['qualification_status'] == 'qualified'


def test_omitting_explicit_validity_clause_fails_source_validation():
    from saqr.contracts.commercial import CommercialOffer
    from saqr.language.extraction.commercial import validate_sources
    raw, text = structured_offer(clause='Valid until 2000-01-01')
    raw['conditions'] = []
    with pytest.raises(ValueError, match='validity clause'):
        validate_sources(CommercialOffer.model_validate(raw), [{'page': 1, 'text': text}])


def test_requirement_expiry_invalidates_stored_results_without_writes(client, monkeypatch):
    from datetime import datetime, timedelta, UTC
    from saqr.domain import validity
    end = validity.clock() + timedelta(minutes=1)
    repo, cid, base, sid = sourcing_case(client, [requirement(valid_until=end.isoformat())])
    fact(repo, cid, sid)
    raw, text = structured_offer()
    record_offer(repo, cid, sid, raw, text)
    assert client.post(base + '/compare').json()['status'] == 'decision_ready'
    class Future(datetime):
        @classmethod
        def now(cls, tz=None):
            return (end + timedelta(seconds=1)).astimezone(tz or UTC)
    monkeypatch.setattr(validity, 'datetime', Future)
    cached = client.get(base).json()
    assert cached['latest_decision_package']['is_stale']
    assert cached['suppliers'][0]['qualification_is_stale']
    assert client.post(base + '/compare').json()['status'] == 'incomplete'


@pytest.mark.parametrize('qualified_min,offer_min,expected', [(2, 1, 'decision_ready'), (1, 2, 'incomplete'), (2, 2, 'incomplete'), (3, 1, 'incomplete')])
def test_independent_completion_minima(client, qualified_min, offer_min, expected):
    repo, cid, base, sid = sourcing_case(client)
    fact(repo, cid, sid)
    other = repo.add_supplier(cid, name='Second authored supplier', website=None)
    fact(repo, cid, other)
    raw, text = structured_offer()
    record_offer(repo, cid, sid, raw, text)
    case = repo.require_case(cid)
    repo.revise_authority(cid, case['mandate'], dict(minimum_qualified_suppliers=qualified_min,
        minimum_comparable_quotes=offer_min), 'Distinct buyer completion targets', 1)
    result = client.post(base + '/compare').json()
    assert result['status'] == expected
    assert result['completion']['qualified_supplier_count'] == 2
    assert result['completion']['comparable_offer_count'] == 1
    assert repo.get_case_view(cid)['latest_decision_package']['recommendation']['completion'] == result['completion']


@pytest.mark.parametrize('action', ['qualify', 'compare'])
@pytest.mark.parametrize('mutation', ['source', 'stop', 'drain', 'expiry'])
def test_material_change_after_capture_cannot_publish(client, monkeypatch, action, mutation):
    from datetime import datetime, timedelta, UTC
    from saqr.domain import validity
    end = validity.clock() + timedelta(minutes=1)
    repo, cid, base, sid = sourcing_case(client, [requirement(valid_until=end.isoformat())])
    evidence_id = fact(repo, cid, sid)
    flow = client.app.state.flow
    original = flow._evaluation_inputs
    def change(cid):
        snapshot = original(cid)
        if mutation == 'source':
            fact(repo, cid, sid, 0, supersedes_id=evidence_id)
        elif mutation == 'stop':
            repo.stop_case(cid, 'Buyer stopped during authored evaluation')
        elif mutation == 'drain':
            repo.database.execute("UPDATE runtime_control SET state='draining',version=version+1 WHERE id=1")
        else:
            class Future(datetime):
                @classmethod
                def now(cls, tz=None):
                    return (end + timedelta(seconds=1)).astimezone(tz or UTC)
            monkeypatch.setattr(validity, 'datetime', Future)
        return snapshot
    # Materialize the native control row before the deterministic interleaving.
    from saqr.controls.operations import RuntimeControl
    RuntimeControl(repo.database).control()
    monkeypatch.setattr(flow, '_evaluation_inputs', change)
    result = client.post(base + '/' + action)
    assert result.status_code == (503 if mutation == 'drain' and action == 'qualify' else 409), result.text
    assert not repo.suppliers(cid)[0]['qualification_checked_at']
    assert repo.database.fetch_one('SELECT count(*) AS n FROM decision_packages WHERE case_id=?', (cid,))['n'] == 0


def test_current_offer_fact_cannot_overrule_source_quantity(client):
    repo, cid, base, sid = sourcing_case(client, [requirement(4, unit='unit') | {'key': 'quantity'}])
    raw, text = structured_offer(4)
    quote_id, _ = record_offer(repo, cid, sid, raw, text)
    evidence_id = fact(repo, cid, sid, dict(value=8, unit='units', subject_kind='offer', subject_ref=quote_id,
        case_id=cid, requirement_version=1), claim_key='quantity', scope='offer:' + quote_id)
    result = client.post(base + '/compare').json()
    gate = result['comparison'][0]['gates'][0]
    assert gate['status'] == 'unknown' and evidence_id in gate['evidence_ids']
    assert len(gate['evidence_ids']) == 2 and result['status'] == 'incomplete'


def test_legacy_contradictory_quantity_is_retained_but_cannot_qualify(client):
    repo, cid, base, sid = sourcing_case(client, [requirement(4, unit='unit') | {'key': 'quantity'}])
    raw, text = structured_offer(1)
    ident, _ = record_offer(repo, cid, sid, raw, text)
    # Emulate an old database containing the contradiction; no migration repairs it.
    repo.database.execute('UPDATE quotations SET quantity=4 WHERE id=?', (ident,))
    result = client.post(base + '/compare').json()
    assert result['status'] == 'incomplete'
    assert result['comparison'][0]['gates'][0]['status'] == 'unknown'
    assert repo.latest_quotations(cid)[0]['quantity'] == 4


def test_recorded_offer_survives_blocked_automatic_comparison_once(client, monkeypatch):
    from saqr.model_service.service import ReplayModelService
    repo, cid, base, sid = sourcing_case(client)
    raw, text = structured_offer()
    client.app.state.flow.model = ReplayModelService({'commercial_extraction': raw})
    doc = client.post(base + '/documents', params={'agent': 'comparison', 'supplier_id': sid},
                      files={'file': ('authored.txt', text.encode(), 'text/plain')}).json()
    analysis = client.post(base + '/agents/comparison/analyses', json=dict(
        document_id=doc['id'], supplier_id=sid, request_key='authored-save-once')).json()
    def blocked(*args, **kwargs):
        raise ValueError('Case changed while evaluating; check again')
    monkeypatch.setattr(client.app.state.flow, 'compare_case', blocked)
    saved = client.post(base + '/agent-analyses/' + analysis['id'] + '/record',
                        json={'offer': raw, 'review_note': 'Authored source and terms checked'})
    assert saved.status_code == 201, saved.text
    assert saved.json()['comparison_refresh']['status'] == 'needs_refresh'
    assert len(repo.quotations(cid)) == 1
