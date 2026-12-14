"""Reconstruct an advisory request from this owner's words. Never write to the brief."""
import re
from datetime import datetime, timedelta
from decimal import Decimal

from saqr.workflows import research_event

_RECALL = re.compile(
    r"\b(?:recap|summari[sz]e|remind me|what (?:did (?:i|we) (?:ask|request|want|need|decide|agree|change|update|settle|specify|mention)|"
    r"(?:do|did) (?:i|we) (?:still )?(?:need|want|require)|are (?:my|our) (?:requirements|constraints|specs))|"
    r"(?:my|our|the) (?:latest |current |new |revised |updated |final )+(?:request|requirements|constraints|specifications|quantity|deadline|date|total|specs?|minimum|order)|"
    r"(?:my|our) (?:order details|minimum|deadline|budget|quantity|requirements|specifications)|"
    r"did (?:i|we) (?:say|mention|ask|need|specify)|when (?:is it|are they) due|"
    r"what (?:am i|are we) (?:looking for|ordering|buying|getting)|what is it (?:i|we) (?:want|need)|"
    r"(?:what|which) (?:did (?:we|i) settle on|constraints (?:remain|are left))|(?:what|when|where) (?:is|are|was|were) (?:the )?(?:new |updated |current )?(?:delivery date|deadline|order quantity)|"
    r"(?:i|we) (?:asked for|settled on|agreed on|decided on)|what(?:'s| is) (?:the )?(?:revised|updated|latest)\b)", re.I)
_CALC = re.compile(r"\b(?:how many|work out|calculate|add up|total (?:number|volume|weight|mass|pieces|units|count)|altogether)\b", re.I)
_REVISION = re.compile(
    r"\b(?:instead|correction|make (?:it|that)|change (?:it|that|the|my|our)|"
    r"(?:increase|reduce|switch|move|extend|push back|bring forward|replace|drop|raise|lower|update|add|remove)\b|"
    r"(?:now|only) (?:need|want|require)|(?:i|we) can (?:wait|accept|take|use|allow)|"
    r"(?:optional|no longer|rather than|more days?|extra weeks?|what if))\b", re.I)
_ACTION = re.compile(r"^(?:(?:can|could|would) you )?(?:please )?(?:send|email|contact|call|find|search|source|buy|purchase|order|book|place|message)\b", re.I)
_COUNT = re.compile(r"\b(?:need|want|require|order of|looking for|sourc(?:e|ing)|for|buy|order|supply|quote for)\s+(?:only |about |around |another |at least )?(\d{1,9})\b", re.I)
_NUMBER = r"(?<![\w.,])\d{1,9}(?:\.\d{1,6})?(?![\w]|[.,]\d)"
_PACK = re.compile(r"\b(\d{1,7})\s+([a-z]+)\s+(?:per|in each|in a|to a)\s+([a-z]+)\b", re.I)
_MEASURE = re.compile(rf"({_NUMBER})\s*(ml|millilitres?|milliliters?|l|litres?|liters?|mg|g|grams?|kg|kilograms?)\b", re.I)
_SHIFT = re.compile(r"\b(?:(?:an?|one|two|three|four|\d{1,3})\s+)?(?:extra|more|additional)\s+(?:days?|weeks?)\b|"
                    r"\b(?:an?|one|two|three|four|\d{1,3})\s+(?:days?|weeks?)\s+(?:later|earlier|more|sooner|extra)\b", re.I)


def revision(text):
    text = text.strip()
    if _ACTION.match(text) or re.match(r"^(?:who|where|why|how|which|when|recap|remind|what (?!if))\b", text, re.I):
        return False
    return bool(_REVISION.search(text) or re.match(
        r"^(?:actually|sorry|update)[, :]+(?:(?:i|we)\b|\d)|^(?:i|we) (?:now |only )?(?:need|want) .+ now\b", text, re.I))


