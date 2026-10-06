"""Coordinate the approved sourcing roles through durable case state."""

from __future__ import annotations

from typing import Any

from saqr.agents.commercial_comparison import compare
from saqr.agents.sourcing_brief import prepare_brief
from saqr.context.assessment import assess_context
from saqr.context.builder import build_current_context
from saqr.context.controller import select_response
from saqr.context.interventions import record_intervention
from saqr.storage.database import json_text, utc_now
from saqr.storage.repository import CaseRepository, new_id


class CaseFlow:
    def __init__(self, repository: CaseRepository) -> None:
        self.repository = repository

    def create_from_request(self, request: dict[str, Any]) -> str:
        if request.get("requirements") is None:
            brief = prepare_brief(request["description"], request["jurisdiction"])
            requirements = brief["requirements"]
            unresolved = brief["unresolved_questions"]
        else:
            requirements = request["requirements"]
            unresolved = []
        return self.repository.create_case(
            title=request["title"],
            description=request["description"],
            category=request["category"],
            jurisdiction=request["jurisdiction"],
            language=request["language"],
            mandate=request["mandate"],
            completion=request["completion"],
            requirements=requirements,
            unresolved=unresolved,
        )

    def process_event(self, case_id: str, *, event_id: str, event_type: str, payload: dict[str, Any]) -> dict[str, Any]:
        self.repository.require_case(case_id)
        now = utc_now()
        with self.repository.database.transaction() as connection:
            existing = connection.execute("SELECT outcome FROM events WHERE event_id=?", (event_id,)).fetchone()
            if existing:
                return {"event_id": event_id, "status": "duplicate_ignored", "outcome": existing[0]}
            connection.execute(
                "INSERT INTO events(event_id,case_id,event_type,payload_json,received_at) VALUES (?,?,?,?,?)",
                (event_id, case_id, event_type, json_text(payload), now),
            )
            if event_type == "supplier_reply":
                connection.execute(
                    "UPDATE cases SET status='active', phase='clarification', updated_at=? WHERE id=?",
                    (now, case_id),
                )
                outcome = "case_resumed"
            elif event_type == "deadline_elapsed":
                connection.execute(
                    "UPDATE cases SET status='needs_buyer', updated_at=? WHERE id=?", (now, case_id)
                )
                outcome = "buyer_attention_required"
            else:
                outcome = "recorded"
            connection.execute(
                "UPDATE events SET processed_at=?, outcome=? WHERE event_id=?", (now, outcome, event_id)
            )
            self.repository._audit(connection, case_id, "workflow", "event_processed", {"event_id": event_id, "event_type": event_type, "outcome": outcome})
        return {"event_id": event_id, "status": "processed", "outcome": outcome}

    def assess_and_control(
        self,
        case_id: str,
        *,
        supplier_id: str | None = None,
        proposal: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        context = build_current_context(self.repository, case_id, supplier_id)
        assessment = assess_context(context, proposal)
        decision = select_response(assessment)
        intervention_id = record_intervention(
            self.repository,
            case_id=case_id,
            action_id=None,
            response=decision["response"],
            reason=decision["reason"],
            assessment=assessment,
            result={"status": "requested", "reassessment_required": decision["response"] not in {"continue", "stop"}},
        )
        return {"assessment": assessment, "decision": decision, "intervention_id": intervention_id}

    def compare_case(self, case_id: str) -> dict[str, Any]:
        view = self.repository.get_case_view(case_id)
        if view["status"] == "stopped":
            raise ValueError("Stopped cases cannot be compared")
        requirement_record = view["requirements"]
        if not requirement_record:
            raise ValueError("The case has no requirement version")
        latest_quotes = self.repository.latest_quotations(case_id)
        result = compare(
            requirements=requirement_record["requirements"],
            suppliers=view["suppliers"],
            quotations=latest_quotes,
            evidence=view["evidence"],
            minimum_comparable_quotes=int(view["completion"].get("minimum_comparable_quotes", 2)),
        )
        evidence_version = max((int(item["version"]) for item in view["evidence"]), default=0)
        package_id = self.repository.record_decision_package(
            case_id,
            status=result["status"],
            recommendation=result["recommendation"],
            comparison=result["comparison"],
            evidence_version=evidence_version,
        )
        self._persist_conditions(case_id, result["comparison"])
        return {**result, "package_id": package_id}

    def _persist_conditions(self, case_id: str, rows: list[dict[str, Any]]) -> None:
        now = utc_now()
        with self.repository.database.transaction() as connection:
            connection.execute("DELETE FROM commercial_conditions WHERE case_id=?", (case_id,))
            for row in rows:
                supplier_status = "qualified" if row["eligible"] else (
                    "failed" if any(gate["status"] == "fail" for gate in row["gates"]) else "unknown"
                )
                connection.execute(
                    "UPDATE suppliers SET qualification_status=?, updated_at=? WHERE id=? AND case_id=?",
                    (supplier_status, now, row["supplier_id"], case_id),
                )
                for gate in row["gates"]:
                    connection.execute(
                        """INSERT INTO commercial_conditions(
                            id,case_id,supplier_id,condition_key,operator,expected_json,actual_json,
                            status,explanation,source_evidence_id,created_at
                        ) VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                        (
                            new_id("condition"),
                            case_id,
                            row["supplier_id"],
                            gate["key"],
                            "evaluated",
                            json_text(gate["expected"]),
                            json_text(gate["actual"]),
                            gate["status"],
                            gate["explanation"],
                            gate.get("evidence_id"),
                            now,
                        ),
                    )

    def create_development_scenario(self) -> str:
        """Create the documented illustrative case as labelled replay data."""
        requirements = [
            {"key": "quantity", "label": "Requested quantity", "value": 200, "mandatory": True, "operator": "gte", "unit": "units"},
            {"key": "lead_time_days", "label": "Maximum delivery time", "value": 10, "mandatory": True, "operator": "lte", "unit": "days"},
            {"key": "standard", "label": "Product standard", "value": "EN 1335", "mandatory": True, "operator": "equals", "unit": None},
        ]
        case_id = self.repository.create_case(
            title="200 ergonomic task chairs",
            description="Development replay: source 200 ergonomic task chairs meeting EN 1335 for delivery within 10 days in the UAE.",
            category="repeat-purchase-goods",
            jurisdiction="UAE",
            language="en",
            mandate={
                "allowed_actions": ["draft_rfq", "sandbox_send", "clarify_terms", "follow_up", "request_revision", "compare_offers"],
                "allowed_recipients": [],
                "max_follow_ups": 2,
                "max_negotiation_rounds": 2,
                "operating_budget": "0",
                "purchase_authority": False,
            },
            completion={"minimum_qualified_suppliers": 1, "minimum_comparable_quotes": 1, "require_all_mandatory_supported": True},
            requirements=requirements,
            unresolved=[],
            data_label="development_fixture",
        )
        supplier_a = self.repository.add_supplier(case_id, name="Fixture Supplier A", website=None, data_label="development_fixture")
        supplier_b = self.repository.add_supplier(case_id, name="Fixture Supplier B", website=None, data_label="development_fixture")
        supplier_c = self.repository.add_supplier(case_id, name="Fixture Supplier C", website=None, data_label="development_fixture")

        standard_evidence: dict[str, str] = {}
        for supplier_id, label in ((supplier_a, "A"), (supplier_b, "B"), (supplier_c, "C")):
            standard_evidence[supplier_id] = self.repository.add_evidence(
                case_id,
                {
                    "supplier_id": supplier_id,
                    "claim_key": "standard",
                    "claim_type": "product_compliance",
                    "value": "EN 1335",
                    "evidence_status": "supplier_stated",
                    "source_label": f"Development fixture quotation {label}",
                    "passage": "Quoted chair model states compliance with EN 1335.",
                    "scope": "quoted_model",
                    "version": 1,
                    "confidentiality": "case",
                },
            )

        quote_a_1, _ = self.repository.add_quotation(
            case_id,
            {"supplier_id": supplier_a, "currency": "AED", "unit_price": "380", "quantity": 200, "delivery_charge": "800", "lead_time_days": 10, "minimum_order_quantity": 200, "source_evidence_id": standard_evidence[supplier_a]},
        )
        lead_a_1 = self.repository.add_evidence(
            case_id,
            {"supplier_id": supplier_a, "claim_key": "lead_time_days", "claim_type": "commercial_term", "value": 10, "evidence_status": "supplier_stated", "source_label": "Development fixture quotation A revision 1", "passage": "Delivery within 10 days.", "scope": "quotation", "version": 1, "confidentiality": "case"},
        )
        self.repository.add_quotation(
            case_id,
            {"supplier_id": supplier_a, "currency": "AED", "unit_price": "380", "quantity": 200, "delivery_charge": "800", "lead_time_days": None, "minimum_order_quantity": 500, "terms": {"clarification": "Ten-day delivery applies only from 500 units."}, "source_evidence_id": standard_evidence[supplier_a]},
        )
        self.repository.add_evidence(
            case_id,
            {"supplier_id": supplier_a, "claim_key": "lead_time_days", "claim_type": "commercial_term", "value": None, "evidence_status": "unresolved", "source_label": "Development fixture supplier clarification A", "passage": "The quoted ten-day delivery is available only for a minimum order of 500 units; lead time for 200 units is not confirmed.", "scope": "requested_quantity_200", "version": 2, "supersedes_id": lead_a_1, "confidentiality": "case"},
        )

        quote_b_1, _ = self.repository.add_quotation(
            case_id,
            {"supplier_id": supplier_b, "currency": "AED", "unit_price": "420", "quantity": 200, "delivery_charge": "1200", "lead_time_days": 12, "minimum_order_quantity": 100, "source_evidence_id": standard_evidence[supplier_b]},
        )
        lead_b_1 = self.repository.add_evidence(
            case_id,
            {"supplier_id": supplier_b, "claim_key": "lead_time_days", "claim_type": "commercial_term", "value": 12, "evidence_status": "supplier_stated", "source_label": "Development fixture quotation B revision 1", "passage": "Initial lead time: 12 days.", "scope": "quotation", "version": 1, "confidentiality": "case"},
        )
        self.repository.add_quotation(
            case_id,
            {"supplier_id": supplier_b, "currency": "AED", "unit_price": "410", "quantity": 200, "delivery_charge": "1200", "lead_time_days": 8, "minimum_order_quantity": 100, "terms": {"revision_reason": "Supplier confirmed improved lead time and price."}, "source_evidence_id": standard_evidence[supplier_b]},
        )
        self.repository.add_evidence(
            case_id,
            {"supplier_id": supplier_b, "claim_key": "lead_time_days", "claim_type": "commercial_term", "value": 8, "evidence_status": "supplier_stated", "source_label": "Development fixture quotation B revision 2", "passage": "Revised lead time: 8 calendar days for 200 units.", "scope": "requested_quantity_200", "version": 2, "supersedes_id": lead_b_1, "confidentiality": "case"},
        )

        self.repository.add_quotation(
            case_id,
            {"supplier_id": supplier_c, "currency": "AED", "unit_price": "360", "quantity": 200, "delivery_charge": None, "lead_time_days": 9, "minimum_order_quantity": 100, "source_evidence_id": standard_evidence[supplier_c]},
        )
        self.repository.add_evidence(
            case_id,
            {"supplier_id": supplier_c, "claim_key": "lead_time_days", "claim_type": "commercial_term", "value": 9, "evidence_status": "supplier_stated", "source_label": "Development fixture quotation C", "passage": "Delivery in 9 days; delivery charge omitted.", "scope": "requested_quantity_200", "version": 1, "confidentiality": "case"},
        )
        self.repository.audit(case_id, "system", "development_scenario_loaded", {"warning": "All suppliers, quotations and messages in this case are development fixtures, not real market results."})
        self.compare_case(case_id)
        return case_id
