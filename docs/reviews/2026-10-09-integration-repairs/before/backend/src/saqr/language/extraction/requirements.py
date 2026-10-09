"""Transparent development baseline for request extraction.

The baseline deliberately returns unresolved questions instead of inventing
missing commercial requirements. A configured model can later propose the same
contract through model_service, but the buyer still sees and corrects it.
"""

from __future__ import annotations

import re
from typing import Any


def extract_requirements(text: str, jurisdiction: str) -> tuple[list[dict[str, Any]], list[str]]:
    requirements: list[dict[str, Any]] = []
    unresolved: list[str] = []

    quantity_match = re.search(r"\b(?:quantity|qty|need|request(?:ing)?)\D{0,12}(\d{1,7})\b", text, re.I)
    if not quantity_match:
        quantity_match = re.search(r"\b(\d{1,7})\s+(?:units?|items?|chairs?|laptops?)\b", text, re.I)
    if quantity_match:
        requirements.append(
            {"key": "quantity", "label": "Requested quantity", "value": int(quantity_match.group(1)), "mandatory": True, "operator": "gte", "unit": "units"}
        )
    else:
        unresolved.append("What quantity is required?")

    lead_match = re.search(r"(?:within|no more than|maximum|max)\s+(\d{1,3})\s+(?:calendar\s+)?days?", text, re.I)
    if lead_match:
        requirements.append(
            {"key": "lead_time_days", "label": "Maximum delivery time", "value": int(lead_match.group(1)), "mandatory": True, "operator": "lte", "unit": "days"}
        )
    else:
        unresolved.append("What is the required delivery date or maximum lead time?")

    requirements.append(
        {"key": "jurisdiction", "label": "Delivery jurisdiction", "value": jurisdiction, "mandatory": True, "operator": "equals", "unit": None}
    )

    if re.search(r"(?:must|required|mandatory).{0,40}(?:warranty)", text, re.I):
        warranty = re.search(r"(\d+)\s*(?:year|yr)", text, re.I)
        requirements.append(
            {"key": "warranty_years", "label": "Minimum warranty", "value": int(warranty.group(1)) if warranty else True, "mandatory": True, "operator": "gte" if warranty else "true", "unit": "years" if warranty else None}
        )

    if not re.search(r"(?:specification|standard|model|size|material|warranty|brand)", text, re.I):
        unresolved.append("Which product specification or acceptance standard is mandatory?")

    return requirements, unresolved
