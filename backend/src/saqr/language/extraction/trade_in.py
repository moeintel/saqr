"""Advisory, source-bound comparison of equipment quotes with trade credits.

The signed credit and final balance must be printed independently. Never turn an
OCR reading into a recorded offer, a buyer requirement or a financial clearance.
"""
from decimal import Decimal
import re

from saqr.language.extraction.pdf_prices import evidence, normalized, score_prices

NUMBER = r"(?:\d{1,3}(?:,\d{3}){1,4}|\d{1,12})\.\d{2}"
CASH = rf"(?:US)?\$\s*({NUMBER})"
TOTAL = re.compile(rf"(?:grand total|total|balance due|amount due|net price)\s*:?\s*{CASH}", re.I)
SUMMARY = re.compile(rf"equipment total\s*:?\s*{CASH}", re.I)
CREDIT = re.compile(rf"trade[ -]?in\s*:?\s*\$\s*\(({NUMBER})\)", re.I)
EXTENDED = re.compile(rf"{CASH}\s*[x×]\s*1\s*=+\s*=?\s*{CASH}", re.I)
DOUBLE = re.compile(rf"\$?\s*({NUMBER})\s+-?\$?\s*({NUMBER})")
DIMENSION = re.compile(r'(?<![\d.-])(\d{1,3}(?:\.\d+)?)\s*(?:"|inches?\b|in\b)\s+(?:[\w-]+\s+){0,3}(deck|blade|bucket)\b', re.I)
US_ADDRESS = re.compile(r"^([A-Z][A-Z .'-]{1,70}),\s*([A-Z]{2}\s+\d{5})\b", re.I)


def amount(token):
    return Decimal(token.replace(",", ""))


def _equipment(lines):
    """Read two explicit layouts. Credit direction needs a negative row or parentheses."""
    equipment = [(i, m) for i, line in enumerate(lines) if (m := SUMMARY.fullmatch(line))]
    credits = [(i, m) for i, line in enumerate(lines) if (m := CREDIT.fullmatch(line))]
    if equipment or credits:
        extended = [(i, m) for i, line in enumerate(lines) if (m := EXTENDED.fullmatch(line))]
        if len(equipment) != 1 or len(credits) != 1 or len(extended) != 1:
            return
        j, unit = extended[0]
        k, gross = equipment[0]
        h, trade = credits[0]
        if (j < 1 or not j < k < h or
                amount(unit[1]) != amount(unit[2]) or amount(unit[1]) != amount(gross[1])):
            return
        return (amount(gross[1]), amount(trade[1]), lines[j-1].rstrip(" -"),
                "\n".join(lines[j-1:j+1]), lines[h])

    # On split scan rows the unit and extended columns can precede the
    # description. Require two equal columns and opposite signed quantities.
    columns = [(i, m) for i, line in enumerate(lines) if (m := DOUBLE.fullmatch(line))]
    if len(columns) != 2 or any(amount(m[1]) != amount(m[2]) for _, m in columns):
        return
    (j, gross), (h, trade) = columns
    if (j < 1 or h <= j+1 or h+2 >= len(lines) or "-" in lines[j]
            or not re.fullmatch(r"[A-Za-z][A-Za-z -]{1,38} 1", lines[j-1])
            or not re.fullmatch(r"trade(?:[ -]?in)? -1", lines[h+1], re.I)
            or not re.match(r"trade\b", lines[h+2], re.I)):
        return
    return (amount(gross[1]), amount(trade[1]), lines[j+1],
            "\n".join(lines[j-1:j+2]), "\n".join(lines[h:h+3]))


def _customer(lines):
    # Match the municipality against its address rather than matching a prefix
    # of two potentially unrelated customer names or the issuing dealer.
    customers = []
    for idx, line in enumerate(lines):
        if not re.match(r"(?:city|town|county|village) of \w", line, re.I):
            continue
        for address in lines[idx+1:]:
            match = US_ADDRESS.search(address)
            if not match:
                continue
            city = normalized(match[1])
            buyer = normalized(line).split(" of ", 1)[1]
            if buyer == city or buyer.startswith(city+" "+city+" "):
                customers.append((line, address, city+" "+normalized(match[2])))
            break
    return customers[0] if len(customers) == 1 else None


