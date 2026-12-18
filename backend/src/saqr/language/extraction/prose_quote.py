"""Closed local reader for a numbered quotation with one rate and fixed services."""

import re
from decimal import Decimal

from saqr.contracts.commercial import CommercialOffer
from saqr.contracts.money import financial_context

NUM = r"(?:[0-9]{1,3}(?:,[0-9]{3}){1,2}|[0-9]{1,9})(?:\.[0-9]{1,4})?"

METHOD = "quoted_rates_v1"


def read_rates(pages):
    """Use complete, unique lines only. Unknown wording stays with the normal review."""
    if len(pages) != 1 or pages[0].get("rows") or pages[0].get("reading"):
        return None
    page = pages[0]
    rows = [s.strip() for s in page["text"].splitlines() if s.strip()]
    if not rows or len(rows) > 40 or any(len(s) > 260 for s in rows):
        return None
    supplier = rows[0]
    if not re.fullmatch(r"[A-Z][\w &.-]{1,159}", supplier):
        return None
    patterns = {
        "ref": r"Quotation [A-Z0-9][A-Z0-9._/-]{0,79} · Revision [1-9]\d*(?: replaces [A-Z0-9._/-]+ in full)?\.",
        "issued": r"Issued \d{1,2} [A-Za-z]+ \d{4}",
        "currency": r"[A-Z]{3}",
        "rate": rf"({NUM}) ([a-z]+) ({NUM}) rate ({NUM}) total",
        "service": rf"(Freight|Installation|Operator training|Travel) fixed price ([A-Z]{{3}}) ({NUM})",
        "vat": rf"VAT ({NUM})% on subtotal",
        "total": rf"Grand total ({NUM}) including tax",
        "model": r"([A-Z][A-Z0-9-]*[0-9][A-Z0-9-]* [A-Z][A-Za-z0-9-]*) (research robot arms)",
        "quantity": rf"Order quantity: ({NUM}) ([a-z]+)\.",
        "payload": rf"Payload: ({NUM}) kg\.",
        "reach": rf"Reach: ({NUM}) mm\.",
        "sdk": r"(ROS [0-9]{1,2} [A-Z][a-zA-Z0-9-]* SDK) included\.",
        "warranty": rf"Warranty: ({NUM}) months\.",
        "location": r"(Deliver and commission in [A-Z][A-Za-z]+(?: [A-Z][A-Za-z]+)*)\.",
        "delivery": rf"Delivery and commissioning: ({NUM}) calendar days from purchase order\.",
        "included": r"Installation and operator training included\.",
    }
    found = {}
    services = {}
    for row in rows[1:]:
        for key, pattern in patterns.items():
            m = re.fullmatch(pattern, row)
            if m:
                if key == "service":
                    if m[1] in services:
                        return None
                    services[m[1]] = m
                elif key in found:
                    return None
                else:
                    found[key] = m
                break
        else:
            return None
    if (
        found.keys() != patterns.keys() - {"service"}
        or not {"Freight", "Installation", "Operator training"} <= services.keys()
    ):
        return None
    currency = found["currency"][0]
    rate = found["rate"]
    if (
        any(m[2] != currency for m in services.values())
        or rate[2] != found["quantity"][2]
        or not found["model"][2].endswith(" " + rate[2])
    ):
        return None

    def number(value):
        return value.replace(",", "")

    def source(match):
        return {"page": page["page"], "excerpt": match[0]}

    qty, unit_price, extended = (number(rate[i]) for i in (1, 3, 4))
    if (
        Decimal(qty) <= 0
        or Decimal(unit_price) <= 0
        or Decimal(qty) != Decimal(number(found["quantity"][1]))
    ):
        return None
    lines = [
        {
            "id": "goods",
            "category": "Goods",
            "description": found["model"][0],
            "quantity": qty,
            "unit": rate[2],
            "rate_basis": "quantity",
            "unit_rate": unit_price,
            "quoted_total": extended,
            "source": source(rate),
        }
    ]
    for name, m in services.items():
        lines.append(
            {
                "id": name.lower().replace(" ", "_"),
                "category": "Services",
                "description": name,
                "rate_basis": "fixed",
                "unit_rate": number(m[3]),
                "quoted_total": number(m[3]),
                "source": source(m),
            }
        )
    vat = number(found["vat"][1])
    if Decimal(vat) > 100:
        return None
    offer = CommercialOffer.model_validate(
        {
            "supplier_name": supplier,
            "currency": currency,
            "currency_source": source(found["currency"]),
            "lines": lines,
            "charges": [
                {
                    "kind": "tax",
                    "description": "VAT",
                    "percent": vat,
                    "base": "subtotal",
                    "base_status": "stated",
                    "source": source(found["vat"]),
                }
            ],
            "quoted_grand_total": number(found["total"][1]),
            "quoted_total_basis": "including_tax",
            "total_source": source(found["total"]),
        }
    )
    facts = {}
    for key in (
        "model",
        "quantity",
        "payload",
        "reach",
        "sdk",
        "warranty",
        "location",
        "delivery",
    ):
        m = found[key]
        facts[key] = {"value": m[1], "source": source(m)}
    facts.update(
        freight={
            "value": services["Freight"][1].lower(),
            "source": source(services["Freight"]),
        },
        installation={"value": "installation", "source": source(found["included"])},
        training={"value": "operator training", "source": source(found["included"])},
        vat={"value": "VAT", "source": source(found["vat"])},
    )
    with financial_context():
        subtotal = sum(Decimal(line["quoted_total"]) for line in lines)
        agrees = Decimal(qty) * Decimal(unit_price) == Decimal(extended) and Decimal(
            offer.quoted_grand_total
        ) == subtotal * (1 + Decimal(vat) / 100)
    return offer, {
        "facts": facts,
        "arithmetic_agrees": agrees,
        "reference": found["ref"][0],
    }
