"""Supplier Intelligence qualification: applicable evidence before preferences."""

from __future__ import annotations

from dataclasses import asdict, replace
from decimal import Decimal

from saqr.domain.models import GateStatus
from saqr.language.matching.supplier_evidence import restriction
from saqr.language.matching.gates import evaluate_gate
from saqr.language.matching.facts import bound_value, combine_gates, structured_quantity, unit_name, unknown_gate
from saqr.domain.validity import clock, expired, quotation_validity


def evidence_gates(requirements, supplier_id, evidence, quote=None, *, case_id=None,
                   requirement_version=None, source_pages_by_document=None, money_source_contexts=None, as_of=None):
    """One source/freshness rule for qualification and commercial comparison."""
    as_of = as_of or clock()
    source = next((item for item in evidence if quote and item["id"] == quote.get("source_evidence_id")), None)
    current_source = not quote or bool(source and source.get("supplier_id") == supplier_id
        and source["evidence_status"] in {"supported", "supplier_stated"} and not expired(source.get("valid_until"), as_of=as_of))
    validity = quotation_validity(quote, as_of=as_of)
    current_quote = current_source and validity['status'] not in {'expired', 'unresolved'}
    offer, offer_error = None, None
    if quote and quote.get('commercial') and current_quote:
        from saqr.contracts.commercial import CommercialOffer
        from saqr.language.extraction.commercial import validate_sources
        try:
            offer = CommercialOffer.model_validate(quote['commercial'])
            pages = (source_pages_by_document or {}).get((source or {}).get('document_id'))
            validate_sources(offer, pages if pages is not None else [{'page': 1, 'text': (source or {}).get('passage', '')}])
        except (ValueError, TypeError) as exc:
            offer_error = 'Quotation facts need source review: ' + str(exc)
    quote_keys = {"quantity", "lead_time_days", "minimum_order_quantity"}
    gates = []
    for requirement in requirements:
        if not requirement.get('mandatory'):
            continue
        key = requirement['key']
        candidates = []
        for item in evidence:
            if item.get('supplier_id') != supplier_id or item['claim_key'] != key or item['evidence_status'] == 'superseded':
                continue
            if item.get('review_resolved') and item.get('scope') == 'candidate_only' and item['evidence_status'] == 'unresolved':
                continue
            if expired(item.get('valid_until'), as_of=as_of):
                continue
            value, unit, reason = None, None, None
            try:
                if (isinstance(item.get('value'), dict) and item['value'].get('value_type') == 'money'
                        and requirement.get('value_type') != 'money'):
                    raise ValueError('Money evidence cannot establish a nonfinancial requirement')
                value, unit = bound_value(item, case_id=case_id, requirement_version=requirement_version, quote=quote,
                                          source_context=(money_source_contexts or {}).get(item['id']))
                if isinstance(item.get('value'), dict) and item['value'].get('subject_kind') == 'offer':
                    if not current_quote:
                        raise ValueError('Quotation source or validity is no longer current for this offer-bound fact')
                    if offer_error:
                        raise ValueError(offer_error)
                if item['evidence_status'] not in {'supported', 'supplier_stated'}:
                    raise ValueError('Current evidence is contradicted or unresolved')
                problem = restriction(item, requirement, as_of=as_of, quote=quote)
                if problem:
                    raise ValueError(problem)
            except ValueError as exc:
                reason = str(exc)
            candidates.append((item, value, unit, reason))
        if quote and key in quote_keys:
            ids = [quote['source_evidence_id']] if quote.get('source_evidence_id') else []
            reason = offer_error or (None if current_quote else 'Quotation source or validity is no longer current')
            actual, line_ids = quote.get(key), []
            unit = 'day' if key == 'lead_time_days' else 'unit'
            if key == 'quantity' and quote.get('commercial') and not reason:
                try:
                    actual, unit, line_id = structured_quantity(offer)
                    line_ids = [line_id]
                    if quote.get('quantity') is not None and Decimal(str(quote['quantity'])) != Decimal(actual):
                        raise ValueError('Flat and source-backed structured quantities conflict')
                    if requirement.get('unit') and unit_name(requirement['unit']) != unit_name(unit):
                        raise ValueError('Offer quantity unit does not match the confirmed requirement')
                except ValueError as exc:
                    reason = str(exc)
            if not reason and requirement.get('unit') and unit_name(requirement['unit']) != unit_name(unit):
                reason = 'Quotation term units do not match the confirmed requirement'
            if not requirement.get('unit'):
                unit = None  # Legacy unitless rules retain their existing numeric meaning.
            # Reviewed offer facts may fill an absent term. All current bound
            # claims must also agree with a present native/source-backed term.
            bound = [c for c in candidates if isinstance(c[0].get('value'), dict)
                     and c[0]['value'].get('subject_kind') == 'offer']
            if actual is None and not reason and bound:
                gate = combine_gates(requirement, bound, as_of=as_of)
            elif reason:
                gate = unknown_gate(requirement, reason, list(dict.fromkeys(ids + [c[0]['id'] for c in bound])), as_of=as_of)
            elif bound:
                native = ({'id': ids[0]}, actual, unit, None)
                gate = combine_gates(requirement, [native, *bound], as_of=as_of)
                gate = replace(gate, source_line_ids=line_ids)
            else:
                gate = evaluate_gate(requirement, actual, ids[0] if ids else None, as_of=as_of)
                gate = replace(gate, evidence_ids=ids, source_line_ids=line_ids,
                               resolution_reason=gate.explanation if gate.status is GateStatus.UNKNOWN else 'Source-linked current quotation term')
            gates.append(gate)
        else:
            gates.append(combine_gates(requirement, candidates, as_of=as_of))
    return gates, current_source


def supplier_status(gates):
    statuses = [gate['status'] if isinstance(gate, dict) else gate.status.value for gate in gates]
    if 'fail' in statuses:
        return 'failed'
    return 'qualified' if statuses and all(value == 'pass' for value in statuses) else 'unknown'


def qualification_row(requirements, supplier, evidence, quote=None, **context):
    gates, _ = evidence_gates(requirements, supplier["id"], evidence, quote, **context)
    status = supplier_status(gates)
    return {"supplier_id": supplier["id"], "supplier_name": supplier["name"],
            "qualification_status": status, "gates": [asdict(gate) for gate in gates]}
