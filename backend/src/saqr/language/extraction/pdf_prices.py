"""Read-only comparison of printed project prices. Never creates an offer or an award."""
from __future__ import annotations

import re
from decimal import Decimal, ROUND_HALF_UP

from saqr.agents.commercial_ranking import price_utility
from saqr.language.extraction.commercial import currency_codes, stated_currencies
from saqr.contracts.commercial import stated_total_basis

# Match labels at cell boundaries. Only the complete value after a label can be
# a price. A subtotal, deposit, instalment or bare number is never a final price.
LABEL = re.compile(
    r"^(?P<label>sub[ -]?total|(?:grand|net|project|quote|quotation|contract|proposal|estimated|final) total"
    r"|total(?: (?:price|cost|amount|value|due|payable|bid|investment|project cost))?(?: due| payable)?"
    r"|(?:amount|balance) (?:due|payable)|(?:net|contract|quoted|proposal|fixed|project|lump sum) price"
    r"|lump sum|bid amount|quotation amount|contract sum)"
    r"\b(?: (?:for|of) [^\d$€£:|=]{1,100})?\s*[:=]?\s*(?P<rest>.*)$", re.I)
NUMBER = r"(?:\d{1,3}(?:,\d{3}){1,4}|\d{1,15})(?:\.\d{1,4})?"
CASH = re.compile(rf"(?P<code>[a-zA-Z]{{3}})?\s*(?P<symbol>(?:US|CA|AU|NZ)?\$|[€£₹])?"
                  rf"\s*(?P<number>{NUMBER})(?:\s*(?P<suffix>[a-zA-Z]{{3}}))?")
TAX = re.compile(r"\b(?:tax(?:es)?|vat|gst)\b", re.I)
INCLUSIVE = r"(?:incl(?:\.|uding|usive(?: of)?)?|excl(?:\.|uding|usive(?: of)?)?|before|plus)"
BASIS = re.compile(rf"\(?\b(?:{INCLUSIVE} (?:tax|vat|gst)|(?:tax|vat|gst) (?:included|excluded))\b\)?", re.I)
SYMBOLS = {"US$": "USD", "CA$": "CAD", "AU$": "AUD", "NZ$": "NZD",
           "€": "EUR", "£": "GBP", "₹": "INR"}
US_LOCATION = re.compile(r",\s*[A-Z]{2}\s+\d{5}(?:-\d{4})?\b")
TERMS = {
    "delivery": r"\b(?:lead[ -]?time|deliver(?:ed)? by|delivery|turnaround|business days?)\b",
    "payment": r"\b(?:payment|deposit|payable|net \d+|due (?:upon|within)|instal+ment)\b",
    "validity": r"\b(?:valid(?:ity)?|good for|firm for|expires?|expiration|subject to (?:change|revision))\b",
    "warranty": r"\b(?:warrant(?:y|ies)|guarantee)\b",
    "exclusions": r"\b(?:exclu(?:des?|ded|sions?)|(?:not|doesn't) (?:cover|include[ds]?)|extra charge|by others)\b",
    "tax": TAX.pattern,
}
TOPICS = {k: re.compile(p, re.I) for k, p in TERMS.items()}
QUANTITY = re.compile(r"\b(?:qty\.?|quantity|units?)\s*[:=]?\s*(\d+(?:\.\d+)?)\b"
                      r"|\b(\d+(?:\.\d+)?)\s*(?:(?:units?|pcs|pieces|each|ea|items?|sets?|x)\b|×)", re.I)
CHARGE = re.compile(r"^(?P<kind>sales tax|tax|vat|gst|freight|shipping|delivery|discount)"
                    r"(?:\s*\(?\d+(?:\.\d+)?%\)?)?\s*[:=]?\s*(?P<rest>.+)$", re.I)
UNSAFE = re.compile(r"\b(?:alternat(?:e|ive)s?|options?|optional|trade[- ]?in|financing|"
                    r"monthly|per (?:month|year|unit|hour)|estimated range|starting at|less deposit)\b", re.I)


