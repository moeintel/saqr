"""Save an outbound intent, recheck authority at dispatch, reconcile before retry."""

from __future__ import annotations

from contextlib import nullcontext

from saqr.contracts.roles import ROLE_GUIDANCE_LABELS

from typing import Any
from saqr.controls.mandate import validate_action
from saqr.integrations.mailbox.sandbox import SandboxMailbox
from saqr.storage.database import json_text, read_json, utc_now
from saqr.storage.repository import CaseRepository, new_id


def _authority(repository, case_id, supplier_id, action_type, *, excluding=None):
    case = repository.require_case(case_id)
    supplier = repository.require_supplier(case_id, supplier_id)
    counts = repository.database.fetch_all(
        "SELECT intent_key,payload_json FROM outbox WHERE case_id=? AND supplier_id=? AND status!='cancelled'",
        (case_id, supplier_id),
    )
    types = [
        read_json(row["payload_json"], {}).get("_saqr", {}).get("action_type")
        for row in counts
        if row["intent_key"] != excluding
    ]
    if case["status"] == "stopped":
        raise PermissionError("The buyer stopped this case")
    decision = validate_action(
        action_type=action_type,
        mandate=case["mandate"],
        recipient=supplier["name"],
        follow_up_count=types.count("follow_up"),
        negotiation_round=types.count("request_revision"),
    )
    if not decision.allowed:
        raise PermissionError(decision.reason)
    return case


def stage_message(
    repository: CaseRepository,
    *,
    case_id: str,
    supplier_id: str,
    intent_key: str,
    payload: dict[str, Any],
    action_type: str = "sandbox_send",
    action_id: str | None = None,
    expected_context: str | None = None,
    engagement: dict | None = None,
    connection=None,
) -> str:
    repository.require_supplier(case_id, supplier_id)
    now = utc_now()
    with (repository.database.transaction() if connection is None else nullcontext(connection)) as connection:
        existing = connection.execute(
            "SELECT id FROM outbox WHERE intent_key=? AND case_id=?",
            (intent_key, case_id),
        ).fetchone()
        if existing:
            return existing[0]
        case = _authority(repository, case_id, supplier_id, action_type)
        if (
            expected_context
            and repository.context_fingerprint(case_id, supplier_id) != expected_context
        ):
            raise ValueError("Supplier context changed before the message was staged")
        metadata = {
            "action_type": action_type,
            "action_id": action_id,
            "requirement_version": case["active_requirement_version"],
            "context_fingerprint": repository.context_fingerprint(case_id, supplier_id),
        }
        if engagement:
            from saqr.workflows.engagement import dispatch_guard
            row, plan, position = dispatch_guard(repository, engagement['run_id'], position_id=engagement['position_id'], intent_key=intent_key)
            if (row['case_id'] != case_id or row['supplier_id'] != supplier_id
                    or action_type != position['action'] or payload.get('to') != plan['recipient']
                    or payload.get('subject') != position['subject'] or payload.get('body') != position['body']):
                raise PermissionError('The outgoing message differs from the exact buyer-approved position')
            metadata['engagement'] = engagement
        outbox_id = new_id("outbox")
        connection.execute(
            "INSERT INTO outbox(id,case_id,supplier_id,intent_key,payload_json,status,created_at,updated_at) VALUES (?,?,?,?,?,'pending',?,?)",
            (
                outbox_id,
                case_id,
                supplier_id,
                intent_key,
                json_text({**payload, "_saqr": metadata}),
                now,
                now,
            ),
        )
        connection.execute(
            "INSERT OR IGNORE INTO messages(id,case_id,supplier_id,direction,subject,body,status,dedupe_key,created_at) VALUES (?,?,?,'outbound',?,?,'pending',?,?)",
            (
                new_id("message"),
                case_id,
                supplier_id,
                payload["subject"],
                payload["body"],
                intent_key,
                now,
            ),
        )
        repository._audit(
            connection,
            case_id,
            "workflow",
            "outbound_intent_saved",
            {"intent_key": intent_key, "action_type": action_type},
        )
    return outbox_id


def _record_delivery(connection, row, result):
    now = utc_now()
    status = result["status"]
    connection.execute(
        "UPDATE outbox SET status=?,uncertain=?,provider_id=?,last_error=?,updated_at=? WHERE id=?",
        (
            status,
            int(status == "uncertain"),
            result.get("provider_id"),
            result.get("reason"),
            now,
            row["id"],
        ),
    )
    connection.execute(
        "UPDATE messages SET status=?,external_id=?,sent_at=? WHERE case_id=? AND dedupe_key=?",
        (
            status,
            result.get("provider_id"),
            result.get('sent_at',now) if status == "sent" else None,
            row["case_id"],
            row["intent_key"],
        ),
    )
    metadata = read_json(row["payload_json"], {}).get("_saqr", {})
    if metadata.get("action_id"):
        connection.execute(
            "UPDATE actions SET status=?,output_json=?,completed_at=? WHERE id=? AND case_id=?",
            (status, json_text(result), now, metadata["action_id"], row["case_id"]),
        )
    CaseRepository._audit(
        connection,
        row["case_id"],
        ROLE_GUIDANCE_LABELS['outreach'],
        "message_" + status,
        {"intent_key": row["intent_key"], **result},
    )


