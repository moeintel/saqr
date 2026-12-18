"""Source-linked checks on price schedules. Never select a winning schedule."""

import re
from collections import Counter, defaultdict
from decimal import Decimal

from saqr.contracts.money import admitted, cents
from saqr.domain.validity import CERTIFICATE_DATES

NUMBER = r'(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?'
TOTAL = re.compile(rf'^(?:sub\s*)?total\s*:?\s*(?:([A-Z]{{3}})\s+)?({NUMBER})$', re.IGNORECASE)
SECTION = re.compile(r'^(?:section|lot|schedule|part)\s+\w+(?:\.\d+)*\s*[:–-]\s*\S', re.IGNORECASE)
# A separate, looser scan counts *candidate* rows, including ones the strict
# reader rejected. It never supplies a financial field to the calculation.
CANDIDATE = re.compile(
    rf'^\d+(?:\.\d+)*\s+.+?\s+\d+(?:\.\d+)?\s+[a-z]{{1,12}}\s+'
    rf'(?:[a-z]{{3}}\s+)?{NUMBER}\s+(?:[a-z]{{3}}\s+)?{NUMBER}$',
    re.IGNORECASE,
)
TOPICS = {
    'Company in document': r'^(?:[\w&.,-]+ ){1,10}(?:limited|llc|ltd|inc|plc|gmbh|l\.l\.c)\.?$',
    'Document date': r'^(?:.*?\bdate\s*:?\s+)?(?:\d{1,2}(?:st|nd|rd|th)?[ /-]+[A-Za-z]{3,9}[ /-]+(?:\d{2,4}|\d{3} \d)|\d{4}-\d\d-\d\d)$',
    'Scope': r'^(?:project title|scope of (?:supply|work)|request for (?:budgetary )?quotations?|subject)\b',
    'Payment': r'^(?:\d+[.)]\s*)?(?:payment terms|terms of payment|payment)\s*:',
    'Delivery': r'^(?:\d+[.)]\s*)?(?:delivery|lead time|shipping time)\s*:',
    'Quote validity': r'^(?:\d+[.)]\s*)?(?:(?:quote|quotation|offer) )?(?:validity|valid (?:for|until)|expires)\b',
    'Support': r'\b(?:onsite service|support period|warranty starts|manufacturer.s warranty|warranty period)\b',
    'Tax': r'\b(?:VAT|value added tax|sales tax|GST)\b.*\d|\d+(?:\.\d+)?\s*%.*\b(?:VAT|value added tax|sales tax|GST)\b',
    'Licence period': r'\b(?:subscription|licen[cs]e)\b.*\b(?:year|annual|monthly)\b',
}


def clean(text):
    return ' '.join(text.replace('|', ' ').split())


def terms(pages):
    found = defaultdict(list)
    seen = set()
    for page in pages:
        rows = page['text'].splitlines()
        certs = [m[0] for m in CERTIFICATE_DATES.finditer(page['text'])]
        for block in certs:
            found['Certificate expiry'].append({'page': page['page'], 'excerpt': block})
        for i, raw in enumerate(rows):
            text = clean(raw)
            if not text or text in seen:
                continue
            seen.add(text)
            for label, pattern in TOPICS.items():
                if not re.search(pattern, text, re.IGNORECASE):
                    continue
                if label == 'Quote validity' and any(
                    raw.strip() == s.splitlines()[-1].strip() for s in certs
                ):
                    continue
                excerpt = raw
                if text.endswith(':') and i + 1 < len(rows) and raw + '\n' + rows[i + 1] in page['text']:
                    excerpt = raw + '\n' + rows[i + 1]
                found[label].append({'page': page['page'], 'excerpt': excerpt})
    return dict(found)


def stock_checks(pages, lines):
    """Join only a distinct, explicitly numbered inventory and its price list."""
    base = defaultdict(list)
    active = None
    for page in pages:
        rows = page['text'].splitlines()
        # Identify the unpriced quantity list by its stock title and column headings.
        if not re.search(r'\b(?:inventory|stock)\b', ' '.join(rows[:2]), re.IGNORECASE):
            continue
        if not re.search(r'\b(?:qty|quantity)\b', page['text'], re.IGNORECASE):
            continue
        active = clean(rows[0]).casefold()
        for raw in rows:
            m = re.fullmatch(r'(\d+)\s+(.+?)\s+(\d+)', clean(raw))
            if m and not CANDIDATE.fullmatch(clean(raw)):
                base[(active, m[1])].append((m[2], m[3], {'page': page['page'], 'excerpt': raw}))
    conflicts = []
    checks = 0
    by_number = 0
    by_number_agree = 0
    frequency = Counter((title, clean(line.source.excerpt).split()[0]) for line, title in lines)
    for line, title in lines:
        m = re.match(r'^(\d+)\s+(.+)', clean(line.source.excerpt))
        if not m or not line.quantity:
            continue
        matches = base.get((title, m[1]), [])
        if len(matches) != 1 or frequency[title, m[1]] != 1:
            continue
        desc, qty, source = matches[0]
        # This is an ID-level audit only. No weak wording match creates an
        # item, adjusts a price or qualifies a supplier.
        by_number += 1
        if Decimal(qty) == Decimal(line.quantity):
            by_number_agree += 1
        # Compare the literal item text before the unpriced part-number placeholder.
        prefix = re.sub(r'\s+N/A$', '', desc, flags=re.IGNORECASE)
        if len(prefix) < 5 or not m[2].startswith(prefix + ' '):
            continue
        checks += 1
        if Decimal(qty) != Decimal(line.quantity):
            conflicts.append(
                {
                    'item': m[1],
                    'listed': qty,
                    'priced': line.quantity,
                    'inventory': source,
                    'fee': line.source.model_dump(),
                }
            )
    return {
        'checked': checks,
        'conflicts': conflicts,
        'numbered': by_number,
        'same_quantity': by_number_agree,
    }


