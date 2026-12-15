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
    r"\b(?:instead|correction|make (?:it|that)|change (?:it|that|the|my|our|from)|(?:i|we) meant|change [\w-]+ to|"
    r"(?:increase|reduce|switch(?:ed)?|move(?:d)?|extend|push(?:ed)?|bring|replace|drop|raise|lower|update|add|remove)\b|"
    r"(?:now|only) (?:need|want|require)|(?:i|we) can (?:wait|accept|take|use|allow)|"
    r"(?:(?:new|revised|updated) (?:delivery date|deadline|quantity)|optional|no longer|rather than|more days?|extra weeks?|what if))\b", re.I)
_ACTION = re.compile(r"^(?:(?:can|could|would) you )?(?:please )?(?:send|email|contact|call|find|search|source|buy|purchase|order|book|place|message)\b", re.I)
# Match a whole value, including thousands separators. A suffix of 1,200 or
# 2.5 must never become a separate count or an independent size match.
_INTEGER = r'(?:\d{1,3}(?:,\d{3}){1,2}|\d{1,9})'
_START = r'(?<![\w.,+\-−–—/])'
_NUMBER = rf'{_START}{_INTEGER}(?:\.\d{{1,6}})?(?!\w|[.,]\d)'
_COUNT = re.compile(rf"\b(?:need|want|require|order of|looking for|sourc(?:e|ing)|for|buy|order|supply|quote for)\s+(?:only |another )?({_NUMBER})", re.I)
_PACK = re.compile(rf"({_NUMBER})\s+([a-z]+)\s+(?:per|in each|in a|to a)\s+([a-z]+)\b", re.I)
_INEXACT = re.compile(
    r"\d\s*(?:[-/–—]|\b(?:to|or|through)\b)\s*\d|(?<!\w)[+\-−]\s*\d|"
    r"\b(?:at least|at most|up to|about|around|roughly|approximately|between|more than|less than)\s+\d|[~≈<>]\s*\d", re.I)
_SUPPLIER = re.compile(r"^(?:(?:could|can|would|will|do|did|does|are|is)\s+)?"
                       r"(?:(?:a|the|our|this|that|these|those)\s+)?(?:suppliers?|vendors?|they)\b", re.I)
_MEASURE = re.compile(rf"({_NUMBER})\s*(ml|millilitres?|milliliters?|l|litres?|liters?|mg|g|grams?|kg|kilograms?)\b", re.I)
_SHIFT = re.compile(r"\b(?:(?:an?|one|two|three|four|\d{1,3})\s+)?(?:extra|more|additional)\s+(?:days?|weeks?)\b|"
                    r"\b(?:an?|one|two|three|four|\d{1,3})\s+(?:days?|weeks?)\s+(?:later|earlier|more|sooner|extra)\b|"
                    r"\b(?:back|forward|later|earlier|postpone|delay)\s+(?:it\s+)?(?:by\s+)?"
                    r"((?:an?|one|two|three|four|\d{1,3})\s+(?:days?|weeks?))\b", re.I)


_HISTORY = re.compile(r"\b(?:what (?:else )?(?:did (?:we|i) change|changed|was (?:my|our|the) original)|"
                      r"(?:we|i) (?:started with|originally (?:asked|wanted|needed))|"
                      r"(?:original|previous|initial) (?:request|order|city|location|delivery|quantity|date|deadline)|"
                      r"how (?:has|did) (?:my|our|the) (?:order|request|brief) change)\b", re.I)


def revision(text):
    text = text.strip()
    if _ACTION.match(text) or re.match(r"^(?:who|where|why|how|which|when|recap|remind|(?:do|does|can|could|would|will) (?:the|these|those|they|any|a|this|that|either)|what (?!if))\b", text, re.I):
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
    if revision(text) and (_PAIR.search(text) or _INSTEAD.search(text)):
        return None  # A clear edit can end with a request for a recap.
    if revision(text) and re.search(
            r'^(?:actually|change|make|reduce|raise|lower|instead|update|increase)\b|'
            r'\b(?:new|revised|updated) (?:quantity|deadline|delivery date) (?:is|will be)\b', text, re.I):
        return None
    if re.search(r"\bhow many\b.*\b(?:altogether|in total)\b", text, re.I) and not revision(text):
        return 'calculate'
    if re.search(r"\b(?:how many|which)\b.*\b(?:did (?:we|i)|are we|do (?:i|we))\b", text, re.I):
        return 'recap'
    if _RECALL.search(text) or _HISTORY.search(text) or re.search(
            r"\b(?:what|which) (?:is|are) (?:my|our|the) (?:new|current|final|updated|revised) [\w-]+", text, re.I):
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
    if new:
        token, day = new
        change = change.replace(token, '', 1)
    else:
        shifts = set()
        for shift in _SHIFT.finditer(change):
            first = (shift[1] or shift[0]).split()[0].casefold()
            amount = int(first) if first.isdigit() else {'two': 2, 'three': 3, 'four': 4}.get(first, 1)
            if 'week' in shift[0].casefold():
                amount *= 7
            if re.search(r'earlier|sooner|forward', shift[0], re.I):
                amount *= -1
            shifts.add(amount)
        if len(shifts) != 1:
            return text, change
        try:
            day += timedelta(days=shifts.pop())
        except OverflowError:
            return text, change
        change = _SHIFT.sub(' ', change)
    return text.replace(span, f'{day.day} {day:%B %Y}', 1), change


