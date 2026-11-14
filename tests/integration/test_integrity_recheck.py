"""Second-pass counterexamples; authored fixtures, not research evidence."""
from datetime import UTC, datetime, timedelta

import pytest

from saqr.agents.commercial_ranking import preference_scores
from saqr.agents.qualification import evidence_gates
from saqr.domain.validity import quotation_validity
from test_integrity_remediation import fact, record_offer, requirement, sourcing_case, structured_offer


@pytest.mark.parametrize('expiry', ['expired', 'ambiguous', 'source', 'current'])
def test_offer_bound_noncommercial_facts_share_offer_currentness(client, expiry):
    repo, cid, base, sid = sourcing_case(client)
    raw, text = structured_offer(clause='Valid for 30 days.' if expiry == 'ambiguous' else None)
    qid, _ = record_offer(repo, cid, sid, raw, text,
        valid_until='2000-01-01T00:00:00+00:00' if expiry == 'expired' else None)
    eid = fact(repo, cid, sid, dict(value=80, subject_kind='offer', subject_ref=qid,
        case_id=cid, requirement_version=1), scope='offer:' + qid)
    if expiry == 'source':
        source = repo.latest_quotations(cid)[0]['source_evidence_id']
        with repo.database.transaction() as connection:
            connection.execute("UPDATE evidence SET valid_until='2000-01-01T00:00:00+00:00' WHERE id=?", (source,))
    assessed = client.post(base + '/qualify')
    assert assessed.status_code == 200, assessed.text
    gate = assessed.json()['assessments'][0]['gates'][0]
    expected = 'pass' if expiry == 'current' else 'unknown'
    assert gate['status'] == expected
    assert gate['evidence_ids'] == [eid]
    preferences, _ = preference_scores([requirement() | {'mandatory': False, 'weight': '1'}],
        sid, repo.evidence(cid), repo.latest_quotations(cid)[0], case_id=cid, requirement_version=1)
    assert preferences[0]['status'] == expected


def test_offer_bound_fact_expires_without_writes_but_company_fact_survives(client, monkeypatch):
    from saqr.domain import validity
    end = validity.clock() + timedelta(minutes=1)
    repo, cid, base, sid = sourcing_case(client)
    raw, text = structured_offer()
    qid, _ = record_offer(repo, cid, sid, raw, text, valid_until=end.isoformat())
    eid = fact(repo, cid, sid, dict(value=80, subject_kind='offer', subject_ref=qid,
        case_id=cid, requirement_version=1), scope='offer:' + qid)
    assert client.post(base + '/qualify').json()['assessments'][0]['qualification_status'] == 'qualified'
    class Future(datetime):
        @classmethod
        def now(cls, tz=None):
            return (end + timedelta(seconds=1)).astimezone(tz or UTC)
    monkeypatch.setattr(validity, 'datetime', Future)
    assert client.get(base).json()['suppliers'][0]['qualification_is_stale']
    assert client.post(base + '/qualify').json()['assessments'][0]['qualification_status'] == 'unknown'
    fact(repo, cid, sid, dict(value=80, subject_kind='company', subject_ref=sid),
         scope='company', supersedes_id=eid)
    assert client.post(base + '/qualify').json()['assessments'][0]['qualification_status'] == 'qualified'


@pytest.mark.parametrize('unit', [42, False, [], {}])
@pytest.mark.parametrize('action', ['qualify', 'compare'])
@pytest.mark.parametrize('required_unit', ['kg', None])
def test_malformed_fact_unit_remains_readable_unknown(client, unit, action, required_unit):
    repo, cid, base, sid = sourcing_case(client, [requirement(unit=required_unit)])
    eid = fact(repo, cid, sid, dict(value=80, unit=unit, subject_kind='case',
        subject_ref=sid, case_id=cid, requirement_version=1))
    raw, text = structured_offer()
    record_offer(repo, cid, sid, raw, text)
    response = client.post(base + '/' + action)
    assert response.status_code == 200, response.text
    row = response.json()['assessments' if action == 'qualify' else 'comparison'][0]
    assert row['gates'][0]['status'] == 'unknown'
    assert row['gates'][0]['evidence_ids'] == [eid]
    assert 'unit' in row['gates'][0]['resolution_reason'].lower()
    assert next(row for row in repo.evidence(cid) if row['id'] == eid)['value']['unit'] == unit


@pytest.mark.parametrize('term', [
    '2026-11-01 UTC+4', '2026-11-01 UTC+0400', '2026-11-01 UTC+04:99',
    '2026-11-01 UTC and Asia/Dubai', '2026-11-01T20:00:00+00:00 Asia/Dubai',
    '2026-11-01T01:30:00 America/New_York', '2026-03-08T02:30:00 America/New_York',
    '2026-03-08 America/Phoenix and America/Denver',
])
def test_ambiguous_or_conflicting_timezone_cannot_become_valid(term):
    quote = {'commercial': {'conditions': [{'kind': 'validity', 'text': 'Valid until ' + term + '.'}]}}
    assert quotation_validity(quote, as_of=datetime(2026, 1, 1, tzinfo=UTC))['status'] == 'unresolved'


@pytest.mark.parametrize('term, boundary', [
    ('2026-11-01 UTC+04:00', '2026-11-01T20:00:00+00:00'),
    ('2026-11-01 Etc/GMT+4', '2026-11-02T04:00:00+00:00'),
    ('2026-11-01 America/New_York', '2026-11-02T05:00:00+00:00'),
    # Havana repeated midnight on this date. Use an observed transition rather
    # than the projected November 2026 transition that Cuba later canceled.
    ('2025-11-02 America/Havana', '2025-11-03T05:00:00+00:00'),
    ('2026-11-01T01:30:00-05:00 America/New_York', '2026-11-01T06:30:00+00:00'),
    ('2026-11-01T01:30:00-05:00 UTC-05:00 America/New_York', '2026-11-01T06:30:00+00:00'),
    ('2026-11-01T20:00:00+00:00 UTC', '2026-11-01T20:00:00+00:00'),
])
def test_explicit_timezone_neighbors_keep_exact_boundaries(term, boundary):
    quote = {'commercial': {'conditions': [{'kind': 'validity', 'text': 'Valid until ' + term + '.'}]}}
    instant = datetime.fromisoformat(boundary)
    assert quotation_validity(quote, as_of=instant - timedelta(seconds=1))['status'] == 'valid'
    result = quotation_validity(quote, as_of=instant)
    assert result['effective_valid_until'] == boundary
    assert result['status'] == ('valid' if 'T' in term.split()[0] else 'expired')


def test_offer_bound_fact_cannot_bypass_invalid_structured_source():
    rule = requirement()
    raw, _ = structured_offer()
    quote = dict(id='quote', supplier_id='supplier', source_evidence_id='source', commercial=raw)
    source = dict(id='source', supplier_id='supplier', claim_key='quotation', evidence_status='supported', passage='Unrelated source')
    row = dict(id='fact', supplier_id='supplier', claim_key='capacity', evidence_status='supported',
        scope='offer:quote', value=dict(value=80, subject_kind='offer', subject_ref='quote', case_id='case', requirement_version=1))
    gates, _ = evidence_gates([rule], 'supplier', [source, row], quote, case_id='case', requirement_version=1)
    assert gates[0].status.value == 'unknown'
    assert 'source review' in gates[0].resolution_reason.lower()
