"""Evidence for a buyer-confirmed, like-for-like PDF basket.

The native table reader owns the numbers. Independently check every column,
including item identity, before proposing any requirement. Unknown prose still
goes through the ordinary complete-source and commercial checks.
"""

import re
from collections import Counter
from decimal import Decimal

from saqr.contracts.commercial import material_source_conditions
from saqr.contracts.money import SOURCE_NUMBER
from saqr.language.extraction.price_tables import PRICE, QTY, RATE, TOTAL

COLUMNS_NOTICE = "Explicit price columns are copied; review wrapped item names, package scope and all unstated units or price bases."
CONTEXT_NOTICE = "Unclassified original source context is retained literally, not as interpreted legal clauses or financial approval; review the original layout, including interleaved columns and unresolved wording."
SCOPE_PREFIX = "pdf_item_"
DELIVERY = re.compile(
    r"(?:Delivery(?: time)?\s*:?\s*(?:within )?|Lead time\s*:\s*)[1-9]\d{0,3} (?:calendar |business |working )?(?:days?|weeks?)(?: from (?:purchase order|order confirmation))?(?: in (?:the )?[A-Z][A-Za-z-]*(?: [A-Z][A-Za-z-]*){0,3})?\.?"
)
# Entire source blocks only. An unknown tail is never hidden by a known prefix.
METADATA = re.compile(
    r"(?:(?:fictional|sample|synthetic)(?: software)? (?:test input|quotation|offer)|(?:supplier )?(?:quotation|quote|estimate|commercial offer)|"
    r"(?:quotation|quote|estimate|reference)(?: (?:no\.?|ref|number))?\s*[:#|]\s*[a-z0-9][a-z0-9._/-]{0,79}|"
    r"(?:page )?\d{1,4} (?:of|/) \d{1,4}|"
    r"(?:payment(?: terms)?\s*:\s*|payment due )(?:on delivery|net \d{1,3}(?: days)?)|"
    r"warranty(?: period)?\s*:?\s*(?:not stated|\d{1,3} (?:months?|years?)))\.?",
    re.IGNORECASE,
)
RISK = re.compile(
    r"\b(?:optional|options?|allowance|discount|rebate|extra|excluding|excluded|excl|except|if|unless|subject|members?|minimum|additional|alternative|from|up to|estimated|indicative|provisional|conditional|deposit|advance|monthly|annually|per|only|not|plus|free|TBD|TBC|rental|renewal|charge|VAT|tax|surcharge|fee|fees)\b|[%*†‡]",
    re.IGNORECASE,
)


def _columns(cells):
    columns = []
    for cell in cells:
        label = cell.strip()
        if QTY.fullmatch(label):
            field = "quantity"
        elif RATE.fullmatch(label) or PRICE.fullmatch(label):
            field = "rate"
        elif TOTAL.fullmatch(label) or label.lower() == "total":
            field = "total"
        elif re.fullmatch(r"unit|uom|unit of measure", label, re.IGNORECASE):
            field = "unit"
        elif re.fullmatch(
            r"(?:item |product |service |goods? )?(?:description|name)|item|product|service|particulars|details|goods|material",
            label,
            re.IGNORECASE,
        ):
            field = "label"
        elif re.fullmatch(
            r"(?:s\.?\s*no\.?|#|no\.?|sl\.?\s*no\.?)", label, re.IGNORECASE
        ):
            field = "number"
        elif re.fullmatch(
            r"(?:sku|part (?:no\.?|number)|item code|product code|model|code)",
            label,
            re.IGNORECASE,
        ):
            field = "sku"
        else:
            return None
        columns.append(field)
    if len(columns) == len(set(columns)) and {
        "label",
        "quantity",
        "rate",
        "total",
    } <= set(columns):
        return columns
    return None


def _cells(row, columns):
    """Some PDFs print a whole row as one string, without positioned cells."""
    cells = [c["text"].strip() for c in row["cells"]]
    if len(cells) != 1:
        return cells
    text = cells[0]
    if "|" in text:
        return [v.strip() for v in text.split("|")]
    if not columns:
        match = re.fullmatch(
            r"(description|item|product|service|particulars) (qty\.?|quantity) (?:(unit|uom) )??(unit price|price|rate|unit rate) (extended price|amount|total|line total|total price)",
            text,
            re.IGNORECASE,
        )
        if match:
            return [c for c in match.groups() if c]
    elif columns in (
        ["label", "quantity", "rate", "total"],
        ["label", "quantity", "unit", "rate", "total"],
    ):
        return text.rsplit(None, len(columns) - 1)
    return cells


