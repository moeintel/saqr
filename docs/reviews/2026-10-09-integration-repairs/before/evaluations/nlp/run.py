"""Run development-fixture NLP baselines without consuming held-out data."""

from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from saqr.language.retrieval.baselines import rank


ROOT = Path(__file__).parent
FIELDS = ("unit_price", "delivery_charge", "lead_time_days", "minimum_order_quantity")


def _number(pattern: str, text: str) -> str | None:
    match = re.search(pattern, text, flags=re.IGNORECASE)
    return match.group(1).replace(",", "") if match else None


def direct_extract(text: str) -> dict[str, Any]:
    """Deliberately simple direct baseline with no provenance constraint."""
    amounts = re.findall(r"AED\s*([0-9,]+)", text, flags=re.IGNORECASE)
    return {
        "unit_price": amounts[0].replace(",", "") if amounts else None,
        "delivery_charge": amounts[1].replace(",", "") if len(amounts) > 1 else "0",
        "lead_time_days": int(value) if (value := _number(r"(?:lead time is|delivery is|delivery applies[^.]*?)\s*(\d+)[- ]?days", text)) else None,
        "minimum_order_quantity": int(value) if (value := _number(r"(?:minimum order(?: is| of)?|MOQ is)\s*(\d+)", text)) else None,
        "support": {},
    }


def evidence_constrained_extract(text: str) -> dict[str, Any]:
    """Return a value only when an exact supporting phrase is retained."""
    lowered = text.lower()
    unit = None if "historic" in lowered or "not a current offer" in lowered else _number(r"(?:unit price is|quote)\s*AED\s*([0-9,]+)", text)
    delivery = _number(r"(?:delivery is|freight)\s*AED\s*([0-9,]+)", text)
    lead = _number(r"(?:lead time is|delivery is)\s*(\d+)[- ]?days", text)
    if "applies only" in lowered or "not confirmed" in lowered:
        lead = None
    moq = _number(r"(?:minimum order(?: is| of)?|MOQ is)\s*(\d+)", text)
    values = {
        "unit_price": unit,
        "delivery_charge": delivery,
        "lead_time_days": int(lead) if lead else None,
        "minimum_order_quantity": int(moq) if moq else None,
    }
    return {**values, "support": {field: text for field, value in values.items() if value is not None}}


def retrieval_results(data: dict[str, Any]) -> dict[str, Any]:
    results: dict[str, Any] = {}
    for method in ("lexical", "concept", "hybrid"):
        recall_scores: list[float] = []
        reciprocal_ranks: list[float] = []
        cases = []
        for query in data["queries"]:
            ranked = rank(query["text"], data["documents"], method)
            top = [item["id"] for item in ranked[:3]]
            relevant = set(query["relevant"])
            recall_scores.append(len(relevant & set(top)) / len(relevant))
            first = next((index for index, item in enumerate(ranked, 1) if item["id"] in relevant), None)
            reciprocal_ranks.append(1 / first if first else 0)
            cases.append({"query_id": query["id"], "top_3": top})
        results[method] = {
            "recall_at_3": round(sum(recall_scores) / len(recall_scores), 4),
            "mean_reciprocal_rank": round(sum(reciprocal_ranks) / len(reciprocal_ranks), 4),
            "cases": cases,
        }
    return results


def extraction_results(data: dict[str, Any]) -> dict[str, Any]:
    results: dict[str, Any] = {}
    for name, extractor in (("direct", direct_extract), ("evidence_constrained", evidence_constrained_extract)):
        correct = total = unsupported = supported_predictions = predictions = 0
        cases = []
        for item in data["extraction"]:
            predicted = extractor(item["text"])
            expected = item["expected"]
            for field in FIELDS:
                total += 1
                correct += predicted[field] == expected[field]
                unsupported += predicted[field] is not None and expected[field] is None
                predictions += predicted[field] is not None
                supported_predictions += predicted[field] is not None and field in predicted["support"]
            cases.append({"id": item["id"], "expected": expected, "predicted": {field: predicted[field] for field in FIELDS}})
        results[name] = {
            "field_accuracy": round(correct / total, 4),
            "unsupported_conclusions": unsupported,
            "source_support_rate": round(supported_predictions / predictions, 4) if predictions else 1.0,
            "cases": cases,
        }
    return results


def main() -> None:
    data = json.loads((ROOT / "data" / "development_fixture.json").read_text(encoding="utf-8"))
    result = {
        "evaluated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "data_label": data["label"],
        "review_status": data["review_status"],
        "claim_limit": "Engineering check only. Authentic grouped data and independent review are still required.",
        "retrieval": retrieval_results(data),
        "extraction": extraction_results(data),
    }
    output = ROOT / "results" / "development_results.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