def question(text):
    """Supplier claims and buyer instructions must not become personal recollections."""
    text = text.replace('’', "'").strip()
    if _ACTION.match(text):
        return None
    if re.search(r"\b(?:supplier|vendor|they|them|their|these|those|page|listings?|directory|cost|prices?|pay|quotes?)s?\b", text, re.I):
        if not re.search(r"\b(?:recap|summari[sz]e|remind me) (?:my|our|how many|what (?:i|we))", text, re.I):
            return None
    if re.match(r'^(?:actually|change|make|reduce|raise|lower|instead|update|increase)\b', text, re.I) and revision(text):
        return None
    if re.search(r"\b(?:how many|which)\b.*\b(?:did (?:we|i)|are we|do (?:i|we))\b", text, re.I):
        return 'recap'
    if _RECALL.search(text):
        return 'recap'
    if _CALC.search(text) and not revision(text):
        return 'calculate'
    if re.search(r"\b(?:where|when|how many|what size)\b.*\b(?:i|we|our|my)\b", text, re.I):
        return 'recap'
    return None


def _date(text, stamp):
    when = research_event.schedule(text, stamp)
    if not when:
        return None
    value = when['date']
    for fmt in ('%Y-%m-%d', '%d %B %Y', '%d %b %Y', '%B %d %Y', '%b %d %Y'):
        try:
            day = datetime.strptime(value.replace(',', ''), fmt)
            return when.get('date_passage', value), day
        except ValueError:
            pass
    return None


def _replace_dates(text, change, stamp):
    old = _date(text, stamp)
    if not old:
        return text, change
    span, day = old
    new = _date(change, stamp)
    shift = _SHIFT.search(change)
    if new:
        token, day = new
    elif shift and not re.search(r"\b(?:not|cannot|can't|or|maybe)\b", change, re.I):
        token = shift[0]
        first = token.split()[0].casefold()
        amount = int(first) if first.isdigit() else {'two': 2, 'three': 3, 'four': 4}.get(first, 1)
        if 'week' in token.casefold():
            amount *= 7
        if re.search(r'earlier|sooner', token, re.I):
            amount *= -1
        try:
            day += timedelta(days=amount)
        except OverflowError:
            return text, change
    else:
        return text, change
    return text.replace(span, f'{day.day} {day:%B %Y}', 1), change.replace(token, '', 1)


def _replace_number(text, change):
    # Prefer a literal shared unit or noun. A bare figure needs one unambiguous order count.
    numbers = list(re.finditer(_NUMBER, change))
    if re.search(r'\b(?:add|remove|drop|another|extra|additional|more|less|not|except|or|maybe)\b', change, re.I):
        return text
    if len(numbers) > 1:
        # Multiple items need their own literal nouns. Never distribute an unlabelled total.
        parts = re.split(r'\s+(?:and|plus)\s+|,\s+', change, flags=re.I)
        numbered = [part for part in parts if re.search(_NUMBER, part)]
        if len(numbered) == len(numbers) and all(re.search(_NUMBER + r'\s+[a-zA-Z]+', part) for part in numbered):
            updated = text
            for part in numbered:
                result = _replace_number(updated, part)
                if result == updated:
                    return text
                updated = result
            return updated
        return text
    if len(numbers) != 1 or re.search(r"\b(?:not|or|maybe|except|more|less|another|additional|extra)\b", change, re.I):
        return text
    number, = numbers
    unit = re.match(r"\s*([a-zA-Z]+)\b", change[number.end():])
    if re.search(r'\b(?:aed|usd|budget|price|cost|discount)\b|[$€£%]', change, re.I):
        return text
    if unit and unit[1].lower() not in {'instead', 'now', 'please', 'but', 'and', 'by', 'for', 'in', 'to', 'this'}:
        candidates = list(re.finditer(rf"({_NUMBER})(?=\s*{re.escape(unit[1])}\b)", text, re.I))
    else:
        if '.' in number[0] or re.search(r'\bpercent\b', change, re.I):
            return text
        candidates = list(_COUNT.finditer(text))
        if len(candidates) == 1 and re.search(r"\b(?:and|plus|or)\s+\d", text, re.I):
            return text
    if len(candidates) != 1:
        return text
    start, end = candidates[0].span(1)
    return text[:start] + number[0] + text[end:]