# Bind an edit to an exact phrase, or to a unique shorter noun in a quantity
# description. Match all edits against the same version before applying any.
_LABEL_END = re.compile(r"\b(?:and|plus|or|by|from|at|for|in|to|per|with|of|instead|now|please|"
                        r"but|then|the|on|as|before|after|this|each|only|delivered|needed|due)\b|[,.;!?\n]", re.I)
_MONEY = re.compile(r"\b(?:aed|usd|eur|gbp|budget|price|cost|discount|percent)\b|[$€£%]", re.I)
_UNCERTAIN = re.compile(r"\b(?:or|maybe|possibly|tentative|either|except|unless|might|don['’]t|cannot|can['’]t)\b|(?<!\d)[-−+]\s*\d", re.I)


def _inexact(text):
    # A scheduled delivery date is not a range of pack sizes.
    return _INEXACT.search(re.sub(r'\b\d{4}-\d{2}-\d{2}\b', ' ', text))


def _label(tail):
    return _LABEL_END.split(tail, 1)[0].strip().casefold().split()


def _replace_numbers(text, change, previous=None):
    numbers = list(re.finditer(_NUMBER, change))
    if not numbers:
        return text
    if _inexact(text) or _inexact(change):
        return None
    if _MONEY.search(change) or re.search(
            r'\b(?:add|remove|drop|another|extra|additional|more|less|not|minus|fewer|between)\b|\d[-–:/]\d', change, re.I):
        return None
    targets = [(num.span(), _label(text[num.end():])) for num in re.finditer(_NUMBER, text)
               if not re.search(r'(?:\b(?:aed|usd|gbp|eur)|[$€£])\s*$', text[:num.start()], re.I)]
    replacements = {}
    for number in numbers:
        if '.' in number[0] and not _MEASURE.match(change, number.start()):
            return None
        label = _label(change[number.end():])
        if label:
            matches = [span for span, name in targets if any(
                name[i:i+len(label)] == label for i in range(len(name)-len(label)+1))]
        else:
            if len(numbers) != 1 or '.' in number[0] or re.search(r"\b(?:and|plus|or)\s+\d", text, re.I):
                return None
            matches = [m.span(1) for m in _COUNT.finditer(text)]
        if len(matches) != 1 or matches[0] in replacements:
            return None
        if previous and text[slice(*matches[0])] != previous:
            return None
        replacements[matches[0]] = number[0]
    for (start, end), value in sorted(replacements.items(), reverse=True):
        text = text[:start] + value + text[end:]
    return text


# Buyer-provided pairs supply the vocabulary. Never infer a replacement from
# a catalogue of products, positions in a list, or an unrelated supplier answer.
_PAIR = re.compile(
    r"\b(?:(?:switch(?:ed)?|chang(?:e|ed)|mov(?:e|ed))\s+(?:(?:(?:the|our|my)\s+)?(?:[\w-]+\s+){0,3}from\s+)"
    r"(?P<old>[^!?;]{1,96}?)\s+to\s+|"
    r"change\s+(?P<literal>(?!(?:it|the|that|my|our|from)\b)[\w-]+)\s+to\s+|"
    r"replace\s+(?P<replace>[^!?;]{1,96}?)\s+with\s+|"
    r"remove\s+(?P<remove>[^.,!?]+)[.,]\s*(?:i|we)\s+(?:want|need|require)\s+)"
    r"(?P<new>.+?)(?=\s+(?:and|only|instead|please|but|while|for|this time)\b|[.,!?;](?!\d)|$)", re.I)
