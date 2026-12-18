"""Fictional suppliers and unrelated layouts, with no external documents."""
import pytest

from saqr.contracts.commercial import CommercialOffer
from saqr.language.extraction.pdf_prices import read_prices, compare_prices


def read(body, seller="Aurora Labs", scope="Marine sediment sampling", **kwargs):
    lines = [seller, "85 Bolton Heights", "Salem, OR 97301", "Scope: "+scope, *body.splitlines()]
    pages = [{"page": 3, "text": "\n".join(lines), "reading": kwargs.pop("reading", {})}]
    return read_prices(pages, seller, CommercialOffer(**kwargs))


def test_project_total_is_not_a_sum_or_a_deposit():
    line = "Total cost for the specified services: | $ | 1,250 | .40"
    a = read(line+"\nExclusions:\n• After-hours access\nOffer good for 14 days")
    b = read("Summary | Total: $1,000.32\n50% down payment required\n"
             "Lead time 2\u00ad3 weeks. Does not include freight\n"
             "Subtotal $1,000.32\nTotal $1,000.32", "Blue Research")
    assert a["prices"]["total"] == [{"value":"1250.40","source":{"page":3,"excerpt":line}}]
    assert a["inferred_from"]["excerpt"] == "Salem, OR 97301"
    assert a["terms"]["exclusions"][1]["excerpt"] == "• After-hours access"
    assert b["subtotal"] == b["total"] == "1000.32"
    assert len(b["prices"]["total"]) == 2
    assert b["terms"]["delivery"] == b["terms"]["exclusions"]
    assert b["terms"]["payment"][0]["excerpt"].startswith("50%")
    result = compare_prices([a,b])
    assert result["winner"] == 1 and result["scores"] == ["80.00","100.00"]
    assert result["gap"] == "250.08" and result["saving_percent"] == "20.00"
    assert "bolton" not in result["scope_terms"]


@pytest.mark.parametrize("printed,expected", [
    ("Contract sum:\nAED 315.75", "AED"),
    ("Grand total | 315.75 EUR", "EUR"),
    ("Net price £315.75", "GBP"),
    ("Total amount (including VAT): €315.75", "EUR"),
    ("Quotation total: CAD 315.75", "CAD"),
    ("Total for all services = USD 315.75", "USD"),
])
def test_new_layouts_currency_order_and_ties(printed, expected):
    a = read(printed)
    b = read(printed, "Marine Supply")
    assert a["total"] == "315.75" and a["currency"] == expected and not a["issues"]
    result = compare_prices([a,b])
    assert result["scores"] == ["100.00", "100.00"] and result["winner"] is None


@pytest.mark.parametrize("bad", [
    "Subtotal $550", "Deposit $550", "Total $0.00", "Total $500\nTotal $550",
    "Total $500\nTax excluded", "Total $500\nQuantity: 15", "Total $500 per room",
    "Total 12/08/2025", "Total $500\nSubtotal $450", "Total $500\nOption B $800",
    "Total $500\nTotal ($450)", "Total $550.0.0", "Total $500\nTotal $10,00",
    "Total €500", "Total $500\nTrade-in $100", "Total $500\nMonthly rental",
    "Total $500\nAmount due $100", "Total $500\nTotal $500 or $650", "Total $500\nTotal $700 EUR",
])
def test_ambiguous_inconsistent_or_different_basis_never_ranked(bad):
    result = compare_prices([read(bad),read("Total $650","Blue Research")])
    assert result["scores"] is None and result["winner"] is None


def test_same_bill_to_does_not_match_unrelated_work_or_conflicting_ocr():
    a = read("Total USD 50")
    b = read("Total USD 500", "Blue Research", scope="Building roof waterproofing")
    assert compare_prices([a,b])["scores"] is None
    assert compare_prices([a,a])["scores"] is None
    assert read("Total USD 60", quoted_grand_total="70")["issues"]
    assert read("Total USD 60", reading={"alternate_readings":[{"primary_text":["60"],"alternate_text":"80"}]})["issues"]
    assert read_prices([{"page":1,"text":"Unknown\nTotal $55"}],"Supplier",CommercialOffer())["issues"]


def test_tax_reconciliation_and_different_counts():
    a = read("Subtotal AED 100.00\nVAT 5% AED 5.00\nTotal AED 105.00 including VAT")
    assert a["tax_basis"] == "included" and not a["issues"]
    assert read("Subtotal AED 100.00\nVAT AED 5.00\nTotal AED 100.00")["issues"]
    a = read("Total AED 400",scope="2 embroidered jackets")
    b = read("Total AED 700","Green Textile",scope="55 embroidered jackets")
    assert compare_prices([a,b])["scores"] is None
