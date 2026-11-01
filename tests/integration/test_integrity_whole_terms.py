"""Source-backed counterexamples: preserve complete terms and price fields."""
from copy import deepcopy
from datetime import UTC, datetime

import pytest

from saqr.contracts.commercial import CommercialOffer
from saqr.domain.validity import quotation_validity
from saqr.language.extraction.commercial import validate_sources, extract_table_offer
from saqr.storage.database import json_text
from test_integrity_remediation import requirement, sourcing_case, structured_offer, record_offer, fact


@pytest.mark.parametrize('clause', [
    'Not valid until 2099-12-01 UTC.',
    'This offer is not valid until 2099-12-01 UTC.',
    'Valid until 2099-12-01 UTC only if the deposit is received.',
    'Valid until 2099-12-01 UTC unless withdrawn earlier.',
    'Valid until 2099-12-01 UTC subject to confirmation.',
    'Valid until 2099-12-01 UTC at the earliest.',
    'Valid until 2099-12-01 UTC or 10 days after issue, whichever is earlier.',
    'Valid until 2099-12-01 UTC PST.',
    'Valid until 2099-12-01, 12:00 UTC.',
    'Valid until 2099-12-01 UTC. Confirmation is required.',
])
def test_unparsed_parts_of_a_validity_clause_cannot_create_ready(client, clause):
    repo, cid, base, sid = sourcing_case(client, [requirement(4, unit='units') | {'key': 'quantity'}])
    raw, text = structured_offer(clause=clause)
    record_offer(repo, cid, sid, raw, text)
    response = client.post(base + '/compare')
    assert response.status_code == 200
    result = response.json()
    assert result['status'] == 'incomplete' and not result['comparison'][0]['eligible']
    assert result['comparison'][0]['commercial']['validity']['status'] == 'unresolved'
    assert result['comparison'][0]['commercial']['validity']['effective_valid_until'] is None
    assert client.post(base + '/qualify').json()['assessments'][0]['qualification_status'] == 'unknown'
    assert repo.latest_quotations(cid)[0]['commercial']['conditions'][0]['text'] == clause
    assert repo.database.fetch_one('SELECT COUNT(*) AS n FROM model_calls')['n'] == 0


@pytest.mark.parametrize('prefix', ['Terms | Not ', 'Not ', 'Only after approval: '])
def test_full_source_clause_retention_includes_its_qualifying_prefix(prefix):
    clause = prefix + 'valid until 2099-12-01 UTC.'
    raw, text = structured_offer(clause=clause)
    truncated = 'valid until 2099-12-01 UTC.'
    raw['conditions'][0].update(text=truncated, source={'page': 1, 'excerpt': truncated})
    with pytest.raises(ValueError, match='validity clause'):
        validate_sources(CommercialOffer.model_validate(raw), [{'page': 1, 'text': text}])
    assert any(condition.text == clause for condition in extract_table_offer([{'page': 1, 'text': text}]).conditions)


@pytest.mark.parametrize('clause', [
    'Valid until 2099-12-01 UTC.',
    '- Valid until 2099-12-01 UTC.',
    'This offer is valid until 2099-12-01 UTC.',
    'The quotation expires on 2099-12-01 UTC.',
    'Offer expires at 2099-12-01T12:00:00Z.',
    'Expiry date: 2099-12-01 (Asia/Dubai).',
    'Valid until 2099-12-01T12:00:00+0400 UTC+04:00 Asia/Dubai.',
])
def test_complete_unconditional_expiry_neighbors_still_work(clause):
    value = quotation_validity({'commercial': {'conditions': [{'kind': 'validity', 'text': clause}]}},
                               as_of=datetime(2026, 11, 1, tzinfo=UTC))
    assert value['status'] == 'valid' and value['effective_valid_until']


@pytest.mark.parametrize('mutation', ['missing_unit', 'fixed_rate', 'missing_total', 'missing_quantity', 'wrong_rate'])
def test_plain_source_fields_cannot_be_dropped_or_reassigned(client, mutation):
    repo, cid, base, sid = sourcing_case(client)
    fact(repo, cid, sid)  # Supplier suitability does not prove a price interpretation.
    raw, text = structured_offer()
    qid, _ = record_offer(repo, cid, sid, raw, text)
    assert client.post(base + '/compare').json()['status'] == 'decision_ready'
    bad = deepcopy(raw)
    line = bad['lines'][0]
    if mutation == 'missing_unit': line['unit'] = None
    elif mutation == 'fixed_rate':
        line.update(quantity=None, unit=None, rate_basis='fixed', quoted_total='100')
        bad.update(quoted_grand_total=None, total_source=None)
    elif mutation == 'missing_total': bad.update(quoted_grand_total=None, total_source=None)
    elif mutation == 'missing_quantity': line['quantity'] = None
    else: line['unit_rate'] = '400'
    with pytest.raises(ValueError):
        record_offer(repo, cid, sid, bad, text)
    # An old malformed extraction remains readable, but revalidation must hold it.
    repo.database.execute('UPDATE quotations SET commercial_json=? WHERE id=?', (json_text(bad), qid))
    saved = repo.database.fetch_one('SELECT commercial_json FROM quotations WHERE id=?', (qid,))
    response = client.post(base + '/compare')
    assert response.status_code == 200
    result = response.json()
    assert result['status'] == 'incomplete' and not result['comparison'][0]['eligible']
    assert any('retained source fields' in reason for reason in result['comparison'][0]['unknowns'])
    assert repo.database.fetch_one('SELECT commercial_json FROM quotations WHERE id=?', (qid,)) == saved
    assert repo.database.fetch_one('SELECT COUNT(*) AS n FROM model_calls')['n'] == 0


def test_r3_verdicts_remain_historical_after_whole_term_correction(client, monkeypatch):
    from saqr.storage import repository as storage
    repo, cid, base, sid = sourcing_case(client)
    fact(repo, cid, sid)
    raw, text = structured_offer()
    record_offer(repo, cid, sid, raw, text)
    original = storage.json_digest
    def preceding(value):
        if isinstance(value, dict) and 'commercial_controls_revision' in value:
            value = {**value, 'commercial_controls_revision': '2026-11-01-source-bound-current-results-r3'}
        return original(value)
    with monkeypatch.context() as change:
        change.setattr(storage, 'json_digest', preceding)
        assert client.post(base + '/compare').json()['status'] == 'decision_ready'
    saved = repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?', (cid,))
    view = client.get(base).json()
    assert view['latest_decision_package']['is_stale'] and view['suppliers'][0]['qualification_is_stale']
    assert repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?', (cid,)) == saved
