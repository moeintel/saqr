"""Regression checks for the 9 October cross-surface audit, using isolated cases."""
from saqr.storage.database import utc_now
import pytest

from conftest import create_case
from saqr.context.builder import build_current_context
from saqr.evidence.reuse import find_reusable_knowledge
from saqr.storage.repository import CaseRepository
from saqr.workflows.case_flow import CaseFlow
from saqr.model_service.service import ReplayModelService, ModelUnavailable
from saqr.integrations.search.replay import ReplaySearchAdapter
from saqr.contracts.commercial import CommercialOffer
from saqr.agents.commercial_analysis import analyse_offer
from saqr.storage.database import Database


def evidence(repo, case, supplier, value=5, **extra):
    return repo.add_evidence(case, dict(supplier_id=supplier, claim_key="lead_time_days",
        claim_type="capability", value=value, evidence_status="supported",
        source_label="Synthetic fixture", passage=f"Delivery in {value} days", **extra))


def test_reuse_enforces_source_case_access_and_preserves_permitted_reuse(repository):
    target, source = create_case(repository), create_case(repository)
    supplier = repository.add_supplier(source, name="Private supplier", website=None)
    evidence(repository, source, supplier, confidentiality="reusable")
    assert find_reusable_knowledge(repository.scoped({target}), target) == []
    assert len(find_reusable_knowledge(repository.scoped({target, source}), target)) == 1


def test_answer_survives_reopening_and_invalidates_context_without_inventing_requirements(repository):
    case = create_case(repository)
    requirements = repository.requirement_versions(case)[-1]["requirements"]
    repository.revise_requirements(case, requirements, ["Delivery date?"], "Need date", 1)
    view = repository.get_case_view(case)
    question = next(q for q in view["questions"] if q["status"] == "open")
    repository.resolve_question(case, question["id"], "14 May 2027")
    reopened = CaseRepository(repository.database)
    context = build_current_context(reopened, case)
    assert context["buyer_answers"][0]["answer"] == "14 May 2027"
    assert context["open_questions"] == []
    assert context["requirements"]["unresolved"] == []
    assert reopened.requirement_versions(case)[-1]["unresolved"] == ["Delivery date?"]
    assert context["requirements"]["requirements"] == requirements
    assert reopened.require_case(case)["active_requirement_version"] == 2
    assert reopened.context_fingerprint(case) != view["context_fingerprint"]
    before = reopened.context_fingerprint(case)
    reopened.resolve_question(case, question["id"], "15 May 2027")
    assert before != reopened.context_fingerprint(case)
    research = CaseFlow(reopened).research
    research_record = research.start(case, dict(goal="Find event suppliers", location="Abu Dhabi", depth="quick",
        request_key="answered-research", max_requests=12, minutes=5))
    assert "15 May 2027" in research._model_request(case, research_record["state"]).prompt


@pytest.mark.parametrize("names", [("شركة النور", "شركة الأمل"), ("Atlas Events", "Atlas Events")])
def test_distinct_suppliers_do_not_merge_and_repeated_identity_is_idempotent(repository, names):
    case = create_case(repository)
    first = repository.add_supplier(case, name=names[0], website="https://first.example")
    second = repository.add_supplier(case, name=names[1], website="https://second.example")
    assert first != second
    assert repository.add_supplier(case, name=names[0], website="https://first.example/") == first
    assert len(repository.suppliers(case)) == 2


def test_qualification_is_independent_and_portfolio_invalidates_changed_brief(client):
    repo = client.app.state.repository
    case = create_case(repo)
    supplier = repo.add_supplier(case, name="Five-day supplier", website=None)
    source_id = repo.add_evidence(case, dict(supplier_id=supplier, claim_key='lead_time_days', claim_type='capability',
        value={'value':5, 'unit':'days', 'subject_kind':'case', 'subject_ref':supplier,
               'case_id':case, 'requirement_version':1}, scope='case', evidence_status='supported',
        source_label='Synthetic fixture', passage='Delivery in 5 days', observed_at=utc_now()))
    base = f"/api/cases/{case}"
    response = client.post(base + "/qualify")
    assert response.status_code == 200, response.text
    assert response.json()["assessments"][0]["qualification_status"] == "qualified"
    assert repo.get_case_view(case)["decision_packages"] == []
    requirements = repo.requirement_versions(case)[-1]["requirements"]
    requirements[0]["value"] = 3
    repo.revise_requirements(case, requirements, [], "Need three days", 1)
    supplier_view = repo.get_case_view(case)["suppliers"][0]
    listed = repo.portfolio_suppliers(data_class="fixture", case_id=case)["items"][0]
    assert supplier_view["qualification_status"] == listed["qualification_status"] == "needs_check"
    assert listed["qualification_is_stale"] is True
    assert client.post(base + "/qualify").json()["assessments"][0]["qualification_status"] == "unknown"
    repo.add_evidence(case, dict(supplier_id=supplier, claim_key='lead_time_days', claim_type='capability',
        value={'value':5, 'unit':'days', 'subject_kind':'case', 'subject_ref':supplier,
               'case_id':case, 'requirement_version':2}, scope='case', evidence_status='supported',
        source_label='Reviewed synthetic fixture', passage='Delivery in 5 days', observed_at=utc_now(), supersedes_id=source_id))
    assert client.post(base + "/qualify").json()["assessments"][0]["qualification_status"] == "failed"