def flat_rows(pages, currency):
    """Fallback for literal, delimited rows under an explicit header."""
    if not currency:
        return []
    lines = []
    for page in pages:
        columns = None
        for index, row in enumerate(page.get("rows", [])):
            raw = row["text"]
            if len(row.get("cells", [])) != 1 or len(raw) > 900:
                columns = None
                continue
            header = _columns(_cells(row, None))
            if header:
                columns = header
                category = raw
                continue
            if not columns:
                continue
            cells = _cells(row, columns)
            if len(cells) != len(columns):
                columns = None
                continue
            fields = dict(zip(columns, cells, strict=True))
            if not re.fullmatch(SOURCE_NUMBER, fields["quantity"]):
                continue
            qty, rate, total = (
                _value(fields[k], currency) for k in ("quantity", "rate", "total")
            )
            if None in (qty, rate, total):
                continue
            lines.append(
                {
                    "id": f"columns_{page['page']}_{index}",
                    "description": raw,
                    "category": category,
                    "quantity": str(qty),
                    "unit": fields.get("unit"),
                    "unit_rate": str(rate),
                    "quoted_total": str(total),
                    "rate_basis": "quantity",
                    "allowance": bool(RISK.search(fields["label"])),
                    "source": {"page": page["page"], "excerpt": raw},
                }
            )
    return lines


def _value(text, currency):
    match = re.fullmatch(
        rf"(?:{re.escape(currency)}\s*)?({SOURCE_NUMBER})", text, re.IGNORECASE
    )
    return (
        Decimal(match[1].replace(",", "")) if match and match[1][0].isdigit() else None
    )


def _item(line, fields, currency):
    if (
        line.rate_basis != "quantity"
        or line.allowance
        or line.parent_id
        or line.duration is not None
        or not all([line.quantity, line.unit_rate, line.quoted_total])
    ):
        return None
    qty = Decimal(line.quantity)
    if (
        qty <= 0
        or not re.fullmatch(SOURCE_NUMBER, fields["quantity"])
        or _value(fields["quantity"], currency) != qty
        or _value(fields["rate"], currency) != Decimal(line.unit_rate)
        or _value(fields["total"], currency) != Decimal(line.quoted_total)
        or fields.get("unit") != line.unit
        or not fields.get("number", "1").rstrip(".").isdigit()
        or (
            line.unit
            and (
                not re.fullmatch(r"[a-zA-Z]{1,20}", line.unit) or RISK.search(line.unit)
            )
        )
    ):
        return None
    name = " ".join(fields[k] for k in ("sku", "label") if k in fields)
    if (
        not re.search(r"[^\W\d_]", name)
        or RISK.search(name)
        or material_source_conditions(name)
        or len(name) > 280
        or "|" in name
    ):
        return None
    quantity = format(qty, "f")
    if "." in quantity:
        quantity = quantity.rstrip("0").rstrip(".")
    unit = " " + line.unit if line.unit else ""
    label = " ".join(name.split())
    return {
        "id": line.id,
        "label": label,
        "value": f"{quantity}{unit} × {label}",
        "source": line.source.model_dump(),
    }


def _printed_total(offer, raw):
    """Only an explicit tax basis with the exact retained grand total."""
    if not offer.quoted_grand_total or offer.quoted_total_basis != "including_tax":
        return False
    tax = r"(?:(?:including|inclusive(?: of)?) (?:tax|VAT)|(?:tax|VAT) included)"
    money = rf"((?:{re.escape(offer.currency)}\s*)?{SOURCE_NUMBER})"
    for pattern in (
        rf"Grand total\s*[:|]?\s*{money}\s+{tax}",
        rf"Grand total\s*\({tax}\)\s*[:|]?\s*{money}",
    ):
        match = re.fullmatch(pattern + r"\.?", raw, re.IGNORECASE)
        if match and _value(match[1], offer.currency) == Decimal(
            offer.quoted_grand_total
        ):
            return True
    return False