def read_trade(pages, supplier):
    """Extract a single reconciled equipment schedule or decline this reading."""
    if not pages or not supplier or any(not p["text"].strip() or
            p.get("reading", {}).get("image_text") == "not_read" for p in pages):
        return
    text = "\n".join(p["text"] for p in pages)
    if not re.search(r"\btrade\b", text, re.I) or re.search(
            r"\b(?:CAD|AUD|NZD|SGD|HKD|EUR|AED|GBP|MXN|CNY)\b|[£€]|(?:AU|CA|NZ|C|A)\$", text, re.I):
        return
    totals = []
    for page in pages:
        for line in page["text"].splitlines():
            m = TOTAL.fullmatch(line)
            if m:
                totals.append((page, line, amount(m[1])))
            elif re.match(r"(?:grand total|total|balance due|amount due|net price)\b", line, re.I) and re.search(r"\d", line):
                return
    if not totals or len({(p["page"], value) for p, _, value in totals}) != 1:
        return
    page, final, net = totals[-1]
    lines = page["text"].splitlines()
    schedule = _equipment(lines)
    if not schedule:
        return
    gross, credit, product, equipment_source, trade_source = schedule
    if not (net > 0 and credit > 0 and gross-credit == net and re.search(r"[A-Za-z]", product)):
        return
    for line in text.splitlines():
        if re.match(r"^(?:trade in total|total trade allowance)\b", line, re.I):
            if any(amount(n) != credit for n in re.findall(NUMBER, line)):
                return
        if re.fullmatch(r"(?:tax|freight|shipping|delivery)(?:es)?\s+(?:extra|excluded|additional)", line, re.I):
            return
    # Do not treat financing, extra tax or a deposit as a lower offer price.
    for idx, line in enumerate(lines):
        if re.search(r"\b(?:down payment|deposit|rental applied|payoff|sales tax|tax|surcharge|fees?)\b", line, re.I):
            value = lines[idx+1] if line.lower() == "payoff" and idx+1 < len(lines) else line
            numbers = re.findall(rf"({NUMBER})(?![\d%])", value)
            if not numbers or any(amount(v) for v in numbers):
                return
        if re.search(r"\b(?:optional|alternative|plus tax|tax excluded|excluding tax|monthly|per month)\b", line, re.I):
            return
        if re.match(r"subtotal\b", line.strip("| "), re.I):
            values = re.findall(CASH, line)
            if len(values) != 1 or amount(values[0]) != net:
                return
    differences = []
    for alternate in page.get("reading", {}).get("alternate_readings", []):
        primary = " ".join(alternate["primary_text"])
        other = alternate["alternate_text"]
        if re.search(r"\d", primary+other) and primary != other:
            if ("." in primary+other or "$" in primary+other) and (
                    not re.fullmatch(NUMBER, primary) or other != "-"+primary or amount(primary) != credit):
                return
            differences.append({"primary": primary, "alternate": other})
    # Only compare a common named public buyer, dollar context and printed
    # equipment dimension. Keep asset identification separate from new scope.
    issuer = next((line for line in lines if normalized(
        re.sub(r"\s+(?:e\s*s\s*t\s*i\s*m\s*a\s*t\s*e|quote)$", "", line, flags=re.I)
    ) == normalized(supplier)), None)
    customer = _customer(lines)
    # Scope comes from the priced item or an ordered option, never a
    # specification range or other products in a warranty appendix.
    dimensions = [(m[1], m[2].lower(), evidence(p, line)) for p in pages
                  for line in p["text"].splitlines()
                  if line == product or re.fullmatch(r"[\w-]+ .+ 1", line) and "Qty" in p["text"]
                  for m in DIMENSION.finditer(line)]
    if not issuer or not customer or len({d[:2] for d in dimensions}) != 1:
        return
    buyer, address, destination = customer
    size, kind, dimension = dimensions[0]
    assets = [line for line in lines if re.search(r"\b\w*\d{2,}[A-Z]\b", line, re.I)
              and (re.match(r"Trade\b", line, re.I) or re.match(r"\d{4} [A-Z]", line, re.I))
              and line != product and not line.startswith(product)]
    expiry = next((evidence(p, line) for p in pages for line in p["text"].splitlines()
                   if re.search(r"\b(?:expiration date|offer expires|valid until)\b", line, re.I)), None)
    tax = next((evidence(page, line) for line in lines if re.match(r"(?:sales )?tax\b", line, re.I)), None)
    return {
        "currency": "USD", "quantity": "1", "item": product,
        "equipment": str(gross), "credit": str(credit), "balance": str(net),
        "scope": f'{size}-inch {kind}', "buyer": buyer, "destination": destination,
        "sources": {"equipment": evidence(page, equipment_source), "credit": evidence(page, trade_source),
                    "balance": evidence(page, final), "supplier": evidence(page, issuer),
                    "buyer": evidence(page, buyer), "address": evidence(page, address),
                    "scope": dimension},
        "trade_asset": evidence(page, assets[0]) if len(assets) == 1 else None,
        "tax": tax, "expiry": expiry, "disagreements": differences,
    }


def compare_trade(reviews):
    """Price sensitivity only. No eligibility, award, order or authority change."""
    if len(reviews) != 2 or not all(reviews):
        return
    a, b = reviews
    if normalized(a["buyer"]).split()[0] != normalized(b["buyer"]).split()[0]:
        return
    if any(a[k] != b[k] for k in ("currency", "quantity", "scope", "destination")):
        return
    prices = [Decimal(r["balance"]) for r in reviews]
    equipment = [Decimal(r["equipment"]) for r in reviews]
    return {"basis": "quoted_balance", **score_prices(prices),
            "equipment_gap": str(abs(equipment[0]-equipment[1])),
            "equipment_winner": equipment.index(min(equipment)) if equipment[0] != equipment[1] else None}