def normalized(value):
    return " ".join(re.findall(r"[^\W_]+", value.casefold()))


def evidence(page, excerpt):
    return {"page": page["page"], "excerpt": excerpt}


def _clean(text):
    # Preserve the unmodified row for evidence, including PDF column separators.
    text = " ".join(text.replace("\xad", "-").replace("|", " ").split())
    return re.sub(r"(?<=\d)\s+(?=\.\d{2}\b)", "", text)


def _amount(value):
    m = CASH.fullmatch(BASIS.sub("", value).strip(" :="))
    if not m:
        return None
    codes = {token.upper() for token in (m["code"], m["suffix"]) if token}
    if not codes.issubset(currency_codes()):
        return None
    if m["symbol"] in SYMBOLS:
        codes.add(SYMBOLS[m["symbol"]])
    return Decimal(m["number"].replace(",", "")), codes, m["symbol"]


def _prices(rows):
    for i, (_, ref) in enumerate(rows):
        # A summary can be in the right column next to unrelated left text.
        for start in [0, *(m.end() for m in re.finditer(r"\|\s*(?=[a-z])", ref["excerpt"], re.I))]:
            # Check the prefix before processing the entire row.
            if not LABEL.match(_clean(ref["excerpt"][start:start+160])):
                continue
            m = LABEL.fullmatch(_clean(ref["excerpt"][start:]))
            if not m:
                continue
            rest = m["rest"]
            src = ref
            if not rest and i+1 < len(rows) and rows[i+1][1]["page"] == ref["page"]:
                rest, following = rows[i+1]
                if not _amount(rest):
                    continue
                src = dict(ref, excerpt=ref["excerpt"]+"\n"+following["excerpt"])
            if re.search(r"[\d$£€₹]", rest):
                yield m["label"].lower(), _amount(rest), src
            break


def _reconciled(rows, subtotal, total, currency):
    """Require unique, explicitly priced adjustments for any difference."""
    adjustments = {}
    for line, _ in rows:
        m = CHARGE.fullmatch(line)
        if not m or not (parsed := _amount(m["rest"])):
            continue
        value, codes, symbol = parsed
        kind = m["kind"].lower()
        if kind in adjustments or codes - {currency} or not (symbol or codes or "." in m["rest"]):
            return False
        adjustments[kind] = -value if kind == "discount" else value
    return subtotal + sum(adjustments.values()) == total


# A shared billing address, boilerplate or a pair of company names cannot
# establish scope. Require multiple distinctive words together in each quote.
GENERIC = set("""above additional after agreement amount annual applicable approved assume authorized
before below business center centre changes charge charges client company complete completion conditions
contract cost costs customer date days delivery department description details equipment estimate estimated
existing following furnish general goods grand hours include included includes including installation install
invoice item items labor labour limited material materials necessary offer order parts payment please price
pricing project proposal provide provided public purchase quantity quotation quote rates removal remove
repair replace replacement required safety sales scope service services shall standard subtotal supply system
terms thank this time total upon valid value week weeks with work works your
according agreed also applicable approval address attached below between business contact days detailed
description during excluding following from have hours information including listed location month months
notes other period prepared prior requested responsible schedule site subject submitted their they these through
under unit units using where which will within without years""".split())
NON_SCOPE = re.compile(r"@|https?://|\b(?:road|street|drive|avenue|avenida|boulevard|suite|lane|"
                       r"phone|email|fax|zip|city of|village of|bill to|ship to|address|"
                       r"customer|client|attention|signature|accepted|authorized|thank you)\b", re.I)
HEADING = re.compile(r"^(?:scope(?: of (?:work|services))?|work description|description|"
                     r"item description|subject|project|service|product|equipment)\s*(?:[:\-]|$)"
                     r"|^description\s+(?:amount|quantity|qty|price)\b", re.I)