def tax_summary(offer):
    """Verify a complete printed subtotal, VAT amount and grand total block."""
    if not offer.currency or not offer.total_source or len(offer.charges) != 1:
        return None
    charge = offer.charges[0]
    if not (offer.quoted_subtotal and offer.quoted_grand_total and charge.kind == 'tax' and charge.percent):
        return None
    rows = [clean(row) for row in offer.total_source.excerpt.splitlines()]
    if (
        len(rows) != 3
        or rows[1] != clean(charge.source.excerpt)
        or charge.source.page != offer.total_source.page
    ):
        return None
    match = re.fullmatch(rf'(?:VAT|tax|GST) ({NUMBER})\s*% ({NUMBER})', rows[1], re.IGNORECASE)
    if (
        not match
        or not re.fullmatch(rf'total price in {offer.currency} {NUMBER}', rows[0], re.IGNORECASE)
        or not re.fullmatch(rf'grand total in {offer.currency} {NUMBER}', rows[2], re.IGNORECASE)
    ):
        return None
    tax = admitted(match[2].replace(',', ''))
    base = Decimal(offer.quoted_subtotal)
    return {
        'amount': cents(tax),
        'percent': charge.percent,
        'agrees': cents(base * Decimal(charge.percent) / 100) == cents(tax)
        and base + tax == Decimal(offer.quoted_grand_total),
        'source': offer.total_source.model_dump(),
    }


