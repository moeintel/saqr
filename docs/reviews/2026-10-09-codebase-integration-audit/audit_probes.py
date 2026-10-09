"""Read-only product audit: reproduce current defects using temporary fixtures.

These assertions document observed defects, not the desired product behavior.
No live model, source service, user database or external mailbox is used.
Run from backend: uv run python ../docs/reviews/2026-10-09-codebase-integration-audit/audit_probes.py
"""
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "tests/security"))
from conftest import create_case
from test_settings_center import client_for, sign_in
from saqr.agents.commercial_analysis import analyse_offer
from saqr.context.builder import build_current_context
from saqr.contracts.commercial import CommercialOffer
from saqr.integrations.search.replay import ReplaySearchAdapter
from saqr.model_service.service import ReplayModelService
from saqr.storage.repository import CaseRepository
from saqr.workflows.case_flow import CaseFlow


def main():
    receipts = {}
    with TemporaryDirectory(prefix="saqr-integration-audit-") as directory:
        client = client_for(Path(directory))
        repo = CaseRepository(client.app.state.database)
        target = create_case(repo, title="Permitted audit case")
        source = create_case(repo, title="Ungranted audit case")
        supplier = repo.add_supplier(source, name="Private audit supplier", website=None)
        repo.add_evidence(source, dict(supplier_id=supplier, claim_key="capability", claim_type="sourcing_claim", value="Synthetic private observation", evidence_status="supported", source_label="Synthetic source", passage="Synthetic private observation from an ungranted case.", confidentiality="reusable"))
        principal, csrf = sign_in(client, "audit-buyer", "buyer", case_id=target, access_level="owner")
        assert client.get(f"/api/cases/{source}").status_code == 403
        knowledge = client.get(f"/api/cases/{target}/knowledge")
        assert knowledge.status_code == 200
        assert knowledge.json()["candidates"][0]["source_case_id"] == source
        assert client.get("/api/portfolio/knowledge").json()["total"] == 0
        receipts["ungranted_reusable_evidence"] = {"source_case_read": 403, "target_reuse_read": 200, "foreign_observations_returned": len(knowledge.json()["candidates"]), "portfolio_observations": 0}

        repo.revise_requirements(target, repo.requirement_versions(target)[-1]["requirements"], ["What date must delivery meet?"], "Audit question", expected_version=1)
        question = next(q for q in repo.get_case_view(target)["questions"] if q["status"] == "open")
        answer = "14 May 2027"
        response = client.post(f"/api/cases/{target}/questions/{question['id']}/resolve", json={"answer": answer}, headers={"X-CSRF-Token": csrf})
        assert response.status_code == 200, response.text
        context = build_current_context(repo, target)
        assert answer not in json.dumps(context)
        assert any(event["detail"].get("answer") == answer for event in repo.get_case_view(target)["activity"])
        receipts["buyer_answer_context"] = {"save_status": 200, "question_resolved": True, "answer_retained_in_audit": True, "answer_in_agent_context": False, "requirement_version_after_answer": repo.require_case(target)["active_requirement_version"]}

        first = repo.add_supplier(target, name="شركة النور", website="https://first.example.com")
        second = repo.add_supplier(target, name="شركة الأمل", website="https://second.example.com")
        assert first == second
        receipts["distinct_arabic_suppliers"] = {"different_names_and_websites": True, "same_supplier_id_returned": True, "saved_supplier_count": len(repo.suppliers(target))}
        first = repo.add_supplier(target, name="Atlas Events", website="https://atlas-one.example.com")
        second = repo.add_supplier(target, name="Atlas Events", website="https://atlas-two.example.com")
        assert first == second
        receipts["ambiguous_same_name_suppliers"] = {"different_websites": True, "same_supplier_id_returned": True, "second_website_retained": False}

        _, admin_csrf = sign_in(client, "audit-admin", "workspace_admin", "operator", "release_owner")
        config = next(v for v in client.get("/api/settings/administration").json()["configurations"] if v["status"] == "active")["config"]
        config["session_minutes"] = 15
        config["operating_scope"]["category"] = "Audit changed category"
        headers = {"X-CSRF-Token": admin_csrf}
        draft = client.post("/api/settings/configurations", json={"config": config, "reason": "Audit activation"}, headers=headers)
        assert draft.status_code == 201
        config_id = draft.json()["id"]
        assert client.post(f"/api/settings/configurations/{config_id}/validate", json={}, headers=headers).status_code == 200
        activated = client.post(f"/api/settings/configurations/{config_id}/activate", json={}, headers=headers)
        assert activated.status_code == 200
        status = client.get("/api/settings/administration").json()
        assert status["identity"]["session_minutes"] == 60
        reopened = client_for(Path(directory))
        assert reopened.app.state.auth_settings.session_minutes == 60
        receipts["active_config_runtime"] = {"active_session_minutes": 15, "running_session_minutes": 60, "session_minutes_after_restart": 60, "active_category": "Audit changed category", "runtime_scope_category": client.get("/api/runtime-status").json()["validated_scope"]["category"]}

        plan = {"action": "search", "rationale": "Investigate permitted sources", "query": "audit event suppliers", "plan": ["Service capability"], "coverage": [], "candidates": [], "gaps": []}
        flow = CaseFlow(repo, model=ReplayModelService({"research_plan": plan}), search=ReplaySearchAdapter([]))
        flow.research.start(target, dict(goal="Find suppliers for this audit", location="Abu Dhabi", depth="quick", request_key="audit-research", max_requests=12, minutes=5))
        flow.research.step(target)
        actions = repo.database.fetch_all("SELECT kind FROM research_actions WHERE case_id=?", (target,))
        assert actions == [{"kind": "model"}]
        assert repo.system_record(target)["model_calls"] == []
        receipts["settings_model_trace"] = {"research_model_actions": 1, "system_record_model_calls": 0}
        command = repo.portfolio(data_class="fixture", case_id=target)
        assert command["items"][0]["execution"]["state"] == "not_started"
        assert repo.portfolio(data_class="fixture", case_id=target, stage="research")["total"] == 0
        receipts["standalone_research_command"] = {"research_status": repo.get_case_view(target)["research"]["status"], "command_execution_state": command["items"][0]["execution"]["state"], "research_stage_filter_matches": 0}

        class CaptureModel(ReplayModelService):
            def complete(self, request):
                self.request = request
                return super().complete(request)

        model = CaptureModel({"brief": {"text": "Audit draft", "source_ids": []}})
        for index in range(20):
            repo.add_evidence(target, dict(claim_key=f"audit_{index}", claim_type="sourcing_claim", value=True, evidence_status="supported", source_label="Synthetic long evidence", passage="Synthetic retained source. " * 400))
        CaseFlow(repo, model=model).generate_draft(target, dict(surface="brief", supplier_id=None, request_key="audit-large-context", input_text="Audit"))
        assert len(model.request.prompt) > 200_000
        receipts["narrative_input_allowance"] = {"accepted_prompt_characters": len(model.request.prompt), "output_limit": model.request.max_output_tokens, "input_cap_checked": False, "live_model_called": False}

        independent = create_case(repo, title="Qualification authority audit")
        repo.revise_authority(independent, {"allowed_actions": ["draft_rfq"], "allowed_recipients": [], "max_follow_ups": 0, "max_negotiation_rounds": 0, "purchase_authority": False}, {"minimum_comparable_quotes": 1}, "Qualification only", 1)
        repo.add_supplier(independent, name="Qualification audit supplier", website=None)
        try:
            CaseFlow(repo, model=ReplayModelService({})).compare_case(independent)
        except PermissionError as exc:
            receipts["standalone_qualification"] = {"ui_handler": "api.compare", "error": str(exc), "separate_qualification_route_exists": False}
        else:
            raise AssertionError("Expected comparison-authority rejection")

        stale_case = create_case(repo, title="Stale supplier qualification audit")
        authority = repo.require_case(stale_case)
        authority["mandate"]["allowed_actions"].append("compare_offers")
        repo.revise_authority(stale_case, authority["mandate"], authority["completion"], "Allow comparison", 1)
        stale_supplier = repo.add_supplier(stale_case, name="Stale status supplier", website=None)
        repo.add_evidence(stale_case, dict(supplier_id=stale_supplier, claim_key="lead_time_days", claim_type="capability", value=5, evidence_status="supported", source_label="Synthetic source", passage="Lead time five days."))
        CaseFlow(repo, model=ReplayModelService({})).compare_case(stale_case)
        assert repo.suppliers(stale_case)[0]["qualification_status"] == "qualified"
        requirements = repo.requirement_versions(stale_case)[-1]["requirements"]
        requirements[0]["value"] = 3
        repo.revise_requirements(stale_case, requirements, [], "Need three days", expected_version=1)
        current = repo.get_case_view(stale_case)
        listed = repo.portfolio_suppliers(data_class="fixture", case_id=stale_case)["items"][0]
        assert current["latest_decision_package"]["is_stale"] is True
        assert listed["qualification_status"] == "qualified"
        receipts["stale_portfolio_qualification"] = {"new_maximum_days": 3, "supplier_evidence_days": 5, "decision_is_stale": True, "portfolio_qualification_status": listed["qualification_status"], "portfolio_stale_marker": listed.get("is_stale")}

    offer = CommercialOffer.model_validate({"currency": "AED", "currency_source": {"page": 1, "excerpt": "All prices AED"}, "quoted_subtotal": "100", "quoted_grand_total": "105", "total_source": {"page": 1, "excerpt": "Subtotal 100; VAT 5; Grand total including VAT 105"}, "lines": [{"id": "service", "category": "Service", "description": "Fixed service", "rate_basis": "fixed", "unit_rate": "100", "quoted_total": "100", "source": {"page": 1, "excerpt": "Service 100"}}], "charges": [{"description": "VAT", "kind": "tax", "percent": "5", "base": "subtotal", "base_status": "stated", "source": {"page": 1, "excerpt": "VAT 5% on subtotal"}}]})
    assessment = analyse_offer(offer)
    assert assessment["conditional_total"] == "105.00"
    assert any(flag["code"] == "grand_total_mismatch" for flag in assessment["flags"])
    receipts["tax_inclusive_grand_total"] = {"source_total_including_tax": "105", "calculated_payable": assessment["conditional_total"], "false_grand_total_mismatch": True, "commercial_action": assessment["commercial_action"]}
    print(json.dumps(receipts, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
