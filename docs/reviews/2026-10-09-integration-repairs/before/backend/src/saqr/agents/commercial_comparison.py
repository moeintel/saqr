"""Commercial Intelligence Agent: evidence, commercial analysis and mandatory gates."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from datetime import UTC, datetime
from typing import Any

from saqr.domain.models import GateStatus, QuoteValue, SupplierComparison
from saqr.language.matching.gates import evaluate_gate
from saqr.contracts.commercial import CommercialOffer
from saqr.agents.commercial_analysis import analyse_offer
from saqr.language.extraction.commercial import validate_sources


ROLE = "Commercial Intelligence Agent"
AUTHORITY = "Recommend supported options; the buyer retains commercial decisions."


def _decimal(value: Any) -> Decimal | None:
    if value in (None, ""):
        return None
    try:
        parsed = Decimal(str(value))
        return parsed if parsed.is_finite() and parsed >= 0 else None
    except (InvalidOperation, ValueError):
        return None


def compare(
    *,
    requirements: list[dict[str, Any]],
    suppliers: list[dict[str, Any]],
    quotations: list[dict[str, Any]],
    evidence: list[dict[str, Any]],
    minimum_comparable_quotes: int,
    unreviewed_supplier_ids: set[str] | None = None,
    buyer_questions: list[str] | None = None,
    source_pages_by_document: dict[str, list[dict]] | None = None,
) -> dict[str, Any]:
    evidence_by_supplier: dict[str, dict[str, dict[str, Any]]] = {}
    for item in reversed(evidence):
        if not item.get("supplier_id") or item["evidence_status"] == "superseded":
            continue
        evidence_by_supplier.setdefault(item["supplier_id"], {})[item["claim_key"]] = (
            item
        )

    rows: list[SupplierComparison] = []
    commercial_results: dict[str, dict] = {}
    for supplier in suppliers:
        quote = next(
            (item for item in quotations if item["supplier_id"] == supplier["id"]), None
        )
        values = evidence_by_supplier.get(supplier["id"], {})
        quote_source = next((item for item in evidence if quote and item["id"] == quote.get("source_evidence_id")), None)
        current_quote_source = not quote or bool(
            quote_source and quote_source.get("supplier_id") == supplier["id"]
            and quote_source["evidence_status"] in {"supported", "supplier_stated"}
            and not expired(quote_source.get("valid_until"))
        )
        current_quote = current_quote_source and not expired(quote.get("valid_until") if quote else None)
        supported: dict[str, Any] = {
            key: item["value"]
            if item["evidence_status"] in {"supported", "supplier_stated"}
            and not expired(item.get("valid_until"))
            else None
            for key, item in values.items()
        }
        if quote:
            supported.update(
                {
                    "quantity": quote.get("quantity") if current_quote else None,
                    "lead_time_days": quote.get("lead_time_days") if current_quote else None,
                    "minimum_order_quantity": quote.get("minimum_order_quantity") if current_quote else None,
                }
            )
        gates = []
        for requirement in requirements:
            if not requirement.get("mandatory"):
                continue
            actual = supported.get(requirement["key"])
            evidence_id = values.get(requirement["key"], {}).get("id")
            if quote and requirement["key"] in {"quantity", "lead_time_days", "minimum_order_quantity"}:
                evidence_id = quote.get("source_evidence_id")
            gate = evaluate_gate(requirement, actual, evidence_id)
            gates.append(gate)

        unknowns: list[str] = []
        if supplier["id"] in (unreviewed_supplier_ids or set()):
            unknowns.append("A supplier reply needs buyer review before relying on the recorded quotation")
        if buyer_questions:
            unknowns.append("Resolve the open buyer questions before treating the brief as confirmed")
        if not current_quote_source:
            unknowns.append("Quotation source is missing, expired or no longer supported; confirm current terms")
        quote_value: QuoteValue | None = None
        if quote and quote.get("commercial"):
            offer = CommercialOffer.model_validate(quote["commercial"])
            pages = (source_pages_by_document or {}).get((quote_source or {}).get('document_id'))
            if pages is None:
                pages = [{'page':1, 'text':(quote_source or {}).get('passage','')}]
            try:
                validate_sources(offer, pages)
            except (ValueError, TypeError):
                unknowns.append('Quotation facts do not match the retained source fields or clauses; review the original document')
            analysis = analyse_offer(offer, evidence)
            commercial_results[supplier["id"]] = analysis
            unknowns.extend(analysis["unknowns"])
            quote_value = QuoteValue(analysis["currency"], _decimal(analysis["conditional_total"]), 1, Decimal(0))
            if expired(quote.get("valid_until")):
                unknowns.append("Quotation validity has expired; request current terms")
        elif quote:
            quote_value = QuoteValue(
                quote["currency"],
                _decimal(quote.get("unit_price")),
                quote.get("quantity"),
                _decimal(quote.get("delivery_charge")),
            )
            if quote_value.delivery_charge is None:
                unknowns.append("Delivery charge is unknown")
            if quote.get("lead_time_days") is None:
                unknowns.append("Lead time is unknown")
            requested = next(
                (item["value"] for item in requirements if item["key"] == "quantity"),
                None,
            )
            if requested is not None and (_decimal(requested) is None or _decimal(quote.get("quantity")) != _decimal(requested)):
                unknowns.append(
                    "Quotation quantity does not match the current requested quantity"
                )
            if requested is not None:
                minimum = quote.get("minimum_order_quantity")
                if minimum is None:
                    unknowns.append("Minimum order quantity is unknown")
                elif _decimal(requested) is None or Decimal(str(minimum)) > Decimal(
                    str(requested)
                ):
                    unknowns.append(
                        f"Minimum order of {minimum} exceeds requested quantity {requested}"
                    )
            if expired(quote.get("valid_until")):
                unknowns.append("Quotation validity has expired; request current terms")
            if quote_value.unit_price is None:
                unknowns.append("A valid non-negative unit price is required")
            if any(key in (quote.get("terms") or {}) for key in (
                "tax", "vat", "fees", "discounts", "advance", "exclusions",
                "cancellation", "recurring", "escalation",
            )):
                unknowns.append("Record material commercial terms in the structured offer before treating this quotation as complete")
        else:
            unknowns.append("No quotation is recorded")
        if quote and not quote.get("currency"):
            unknowns.append("Currency is not explicitly stated")
        unknowns.extend(
            gate.label for gate in gates if gate.status is GateStatus.UNKNOWN
        )
        eligible = (
            bool(quote)
            and all(gate.status is GateStatus.PASS for gate in gates)
            and not unknowns
            and quote_value.total is not None
        )
        rows.append(
            SupplierComparison(
                supplier["id"],
                supplier["name"],
                quote.get("revision") if quote else None,
                quote_value.total if quote_value else None,
                quote_value.currency if quote_value else None,
                gates,
                list(dict.fromkeys(unknowns)),
                eligible,
            )
        )

    eligible_rows = [row for row in rows if row.eligible and row.total is not None]
    mixed_currencies = len({row.currency for row in eligible_rows}) > 1
    eligible_rows.sort(key=lambda row: row.total)
    if len(eligible_rows) >= minimum_comparable_quotes and not mixed_currencies:
        selected = eligible_rows[0]
        status = "decision_ready"
        recommendation = {
            "supplier_id": selected.supplier_id,
            "supplier_name": selected.supplier_name,
            "reason": "Lowest supported comparable total among suppliers that pass every mandatory gate.",
            "buyer_authority": "Buyer approval is still required. This is not an award or purchase.",
        }
    else:
        status = "incomplete"
        recommendation = {
            "supplier_id": None,
            "supplier_name": None,
            "reason": "Eligible offers use different currencies. Obtain comparable terms before ranking their totals."
            if mixed_currencies
            else f"Only {len(eligible_rows)} fully comparable eligible offer(s); {minimum_comparable_quotes} required.",
            "buyer_authority": "Resolve the listed unknowns or change completion criteria explicitly.",
        }
    result_rows = [row.to_dict() for row in rows]
    for row in result_rows:
        analysis = commercial_results.get(row["supplier_id"])
        if analysis:
            row["commercial"] = analysis
        row["commercial_action"] = "REJECT" if any(g["status"] == "fail" for g in row["gates"]) else "HOLD" if not row["eligible"] else analysis["commercial_action"] if analysis else "APPROVE"
    recommendation["commercial_action"] = (
        next(row["commercial_action"] for row in result_rows if row["supplier_id"] == recommendation["supplier_id"])
        if recommendation["supplier_id"] else "HOLD"
    )
    return {
        "role": ROLE,
        "status": status,
        "comparison": result_rows,
        "recommendation": recommendation,
        "authority": AUTHORITY,
    }


def expired(value: str | None) -> bool:
    if not value:
        return False
    try:
        parsed = datetime.fromisoformat(value)
        return parsed.replace(tzinfo=parsed.tzinfo or UTC) < datetime.now(UTC)
    except ValueError:
        return True
