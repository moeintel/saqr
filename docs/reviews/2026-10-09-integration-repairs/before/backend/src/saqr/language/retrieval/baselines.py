"""Small reproducible retrieval baselines for the Applied NLP study.

The concept-normalized score is a transparent semantic proxy for development.
It is not presented as an embedding-model result.
"""

from __future__ import annotations

import re
from collections.abc import Iterable


CONCEPTS = {
    "delivery_charge": {"delivery", "charge", "fee", "freight", "shipping"},
    "lead_time": {"lead", "time", "delivery", "days", "shipment"},
    "minimum_order": {"minimum", "order", "quantity", "moq", "units"},
    "unit_price": {"unit", "price", "cost", "rate", "aed"},
    "compliance": {"compliance", "complies", "standard", "certified", "en"},
    "validity": {"valid", "validity", "expires", "expiry"},
}


def tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def concepts(text: str) -> set[str]:
    words = tokens(text)
    return {name for name, aliases in CONCEPTS.items() if words & aliases}


def _overlap(left: set[str], right: set[str]) -> float:
    return len(left & right) / len(left | right) if left | right else 0.0


def score(query: str, document: str, method: str) -> float:
    lexical = _overlap(tokens(query), tokens(document))
    if method == "lexical":
        return lexical
    semantic = _overlap(concepts(query), concepts(document))
    if method == "concept":
        return semantic
    if method == "hybrid":
        return (0.5 * lexical) + (0.5 * semantic)
    raise ValueError(f"Unknown retrieval method: {method}")


def rank(query: str, documents: Iterable[dict[str, str]], method: str) -> list[dict[str, object]]:
    ranked = [
        {"id": item["id"], "score": round(score(query, item["text"], method), 6)}
        for item in documents
    ]
    return sorted(ranked, key=lambda item: (-float(item["score"]), str(item["id"])))