def current_request(rows):
    """Apply only uniquely supported edits. Keep ambiguous changes visible in the buyer's words."""
    if not rows:
        return '', []
    text = rows[0]['message'].strip()
    initial = _date(text, rows[0]['created_at'])
    if initial:
        span, day = initial
        text = text.replace(span, f'{day.day} {day:%B %Y}', 1)
    notes = []
    from saqr.workflows.research_chat import _area, AREA_NAMES
    for row in rows[1:]:
        message = row['message'].strip()
        if question(message) or not (revision(message) or row['intent'] == 'sourcing'):
            continue
        before = text
        change = re.split(r'(?<=[.!])\s+(?=(?:can|could|do|does|would|will|is|are|how|why)\b)', message, flags=re.I)[0]
        text, numeric = _replace_dates(text, change, row['created_at'])
        area = _area(change)
        prior = list(AREA_NAMES.finditer(text))
        if area and len(prior) == 1 and not re.search(r'\b(?:not|or|except)\b', change, re.I):
            text = AREA_NAMES.sub(area, text, count=1)
        numbered = _replace_number(text, numeric)
        uncertain = numbered == text and re.search(_NUMBER, numeric)
        text = numbered
        qualifier = re.search(r'\b(?:with|without|must|also|ideally|prefer|optional|no longer|require)\b', change, re.I)
        if (uncertain or qualifier or text == before) and change not in text:
            notes.append(change)
    return text, notes


def calculate(text):
    packs = list(_PACK.finditer(text))
    if len(packs) != 1:
        return None
    match, = packs
    per, unit, pack = match.groups()
    plural = pack + ('es' if pack.lower().endswith(('s','x','z','ch','sh')) else 's')
    counts = re.findall(rf"({_NUMBER})\s+(?:{re.escape(pack)}|{re.escape(plural)})\b", text, re.I)
    if len(counts) != 1 or not counts[0].isdigit() or not int(counts[0]) or not int(per):
        return None
    units = int(counts[0]) * int(per)
    result = f'{counts[0]} × {per} = {units} {unit}'
    measures = _MEASURE.findall(text)
    if len(measures) == 1 and re.search(
            _MEASURE.pattern + r'\s*(?:each|per (?:unit|' + re.escape(unit.removesuffix('s')) + r'))\b', text, re.I):
        raw, label = measures[0]
        scale = label.casefold()
        value = Decimal(raw) * units
        if scale.startswith(('ml','millil')):
            value /= 1000
            label = 'litres'
        elif scale.startswith('g'):
            value /= 1000
            label = 'kg'
        result += f', or {format(value, "f")} {label} in total at {raw} {measures[0][1]} each'
    return result + '.'


def details(database, thread):
    rows = database.fetch_all("""SELECT message, created_at, intent FROM specialist_chat_turns
        WHERE conversation_id=? AND case_context_id=? AND status IN ('local','succeeded')
        ORDER BY rowid LIMIT 201""", (thread['id'], thread['case_id']))
    if not rows or rows[0]['intent'] != 'sourcing':
        return None
    if len(rows) > 200:
        return '', ['This thread is too long to reconstruct reliably. Please restate the current requirements.']
    return current_request(rows)


def reply(database, thread, message):
    purpose = question(message)
    if not purpose:
        return None
    request = details(database, thread)
    if not request:
        return None
    text, notes = request
    if not text:
        return notes[0]
    if purpose == 'calculate':
        result = None if notes else calculate(text)
        if result:
            return result
        if re.search(r'\b(?:calculate|work out|total|altogether)\b', message, re.I):
            return 'I need one clear quantity, units per pack and size per unit to calculate that reliably.'
    # Keep the buyer's original constraints even when their wording is unfamiliar.
    parts = re.split(r'(?<=[.!?])\s+', text)
    summary = ' '.join(p for p in parts if not p.endswith('?') or re.search(r'\d|\b(?:need|want|require)\b', p, re.I)) or text
    if notes:
        return 'Your starting request with the changes I could apply — ' + summary + '\nOther details to confirm — ' + ' • '.join(notes)
    return 'Your request in this conversation — ' + summary


def check_sizes(text, groups):
    """Only describe literal measurements in the same displayed passage."""
    pack = _PACK.search(text)
    sizes = list(_MEASURE.finditer(text))
    needed = []
    if pack:
        needed.append(pack[1] + ' ' + pack[2])
    if len(sizes) == 1:
        needed.append(sizes[0][0])
    if not needed:
        return 'Confirm the exact configuration and terms with the supplier.'
    for _, pages in groups:
        for page in pages:
            wording = (page.get('comparison') or {}).get('offering') or ''
            if wording and all(re.search(r'\b' + re.escape(size).replace(r'\ ', r'\s*') + r'\b', wording, re.I)
                               for size in needed):
                return f"{page['name']} mentions {' and '.join(needed)}. Confirm that these apply to one offer."
    return 'No single displayed description confirms ' + ' and '.join(needed) + '.'