def deliver_pending(
    repository: CaseRepository, mailbox: SandboxMailbox, *, limit: int = 20, intent_key: str | None = None
) -> list[dict[str, Any]]:
    rows = repository.database.fetch_all(
        "SELECT * FROM outbox WHERE status='pending' AND (? IS NULL OR intent_key=?) ORDER BY rowid LIMIT ?", (intent_key, intent_key, limit)
    )
    results = []
    from saqr.workflows.engagement import DeliveryHeld
    for candidate in rows:
        if not repository.allows_case(candidate["case_id"]):
            continue
        if getattr(mailbox,'is_external',False):
            # The native router claims and reserves external work before calling
            # a provider. The existing local sandbox retains its original path.
            try:
                result=mailbox.deliver(repository,candidate['id'])
                if result is not None:results.append(result)
            except (ValueError,KeyError,PermissionError) as exc:
                results.append({'intent_key':candidate['intent_key'],'status':'held','reason':str(exc)})
            continue
        # The only active mailbox is local. The transaction also excludes concurrent workers.
        with repository.database.transaction() as connection:
            row = connection.execute(
                "SELECT * FROM outbox WHERE id=? AND status='pending'",
                (candidate["id"],),
            ).fetchone()
            if not row:
                continue
            row = dict(row)
            payload = read_json(row["payload_json"], {})
            meta = payload.get("_saqr", {})
            try:
                case = _authority(
                    repository,
                    row["case_id"],
                    row["supplier_id"],
                    meta.get("action_type", "sandbox_send"),
                    excluding=row["intent_key"],
                )
                if meta.get("requirement_version") != case[
                    "active_requirement_version"
                ] or meta.get("context_fingerprint") != repository.context_fingerprint(
                    row["case_id"], row["supplier_id"]
                ):
                    raise PermissionError(
                        "Case inputs changed before dispatch. Prepare a current message."
                    )
                if meta.get('engagement'):
                    from saqr.workflows.engagement import dispatch_guard
                    run, plan, position = dispatch_guard(repository, meta['engagement']['run_id'], position_id=meta['engagement']['position_id'], intent_key=row['intent_key'])
                    if (run['case_id'] != row['case_id'] or run['supplier_id'] != row['supplier_id']
                            or payload.get('to') != plan['recipient'] or payload.get('subject') != position['subject']
                            or payload.get('body') != position['body'] or meta.get('action_type') != position['action']):
                        raise PermissionError('The saved outgoing message no longer matches its approved mandate')
            except DeliveryHeld as exc:
                results.append({'intent_key': row['intent_key'], 'status': 'held', 'reason': str(exc)})
                continue  # Preserve the pending intent without repeated state/audit writes.
            except PermissionError as exc:
                result = {"status": "cancelled", "reason": str(exc)}
            else:
                prior = mailbox.reconcile(intent_key=row["intent_key"])
                if prior["status"] == "sent":
                    result = prior
                elif prior["status"] != "not_found":
                    result = {
                        "status": "uncertain",
                        "reason": "Delivery requires reconciliation; not resent",
                    }
                else:
                    try:
                        result = mailbox.send(
                            intent_key=row["intent_key"],
                            payload={
                                key: value
                                for key, value in payload.items()
                                if key != "_saqr"
                            },
                        )
                    except Exception:
                        result = {
                            "status": "uncertain",
                            "reason": "Mailbox outcome unknown; reconcile before retry",
                        }
                    connection.execute(
                        "UPDATE outbox SET attempt_count=attempt_count+1 WHERE id=?",
                        (row["id"],),
                    )
            _record_delivery(connection, row, result)
            results.append({"intent_key": row["intent_key"], **result})
    return results


def reconcile_uncertain(
    repository: CaseRepository, mailbox: SandboxMailbox
) -> list[dict[str, Any]]:
    results = []
    for row in repository.database.fetch_all(
        "SELECT * FROM outbox WHERE status='uncertain'"
    ):
        if not repository.allows_case(row["case_id"]):
            continue
        result = mailbox.reconcile(intent_key=row["intent_key"])
        if result["status"] == "sent":
            with repository.database.transaction() as connection:
                _record_delivery(connection, row, result)
        results.append({"intent_key": row["intent_key"], **result})
    return results
