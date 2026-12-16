"""Fictional supplier examples for the proposed policy. No model or live sources."""
from datetime import UTC, datetime, timedelta
from time import monotonic

import pytest

from saqr.contracts.schemas import EvidenceInput, RequirementInput
from saqr.controls.access import AccessService
from saqr.controls.operations import acting_as
from saqr.workflows.case_flow import CaseFlow
from saqr.workflows.research_order import conditions, scope_hash, ORDER_VERSION
from saqr.workflows.research_policy import policy_snapshot
from saqr.workflows.research_requirements import RequirementScreen, POLICY
from saqr.workflows.saved_case_retrieval import inventory


OWNER = "principal_development_owner"
WARRANTY = RequirementInput(
    key="warranty_years", label="Warranty in years", mandatory=True,
    operator="gte", value=3, value_type="number",
).model_dump()
AUTHORITY = RequirementInput(
    key="authorized_distributor", label="Authorized distributor", mandatory=True,
    operator="true", value=True, value_type="boolean",
).model_dump()


def _research_result(repo, cid, sid, rule):
    state = {
        "goal": "Find office chairs", "mode": "suppliers", "source_mode": "case",
        "specific_purchase": "office chairs", "category_group": "Marketing & Media",
        "location": "Dubai", "language": "en", "requirement_version": 1,
        "directory_actor_id": OWNER, "source_policy": policy_snapshot([rule]),
        "unified": {"version": 2, "authorization": {"requirement_screening": POLICY}},
    }
    state["research_conditions"] = conditions(repo, cid, state)
    state["order"] = {
        "version": ORDER_VERSION, "confirmed": True, "receipt_current": True,
        "confirmed_scope_hash": scope_hash(repo, cid, state),
    }
    pool = inventory(repo.database, OWNER, cid, category="Marketing & Media", area="Dubai")
    screen = RequirementScreen(repo.database, state, cid, deadline=monotonic() + 2)
    receipt = screen.finish(screen.select({"saved_case": pool}))
    assert receipt["status"] == "complete", receipt["reason"]
    rows = receipt["pools"]["saved_case"]
    matches = [c["status"] for row in rows["selected"] + rows["excluded"]
               if row["subject_ref"] == sid for c in row["checks"]
               if c["requirement_key"] == "req:" + rule["key"]]
    assert len(matches) == 1
    return matches[0]


@pytest.mark.parametrize("rule,value,age,passage,screen,decision", [
    pytest.param(AUTHORITY, True, 1, "Fictional Chairs says it is authorized.",
                 "unknown", "unknown", id="self-claim"),
    pytest.param(WARRANTY, 3, 45, "Three year warranty.",
                 "unknown", "unknown", id="stale-undated-expiry"),
    pytest.param(WARRANTY, 3, 1, "Three year warranty.",
                 "pass", "qualified", id="current-three-years"),
    pytest.param(WARRANTY, 2, 1, "Two year warranty.",
                 "fail", "failed", id="current-two-years"),
    pytest.param(dict(WARRANTY, key="warranty"), 3, 1, "Fictional Chairs offers a 3 month warranty.",
                 "unknown", "unknown", id="unit-missing-in-key-and-rule"),
    pytest.param(WARRANTY, 3, 1, "Fictional Chairs offers a 3 month warranty.",
                 "unknown", "unknown", id="wrong-duration"),
    pytest.param(WARRANTY, 3, 1, "Fictional Chairs offers a warranty for 3 chairs.",
                 "unknown", "unknown", id="wrong-count"),
    pytest.param(WARRANTY, 3, 1, "A 2 year warranty and delivery in 3 days.",
                 "unknown", "unknown", id="wrong-number"),
    pytest.param(dict(AUTHORITY, key="protective_cover", label="Protective cover"), True,
                 1, "Fictional Chairs says it carries insurance.",
                 "unknown", "unknown", id="generic-name-cannot-grant-authority"),
])
@pytest.mark.parametrize("direct", [False, True], ids=["qualification-first", "comparison-first"])
def test_one_fact_across_three_checks(repository, rule, value, age, passage, screen, decision, direct):
    access = AccessService(repository.database)
    access.ensure_development_principal()
    with acting_as(OWNER):
        cid = repository.create_case(
            title="Test chair supplier", description="Investigate a fictional sourcing requirement.",
            category="Marketing & Media", jurisdiction="Dubai", language="en",
            mandate={"allowed_actions": ["compare_offers"], "purchase_authority": False},
            completion={"minimum_comparable_quotes": 1, "minimum_qualified_suppliers": 1},
            requirements=[rule], unresolved=[], data_label="development_fixture",
        )
        access.grant_case(OWNER, cid, "owner", granted_by="test")
        sid = repository.add_supplier(cid, name="Fictional Chairs", website=None)
        repository.add_evidence(cid, EvidenceInput(
            supplier_id=sid, claim_key=rule["key"], value=value, scope="company",
            evidence_status="supplier_stated", source_label="Test supplier statement",
            observed_at=(datetime.now(UTC) - timedelta(days=age)).isoformat(),
            passage=passage, claim_type="sourcing_claim",
        ).model_dump())
        assert _research_result(repository, cid, sid, rule) == screen
        flow = CaseFlow(repository)
        if not direct:
            assert flow.qualify_case(cid)["assessments"][0]["qualification_status"] == decision
        result = flow.compare_case(cid)
        assert repository.get_case_view(cid)["suppliers"][0]["qualification_status"] == decision
        assert result["completion"]["qualified_supplier_count"] == int(decision == "qualified")
        assert result["completion"]["comparable_offer_count"] == 0


@pytest.mark.parametrize("other,status", [
    ("3.000000000000000000000000000010", "pass"),
    ("3.00000000000000000000000000002", "unknown"),
])
def test_exact_numeric_agreement_in_both_paths(other, status):
    from saqr.language.matching.facts import combine_gates
    from saqr.workflows.research_requirements import combine, compare

    values = ("3.00000000000000000000000000001", other)
    rule = dict(WARRANTY, expected=3, text=WARRANTY["label"])
    checks = [compare(rule, value, None, source_ref=str(i), fact_ref=str(i))
              for i, value in enumerate(values)]
    assert combine(rule, checks)["status"] == status
    candidates = [(dict(id=str(i)), value, None, None) for i, value in enumerate(values)]
    assert combine_gates(WARRANTY, candidates).status.value == status


def test_new_passage_requires_the_complete_unit_basis():
    from saqr.language.matching.facts import measurement_error

    rule = dict(key="capacity", value_type="number", unit="kg per desk")
    assert measurement_error(rule, 80, "Rated for 80 kg per desk.", reviewing=True) is None
    assert measurement_error(rule, 80, "Rated for 80 kg.", reviewing=True)
    assert measurement_error(dict(rule, unit="kg"), 80, "Rated for 80 kg per desk.", reviewing=True)
    assert measurement_error(dict(rule, unit="kg"), 80, "Rated for 80 kg/desk.", reviewing=True)
    assert measurement_error(rule, 80, "Capacity 80.", reviewing=True)