def table_scope(offer, pages, supplier):
    """One row per chargeable item. No fuzzy names or assignment by row order."""
    if (
        not pages
        or not offer.lines
        or not offer.currency
        or not supplier
        or offer.buyer_assumptions
        or len(offer.lines) > 512
        or any(
            not p.get("rows")
            or not p["text"].strip()
            or p.get("reading", {}).get("method") == "local_ocr"
            or p.get("reading", {}).get("image_input")
            or p.get("reading", {}).get("original_review_required")
            for p in pages
        )
    ):
        return None
    by_source = {(line.source.page, line.source.excerpt): line for line in offer.lines}
    if len(by_source) != len(offer.lines):
        return None
    items = []
    accounted = set()
    issuers = set()
    counts = Counter()
    for page in pages:
        columns = None
        original_lines = set(page["text"].splitlines())
        for row in page["rows"]:
            raw = row["text"]
            cells = _cells(row, columns)
            key = (page["page"], raw)
            if raw not in original_lines or not cells:
                return None
            header = _columns(_cells(row, None))
            if header:
                columns = header
                accounted.add(key)
            elif key in by_source:
                if not columns or len(cells) != len(columns):
                    return None
                item = _item(
                    by_source[key],
                    dict(zip(columns, cells, strict=True)),
                    offer.currency,
                )
                if not item:
                    return None
                items.append(item)
                accounted.add(key)
            elif re.match(
                r"^(?:supplier|vendor|issued by|seller)\s*[:|]", raw, re.IGNORECASE
            ):
                name = re.split(r"[:|]", raw, maxsplit=1)[1].strip()
                if name.casefold() != supplier.strip().casefold() or RISK.search(name):
                    return None
                issuers.add(name.casefold())
                accounted.add(key)
            elif _printed_total(offer, raw):
                counts["grandtotal"] += 1
                columns = None
                accounted.add(key)
            elif (
                METADATA.fullmatch(raw)
                or DELIVERY.fullmatch(raw)
                or (
                    raw.casefold() == supplier.strip().casefold()
                    and not RISK.search(raw)
                    and page is pages[0]
                    and row is page["rows"][0]
                )
            ):
                accounted.add(key)
            else:
                m = re.match(
                    r"^(sub\s*total|grand total|tax|vat|discount|fees?)\b",
                    raw,
                    re.IGNORECASE,
                )
                if m:
                    counts[re.sub(r"\s+", "", m[1].lower())] += 1
                    columns = None
    if (
        len(items) != len(offer.lines)
        or len({i["value"].casefold() for i in items}) != len(items)
        or len(issuers) > 1
        or any(n > 1 for n in counts.values())
    ):
        return None
    return items, accounted


def confirmed_scope(offer, pages, supplier, requirements):
    rules = [r for r in requirements if r.get("key", "").startswith(SCOPE_PREFIX)]
    if not rules or any(
        not r.get("mandatory")
        or r.get("operator") != "equals"
        or r.get("value_type") != "text"
        or not isinstance(r.get("value"), str)
        for r in rules
    ):
        return set()
    scope = table_scope(offer, pages, supplier)
    if not scope or Counter(r["value"] for r in rules) != Counter(
        i["value"] for i in scope[0]
    ):
        return set()
    return scope[1]


def original_agrees(pages, text):
    """Require every printed token, in order. Only parser-inserted column dividers differ."""
    if not text or not pages:
        return False
    words = []
    for page in pages:
        rows = page.get("rows", [])
        if not rows or page["text"] != "\n".join(row["text"] for row in rows):
            return False
        for row in rows:
            cells = [c["text"] for c in row["cells"]]
            if not cells or " | ".join(cells) != row["text"]:
                return False
            for cell in cells:
                words.extend(cell.split())
    return bool(words) and words == text.split()


def preview(offer, pages, supplier, text):
    """Compute potential blockers only. No authority or saved decision follows."""
    from saqr.agents.commercial_analysis import analyse_offer

    scope = table_scope(offer, pages, supplier)
    if not scope:
        return {
            "items": [],
            "blockers": [
                "Check supplier identity and the complete item, quantity, unit price and amount columns. Unreadable, duplicated, optional or ambiguous lines need review."
            ],
        }
    items = scope[0]
    rules = [
        {
            "key": SCOPE_PREFIX + str(i + 1),
            "value": item["value"],
            "operator": "equals",
            "mandatory": True,
            "value_type": "text",
        }
        for i, item in enumerate(items)
    ]
    result = analyse_offer(
        offer,
        source_context={
            "supplier_name": supplier,
            "pages": pages,
            "requirements": rules,
        },
    )
    blockers = list(result["unknowns"])
    if not original_agrees(pages, text):
        blockers.append(
            "The PDF text and the printed table cells differ in content or reading order. Check the complete original."
        )
    if (
        not offer.quoted_grand_total
        or offer.quoted_total_basis != "including_tax"
        or not result["conditional_total"]
        or Decimal(result["conditional_total"]) <= 0
    ):
        blockers.append("A positive, tax-inclusive comparable total is required.")
    return {"items": items, "blockers": blockers}
