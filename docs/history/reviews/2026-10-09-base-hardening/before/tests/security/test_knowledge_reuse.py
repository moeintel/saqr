from datetime import UTC, datetime, timedelta

from conftest import create_case
from saqr.evidence.reuse import find_reusable_knowledge


def _evidence(supplier_id: str, confidentiality: str, valid_until: str | None = None) -> dict:
    return {
        "supplier_id": supplier_id,
        "claim_key": "standard",
        "claim_type": "product_compliance",
        "value": "EN 1335",
        "evidence_status": "supported",
        "source_label": "Reviewed internal record",
        "passage": "The reviewed product record supports EN 1335.",
        "scope": "quoted_model",
        "valid_until": valid_until,
        "version": 1,
        "confidentiality": confidentiality,
    }


def test_reuse_excludes_case_confidential_evidence_and_requires_recheck(repository) -> None:
    source = create_case(repository, title="Source")
    target = create_case(repository, title="Target")
    supplier = repository.add_supplier(source, name="Fixture Supplier", website=None, data_label="development_fixture")
    repository.add_evidence(source, _evidence(supplier, "case"))
    repository.add_evidence(
        source,
        _evidence(supplier, "reusable", (datetime.now(UTC) - timedelta(days=1)).isoformat()),
    )

    candidates = find_reusable_knowledge(repository, target)
    assert len(candidates) == 1
    assert candidates[0]["confidentiality"] == "reusable"
    assert candidates[0]["fresh"] is False
    assert candidates[0]["request_conditions_match"] is False
    assert candidates[0]["current_claim"] is False