def _scope(rows, supplier, terms):
    skip = {s["excerpt"] for sources in terms.values() for s in sources}
    words = GENERIC.union(normalized(supplier).split())
    candidates = []
    start = next((i for i,(line,_) in enumerate(rows) if HEADING.search(line)), 0)
    for line, ref in rows[start:]:
        if (label := LABEL.match(line)) and _amount(label["rest"]) and candidates:
            break
        if (ref["excerpt"] in skip or NON_SCOPE.search(line) or US_LOCATION.search(line)
                or (not start and re.match(r"^\d{2,}\s+[A-Za-z]", line))):
            continue
        if re.search(r"\b(?:total|subtotal|validity|exclusions?|proposal|quote|quotation|respectfully|"
                     r"billing|delivery address|prepared for|contact|payment|conditions|terms)\b", line, re.I):
            continue
        tokens = sorted(set(re.findall(r"\b[^\W\d_][\w-]{3,}\b", line.casefold())) - words)
        if tokens and (not line.endswith(":") or len(tokens) >= 2):
            candidates.append({"tokens": tokens, "source": ref})
    return candidates


def read_prices(pages, supplier, offer):
    if len(pages) == 1 and pages[0].get("reading", {}).get("table_scan"):
        from saqr.language.extraction.scan_prices import scanned_price
        checked = scanned_price(pages[0], supplier, offer)
        if checked:
            return checked
    rows = [(_clean(line), evidence(page, line)) for page in pages
            for line in page["text"].splitlines() if line.strip()]
    text = "\n".join(line for line, _ in rows)
    issues = []
    if not pages or any(not p["text"].strip() for p in pages):
        issues.append("A page has no readable text.")
    if any(p.get("reading", {}).get("alternate_readings") for p in pages):
        issues.append("Resolve the conflicting OCR readings.")
    name = normalized(supplier)
    issuer = next((ref for _, ref in rows if name and any(
        normalized(cell) in {name, name+" quote", name+" estimate", name+" quotation"}
        for cell in ref["excerpt"].split("|"))), None)
    if not issuer:
        issues.append("Verify the supplier name against the original.")
    terms = {key: [] for key in TERMS}
    excluding = False
    for line, ref in rows:
        if excluding and (re.match(r"^(?:thanks?|respectfully|please|accepted|signature|date)\b", line, re.I)
                          or line.endswith(":") or LABEL.match(line)):
            excluding = False
        for key, pattern in TOPICS.items():
            if pattern.search(line) or (key == "exclusions" and excluding):
                terms[key].append(ref)
        if re.fullmatch(r"exclusions?\s*:?", line, re.I):
            excluding = True

    codes = set(stated_currencies(text))
    if offer.currency:
        codes.add(offer.currency)
    amounts = {"total": [], "subtotal": []}
    dollar = False
    for label, parsed, ref in _prices(rows):
        if not parsed:
            issues.append("A labelled amount is ambiguous or incomplete.")
            continue
        number, currencies, symbol = parsed
        codes.update(currencies)
        dollar |= symbol == "$"
        key = "subtotal" if label.startswith("sub") else "total"
        amounts[key].append({"value": str(number), "source": ref})
        if label.endswith("due") and terms["payment"]:
            issues.append("Check whether the amount due is a partial payment.")

    location = next((ref for line, ref in rows if US_LOCATION.search(line)), None)
    inferred = dollar and not codes and bool(location)
    if inferred:
        codes.add("USD")
    currency = next(iter(codes)) if len(codes) == 1 else None
    if not currency or (dollar and currency not in {"USD", "CAD", "AUD", "NZD", "SGD", "HKD", "MXN"}):
        issues.append("Currency is ambiguous or conflicting.")
    values = {}
    for key, sources in amounts.items():
        distinct = {Decimal(s["value"]) for s in sources}
        if len(distinct) > 1:
            issues.append(f"Conflicting {key} amounts.")
        values[key] = sources[-1]["value"] if len(distinct) == 1 else None
    total = values["total"]
    if total is None or Decimal(total) <= 0:
        issues.append("A single positive final price is required.")
    elif offer.quoted_grand_total and Decimal(offer.quoted_grand_total) != Decimal(total):
        issues.append("The table and printed final price disagree.")
    if total and values["subtotal"] and not _reconciled(rows, Decimal(values["subtotal"]), Decimal(total), currency):
        issues.append("Reconcile the difference between subtotal and total.")
    if UNSAFE.search(text) or re.search(r"\btrade\s+-\s*\d", text, re.I):
        issues.append("Check options, credits and recurring or unit charges.")
    bases = {"excluded" if re.search(r"excl|before|plus", m[0], re.I) else "included"
             for m in BASIS.finditer(text)}
    tax = stated_total_basis(text)
    if tax != "unknown":
        bases.add("included" if tax == "including_tax" else "excluded")
    if len(bases) > 1:
        issues.append("The tax wording conflicts.")
    quantities = sorted(format(Decimal(a or b).normalize(), "f") for a, b in QUANTITY.findall(text))
    if (any(line.unit_rate or line.quantity for line in offer.lines)
            or re.search(r"\b(?:qty|quantity)\b[^\n]{0,80}\b(?:rate|unit price|amount|total)\b", text, re.I)):
        issues.append("Verify the priced lines, quantities and rates against the complete scope.")
    if any(p.get("reading", {}).get("table_scan") for p in pages):
        issues.append("Check the scanned item and all delivered-price components against the PDF.")
    return {**values, "prices": amounts, "issuer": issuer, "currency": currency,
            "inferred_from": location if inferred else None, "terms": terms,
            "scope": _scope(rows, supplier, terms), "quantities": quantities,
            "tax_basis": next(iter(bases)) if len(bases) == 1 else "unknown", "issues": list(dict.fromkeys(issues))}