def review_tables(offer, pages):
    """Compare occurrence counts and reconcile separately printed tables.

    This layer uses original pages, never model-supplied schedule membership.
    Decimal arithmetic runs inside the caller's existing financial context.
    """
    if not pages or not offer.lines:
        return {}
    review = {'terms': terms(pages)}
    summary = tax_summary(offer)
    if summary:
        review['tax_check'] = summary
    lookup = defaultdict(list)
    for line in offer.lines:
        if line.rate_basis != 'component' and line.quoted_total is not None:
            lookup[(line.source.page, line.source.excerpt)].append(line)
    # Centred offers often put all specifications in one cell around
    # the numeric row. Count visible numeric price pairs independently.
    frames = Counter(
        (line.source.page, part)
        for line in offer.lines
        if line.rate_basis != 'component' and line.quoted_total is not None
        for part in line.source.excerpt.splitlines()
    )
    groups = []
    group = None
    heading = ''
    stock = ''
    stock_lines = []
    allocations = []
    candidates = matched = 0
    missed = []
    included = []
    for page in pages:
        page_num = page['page']
        positioned = False
        for row in page.get('rows', []):
            raw = row['text']
            text = clean(raw)
            source = {'page': page_num, 'excerpt': raw}
            if SECTION.match(text):
                heading = text.casefold()
                if group and heading in group['sections']:
                    group = None
                stock = ''
                continue
            if re.search(r'\b(?:stock|inventory)\s*\)?$', text, re.IGNORECASE) and not re.match(r'^\d', text):
                stock = text.casefold()
                heading = ''
                continue
            total = TOTAL.fullmatch(text)
            if total and group:
                group['total_source'] = source
                if not total[1] or total[1].upper() == offer.currency:
                    group['stated'] = admitted(total[2].replace(',', ''))
                group = None
                heading = ''
                stock = ''
                continue
            if re.search(r'\bincluded\s+included$', text, re.IGNORECASE) and re.match(r'^\d', text):
                included.append(source)
            matched_lines = lookup.get((page_num, raw))
            if re.search(r'\bunit (?:price|rate)\b.*\b(?:total|amount)\b', text, re.IGNORECASE):
                positioned = True
            if re.match(r'^(?:grand total|sub\s*total|tax|vat|terms)\b', text, re.IGNORECASE):
                positioned = False
            cells = row.get('cells', [])
            pair = (
                positioned
                and len(cells) >= 3
                and all(re.fullmatch(rf'(?:[A-Z]{3}\s*)?{NUMBER}', c['text'].strip()) for c in cells[-2:])
                and any(re.fullmatch(NUMBER, c['text'].strip()) for c in cells[:-2])
            )
            candidate = pair or CANDIDATE.fullmatch(text)
            if candidate:
                candidates += 1
                if frames[page_num, raw]:
                    frames[page_num, raw] -= 1
                    matched += 1
                else:
                    missed.append(source)
            if not matched_lines:
                continue
            line = matched_lines.pop(0)
            # A second unsectioned sheet can repeat a complete numbered row
            # without printing a subtotal. Quarantine the overlap, never drop it.
            if (
                group
                and not heading
                and not stock
                and group['end'] != page_num
                and text.casefold() in group['items']
                and candidate
            ):
                group = None
            if not group:
                group = {
                    'start': page_num,
                    'sections': Counter(),
                    'count': 0,
                    'amount': Decimal(0),
                    'stated': None,
                    'total_source': None,
                    'items': Counter(),
                    'stock': stock,
                    'page_ranges': {},
                }
                groups.append(group)
            value = Decimal(line.quoted_total)
            group['count'] += 1
            group['end'] = page_num
            group['amount'] += value
            group['items'][text.casefold()] += 1
            if heading:
                group['sections'][heading] += value
                group['page_ranges'].setdefault(heading, [page_num, page_num])[1] = page_num
                room = re.search(r'\b(\d+)[ -]+(?:pax|person)\b', heading, re.IGNORECASE)
                zone = re.match(r'^\d+(?:\.\d+)*\s+(\d+)[ -]+(?:pax|person)\b', text, re.IGNORECASE)
                if room and zone and room[1] != zone[1]:
                    allocations.append({'heading': heading, 'source': source, 'zone': zone[1]})
            if stock:
                stock_lines.append((line, stock))
    if allocations:
        review['allocations'] = allocations
    if candidates:
        review.update(candidates=candidates, matched=matched, missed=missed)
    if included:
        review['included'] = included
    if stock_lines:
        review['inventory'] = stock_checks(pages, stock_lines)
    if len(groups) < 2:
        return review
    overlaps = []
    for i, first in enumerate(groups):
        for j in range(i + 1, len(groups)):
            second = groups[j]
            shared = first['sections'].keys() & second['sections'].keys()
            identical = sum((first['items'] & second['items']).values())
            if not shared and not identical:
                continue
            differences = []
            for label, left in first['sections'].items():
                if label not in shared:
                    continue
                right = second['sections'][label]
                if left != right:
                    differences.append(
                        {
                            'name': label,
                            'left': cents(left),
                            'right': cents(right),
                            'pages': [
                                '–'.join(map(str, dict.fromkeys(g['page_ranges'][label])))
                                for g in (first, second)
                            ],
                        }
                    )
            overlaps.append(
                {
                    'first': i + 1,
                    'second': j + 1,
                    'shared': len(shared),
                    'identical': identical,
                    'difference': cents(abs(first['amount'] - second['amount'])),
                    'sections': differences,
                }
            )
    review['schedules'] = [
        {
            'start': g['start'],
            'end': g['end'],
            'count': g['count'],
            'amount': cents(g['amount']),
            'stated': cents(g['stated']),
            'source': g['total_source'],
            'reconciled': g['amount'] == g['stated'],
            'stock': bool(g['stock']),
        }
        for g in groups
    ]
    review['overlaps'] = overlaps
    # Only provide a labelled scenario when all non-overlapping stated
    # subtotals reconcile. Never transfer this sum into the payable fields.
    if (
        len(overlaps) == 1
        and offer.currency
        and not missed
        and not any(lookup.values())
        and not any(l.allowance for l in offer.lines)
        and sum(g['stated'] is None for g in groups) == 1
        and all(not g['total_source'] or g['stated'] == g['amount'] for g in groups)
    ):
        a, b = overlaps[0]['first'], overlaps[0]['second']
        if (groups[a - 1]['stated'] is None) != (groups[b - 1]['stated'] is None):
            chosen = [i + 1 for i, g in enumerate(groups) if g['stated'] is not None]
            estimate = sum(groups[i - 1]['stated'] for i in chosen)
            scenario = {'groups': chosen, 'amount': cents(estimate)}
            if (
                offer.quoted_total_basis == 'before_tax'
                and len(offer.charges) == 1
                and offer.charges[0].kind == 'tax'
                and offer.charges[0].percent is not None
            ):
                pct = admitted(offer.charges[0].percent)
                if 0 <= pct <= 100:
                    scenario.update(percent=str(pct), with_tax=cents(estimate * (1 + pct / 100)))
            review['scenario'] = scenario
    return review
