"""Historical delivered-price comparison for one-item, US-dollar scans.

Require two matching table readings and the printed sum. These sources are
advisory and never create a commercial offer, qualification, or purchase.
"""
from decimal import Decimal, ROUND_HALF_UP
import re

from saqr.language.extraction.commercial import stated_currencies
from saqr.language.extraction.pdf_prices import US_LOCATION, evidence, normalized, TERMS, UNSAFE

CASH = re.compile(r"\$(?:\d{1,3}(?:,\d{3})+|\d+)\.\d{2}(?!\d)")
CODE = re.compile(r"\b(?=[A-Z0-9-]*[A-Z])(?=[A-Z0-9-]*\d)[A-Z0-9][A-Z0-9-]{4,29}\b", re.I)
SUMMARY = {"subtotal": r"sub\s*total", "shipping": r"shipping|freight",
           "tax": r"(?:\d+(?:\.\d+)?\s*%\s*)?(?:sales\s+)?tax", "total": r"(?:grand )?total",
           "balance": r"balance due"}
RISK = re.compile(r"\b(discount|additional charge|extra charge|excluding|excluded|not included|"
                  r"rebate|surcharge|estimate only|allowance|credit|substitute|refurbished|rental)\b", re.I)


def amounts(line):
    return [m[1:].replace(",", "") for m in CASH.findall(line)]


def parse_table(lines):
    """Require one row with a product identifier and an explicit line extension."""
    values, sources = {}, {}
    for i, line in enumerate(lines):
        prices = amounts(line)
        if re.match(r"^total qty ordered\s*:", line, re.I):
            if re.findall(r"\d+", line)[:1] != [values.get("quantity")]:
                return None
        if not prices:
            if "$" in line or re.search(r"\b(?:shipping|freight|tax|total|subtotal)\b.*\d+\.\d{2}", line, re.I):
                return None
            continue
        if not any(Decimal(p) for p in prices) and not re.search(r"\b(?:shipping|freight|tax|subtotal|total)\b", line, re.I):
            if CODE.search(line) or re.search(r"\b(?:discount|fee|charge)\b", line, re.I):
                return None
            continue
        if re.search(r"[-−(]\s*\$|\$\s*[-−]", line) or line.count("$") != len(prices):
            return None
        if len(prices) == 2 and i and "item" not in sources:
            header = next((s.lower() for s in reversed(lines[max(i-3,0):i]) if "price" in s.lower()), "")
            if "price" not in header or not re.search(r"\b(?:style|sku|model|code|part|item)\b", header):
                return None
            prefix = line.split("$")[0].strip()
            codes = CODE.findall(prefix)
            quantities = re.findall(r"(?<![\w.,])\d{1,7}(?![\w.,])", prefix)
            # One quantity, or a clearly identified order / sold / due schedule.
            if len(quantities) == 3 and re.search(r"\border sold due\b", header):
                if quantities[1:] != ["0", quantities[0]]:
                    return None
            elif len(quantities) != 1:
                return None
            qty = quantities[0]
            if len(codes) != 1 or not int(qty) or Decimal(qty)*Decimal(prices[0]) != Decimal(prices[1]):
                return None
            values.update(code=codes[0].upper(), quantity=qty, rate=prices[0], extension=prices[1])
            sources["item"] = line
        elif len(prices) == 1:
            # A second amount, a duplicate label or an unclassified adjustment is unsafe.
            prefix = line.split("$")[0].strip(" :+")
            if re.search(r"\b(?:less|optional|partial|remaining|prepaid)\b", prefix, re.I):
                return None
            fields = [k for k, pattern in SUMMARY.items()
                      if re.search(r"\b(?:"+pattern+r")$", prefix, re.I)]
            if len(fields) != 1 or fields[0] in values:
                return None
            field = fields[0]
            if field == "tax" and (match := re.search(r"(\d+(?:\.\d+)?)\s*%", prefix)):
                values["percent"] = match[1]
            values[field] = prices[0]
            sources[field] = line
        else:
            return None
    if not {"item","subtotal","shipping","tax","total"} <= sources.keys():
        return None
    if values["subtotal"] != values["extension"] or values.get("balance",values["total"]) != values["total"]:
        return None
    if sum(Decimal(values[k]) for k in ("subtotal","shipping","tax")) != Decimal(values["total"]):
        return None
    if "percent" in values:
        due = (Decimal(values["subtotal"])+Decimal(values["shipping"]))*Decimal(values["percent"])/100
        if due.quantize(Decimal(".01"), rounding=ROUND_HALF_UP) != Decimal(values["tax"]):
            return None
    return values, sources