_INSTEAD = re.compile(r"\b(?:use|make (?:it|that)|go with|choose|want|need|prefer)(?: it)?\s+"
                      r"(?P<new>[^.,!?;]+?)\s+instead of\s+(?P<old>[^.,!?;]+?)(?=[.,!?;]|$)", re.I)


def _swap(text, match):
    old = next(v for k, v in match.groupdict().items() if k != 'new' and v).strip()
    new = match['new'].strip()
    if not old or not new or max(len(old.split()), len(new.split())) > 7 or _MONEY.search(match[0]):
        return None
    if research_event.exact_date(old) == old and research_event.exact_date(new) == new:
        current = research_event.exact_date(text)
        if current not in (old, new):
            return None
        return text.replace(current, new, 1)
    # A pack correction can name the container only on the right. Match
    # both nouns and edit just the per-pack number, never the order count.
    desired = _PACK.fullmatch(new)
    if desired:
        prior = re.fullmatch(rf'({_INTEGER})(?:\s+([a-z]+))?(?:\s+per\s+([a-z]+))?', old, re.I)
        if '.' in desired[1] or not prior or any(prior[i] and prior[i].lower() != desired[i].lower() for i in (2, 3)):
            return None
        packs = [m for m in _PACK.finditer(text) if all(m[i].lower() == desired[i].lower() for i in (2, 3))]
        if len(packs) != 1 or packs[0][1] not in (prior[1], desired[1]):
            return None
        start, end = packs[0].span(1)
        return text[:start] + desired[1] + text[end:]
    if re.fullmatch(_INTEGER, old) and re.fullmatch(_INTEGER + r'(?: [\w-]+)?', new):
        # "from 3 to 6 baskets" must match both the old value and the named item.
        return _replace_numbers(text, new, previous=old)
    if re.search(r'\d', old+new):
        # A size or quantity pair must retain its unit. Never rewrite part of a date.
        units = [re.fullmatch(rf'{_NUMBER}\s*([a-z]+)', x, re.I) for x in (old, new)]
        if not all(units) or units[0][1].lower() != units[1][1].lower():
            return None
        if '.' in new and not _MEASURE.fullmatch(new):
            return None
    start = _START if old[0].isdigit() else r'(?<!\w)'
    places = list(re.finditer(start + re.escape(old) + r'(?!\w)', text, re.I))
    if not places:
        if re.search(start + re.escape(new) + r'(?!\w)', text, re.I):
            return text  # A repeated correction already holds.
        # "20 shirts" can refer to "20 white shirts" only when the noun
        # uniquely selects that line and the previous count is correct.
        if re.match(r'\d+\s', old):
            return _replace_numbers(text, new, previous=old.split()[0])
        return None
    if len(places) != 1:
        return None
    pos, = places
    return text[:pos.start()] + new + text[pos.end():]


_DESTINATION = re.compile(r'\b(?:deliver(?:y|ed)?|ship(?:ping|ped)?|send|destination|drop.off)\b', re.I)


def _move(text, change):
    from saqr.workflows.research_chat import _area, AREA_NAMES
    area = _area(change)
    if not area:
        return text
    places = list(AREA_NAMES.finditer(text))
    if _DESTINATION.search(change):
        destinations = [p for p in places if _DESTINATION.search(re.split(r'[.?!]', text[:p.start()])[-1])]
        if not destinations:
            return text.rstrip() + ' Delivery to ' + area + '.'
        places = destinations
    if len(places) != 1:
        return None
    pos, = places
    return text[:pos.start()] + area + text[pos.end():]


def _named_counts(change):
    """Normalize complete named instructions before resolving all targets at once."""
    command = re.fullmatch(
        r'(?:(?:can|could|would) you )?(?:please )?(?:change|increase|reduce|raise|lower|update) (.+?)[.?!]*',
        change.strip(), re.I)
    noun = r'(?:(?:the|my|our) )?([^\W\d_][\w-]*(?: [^\W\d_][\w-]*){0,4})'
    if command:
        parts = re.split(r'\s+and\s+|,(?!\d)\s*', command[1], flags=re.I)
        edits = []
        for part in parts:
            target = re.fullmatch(noun + rf' to ({_INTEGER})', part, re.I)
            if not target or target[1].lower() in {'it','that','quantity','order','count'}:
                return change
            edits.append(f'{target[2]} {target[1]}')
        return ' and '.join(edits)
    target = re.fullmatch(rf'make (?:it|that) ({_INTEGER}) for ' + noun + r'[.?!]*', change.strip(), re.I)
    return f'{target[1]} {target[2]}' if target else change