def compare_prices(reviews):
    a, b = reviews
    blockers = []
    if a["issuer"] and b["issuer"] and normalized(a["issuer"]["excerpt"]) == normalized(b["issuer"]["excerpt"]):
        blockers.append("Verify that these are different suppliers.")
    if a["currency"] != b["currency"]:
        blockers.append("The currencies differ.")
    if a["tax_basis"] != b["tax_basis"]:
        blockers.append("Check the different tax bases.")
    if a["quantities"] != b["quantities"] or "0" in a["quantities"]:
        blockers.append("Check the quoted quantities.")
    shared = set.intersection(*({t for line in r["scope"] for t in line["tokens"]} for r in reviews))
    matches = [[line["source"] for line in r["scope"] if len(shared.intersection(line["tokens"])) >= 2]
               for r in reviews]
    # A plain product count at the start of a matched line must agree too.
    def counts(lines):
        return sorted(m[1] for s in lines if (m := re.match(
            r"^(?:scope:\s*)?(\d+)\s+(?=[A-Za-z])", _clean(s["excerpt"]), re.I)))

    left, right = a.get("scan"), b.get("scan")
    if left or right:
        if not left or not right:
            blockers.append("Only one itemized scan reconciled.")
        elif left["code"] != right["code"] or left["buyer"] != right["buyer"]:
            blockers.append("The scanned item codes or buyers differ.")
    elif counts(matches[0]) != counts(matches[1]):
        blockers.append("Check the counts in the scope descriptions.")
    if not all(matches):
        blockers.append("Insufficient shared scope wording. Check both specifications.")
    result = {"basis": "quoted_total", "scope_terms": sorted(shared), "matches": matches,
              "blockers": blockers, "scores": None, "winner": None}
    if blockers or a["issues"] or b["issues"]:
        return result
    if left and right:
        result["matched_item"] = left["code"]
    prices = [Decimal(r["total"]) for r in reviews]
    return {**result, **score_prices(prices)}


def score_prices(prices):
    """Price only. The caller has already checked the basis and positive amounts."""
    low, high = min(prices), max(prices)

    def percent(value):
        return str((value * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

    return {"winner": prices.index(low) if low != high else None,
            "scores": [percent(price_utility(low, price)) for price in prices],
            "gap": str(high-low), "saving_percent": percent((high-low)/high)}
