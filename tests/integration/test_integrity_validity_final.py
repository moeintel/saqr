"""Whole validity clauses must establish expiry, not just contain a date."""
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from saqr.domain.validity import quotation_validity
from test_integrity_remediation import requirement, sourcing_case, structured_offer, record_offer


@pytest.mark.parametrize('clause', [
    'Valid for 30 days from 2099-12-01 UTC.',
    'Offer valid from 2099-12-01 UTC.',
    'Valid for 30 days from 2026-10-15 UTC.',
    'Expiry 30 days from 2099-12-01 UTC.',
    'Issued 2099-12-01 UTC; expiry awaiting confirmation.',
])
def test_start_and_relative_dates_do_not_invent_expiry(client, clause):
    repo, cid, base, sid = sourcing_case(client, [requirement(4, unit='units') | {'key': 'quantity'}])
    raw, text = structured_offer(4, clause=clause)
    record_offer(repo, cid, sid, raw, text)
    result = client.post(base + '/compare')
    assert result.status_code == 200
    row = result.json()['comparison'][0]
    assert result.json()['status'] == 'incomplete' and not row['eligible']
    assert row['commercial']['validity']['status'] == 'unresolved'
    assert row['commercial']['validity']['effective_valid_until'] is None
    assert row['gates'][0]['status'] == 'unknown'
    assert client.post(base + '/qualify').json()['assessments'][0]['qualification_status'] == 'unknown'
    assert repo.latest_quotations(cid)[0]['commercial']['conditions'][0]['text'] == clause
    assert repo.database.fetch_one('SELECT COUNT(*) AS n FROM model_calls')['n'] == 0


def test_a_start_validity_clause_cannot_be_omitted():
    from saqr.contracts.commercial import CommercialOffer
    from saqr.language.extraction.commercial import validate_sources, extract_table_offer
    clause = 'Offer valid from 2099-12-01 UTC.'
    raw, text = structured_offer(4, clause=clause)
    raw['conditions'] = []
    with pytest.raises(ValueError, match='validity clause'):
        validate_sources(CommercialOffer.model_validate(raw), [{'page': 1, 'text': text}])
    assert any(c.kind == 'validity' and c.text == clause
               for c in extract_table_offer([{'page': 1, 'text': text}]).conditions)


@pytest.mark.parametrize('wording', ['Valid until', 'Valid through', 'Offer expires on',
                                    'Quotation expires at', 'Expiry date:', 'Validity until'])
def test_explicit_expiry_wording_stays_supported(wording):
    quote = {'commercial': {'conditions': [{'kind': 'validity', 'text': wording + ' 2099-12-01 UTC.'}]}}
    result = quotation_validity(quote, as_of=datetime(2026, 11, 1, tzinfo=UTC))
    assert result['status'] == 'valid'
    assert result['effective_valid_until'] == '2099-12-02T00:00:00+00:00'


@pytest.mark.parametrize('offset', ['+0400', '+04:00'])
def test_all_explicit_timestamp_offsets_participate_in_conflict_checks(client, offset):
    repo, cid, base, sid = sourcing_case(client, [requirement(4, unit='units') | {'key': 'quantity'}])
    raw, text = structured_offer(4, clause=f'Valid until 2099-11-01T20:00:00{offset} UTC.')
    record_offer(repo, cid, sid, raw, text)
    response = client.post(base + '/compare')
    assert response.status_code == 200
    row = response.json()['comparison'][0]
    assert response.json()['status'] == 'incomplete' and not row['eligible']
    assert row['commercial']['validity']['status'] == 'unresolved'
    assert 'conflict' in row['commercial']['validity']['reason']


@pytest.mark.parametrize('term', [
    '2099-11-01T20:00:00+0400junk UTC',
    '2099-11-01T20:00:00+04 UTC',
    '2099-11-01T20:00:00+04:99 UTC',
    '2099-11-01 20:00:00+invalid UTC',
    '2099-11-01+0400 UTC',
    '2099-11-01T20:00:00Zextra UTC',
])
def test_partial_date_or_offset_prefix_never_grants_validity(term):
    quote = {'commercial': {'conditions': [{'kind': 'validity', 'text': 'Valid until ' + term + '.'}]}}
    value = quotation_validity(quote, as_of=datetime(2026, 11, 1, tzinfo=UTC))
    assert value['status'] == 'unresolved' and value['effective_valid_until'] is None


@pytest.mark.parametrize('term', [
    '2026-11-01T20:00:00+0400',
    '2026-11-01T20:00:00+04:00',
    '2026-11-01 20:00:00+0400 Asia/Dubai',
    '2026-11-01T20:00:00+0400 UTC+04:00',
])
def test_complete_equivalent_timestamps_keep_exact_expiry(term):
    quote = {'commercial': {'conditions': [{'kind': 'validity', 'text': 'Valid until ' + term + '.'}]}}
    end = datetime(2026, 11, 1, 16, tzinfo=UTC)
    at_end = quotation_validity(quote, as_of=end)
    assert at_end['status'] == 'valid' and at_end['effective_valid_until'] == end.isoformat()
    assert quotation_validity(quote, as_of=end + timedelta(microseconds=1))['status'] == 'expired'


def test_basic_offset_expires_saved_results_without_source_writes(client, monkeypatch):
    from saqr.domain import validity
    end = validity.clock().replace(microsecond=0) + timedelta(minutes=1)
    source_time = end.astimezone(ZoneInfo('Asia/Dubai')).strftime('%Y-%m-%dT%H:%M:%S%z')
    repo, cid, base, sid = sourcing_case(client, [requirement(4, unit='units') | {'key': 'quantity'}])
    raw, text = structured_offer(4, clause='Valid until ' + source_time + '.')
    record_offer(repo, cid, sid, raw, text)
    assert client.post(base + '/compare').json()['status'] == 'decision_ready'
    saved = repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?', (cid,))
    class Future(datetime):
        @classmethod
        def now(cls, tz=None):
            return (end + timedelta(seconds=1)).astimezone(tz or UTC)
    monkeypatch.setattr(validity, 'datetime', Future)
    view = client.get(base).json()
    assert view['latest_decision_package']['is_stale']
    assert view['suppliers'][0]['qualification_is_stale']
    assert repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?', (cid,)) == saved
    assert client.post(base + '/compare').json()['status'] == 'incomplete'


def test_preceding_controls_revision_stays_historical(client, monkeypatch):
    from saqr.storage import repository as storage
    repo, cid, base, sid = sourcing_case(client, [requirement(4, unit='units') | {'key': 'quantity'}])
    raw, text = structured_offer(4, clause='Valid until 2099-12-01 UTC.')
    record_offer(repo, cid, sid, raw, text)
    original = storage.json_digest
    def old_revision(value):
        if isinstance(value, dict) and 'commercial_controls_revision' in value:
            value = {**value, 'commercial_controls_revision': '2026-11-01-source-bound-current-results-r2'}
        return original(value)
    with monkeypatch.context() as context:
        context.setattr(storage, 'json_digest', old_revision)
        assert client.post(base + '/compare').json()['status'] == 'decision_ready'
    saved = repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?', (cid,))
    view = client.get(base).json()
    assert view['latest_decision_package']['is_stale']
    assert view['suppliers'][0]['qualification_is_stale']
    assert repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?', (cid,)) == saved
