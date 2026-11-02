"""Commercial Intelligence Agent: evidence, commercial analysis and mandatory gates."""

from __future__ import annotations

from saqr.contracts.roles import ROLE_GUIDANCE_LABELS

from decimal import Decimal, InvalidOperation
from typing import Any

from saqr.domain.models import GateResult, GateStatus, QuoteValue, SupplierComparison
from saqr.agents.qualification import evidence_gates, expired
from saqr.contracts.commercial import CommercialOffer
from saqr.agents.commercial_analysis import analyse_offer
from saqr.agents.commercial_ranking import preference_scores, lifecycle_cost, rank
from saqr.language.extraction.commercial import validate_sources
from saqr.domain.validity import clock, quotation_validity


ROLE = ROLE_GUIDANCE_LABELS['comparison']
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
    minimum_qualified_suppliers: int | None = None,
    unreviewed_supplier_ids: set[str] | None = None,
    buyer_questions: list[str] | None = None,
    source_pages_by_document: dict[str, list[dict]] | None = None,
    completion: dict | None = None,
    document_review_incomplete: bool = False,
    case_id: str | None = None,
    requirement_version: int | None = None,
    as_of=None,
) -> dict[str, Any]:
    rows: list[SupplierComparison] = []
    as_of = as_of or clock()
    commercial_results: dict[str, dict] = {}
    metrics = {}
    completion = completion or {}
    for supplier in suppliers:
        quote = next(
            (item for item in quotations if item["supplier_id"] == supplier["id"]), None
        )
        quote_source = next((item for item in evidence if quote and item["id"] == quote.get("source_evidence_id")), None)
        fact_context = dict(case_id=case_id, requirement_version=requirement_version,
                            source_pages_by_document=source_pages_by_document, as_of=as_of)
        gates, current_quote_source = evidence_gates(requirements, supplier["id"], evidence, quote, **fact_context)
        if document_review_incomplete:
            gates.append(GateResult('document:coverage', 'Selected extracted text review', GateStatus.UNKNOWN,
                'All selected extracted text reviewed', None,
                'Review all selected document text and confirm its linked requirements before relying on this comparison.', None))

        unknowns: list[str] = []
        preferences, preference_unknowns = preference_scores(requirements, supplier["id"], evidence, quote, **fact_context)
        unknowns.extend(preference_unknowns)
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
            source_error = None
            try:
                validate_sources(offer, pages)
            except (ValueError, TypeError) as exc:
                source_error = 'Quotation facts do not match the retained source fields or clauses; review the original document: ' + str(exc)
                unknowns.append(source_error)
            analysis = analyse_offer(offer, evidence, as_of=as_of, validity=quotation_validity(quote, as_of=as_of))
            if source_error:
                analysis = {**analysis, 'conditional_total': None, 'commercial_action': 'HOLD',
                            'unknowns': [source_error, *analysis['unknowns']]}
            commercial_results[supplier["id"]] = analysis
            unknowns.extend(analysis["unknowns"])
            quote_value = QuoteValue(analysis["currency"], _decimal(analysis["conditional_total"]), 1, Decimal(0))
            if expired(quote.get("valid_until"), as_of=as_of):
                unknowns.append("Quotation validity has expired; request current terms")
        elif quote:
            unknowns.append("Review material commercial terms in a source-linked structured offer before treating this flat quotation as complete")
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
            if expired(quote.get("valid_until"), as_of=as_of):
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
        tco, tco_unknowns = lifecycle_cost(completion.get("tco"), supplier["id"], evidence, quote_value.total if quote_value else None, quote_value.currency if quote_value else None, as_of=as_of)
        unknowns.extend(tco_unknowns)
        metrics[supplier["id"]] = {"preferences":preferences, "tco":tco, "cost":Decimal(tco["total"]) if tco and tco["total"] is not None else quote_value.total if quote_value else None}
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

    eligible_rows = rank(rows, metrics, completion.get("price_weight", 1))
    minimum_qualified_suppliers = (int(completion.get('minimum_qualified_suppliers', 2))
                                   if minimum_qualified_suppliers is None else minimum_qualified_suppliers)
    qualified_count = len({row.supplier_id for row in rows if row.gates
                           and all(gate.status is GateStatus.PASS for gate in row.gates)})
    comparable_count = len({row.supplier_id for row in eligible_rows})
    shortfalls = []
    if qualified_count < minimum_qualified_suppliers:
        shortfalls.append(f'Only {qualified_count} currently qualified supplier(s); {minimum_qualified_suppliers} required.')
    if comparable_count < minimum_comparable_quotes:
        shortfalls.append(f'Only {comparable_count} fully comparable eligible offer(s); {minimum_comparable_quotes} required.')
    counts = {'qualified_supplier_count': qualified_count, 'comparable_offer_count': comparable_count,
              'minimum_qualified_suppliers': minimum_qualified_suppliers,
              'minimum_comparable_quotes': minimum_comparable_quotes, 'shortfalls': shortfalls}
    mixed_currencies = len({row.currency for row in eligible_rows}) > 1
    if not shortfalls and eligible_rows and not mixed_currencies:
        selected = eligible_rows[0]
        status = "decision_ready"
        recommendation = {
            "supplier_id": selected.supplier_id,
            "supplier_name": selected.supplier_name,
            "reason": "Highest declared weighted score among suppliers that pass every mandatory gate; inspect criterion contributions and source evidence." if metrics[selected.supplier_id]["preferences"] else "Lowest supported lifecycle cost within the buyer-defined scope." if completion.get("tco") else "Lowest supported comparable total among suppliers that pass every mandatory gate.",
            "buyer_authority": "Buyer approval is still required. This is not an award or purchase.",
        }
    else:
        status = "incomplete"
        recommendation = {
            "supplier_id": None,
            "supplier_name": None,
            "reason": "Eligible offers use different currencies. Obtain comparable terms before ranking their totals."
            if mixed_currencies
            else ' '.join(shortfalls) or 'No currently eligible offer is available.',
            "buyer_authority": "Resolve the listed unknowns or change completion criteria explicitly.",
        }
    result_rows = [row.to_dict() for row in rows]
    for row in result_rows:
        details = metrics[row["supplier_id"]]
        row["preferences"] = details["preferences"]
        row["tco"] = details["tco"]
        row["ranking"] = details.get("ranking")
        analysis = commercial_results.get(row["supplier_id"])
        if analysis:
            row["commercial"] = analysis
        row["commercial_action"] = "REJECT" if any(g["status"] == "fail" for g in row["gates"]) else "HOLD" if not row["eligible"] else analysis["commercial_action"] if analysis else "APPROVE"
    recommendation["commercial_action"] = (
        next(row["commercial_action"] for row in result_rows if row["supplier_id"] == recommendation["supplier_id"])
        if recommendation["supplier_id"] else "HOLD"
    )
    recommendation['completion'] = counts
    return {
        "role": ROLE,
        "status": status,
        "comparison": result_rows,
        "recommendation": recommendation,
        "authority": AUTHORITY,
        "completion": counts,
    }
