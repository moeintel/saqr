"""Buyer scheduling facts for event sourcing in Explore."""
import re
from datetime import date, datetime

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


def event_request(goal):
    return bool(_EVENT.search(goal))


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
    if re.search(r'\b(?:or|to|through|and)\s+\d{1,2}\b', text[spans[0].end():], re.I):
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
