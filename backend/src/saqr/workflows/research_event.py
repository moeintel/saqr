"""Buyer scheduling facts for event sourcing in Explore."""
import re
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

DATE_QUESTION = 'What date is the event? If you’re still deciding, I can look for suppliers and leave availability open.'
_EVENT = re.compile(r"\b(?:for|at)\s+(?:[\w’'-]+\s+){0,6}(?:events?|(?:student|campus) even|wedding|gala|reception|conference|party|festival)\b", re.I)
_MONTH = r'(?:January|Jan|February|Feb|March|Mar|April|Apr|May|June|Jun|July|Jul|August|Aug|September|Sep|October|Oct|November|Nov|December|Dec)'
_DATE = re.compile(rf'\b(?:\d{{4}}-\d{{2}}-\d{{2}}|{_MONTH}\s+\d{{1,2}}(?:,\s*|\s+)\d{{4}}|\d{{1,2}}\s+{_MONTH}\s+\d{{4}})\b', re.I)
_DATE_REJECTION_BEFORE = re.compile(
    r"\b(?:not(?: (?:on|before|after))?|(?:can['’]t|cannot) (?:do|make|use)|anything but|except(?: for)?|"
    r"rule out|avoid)\s*$", re.I,
)
_DATE_REJECTION_AFTER = re.compile(
    r"^(?:\s*[,;:–—]\s*|\s+)(?:(?:won['’]t|will not|doesn['’]t|does not) (?:work|suit)\b|"
    r"(?:is|was) (?:unavailable|ruled out|off the table|not (?:possible|available|an option))\b)", re.I,
)
_BOOKING = re.compile(r'\b(?:availab\w*|free|book\w*|slot\w*)\b', re.I)
_EVENT_TIME = re.compile(r'\b(?:event|booking|date|day|schedule)\b', re.I)


_OCCASION = re.compile(r"\b(?:event|wedding|gala|reception|conference|party|festival)\b", re.I)
_RELATIVE = re.compile(r'\b(today|tomorrow)\b', re.I)
_HOURS = re.compile(
    r'\b(?:[01]?\d|2[0-3])(?::[0-5]\d)?\s*(?:am|pm|a\.m\.|p\.m\.)\b|'
    r'\b(?:[01]?\d|2[0-3]):[0-5]\d\b|\b(?:noon|midnight|morning|evening|afternoon|all day)\b', re.I)
_HOUR_RANGE = re.compile(r'(?<![\d/.-])\b(?:[01]?\d|2[0-3])\s*(?:to|–|-)\s*(?:[01]?\d|2[0-3])\b(?![-/]\d)', re.I)


def event_request(goal):
    return bool(_EVENT.search(goal) or (
        _OCCASION.search(goal) and re.search(r'\b(?:upcoming|tomorrow|today|organising|organizing|hosting|planning|scheduled)\b', goal, re.I)))


def schedule(text, created_at):
    """Resolve one relative date against its saved turn, never the time the case is reopened."""
    relative = list(_RELATIVE.finditer(text))
    if not relative:
        explicit = exact_date(text)
        return {'date': explicit, 'deferred': False} if explicit else None
    if len(relative) != 1 or _DATE.search(text) or re.search(
            r'\b(?:maybe|possibly|or|instead|tentative|day after|next week|yesterday|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b', text, re.I):
        return None
    span = relative[0]
    if _DATE_REJECTION_BEFORE.search(text[:span.start()]) or _DATE_REJECTION_AFTER.match(text[span.end():]):
        return None
    day = datetime.fromisoformat(created_at).astimezone(ZoneInfo('Asia/Dubai')).date()
    if span[0].casefold() == 'tomorrow':
        day += timedelta(days=1)
    return {'date': f'{day.day} {day:%B %Y}', 'date_passage': span[0], 'deferred': False}


def has_hours(text, *, reply=False):
    text = _DATE.sub('', text)
    if re.search(r'\b(?:not|except|avoid|or)\b', text, re.I):
        return False
    if _HOURS.search(text):
        return True
    # A quantity range before a requested item is not a work schedule.
    return any((reply or re.search(r'\b(?:from|hours|time)\s*$', text[:span.start()], re.I))
               and re.match(r'^\s*(?:$|[,.!]|(?:in|on|at|today|tomorrow|hours)\b)', text[span.end():], re.I)
               for span in _HOUR_RANGE.finditer(text))


def date_is_open(text):
    return bool(re.search(
        r"\b(?:not sure|not (?:yet )?set|still deciding|don['’]?t know|not decided|"
        r"no date yet|isn['’]?t set|to be confirmed|tbd)\b", text, re.I,
    ))


def exact_date(text):
    """Return an exact, unambiguous buyer span; never infer a month, day or year."""
    spans = list(_DATE.finditer(text))
    if len(spans) != 1:
        return None
    span, = spans
    value = span[0]
    if _DATE_REJECTION_BEFORE.search(text[:span.start()]) or _DATE_REJECTION_AFTER.match(text[span.end():]):
        return None
    if re.search(r"\b(?:maybe|tentative(?:ly)?|possibly|not (?:sure|confirmed))\b", text, re.I):
        return None
    # A marked clock time ("to 8 pm" or "to 20:00") is not a second day.
    # Leave unmarked numbers intact so abbreviated date ranges still need review.
    tail = _HOURS.sub(' ', text[span.end():])
    if re.search(r'\b(?:or|to|through|and)\s+\d{1,2}\b', tail, re.I):
        return None
    try:
        if value[0].isdigit() and '-' in value:
            date.fromisoformat(value)
        else:
            normalized = ' '.join(value.replace(',', ' ').split())
            formats = ('%d %B %Y', '%d %b %Y') if value[0].isdigit() else ('%B %d %Y', '%b %d %Y')
            for fmt in formats:
                try:
                    datetime.strptime(normalized, fmt)
                    break
                except ValueError:
                    pass
            else:
                return None
    except ValueError:
        return None
    return value


def booking_question(question):
    return bool(_BOOKING.search(question) and (_EVENT_TIME.search(question) or _DATE.search(question)))


def follow_up(event, *, supplier_found):
    if not event['date']:
        return {'owner':'buyer', 'question':'What date is the event?',
                'next_action':'Get the event date from the buyer before checking supplier availability.', 'material':True}
    if supplier_found:
        from saqr.workflows.research_order import SUPPLIER_FOLLOW_UP
        return {'owner':'supplier', 'question':f'Can you confirm availability for the event on {event["date"]}?',
                'next_action':SUPPLIER_FOLLOW_UP, 'material':True}
    return None