def test_qualification_does_not_accept_expired_or_contradicted_evidence(repository):
    case = create_case(repository)
    supplier = repository.add_supplier(case, name="Evidence-limited supplier", website=None)
    evidence(repository, case, supplier, valid_until="2020-01-01T00:00:00+00:00")
    assert CaseFlow(repository).qualify_case(case)["assessments"][0]["qualification_status"] == "unknown"
    repository.stop_case(case, "Stop fixture")
    with pytest.raises(ValueError, match="Stopped"):
        CaseFlow(repository).qualify_case(case)


def test_reply_after_buyer_stop_is_recorded_without_resuming_case(repository, monkeypatch):
    case = create_case(repository)
    supplier = repository.add_supplier(case, name="Synthetic reply supplier", website=None)
    require_supplier = repository.require_supplier

    def stop_after_supplier_read(case_id, supplier_id):
        record = require_supplier(case_id, supplier_id)
        repository.stop_case(case, "Buyer stopped before the reply was saved")
        return record

    monkeypatch.setattr(repository, "require_supplier", stop_after_supplier_read)
    reply = CaseFlow(repository).process_event(
        case, event_id="reply-after-stop", event_type="supplier_reply",
        payload={"supplier_id": supplier, "body": "Synthetic supplier clarification."},
    )

    assert reply["outcome"] == "recorded_after_stop"
    view = repository.get_case_view(case)
    assert view["status"] == "stopped"
    assert view["messages"][0]["status"] == "needs_review"
    assert not repository.database.fetch_all("SELECT * FROM outbox")


def test_empty_mandatory_checks_do_not_claim_qualification(repository):
    from saqr.agents.qualification import qualification_row
    case = create_case(repository)
    supplier = repository.add_supplier(case, name="Unchecked supplier", website=None)
    requirements = repository.requirement_versions(case)[-1]["requirements"]
    requirements[0]["mandatory"] = False
    repository.revise_requirements(case, requirements, [], "Only a preference confirmed", 1)
    assert qualification_row([], {"id": supplier, "name": "Unchecked supplier"}, [])["qualification_status"] == "unknown"
    flow = CaseFlow(repository)
    assert flow.qualify_case(case)["assessments"][0]["qualification_status"] == "unknown"
    flow._persist_conditions(case, [{"supplier_id":supplier,"gates":[]}], repository.context_fingerprint(case))
    assert repository.get_case_view(case)["suppliers"][0]["qualification_status"] == "unknown"


def test_upgrade_recovers_answer_without_rewriting_requirements(tmp_path):
    from pathlib import Path
    import shutil
    migrations = Path(__file__).parents[2] / "backend" / "migrations"
    old_migrations = tmp_path / "old-migrations"
    old_migrations.mkdir()
    for path in migrations.glob("*.sql"):
        if path.name < "010":
            shutil.copy2(path, old_migrations / path.name)
    database = Database(tmp_path / "upgrade.db", migrations_path=old_migrations)
    database.migrate()
    repo = CaseRepository(database)
    case = create_case(repo)
    database.execute("""INSERT INTO unresolved_questions(id,case_id,question,materiality,status,created_at,resolved_at)
        VALUES ('legacy-question',?,'Delivery date?','material','resolved','2026-10-08','2026-10-09')""", (case,))
    repo.audit(case, "buyer", "question_resolved", {"question_id":"legacy-question","answer":"14 May 2027"})
    original = repo.requirement_versions(case)
    database.migrations_path = migrations
    database.migrate()
    database.migrate()
    context = build_current_context(repo, case)
    assert context["buyer_answers"][0]["answer"] == "14 May 2027"
    assert context["buyer_answers"][0]["answered_requirement_version"] is None
    assert repo.requirement_versions(case) == original


def test_total_basis_requires_supporting_source_wording():
    from saqr.language.extraction.commercial import validate_sources
    offer = CommercialOffer.model_validate({"quoted_grand_total":"100", "quoted_total_basis":"including_tax",
        "total_source":{"page":1,"excerpt":"Grand total 100"}})
    with pytest.raises(ValueError, match="tax basis"):
        validate_sources(offer, [{"page":1,"text":"Grand total 100"}])


