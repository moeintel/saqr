"""Restart recovery for pending events and outbound intents."""

from __future__ import annotations

from typing import Any

from saqr.integrations.mailbox.sandbox import SandboxMailbox
from saqr.storage.repository import CaseRepository
from saqr.storage.database import utc_now
from saqr.workflows.outbox import deliver_pending, reconcile_uncertain


def recover(
    repository: CaseRepository, mailbox: SandboxMailbox, *, flow=None
) -> dict[str, Any]:
    reconciled = reconcile_uncertain(repository, mailbox)
    delivered = deliver_pending(repository, mailbox)
    from saqr.workflows.case_flow import CaseFlow

    workflow = flow or CaseFlow(repository, mailbox=mailbox)
    now = utc_now()
    # A lost provider response keeps the full reservation. Five minutes exceeds
    # the bounded model/research request timeout and permits explicit billing review.
    for row in repository.database.fetch_all("SELECT id,case_id FROM budget_reservations WHERE status='reserved' AND datetime(created_at)<datetime('now','-5 minutes')"):
        if repository.allows_case(row['case_id']):
            repository.database.execute("UPDATE budget_reservations SET status='uncertain',settled_at=? WHERE id=? AND status='reserved'", (now,row['id']))
    pending = repository.database.fetch_all(
        """SELECT case_id FROM case_runs WHERE status='queued'
        OR (status='running' AND lease_until<?) OR (status='waiting' AND next_due_at<=?)""",
        (now, now),
    )
    advanced = [
        {"case_id": row["case_id"], **workflow.advance(row["case_id"])}
        for row in pending if repository.allows_case(row["case_id"])
    ]
    research_pending = repository.database.fetch_all("SELECT case_id FROM market_research WHERE status IN ('queued','running')")
    research_advanced = [{"case_id": row['case_id'], "result": workflow.research.step(row['case_id'])}
                         for row in research_pending if repository.allows_case(row['case_id'])]
    # A lost model response is not blindly repeated or charged again after restart.
    if repository.allowed_case_ids is None:
        repository.database.execute(
            """UPDATE generation_drafts SET status='failed',error='Generation was interrupted. Accepted text is preserved; retry explicitly.',updated_at=?
            WHERE status='generating' AND datetime(updated_at)<datetime('now','-5 minutes')""",
            (now,),
        )
    elif repository.allowed_case_ids:
        case_ids = tuple(sorted(repository.allowed_case_ids))
        marks = ",".join("?" for _ in case_ids)
        repository.database.execute(
            f"""UPDATE generation_drafts SET status='failed',error='Generation was interrupted. Accepted text is preserved; retry explicitly.',updated_at=?
            WHERE status='generating' AND datetime(updated_at)<datetime('now','-5 minutes')
            AND case_id IN ({marks})""",
            (now, *case_ids),
        )
    waiting_cases = [
        row for row in repository.database.fetch_all(
            "SELECT id,status,phase FROM cases WHERE status IN ('waiting','active','needs_buyer') ORDER BY updated_at"
        ) if repository.allows_case(row["id"])
    ]
    return {
        "reconciled": reconciled,
        "delivered": delivered,
        "advanced": advanced,
        "research_advanced": research_advanced,
        "resumable_cases": waiting_cases,
    }
