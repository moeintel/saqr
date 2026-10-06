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
    pending = repository.database.fetch_all(
        """SELECT case_id FROM case_runs WHERE status='queued'
        OR (status='running' AND lease_until<?) OR (status='waiting' AND next_due_at<=?)""",
        (now, now),
    )
    advanced = [
        {"case_id": row["case_id"], **workflow.advance(row["case_id"])}
        for row in pending
    ]
    # A lost model response is not blindly repeated or charged again after restart.
    repository.database.execute(
        """UPDATE generation_drafts SET status='failed',error='Generation was interrupted. Accepted text is preserved; retry explicitly.',updated_at=?
        WHERE status='generating' AND datetime(updated_at)<datetime('now','-5 minutes')""",
        (now,),
    )
    waiting_cases = repository.database.fetch_all(
        "SELECT id,status,phase FROM cases WHERE status IN ('waiting','active','needs_buyer') ORDER BY updated_at"
    )
    return {
        "reconciled": reconciled,
        "delivered": delivered,
        "advanced": advanced,
        "resumable_cases": waiting_cases,
    }