def _revise(text, change, stamp):
    exclusion = re.search(r',\s*not\s+(\d+)[.!]?$', change, re.I)
    if exclusion:
        change = change[:exclusion.start()]
        if len(re.findall(_NUMBER, change)) != 1:
            return None
    if (_UNCERTAIN.search(change) or re.search(r"\b(?:not|what if|suppose|perhaps)\b", change, re.I)
            or re.search(r"\b(?:increase|reduce|decrease|raise|lower|cut)\b[^\d.!?]*\bby\s+\d", change, re.I)):
        return None
    change = _named_counts(change)
    paired = False
    for pattern in (_PAIR, _INSTEAD):
        for match in list(pattern.finditer(change)):
            # Quantity instructions such as "replace the old quantities with ..."
            # are matched by the item labels below.
            if re.search(r'\b(?:quantities|counts|numbers)\b', match[0], re.I):
                continue
            if _DESTINATION.search(match[0]):
                # A delivery change does not move a site mentioned elsewhere in the request.
                from saqr.workflows.research_chat import _area
                destination = _area(match['new'])
                if not destination:
                    return None
                text = _move(text, 'Delivery to ' + destination)
            else:
                text = _swap(text, match)
            if text is None:
                return None
            paired = True
            change = change.replace(match[0], ' ', 1)
    before = text
    text, rest = _replace_dates(text, change, stamp)
    if _SHIFT.search(rest) or research_event.exact_date(rest):
        return None
    moved = _move(text, rest)
    if moved is None:
        return None
    result = _replace_numbers(moved, rest, previous=exclusion[1] if exclusion else None)
    # Repeating a date already applied by a relative shift confirms that value.
    if result == before and not paired and rest == change and not re.search(_NUMBER, rest):
        return None
    return result


def current_request(rows):
    """Replay only this buyer's accepted turns. A revision never writes a confirmed requirement."""
    if not rows:
        return '', []
    text = rows[0]['message'].strip()
    initial = _date(text, rows[0]['created_at'])
    if initial:
        span, day = initial
        text = text.replace(span, f'{day.day} {day:%B %Y}', 1)
    notes = []
    for row in rows[1:]:
        message = row['message'].strip()
        if row.get('setup_answer'):
            # After the attached opening these are buyer answers, not edits to an
            # earlier count. Never include model replies or an inferred default.
            if message.casefold() not in {'yes', 'yes please', 'keep my spelling', 'use suggested spelling'}:
                date = _date(message, row['created_at'])
                if date:
                    span, day = date
                    message = message.replace(span, f'{day.day} {day:%B %Y}', 1)
                text = text.rstrip() + (' ' if text.endswith(('.', '?', '!')) else '. ') + message
            continue
        if _SUPPLIER.match(message) or question(message) or not (revision(message) or row['intent'] == 'sourcing'):
            continue
        change = re.split(r'(?<=[.!])\s+(?=(?:can|could|do|does|would|will|is|are|how|why)\b)', message, flags=re.I)[0]
        revised = _revise(text, change, row['created_at'])
        if revised is not None:
            text = revised
            # A later named value can disambiguate a bare number. Do not clear
            # unrelated notes or infer which item the buyer meant by position.
            for value in re.findall(_NUMBER, change):
                if re.search(r'\b' + re.escape(value) + r'\s+[a-z]', change, re.I) and value in re.findall(_NUMBER, text):
                    bare = rf'(?:make (?:it|that)|change (?:it|that) to)\s+{re.escape(value)}(?: instead)?[.!]?'
                    notes = [n for n in notes if not re.fullmatch(bare, n, re.I)]
        qualifier = re.search(r'\b(?:without|must|should be|also|ideally|prefer|optional|no longer|require|with(?!\s+\d))\b', change, re.I)
        # Keep additional conditions in the buyer's own words. A successful
        # count change alone says nothing about lid colour or another feature.
        extra = re.search(r'\bkeep\s+(?![^.!?]*(?:the same|unchanged)\b)|'
                          r'\bchange (?:the )?(?:colou?r|material|finish) to\b', change, re.I)
        if revised is None or ((qualifier or extra) and not _PAIR.search(change)):
            if change not in notes and change not in text:
                notes.append(change)
    return text, notes


