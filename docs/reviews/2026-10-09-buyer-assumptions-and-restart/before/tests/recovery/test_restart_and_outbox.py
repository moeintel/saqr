from saqr.integrations.mailbox.sandbox import SandboxMailbox
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.workflows.case_flow import CaseFlow
from saqr.workflows.outbox import deliver_pending, reconcile_uncertain, stage_message


def test_database_restart_preserves_complete_case(app_paths) -> None:
    database = Database(app_paths["database"])
    database.migrate()
    repository = CaseRepository(database)
    case_id = CaseFlow(repository).create_development_scenario()

    reopened = CaseRepository(Database(app_paths["database"]))
    view = reopened.get_case_view(case_id)
    assert view["status"] == "decision_ready"
    assert view["latest_decision_package"]["recommendation"]["supplier_name"] == "Fixture Supplier B"


def test_uncertain_send_is_reconciled_before_any_retry(repository, app_paths) -> None:
    from conftest import create_case

    case_id = create_case(repository)
    supplier_id = repository.add_supplier(case_id, name="Fixture Supplier", website=None, data_label="development_fixture")
    intent_key = "case:fixture:clarify:1"
    stage_message(
        repository,
        case_id=case_id,
        supplier_id=supplier_id,
        intent_key=intent_key,
        payload={"to": "Fixture Supplier", "subject": "Clarify", "body": "Confirm delivery."},
    )
    mailbox = SandboxMailbox(app_paths["mailbox"], uncertain_intent_keys={intent_key})

    assert deliver_pending(repository, mailbox)[0]["status"] == "uncertain"
    row = repository.database.fetch_one("SELECT * FROM outbox WHERE intent_key=?", (intent_key,))
    assert row["attempt_count"] == 1

    mailbox.uncertain_intent_keys.clear()
    payload = __import__("json").loads((app_paths["mailbox"] / f"{intent_key}.json").read_text())
    payload["delivery"] = "sent"
    (app_paths["mailbox"] / f"{intent_key}.json").write_text(__import__("json").dumps(payload))
    assert reconcile_uncertain(repository, mailbox)[0]["status"] == "sent"
    row = repository.database.fetch_one("SELECT * FROM outbox WHERE intent_key=?", (intent_key,))
    assert row["status"] == "sent"
    assert row["attempt_count"] == 1
