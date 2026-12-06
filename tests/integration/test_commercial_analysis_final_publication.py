"""Time-only processing expiry must be checked after final serialization."""
from copy import deepcopy
from datetime import datetime, timedelta
from decimal import Decimal
import hashlib

import pytest

from integration.test_commercial_question_batch_review import paid_questions
from saqr.storage.database import read_json


def completed_accounting(repo, expected):
    calls = repo.database.fetch_all('SELECT * FROM model_calls ORDER BY rowid')
    budgets = repo.database.fetch_all('SELECT * FROM budget_reservations ORDER BY rowid')
    assert len(calls) == len(budgets) == expected
    assert all(row['status'] == 'succeeded' and row['usage_state'] == 'reported'
               and row['dispatch_state'] == 'attempted' and row['retry_of'] is None for row in calls)
    assert all(row['status'] == 'settled' and Decimal(row['charged_aed']) > 0 for row in budgets)
    receipts = {}
    for row in calls:
        path = repo.database.path.parent / 'model-usage-receipts' / (row['id'] + '.json')
        receipts[row['id']] = path.read_bytes()
        assert hashlib.sha256(receipts[row['id']]).hexdigest() == row['usage_receipt_sha256']
    return deepcopy(calls), deepcopy(budgets), receipts


@pytest.mark.parametrize('target', ['body', 'attribution'])
@pytest.mark.parametrize('empty', [False, True])
def test_original_permit_expiring_during_final_serialization_withholds_analysis(
        client, monkeypatch, target, empty):
    from saqr.controls import provider_data
    from saqr.workflows import agent_documents

    repo, cid, provider, url, payload, seen, permit = paid_questions(client, monkeypatch, empty=empty)
    expected_calls = 1 if empty else 2
    permit_before = repo.database.fetch_one('SELECT * FROM provider_data_approvals WHERE id=?', (permit['id'],))
    past_expiry = datetime.fromisoformat(permit['expires_at']) + timedelta(microseconds=1)
    advanced = []
    before_accounting = []

    class PermissionClock(datetime):
        @classmethod
        def now(cls, tz=None):
            if advanced:
                return past_expiry.astimezone(tz) if tz else past_expiry.replace(tzinfo=None)
            return datetime.now(tz)

    monkeypatch.setattr(provider_data, 'datetime', PermissionClock)
    original = agent_documents.json_text

    def serialize_with_clock_advance(value):
        is_body = isinstance(value, dict) and 'offer' in value and 'assessment' in value
        is_attribution = (isinstance(value, dict) and value.get('fact_method') == 'explicit_table'
                          and 'publication_permission' in value)
        if not advanced and (is_body if target == 'body' else is_attribution):
            assert repo.database._read_connection.get().in_transaction
            before_accounting.append(completed_accounting(repo, expected_calls))
            advanced.append(target)  # Time changes; no source/permission row is modified.
        return original(value)

    monkeypatch.setattr(agent_documents, 'json_text', serialize_with_clock_advance)
    response = client.post(url, json=payload)
    assert advanced == [target] and provider.calls == expected_calls
    assert completed_accounting(repo, expected_calls) == before_accounting[0]
    assert repo.database.fetch_one('SELECT * FROM provider_data_approvals WHERE id=?', (permit['id'],)) == permit_before
    assert response.status_code in {403, 409}, response.text
    assert 'PRIVATE_SENTINEL' not in response.text and 'analysis_id' not in response.text
    assert repo.database.fetch_all('SELECT * FROM agent_analyses') == []
    assert repo.database.fetch_all('SELECT * FROM quotations') == []
    assert repo.database.fetch_all('SELECT * FROM outbox') == []
    request = repo.database.fetch_one('SELECT * FROM agent_analysis_requests')
    assert request['status'] == 'failed'
    diagnostic = read_json(request['diagnostic_json'])
    assert diagnostic['state'] == 'rejected' and len(diagnostic['stages']) == expected_calls
    assert all(stage['content_sha256'] and 'content' not in stage for stage in diagnostic['stages'])
    replay = client.post(url, json=payload)
    assert replay.status_code == 409 and provider.calls == expected_calls
    assert completed_accounting(repo, expected_calls) == before_accounting[0]