def calculate(text):
    if _inexact(text):
        return None
    packs = list(_PACK.finditer(text))
    if len(packs) != 1:
        return None
    match, = packs
    per, unit, pack = match.groups()
    plural = pack + ('es' if pack.lower().endswith(('s','x','z','ch','sh')) else 's')
    counts = re.findall(rf"({_NUMBER})\s+(?:{re.escape(pack)}|{re.escape(plural)})\b", text, re.I)
    if len(counts) != 1:
        return None
    count, per = counts[0].replace(',', ''), per.replace(',', '')
    if not count.isdigit() or not per.isdigit() or not int(count) or not int(per):
        return None
    units = int(count) * int(per)
    result = f'{count} × {per} = {units} {unit}'
    measures = _MEASURE.findall(text)
    if len(measures) == 1 and re.search(
            _MEASURE.pattern + r'\s*(?:each|per (?:unit|' + re.escape(unit.removesuffix('s')) + r'))\b', text, re.I):
        raw, label = measures[0]
        scale = label.casefold()
        value = Decimal(raw.replace(',', '')) * units
        if scale.startswith(('ml','millil')):
            value /= 1000
            label = 'litres'
        elif scale.startswith('g'):
            value /= 1000
            label = 'kg'
        result += f', or {format(value, "f")} {label} in total at {raw} {measures[0][1]} each'
    return result + '.'


def _rows(database, thread):
    rows = database.fetch_all("""SELECT message, created_at, intent,
        (intent='sourcing' AND status='local' AND reply IS NULL) AS setup_answer FROM specialist_chat_turns
        WHERE conversation_id=? AND case_context_id=? AND status IN ('local','succeeded')
        ORDER BY rowid LIMIT 201""", (thread['id'], thread['case_id']))
    if not rows or rows[0]['intent'] != 'sourcing':
        return None
    return rows


_TOO_LONG = 'This thread is too long to reconstruct reliably. Please restate the current requirements.'


def details(database, thread):
    rows = _rows(database, thread)
    if not rows:
        return None
    if len(rows) > 200:
        return '', [_TOO_LONG]
    return current_request(rows)


def preview(database, thread, message):
    """Include only the in-flight buyer message, using its stored Dubai date anchor."""
    pending = database.fetch_one("""SELECT message,created_at,intent FROM specialist_chat_turns
        WHERE conversation_id=? AND case_context_id=? AND status='pending' AND message=?""",
        (thread['id'], thread['case_id'], message))
    if not pending or not revision(message):
        return ''
    rows = _rows(database, thread)
    if not rows:
        return ''
    if len(rows) >= 200:
        return _TOO_LONG
    proposed, notes = current_request([*rows, pending])
    if notes:
        return 'Please specify the item and its new value so I can resolve the open changes.'
    return 'Current request — ' + summary(proposed)


def summary(text):
    # Keep the buyer's original constraints even when their wording is unfamiliar.
    parts = re.split(r'(?<=[.!?])\s+', text)
    return ' '.join(p for p in parts if not p.endswith('?') or re.search(r'\d|\b(?:need|want|require)\b', p, re.I)) or text


def reply(database, thread, message):
    purpose = question(message)
    if not purpose:
        return None
    rows = _rows(database, thread)
    if not rows:
        return None
    if len(rows) > 200:
        return _TOO_LONG
    text, notes = current_request(rows)
    if not text:
        return notes[0]
    if purpose == 'calculate':
        result = None if notes else calculate(text)
        if result:
            return result
        if re.search(r'\b(?:calculate|work out|total|altogether)\b', message, re.I):
            return 'I need one clear quantity, units per pack and size per unit to calculate that reliably.'
    answer = 'Current request — ' + summary(text)
    if _HISTORY.search(message):
        original = rows[0]['message'].strip()
        answer = 'Original request — ' + original + '\n\n' + answer
    if notes:
        answer += '\n\nPlease clarify which item or detail should change.\n' + '\n'.join('- ' + n for n in notes)
    return answer


def check_sizes(text, groups):
    """Only describe literal measurements in the same displayed passage."""
    pack = _PACK.search(text)
    sizes = list(_MEASURE.finditer(text))
    needed = []
    if _inexact(text) or (pack and '.' in pack[1]):
        return 'Confirm the exact configuration and terms with the supplier.'
    if pack:
        needed.append(pack[1] + ' ' + pack[2])
    if len(sizes) == 1:
        needed.append(sizes[0][0])
    if not needed:
        return 'Confirm the exact configuration and terms with the supplier.'
    for _, pages in groups:
        for page in pages:
            wording = (page.get('comparison') or {}).get('offering') or ''
            if wording and not _inexact(wording) and all(re.search(_START + re.escape(size).replace(r'\ ', r'\s*') + r'\b', wording, re.I)
                               for size in needed):
                return f"{page['name']} mentions {' and '.join(needed)}. Confirm that these apply to one offer."
    return 'No single displayed description confirms ' + ' and '.join(needed) + '.'
