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


def test_old_development_cleanup_preserves_a_new_runs_pid_files(tmp_path):
    """Reproduce the real delayed-cleanup race, without killing any services."""
    from pathlib import Path
    import subprocess
    import re
    text = (Path(__file__).parents[2]/'justfile').read_text()
    helper = re.search(r'    remove_owned_pid\(\) \{.*?\n    \}', text, re.S).group()
    for filename in ['api.pid','worker.pid','stop.requested']:
        path = tmp_path/filename
        path.write_text('2002\n')
        subprocess.run(['bash','-c',helper+'\nremove_owned_pid "$1" "$2"','cleanup',str(path),'1001'],check=True)
        assert path.read_text() == '2002\n'
        subprocess.run(['bash','-c',helper+'\nremove_owned_pid "$1" "$2"','cleanup',str(path),'2002'],check=True)
        assert not path.exists()
