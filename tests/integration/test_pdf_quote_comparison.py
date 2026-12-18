"""Real PDF bytes and normalized PDF rows. No prices supplied to the decision engine."""

from pathlib import Path

import pytest
from saqr.agents.commercial_analysis import analyse_offer
from saqr.integrations.documents.parser import extract_pages, extract_text
from saqr.language.extraction.commercial import extract_table_offer, validate_sources
from saqr.language.extraction.pdf_quote import confirmed_scope, original_agrees, preview

PDF = (
    Path(__file__).resolve().parents[2]
    / "docs/handoff/fixtures/supported-price-columns.pdf"
)
BASE = [
    "Quotation",
    "Supplier: Harbor Office",
    "Currency: USD",
    "Description Qty Unit Price Total",
    "Blue pens 10 2.00 20.00",
    "Subtotal USD 20.00",
    "VAT 5% on subtotal",
    "Grand total USD 21.00 including VAT.",
]


def read(rows):
    text = "\n".join(rows)
    pages = [
        {
            "page": 1,
            "text": text,
            "rows": [{"text": r, "cells": [{"text": r, "x": 20}]} for r in rows],
        }
    ]
    offer = extract_table_offer(pages)
    validate_sources(offer, pages)
    return offer, preview(offer, pages, "Harbor Office", text)


def test_exact_file_reordered_requirements_and_source_reconciliation():
    pages = extract_pages(str(PDF), "application/pdf")
    text = extract_text(str(PDF), "application/pdf")
    offer = extract_table_offer(pages)
    validate_sources(offer, pages)
    name = "Fixture Supplier B"
    assert original_agrees(pages, text)
    assert not original_agrees(pages, text.replace("410.00", "400.00"))
    assert not original_agrees(pages, text + " Payment on condition.")
    assert not original_agrees(pages, text.replace("Qty", "| Qty"))
    assert preview(offer, pages, "Different company", text)["blockers"]
    info = preview(offer, pages, name, text)
    assert not info["blockers"]
    assert [x["value"] for x in info["items"]] == [
        "200 × Ergonomic task chair EN 1335",
        "1 × Delivery and installation",
    ]
    context = {"pages": pages, "supplier_name": name, "requirements": []}
    assert analyse_offer(offer, source_context=context)["unknowns"]
    rules = [
        {
            "key": f"pdf_item_{i + 1}",
            "value": x["value"],
            "operator": "equals",
            "mandatory": True,
            "value_type": "text",
        }
        for i, x in enumerate(reversed(info["items"]))
    ]
    result = analyse_offer(offer, source_context={**context, "requirements": rules})
    assert not result["unknowns"] and result["conditional_total"] == "83200.00"
    assert not confirmed_scope(offer, pages, name, rules[:1])
    rules[1]["value"] = rules[1]["value"].replace("200", "100")
    assert not confirmed_scope(offer, pages, name, rules)
    assert preview(offer, pages, name, text + " altered")["blockers"]
    pages[0]["reading"] = {"method": "local_ocr"}
    assert preview(offer, pages, name, text)["blockers"]


@pytest.mark.parametrize(
    ("header", "row", "value"),
    [
        ("Item Qty Rate Amount", "Blue pens 10 2.00 20.00", "10 × Blue pens"),
        (
            "Description Qty Unit Price Total",
            "Blue pens 10 2.00 20.00",
            "10 × Blue pens",
        ),
        (
            "Service | Quantity | Unit | Rate | Total",
            "Setup | 10 | h | 2.00 | 20.00",
            "10 h × Setup",
        ),
        (
            "Qty | Product | Amount | Price",
            "10 | Blue pens | 20.00 | 2.00",
            "10 × Blue pens",
        ),
    ],
)
def test_literal_pdf_columns_and_explicit_vat(header, row, value):
    offer, info = read([*BASE[:3], header, row, *BASE[5:]])
    assert info["blockers"] == []
    assert info["items"][0]["value"] == value
    assert offer.currency == "USD" and offer.charges[0].base_status == "stated"
    assert offer.charges[0].base == "subtotal" and offer.quoted_subtotal == "20.00"


@pytest.mark.parametrize(
    "change",
    [
        {4: "Optional blue pens 10 2.00 20.00"},
        {4: "Blue pens 10 3.00 20.00"},
        {5: "Subtotal USD 30.00"},
        {6: ""},
        {7: "Grand total USD 20.00 including tax."},
        {7: "Grand total USD 21.00"},
        {8: "For members only."},
        {8: "Delivery within 7 days if available."},
        {8: "Valid until 2001-01-01T00:00:00+00:00."},
        {8: "Grand total USD 21.00 including VAT."},
    ],
)
def test_hold_on_unsettled_terms(change):
    rows = [change.get(i, default) for i, default in enumerate([*BASE, ""])]
    _, info = read([r for r in rows if r])
    assert info["blockers"]
