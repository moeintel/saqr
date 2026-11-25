"""Commercial Intelligence Agent: evidence, commercial analysis and mandatory gates."""

from __future__ import annotations

from saqr.contracts.roles import ROLE_GUIDANCE_LABELS

from decimal import Decimal, InvalidOperation
from saqr.contracts.money import admitted, financial_context, MoneyPrecision
from typing import Any

from saqr.domain.models import GateResult, GateStatus, QuoteValue, SupplierComparison
from saqr.agents.qualification import evidence_gates, expired
from saqr.contracts.commercial import CommercialOffer
from saqr.agents.commercial_analysis import analyse_offer
from saqr.agents.commercial_ranking import preference_scores, lifecycle_cost, rank, rank_tender
from saqr.contracts.tender import TenderPolicy, technical_result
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
    money_source_contexts: dict[str, dict | None] | None = None,
    financial_source_contexts: dict[str, dict] | None = None,
    completion: dict | None = None,
    document_review_incomplete: bool = False,
    case_id: str | None = None,
    requirement_version: int | None = None,
    as_of=None,
    tender_assessments: list[dict] | None = None,
    purchase_budget_aed: str | None = None,
) -> dict[str, Any]:
    rows: list[SupplierComparison] = []
    as_of = as_of or clock()
    commercial_results: dict[str, dict] = {}
    metrics = {}
    unresolved_lifecycle = False
    unresolved_applicability = False
    completion = completion or {}
    policy = TenderPolicy.model_validate(completion['tender_scoring']).model_dump() if completion.get('tender_scoring') else None
    for supplier in suppliers:
        quote = next(
            (item for item in quotations if item["supplier_id"] == supplier["id"]), None
        )
        quote_source = next((item for item in evidence if quote and item["id"] == quote.get("source_evidence_id")), None)
        fact_context = dict(case_id=case_id, requirement_version=requirement_version,
                            source_pages_by_document=source_pages_by_document,
                            money_source_contexts=money_source_contexts, as_of=as_of)
        gates, current_quote_source = evidence_gates(requirements, supplier["id"], evidence, quote, **fact_context)
        if document_review_incomplete:
            gates.append(GateResult('document:coverage', 'Selected extracted text review', GateStatus.UNKNOWN,
                'All selected extracted text reviewed', None,
                'Review all selected document text and confirm its linked requirements before relying on this comparison.', None))

        unknowns: list[str] = []
        preference_requirements = [{**r, 'weight': r.get('weight') or 1} for r in requirements] if policy else requirements
        preferences, preference_unknowns = preference_scores(preference_requirements, supplier["id"], evidence, quote, **fact_context)
        if policy:
            # Tender criteria own the declared weighting. Retain the underlying
            # qualitative findings without applying a second preference score.
            for finding in preferences:
                finding.update(weight=None, method='Qualitative finding assessed within the tender matrix')
        else:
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
            context = (financial_source_contexts or {}).get(quote.get('id'))
            if source_error:
                context = {}
            elif context is None:
                # Pure engine callers supply their full source pages. Native
                # publication requires repository-resolved original authority.
                context = {} if case_id is not None else {'pages':pages,
                    'validity_timezone':(quote.get('terms') or {}).get('validity_timezone')}
            analysis = analyse_offer(offer, evidence, as_of=as_of, validity=quotation_validity(quote, as_of=as_of), financial_source_contexts=financial_source_contexts, source_context=context)
            applicability = any(flag['code'] == 'price_applicability_unresolved' for flag in analysis['flags'])
            if applicability and all(gate.status is GateStatus.PASS for gate in gates):
                unresolved_applicability = True
            if applicability:
                analysis = {**analysis, 'conditional_total':None}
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
        tender = None
        if policy:
            assessment = next((a for a in tender_assessments or [] if a['supplier_id'] == supplier['id']), None)
            current = bool(assessment and not assessment.get('is_stale') and quote and assessment.get('quotation_id') == quote['id'])
            tender = technical_result(policy, assessment['assessment'] if current else None)
            tender.update(assessment_id=assessment.get('assessment_id') if assessment else None,
                          is_stale=bool(assessment and not current), commercial_score=None, overall_score=None)
            if tender['status'] == 'pending':
                unknowns.append('A complete current buyer-reviewed technical scorecard is required; missing scores stay pending.')
        if quote and not quote.get("currency"):
            unknowns.append("Currency is not explicitly stated")
        unknowns.extend(
            gate.label for gate in gates if gate.status is GateStatus.UNKNOWN
        )
        try:
            with financial_context():
                tco, tco_unknowns = lifecycle_cost(completion.get("tco"), supplier["id"], evidence, quote_value.total if quote_value else None, quote_value.currency if quote_value else None, as_of=as_of, financial_source_contexts=financial_source_contexts)
        except MoneyPrecision as exc:
            tco, tco_unknowns = None, [str(exc)]
        unknowns.extend(tco_unknowns)
        if tco_unknowns and quote_value and all(gate.status is GateStatus.PASS for gate in gates):
            unresolved_lifecycle = True
        budget = None
        if purchase_budget_aed is not None:
            analysis = commercial_results.get(supplier["id"])
            cap = Decimal(purchase_budget_aed)
            verified_total = (
                quote_value.total if analysis and analysis['supplier_currency'] == 'AED'
                and not analysis['unknowns'] and current_quote_source
                and supplier["id"] not in (unreviewed_supplier_ids or set())
                and not document_review_incomplete
                and all(gate.status is GateStatus.PASS for gate in gates) else None
            )
            if verified_total is None:
                budget = {'status': 'unverified', 'limit': str(cap), 'difference': None}
                unknowns.append('The purchase cap needs a current, verified all-in AED total.')
            else:
                try:
                    with financial_context():
                        difference = admitted(cap) - admitted(verified_total)
                        over = difference < 0
                        budget = {'status': 'over_budget' if over else 'within_budget', 'limit': str(cap),
                                  'difference': str(abs(difference))}
                    if over:
                        unknowns.append('The verified offer exceeds the buyer’s purchase cap.')
                except MoneyPrecision as exc:
                    budget = {'status':'unverified', 'limit':str(cap), 'difference':None}
                    unknowns.append(str(exc))
        metrics[supplier["id"]] = {"preferences":preferences, "tco":tco, "tender":tender,
                                  "purchase_budget":budget, "cost":Decimal(tco["total"]) if tco and tco["total"] is not None else quote_value.total if quote_value else None}
        eligible = (
            bool(quote)
            and all(gate.status is GateStatus.PASS for gate in gates)
            and not unknowns
            and quote_value.total is not None
            and (tender is None or tender['status'] == 'pass')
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

    if unresolved_applicability:
        for row in rows:
            if row.eligible:
                row.eligible = False
                row.unknowns.append('Case price comparability remains unresolved; clarify the governing quotation before using this offer in a recommendation.')
    # An unknown required lifecycle component must not change the cost-normalization
    # pool and thereby rank another supplier as the supported cheapest option.
    eligible_rows = [] if unresolved_lifecycle or unresolved_applicability else rank_tender(rows, metrics, policy) if policy else rank(rows, metrics, completion.get("price_weight", 1))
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
    if unresolved_lifecycle:
        shortfalls.append('Required lifecycle-cost evidence remains unresolved; buyer review is required before a cost-based recommendation.')
    if unresolved_applicability:
        shortfalls.append('Quotation price applicability remains unresolved; buyer clarification is required before comparing or recommending prices.')
    counts = {'qualified_supplier_count': qualified_count, 'comparable_offer_count': comparable_count,
              'minimum_qualified_suppliers': minimum_qualified_suppliers,
              'minimum_comparable_quotes': minimum_comparable_quotes, 'shortfalls': shortfalls}
    mixed_currencies = len({row.currency for row in eligible_rows}) > 1
    tied = bool(policy and len(eligible_rows) > 1 and not mixed_currencies and
                Decimal(metrics[eligible_rows[0].supplier_id]['ranking']['score']) == Decimal(metrics[eligible_rows[1].supplier_id]['ranking']['score']))
    if not shortfalls and eligible_rows and not mixed_currencies and not tied:
        selected = eligible_rows[0]
        status = "decision_ready"
        recommendation = {
            "supplier_id": selected.supplier_id,
            "supplier_name": selected.supplier_name,
            "reason": f"Highest tender score using {policy['technical_weight']}% technical and {policy['commercial_weight']}% commercial, after mandatory gates and the {policy['minimum_technical_score']}/100 technical threshold." if policy else "Highest declared weighted score among suppliers that pass every mandatory gate; inspect criterion contributions and source evidence." if metrics[selected.supplier_id]["preferences"] else "Lowest supported lifecycle cost within the buyer-defined scope." if completion.get("tco") else "Lowest supported comparable total among suppliers that pass every mandatory gate.",
            "buyer_authority": "Buyer approval is still required. This is not an award or purchase.",
        }
    else:
        status = "incomplete"
        recommendation = {
            "supplier_id": None,
            "supplier_name": None,
            "reason": "The highest overall tender scores are tied. Buyer review is required before selecting a supplier."
            if tied else "Eligible offers use different currencies. Obtain comparable terms before ranking their totals."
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
        if details["purchase_budget"] is not None:
            row["purchase_budget"] = details["purchase_budget"]
        if policy:
            row['tender_scoring'] = details['tender']
        analysis = commercial_results.get(row["supplier_id"])
        if analysis:
            row["commercial"] = analysis
        row["commercial_action"] = "REJECT" if any(g["status"] == "fail" for g in row["gates"]) or (policy and details['tender']['status'] == 'fail') else "HOLD" if not row["eligible"] else analysis["commercial_action"] if analysis else "APPROVE"
    recommendation["commercial_action"] = (
        next(row["commercial_action"] for row in result_rows if row["supplier_id"] == recommendation["supplier_id"])
        if recommendation["supplier_id"] else "HOLD"
    )
    recommendation['completion'] = counts
    recommendation['purchase_budget_aed'] = purchase_budget_aed
    return {
        "role": ROLE,
        "status": status,
        "comparison": result_rows,
        "recommendation": recommendation,
        "authority": AUTHORITY,
        "completion": counts,
    }