def scanned_price(page, supplier, offer):
    scan = page.get("reading", {}).get("table_scan")
    if not scan or scan.get("version") != 1 or len(scan["layouts"]) != 2:
        return None
    first, second = map(parse_table, scan["layouts"])
    if not first or not second or first[0] != second[0]:
        return None
    values, sources = first
    rows = scan["layouts"][0]
    original = page["text"].splitlines()
    text = "\n".join(original + rows + scan["layouts"][1] + scan["issuer_lines"])
    if (RISK.search(text) or UNSAFE.search(text) or set(stated_currencies(text)) - {"USD"}
            or offer.currency not in (None, "USD") or offer.lines or offer.charges
            or (offer.quoted_grand_total and Decimal(offer.quoted_grand_total) != Decimal(values["total"]))):
        return None
    # Keep every original reading. Reject conflicting printed money, including
    # alternative currency amounts. A bare grid artifact is not a dollar price.
    permitted = {values[k] for k in ("extension","total","shipping","tax","rate")} | {"0.00"}
    alternatives = [s["alternate_text"] for s in page["reading"].get("alternate_readings", [])]
    if (set(amounts(text+"\n"+"\n".join(alternatives))) - permitted
            or any(a.get("alternate_text") not in a.get("primary_text", [])
                   and any(Decimal(v) for s in a.get("primary_text", []) for v in amounts(s))
                   and re.search(r"\d", a.get("alternate_text", ""))
                   for a in page["reading"].get("alternate_readings", []))):
        return None
    name = normalized(supplier)
    issuer = next((s for s in original + scan["issuer_lines"] if name and normalized(s) == name), None)
    location = next((s for s in original + rows if US_LOCATION.search(s)), None)
    buyers = [(m[1], s) for s in rows if (m := re.fullmatch(
        r"(?:bill to|name|customer)\s*:\s*(.+?)(?:\s+ship to\s*:.*)?", s, re.I))]
    if not issuer or not location or len(buyers) != 1:
        return None
    buyer = normalized(buyers[0][0])
    if not buyer or buyer == name or buyer not in normalized(" ".join(scan["layouts"][1])):
        return None
    def ref(s):
        return evidence(page, s)
    refs = {k:ref(s) for k,s in sources.items()}
    refs["buyer"] = ref(buyers[0][1])
    item = refs["item"]
    terms = {key:[ref(s) for s in rows if re.search(pattern,s,re.I)] for key,pattern in TERMS.items()}
    terms["tax"] = [refs["tax"]]
    terms["payment"] = [s for s in terms["payment"] if not re.fullmatch(
        r"(?:deposit|payment|payable)\s*:?", s["excerpt"], re.I)]
    for s in terms["validity"]:
        # Unused rows can print a separate zero extension beside a note.
        s["excerpt"] = re.sub(r"\s+\$0\.00$", "", s["excerpt"])
    tokens = sorted(set(re.findall(r"\b[a-z]{4,}\b", sources["item"].split("$")[0].lower())))
    return {
        "total":values["total"], "subtotal":values["subtotal"], "currency":"USD",
        "issuer":ref(issuer), "inferred_from":ref(location), "tax_basis":"included",
        "prices":{k:[{"value":values[k],"source":refs[k]}] for k in ("subtotal","total")},
        "terms":terms, "scope":[{"source":item,"tokens":tokens}], "quantities":[values["quantity"]],
        "issues":[], "scan":{**values, "buyer":buyer, "sources":refs,
                             "alternatives":len(alternatives)},
    }
