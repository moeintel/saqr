"""Offline native permission/accounting checks, never language-quality evidence."""
from copy import deepcopy
from datetime import datetime, timedelta
from decimal import Decimal

import pytest

from test_offer_publication_permissions import OfflinePaid, TEXT, accounting
from test_shared_budget import mandate
from saqr.controls.access import AccessService
from saqr.controls.operations import acting_as
from saqr.controls.provider_data import ProviderDataPermissions
from saqr.model_service.local_workspace import BuyerModel
from saqr.storage.database import utc_now
from saqr.storage.goal_first import SourcingEntry
from saqr.workflows import reply_offer


def reply_fixture(repository, monkeypatch):
    for name in ('SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(name, '1')
    actor = AccessService(repository.database).ensure_development_principal().id
    with acting_as(actor):
        case = SourcingEntry(repository).create(
            {'goal': 'Review an authored offline supplier reply', 'request_key': 'reply-permission-case',
             'has_initial_attachments': False, 'initial_attachment_count': 0,
             'entry_intent': 'specialist_task', 'entry_capability': 'outreach'}, actor)
        assert repository.require_case(case)['data_label'] == 'user_supplied'
        supplier = repository.add_supplier(case, name='Authored offline reply source', website=None)
        mandate(repository, case, '1')
        message = 'message_1234567890abcdef'
        repository.database.execute(
            "INSERT INTO messages(id,case_id,supplier_id,direction,subject,body,status,dedupe_key,created_at) "
            "VALUES(?,?,?,'inbound','Authored offline reply',?,'needs_review','final-serialization',?)",
            (message, case, supplier, TEXT, utc_now()))
        provider = OfflinePaid()
        model = BuyerModel(repository, provider)
        permit = ProviderDataPermissions(repository).approve(
            case_id=case, provider_binding=model.binding_id, tasks=['clarification'], approved_by=actor,
            terms_confirmed=True, hours=1,
            reason='Authored offline permission-boundary fixture only; no network or real supplier processing.')
    return case, message, actor, provider, model, permit


@pytest.mark.parametrize('target', ['body', 'attribution'])
@pytest.mark.parametrize('expire', [False, True])
def test_reply_serialization_precedes_final_original_permission_check(repository, monkeypatch, target, expire):
    from saqr.controls import provider_data

    case, message, actor, provider, model, permit = reply_fixture(repository, monkeypatch)
    before_permit = repository.database.fetch_one(
        'SELECT * FROM provider_data_approvals WHERE id=?', (permit['id'],))
    after_expiry = datetime.fromisoformat(permit['expires_at']) + timedelta(microseconds=1)
    serialized = []
    before_accounting = []

    class PermissionClock(datetime):
        @classmethod
        def now(cls, tz=None):
            if expire and serialized:
                return after_expiry.astimezone(tz) if tz else after_expiry.replace(tzinfo=None)
            return datetime.now(tz)

    monkeypatch.setattr(provider_data, 'datetime', PermissionClock)
    original = reply_offer.json_text

    def serialize(value):
        body = isinstance(value, dict) and 'interpretation' in value and 'source_message_id' in value
        attribution = (isinstance(value, dict) and value.get('fact_method') == 'reply_source_selection'
                       and 'publication_permission' in value)
        if not serialized and (body if target == 'body' else attribution):
            before_accounting.append(deepcopy(accounting(repository)))
            serialized.append(target)  # Only the permission clock advances; no native row changes.
        return original(value)

    monkeypatch.setattr(reply_offer, 'json_text', serialize)
    payload = {'request_key': 'final-serialization', 'method': 'ai'}
    error = None
    with acting_as(actor):
        try:
            result = reply_offer.prepare(repository, model, case, message, payload)
        except PermissionError as exc:
            error = exc

    assert serialized == [target] and provider.calls == 1
    assert accounting(repository) == before_accounting[0]
    calls = before_accounting[0]['model_calls']
    budgets = before_accounting[0]['budget_reservations']
    assert len(calls) == len(budgets) == 1
    assert calls[0]['status'] == 'succeeded' and calls[0]['usage_state'] == 'reported'
    assert calls[0]['input_units'] == 100 and calls[0]['output_units'] == 50
    assert calls[0]['retry_of'] is None and calls[0]['dispatch_state'] == 'attempted'
    assert budgets[0]['status'] == 'settled' and Decimal(budgets[0]['charged_aed']) > 0
    assert repository.database.fetch_one(
        'SELECT * FROM provider_data_approvals WHERE id=?', (permit['id'],)) == before_permit
    assert repository.database.fetch_all('SELECT * FROM quotations') == []
    assert repository.database.fetch_all('SELECT * FROM outbox') == []
    row = repository.database.fetch_one('SELECT * FROM reply_offer_reviews WHERE case_id=?', (case,))
    if expire:
        assert row['body_json'] is None and row['model_json'] is None
        assert error is not None and row['status'] == 'failed'
        with acting_as(actor), pytest.raises(ValueError, match='already ran or was interrupted'):
            reply_offer.prepare(repository, model, case, message, payload)
    else:
        assert error is None and row['status'] == 'proposed'
        assert result['current'] is True and result['body']['interpretation']['status'] == 'buyer_review_required'
        assert result['model']['publication_permission']['id'] == permit['id']
        with acting_as(actor):
            again = reply_offer.prepare(repository, model, case, message, payload)
        assert again['id'] == result['id']
    assert provider.calls == 1 and accounting(repository) == before_accounting[0]
