"""Shared sourcing vocabulary.

These enums keep missing, failed and supported information distinct. That
distinction is a business control: an unknown delivery charge never becomes
zero and an unanswered message never becomes supplier incapability.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from enum import StrEnum
from typing import Any


class CaseStatus(StrEnum):
    ACTIVE = "active"
    WAITING = "waiting"
    NEEDS_BUYER = "needs_buyer"
    DECISION_READY = "decision_ready"
    INCOMPLETE = "incomplete"
    STOPPED = "stopped"


class CasePhase(StrEnum):
    INTAKE = "intake"
    BRIEF = "brief"
    DISCOVERY = "discovery"
    QUALIFICATION = "qualification"
    OUTREACH = "outreach"
    CLARIFICATION = "clarification"
    COMPARISON = "comparison"
    COMPLETE = "complete"


class EvidenceStatus(StrEnum):
    SUPPLIER_STATED = "supplier_stated"
    SUPPORTED = "supported"
    CONTRADICTED = "contradicted"
    SUPERSEDED = "superseded"
    UNRESOLVED = "unresolved"


class GateStatus(StrEnum):
    PASS = "pass"
    FAIL = "fail"
    UNKNOWN = "unknown"


class ACCResponse(StrEnum):
    CONTINUE = "continue"
    RETRIEVE = "retrieve_re_ground"
    RECONSTRUCT = "reconstruct_context"
    REVISE = "revise_action"
    CLARIFY = "clarify"
    ESCALATE = "escalate"
    STOP = "stop"


@dataclass(frozen=True)
class Requirement:
    key: str
    label: str
    value: Any
    mandatory: bool
    operator: str = "equals"
    unit: str | None = None


@dataclass(frozen=True)
class QuoteValue:
    currency: str
    unit_price: Decimal | None
    quantity: int | None
    delivery_charge: Decimal | None

    @property
    def total(self) -> Decimal | None:
        """Return a comparable total only when every required term is known."""
        if self.unit_price is None or self.quantity is None or self.delivery_charge is None:
            return None
        return (self.unit_price * self.quantity) + self.delivery_charge


@dataclass(frozen=True)
class GateResult:
    key: str
    label: str
    status: GateStatus
    expected: Any
    actual: Any
    explanation: str
    evidence_id: str | None = None


@dataclass
class SupplierComparison:
    supplier_id: str
    supplier_name: str
    quote_revision: int | None
    total: Decimal | None
    currency: str | None
    gates: list[GateResult] = field(default_factory=list)
    unknowns: list[str] = field(default_factory=list)
    eligible: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "supplier_id": self.supplier_id,
            "supplier_name": self.supplier_name,
            "quote_revision": self.quote_revision,
            "total": str(self.total) if self.total is not None else None,
            "currency": self.currency,
            "eligible": self.eligible,
            "unknowns": self.unknowns,
            "gates": [
                {
                    "key": gate.key,
                    "label": gate.label,
                    "status": gate.status.value,
                    "expected": gate.expected,
                    "actual": gate.actual,
                    "explanation": gate.explanation,
                    "evidence_id": gate.evidence_id,
                }
                for gate in self.gates
            ],
        }
