"""Restart recovery for pending events and outbound intents."""

from __future__ import annotations

from typing import Any

from saqr.integrations.mailbox.sandbox import SandboxMailbox
from saqr.storage.repository import CaseRepository
from saqr.workflows.outbox import deliver_pending, reconcile_uncertain


def recover(repository: CaseRepository, mailbox: SandboxMailbox) -> dict[str, Any]:
    reconciled = reconcile_uncertain(repository, mailbox)
    delivered = deliver_pending(repository, mailbox)
    waiting_cases = repository.database.fetch_all(
        "SELECT id,status,phase FROM cases WHERE status IN ('waiting','active','needs_buyer') ORDER BY updated_at"
    )
    return {
        "reconciled": reconciled,
        "delivered": delivered,
        "resumable_cases": waiting_cases,
    }