@pytest.mark.parametrize('empty', [False, True])
def test_current_original_permits_still_publish_once_with_unchanged_accounting(client, monkeypatch, empty):
    repo, cid, provider, url, payload, seen, permit = paid_questions(client, monkeypatch, empty=empty)
    expected_calls = 1 if empty else 2
    response = client.post(url, json=payload)
    assert response.status_code == 201, response.text
    result = response.json()
    assert result['is_stale'] is False and result['body']['assessment']['commercial_action'] == 'HOLD'
    assert result['model']['publication_permission']['id'] == permit['id']
    review = result['model']['question_review']
    assert review['status'] == ('not_needed' if empty else 'verified')
    if not empty:
        assert review['attribution']['publication_permission']['id'] == permit['id']
    before = completed_accounting(repo, expected_calls)
    replay = client.post(url, json=payload)
    assert replay.status_code == 201 and replay.json()['id'] == result['id']
    assert provider.calls == expected_calls and completed_accounting(repo, expected_calls) == before


@pytest.mark.parametrize('expire_first', [False, True])
def test_distinct_original_permits_remain_current_after_both_deep_checks(client, monkeypatch, expire_first):
    from saqr.controls import provider_data
    from saqr.controls.operations import acting_as
    from saqr.language.extraction.commercial import REVIEW_VERSION, QUESTION_REVIEW_VERSION
    from saqr.workflows import agent_documents
    from test_offer_publication_permissions import ACTOR

    newer = {}

    def second_grant(repo, request, first):
        if request.prompt_version == REVIEW_VERSION:
            with acting_as(ACTOR):
                newer.update(provider_data.ProviderDataPermissions(repo).approve(
                    case_id=request.case_id,
                    provider_binding=repo.database.fetch_one(
                        'SELECT provider_binding FROM provider_data_approvals WHERE id=?', (first['id'],))['provider_binding'],
                    tasks=['commercial_review'], approved_by=ACTOR, hours=2, terms_confirmed=True,
                    reason='Separate exact permission for the second fictional initial stage.'))

    repo, cid, provider, url, payload, seen, first = paid_questions(client, monkeypatch, hook=second_grant)
    after_first_expiry = datetime.fromisoformat(first['expires_at']) + timedelta(microseconds=1)
    serialized = []
    advanced = []
    original_json = agent_documents.json_text
    original_require = provider_data.ProviderDataPermissions.require_publication

    class PermissionClock(datetime):
        @classmethod
        def now(cls, tz=None):
            if advanced:
                return after_first_expiry.astimezone(tz) if tz else after_first_expiry.replace(tzinfo=None)
            return datetime.now(tz)

    def serialized_body(value):
        if isinstance(value, dict) and 'offer' in value and 'assessment' in value:
            serialized.append(True)
        return original_json(value)

    def second_deep_check(self, case_id, model, attribution, **kwargs):
        if (expire_first and serialized and not advanced
                and attribution.get('prompt_version') == QUESTION_REVIEW_VERSION):
            # The first proof passed. Time expires while the second proof does
            # its own source/context work; that distinct second grant stays valid.
            advanced.append(True)
        return original_require(self, case_id, model, attribution, **kwargs)

    monkeypatch.setattr(provider_data, 'datetime', PermissionClock)
    monkeypatch.setattr(agent_documents, 'json_text', serialized_body)
    monkeypatch.setattr(provider_data.ProviderDataPermissions, 'require_publication', second_deep_check)
    response = client.post(url, json=payload)
    assert provider.calls == 2 and first['id'] != newer['id']
    completed_accounting(repo, 2)
    assert bool(advanced) is expire_first
    assert response.status_code == (403 if expire_first else 201), response.text
    if expire_first:
        assert not repo.database.fetch_all('SELECT * FROM agent_analyses')
    else:
        model = response.json()['model']
        assert model['publication_permission']['id'] == first['id']
        assert model['question_review']['attribution']['publication_permission']['id'] == newer['id']