@pytest.mark.parametrize("basis,total", [("including VAT", "105"), ("before tax", "100")])
def test_grand_total_reconciles_against_stated_tax_basis(basis, total):
    offer = CommercialOffer.model_validate({"currency":"AED", "quoted_grand_total":total,
        "total_source":{"page":1,"excerpt":f"Grand total {basis} {total}"},
        "lines":[{"id":"service","category":"Services","description":"Service","rate_basis":"fixed","unit_rate":"100",
                  "source":{"page":1,"excerpt":"Service 100"}}],
        "charges":[{"description":"VAT","kind":"tax","percent":"5","base":"subtotal","base_status":"stated",
                    "source":{"page":1,"excerpt":"VAT 5% on subtotal"}}]})
    result = analyse_offer(offer)
    assert result["conditional_total"] == "105.00"
    assert not any(f["code"] == "grand_total_mismatch" for f in result["flags"])
    bad = offer.model_copy(update={"quoted_grand_total":"106"})
    assert any(f["code"] == "grand_total_mismatch" for f in analyse_offer(bad)["flags"])


def test_ambiguous_tax_basis_remains_unresolved():
    offer = CommercialOffer.model_validate({"quoted_grand_total":"100", "lines":[
        {"id":"service","category":"Services","description":"Service","rate_basis":"fixed","unit_rate":"100",
         "source":{"page":1,"excerpt":"Service 100"}}]})
    assert offer.quoted_total_basis == "unknown"
    assert any("whether the quoted grand total includes tax" in q for q in analyse_offer(offer)["unknowns"])


def test_independent_research_is_visible_in_command_filters_and_model_trace(repository):
    case = create_case(repository)
    model = ReplayModelService({"research_plan":{"action":"search","rationale":"Check suppliers",
        "query":"event suppliers","plan":["Capability"],"coverage":[],"candidates":[],"gaps":[]}})
    flow = CaseFlow(repository, model=model, search=ReplaySearchAdapter([]))
    flow.research.start(case, dict(goal="Find event suppliers",location="Abu Dhabi",depth="quick",
        request_key="independent-research",max_requests=12,minutes=5))
    flow.research.step(case) # deterministic local retrieval
    flow.research.step(case) # existing planning call
    projection = repository.portfolio(data_class="fixture", case_id=case, stage="research")
    assert projection["total"] == 1
    assert projection["items"][0]["execution"]["state"] == "queued"
    assert next(role for role in projection["roles"] if role["stage"] == "research")["assignments"] == 1
    calls = repository.system_record(case)["model_calls"]
    assert len(calls) == 1 and calls[0]["origin"] == "market_research"
    repository.database.execute("UPDATE market_research SET lease_until='2099-01-01T00:00:00+00:00' WHERE case_id=?", (case,))
    running = repository.portfolio(data_class="fixture", case_id=case)["items"][0]
    assert running["execution"]["confirmed_executing_role"] == "Supplier Intelligence"
    repository.stop_case(case, "Stop fixture research")
    stopped = repository.portfolio(data_class="fixture", case_id=case)["items"][0]
    assert stopped["execution"]["state"] == "stopped"
    assert not stopped["execution"]["case_processing"]


def test_writing_bounds_context_and_rejects_oversized_input_before_model_call(repository):
    from saqr.workflows.case_flow import NARRATIVE_MAX_INPUT_BYTES
    class CaptureModel(ReplayModelService):
        calls = 0
        def complete(self, request):
            self.calls += 1
            self.request = request
            return super().complete(request)
    case = create_case(repository)
    for index in range(20):
        repository.add_evidence(case, dict(claim_key=f"source_{index}",claim_type="sourcing_claim",value=True,
            evidence_status="supported",source_label="Long fixture",passage="Long retained passage. "*400))
    model = CaptureModel({"brief":{"text":"Bounded draft","source_ids":[]}})
    flow = CaseFlow(repository, model=model)
    flow.generate_draft(case, dict(surface="brief",request_key="bounded",input_text="Draft brief"))
    assert len(model.request.prompt.encode()) <= NARRATIVE_MAX_INPUT_BYTES
    assert "excerpt_abbreviated" in model.request.prompt
    with pytest.raises(ValueError, match="too much source material"):
        flow.generate_draft(case, dict(surface="brief",request_key="oversized",input_text="X"*NARRATIVE_MAX_INPUT_BYTES))
    assert model.calls == 1
    assert len(repository.get_case_view(case)["drafts"]) == 1


def test_failed_writing_keeps_provider_usage(repository):
    class BilledFailure(ReplayModelService):
        def complete(self, request):
            raise ModelUnavailable("Malformed billed response", attribution={"provider":"fixture", "model_id":"fixture-model",
                "input_units":700,"output_units":80,"latency_ms":10})
    case = create_case(repository)
    draft = CaseFlow(repository, model=BilledFailure({})).generate_draft(case, dict(surface="brief",request_key="failure",input_text="Draft"))
    assert draft["status"] == "failed"
    call = repository.system_record(case)["model_calls"][0]
    assert call["input_units"] == 700 and call["output_units"] == 80
