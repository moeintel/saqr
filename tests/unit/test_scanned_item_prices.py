"""Public-facing price checks should agree on source fields before ranking."""
from copy import deepcopy
from types import SimpleNamespace

import pytest

from saqr.language.extraction.pdf_prices import read_prices, compare_prices
from saqr.integrations.documents.scan_table import lines

OFFER = SimpleNamespace(lines=[], charges=[], currency=None, quoted_grand_total=None)


def example(supplier="North Seating", second=False):
    row = ("Swivel Chair AW-604Z 4 0 4 $25.50 $102.00" if second else
           "4 AW-604Z Swivel Chair $25.00 $100.00")
    rows = ["Bill to: Pine Hotel", "Model Description Order Sold Due Price Ext Price", row,
            "Shipping $10.00", "Subtotal $102.00" if second else "Subtotal $100.00",
            "Tax $5.00", "TOTAL $117.00" if second else "TOTAL $115.00",
            "Deposit", "QUOTE VALID FOR 60 DAYS $0.00"]
    return {"text": "Central, WA 98001\n" + "\n".join(rows), "page": 1,
            "reading": {"method": "local_ocr", "table_scan": {"version": 1,
                        "layouts": [rows, rows.copy()], "issuer_lines": [supplier]}}}


def read(page, name="North Seating"):
    return read_prices([page], name, OFFER)


def test_checked_rows_use_two_readings_and_actual_amounts():
    page = example()
    before = deepcopy(page)
    first, second = read(page), read(example("East Hardware", True), "East Hardware")
    assert page == before
    assert first["scan"]["sources"]["shipping"]["excerpt"] == "Shipping $10.00"
    assert first["terms"]["validity"][0]["excerpt"] == "QUOTE VALID FOR 60 DAYS"
    assert first["terms"]["payment"] == []
    ranked = compare_prices([second, first])
    assert ranked["winner"] == 1 and ranked["gap"] == "2.00"
    assert ranked["matched_item"] == "AW-604Z"
    assert ranked["scores"] == ["98.29", "100.00"]
    second["scan"]["buyer"] = "other"
    assert compare_prices([first, second])["scores"] is None


@pytest.mark.parametrize("change", [
    ("$115.00", "$110.00"), ("$10.00", "-$10.00"), ("Tax $5.00", "10% Tax $5.00"),
    ("$25.00", "$20.00"), ("4 AW", "3 AW"), ("$10.00", "TBD"),
    ("$5.00", "$5.00\nService fee $12.00"), ("$5.00", "$5.00\nTax $5.00"),
    ("$10.00", "$10.00\nOptional finish"), ("$115.00", "$115.00\nBalance due $90.00"),
    ("$100.00", "$100.00\n4 AW-603Z Swivel Chair $25.00 $100.00"),
])
def test_unsettled_amounts_and_conditions_withhold_price_rank(change):
    page = example()
    scan = page["reading"]["table_scan"]
    scan["layouts"] = [[line.replace(*change) for line in r] for r in scan["layouts"]]
    result = read(page)
    assert result["issues"] and "scan" not in result
    assert compare_prices([result, read(example("East", True), "East")])["winner"] is None


def test_no_substitutions_or_repair_of_mismatches():
    left = example()
    right = example("East Hardware", True)
    for layout in right["reading"]["table_scan"]["layouts"]:
        layout[2] = layout[2].replace("AW-604Z", "AW-609Z")
    assert compare_prices([read(left), read(right, "East Hardware")])["scores"] is None
    left["reading"]["table_scan"]["layouts"][1][2] = "other item"
    assert "scan" not in read(left)
    assert "scan" not in read(example(), "West Office")
    left = example()
    left["reading"]["alternate_readings"] = [{"alternate_text": "$450.00"}]
    assert "scan" not in read(left)
    left = example()
    left["text"] += "\nDiscount $8.00"
    assert "scan" not in read(left)


def test_layout_uses_word_geometry_instead_of_original_reading_order():
    words = [dict(text="Tax", x=20, y=50, h=10),dict(text="$30.00", x=90, y=18, h=10),
             dict(text="Subtotal", x=15, y=22, h=10)]
    assert lines(words, 250) == ["Subtotal $30.00","Tax"]
