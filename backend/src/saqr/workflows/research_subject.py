"""A public search subject is a literal buyer phrase, never a confirmed requirement."""
import re

from saqr.storage.database import json_digest, read_json

EVENT = 'research_public_subject'
MAX_ITEMS = 6


def validate_subject(message, subject):
    if not isinstance(subject, str):
        raise ValueError('A public search subject must be a short phrase from the buyer message.')
    # Extraction must not provide a way around the public-query privacy gate.
    if re.search(r'\b(?:confidential|internal|private|client|account|reference|password|contact|quote|budget|aed|usd)\b|\d{6}|@|://', message, re.I):
        raise ValueError('This message is not eligible for an extracted public search subject.')
    def normalize(text):
        return ' '.join(re.sub(r'[,.;!?]', ' ', text.casefold()).split())
    phrase = normalize(subject)
    if not phrase or f' {phrase} ' not in f' {normalize(message)} ':
        raise ValueError('The public search subject must occur literally in the buyer message.')
    from saqr.workflows.research_web_search import public_query
    if not public_query(phrase, ''):
        raise ValueError('The public search subject does not pass the existing public-query checks.')
    return phrase


def validate_items(message, subject, items):
    """Keep every product word and require ordered literal item spans; no invented items."""
    subject = validate_subject(message, subject)
    if not items:
        return [subject]
    if len(items) > MAX_ITEMS:
        raise ValueError('Research supports at most six items in one public search plan.')
    from saqr.workflows.case_web_sources import product_terms
    values = [validate_subject(message, item) for item in items]
    if len(set(values)) != len(values):
        raise ValueError('Each requested item must occur once.')
    cursor = 0
    for value in values:
        match = re.search(r'(?<!\w)' + re.escape(value) + r'(?!\w)', subject[cursor:])
        if not match:
            raise ValueError('Requested items must be ordered, non-overlapping phrases in the public subject.')
        cursor += match.end()
    if set(product_terms(' '.join(values))) != set(product_terms(subject)):
        raise ValueError('The item plan must preserve every product word in the public subject.')
    return values


def _case_hint(connection, case_id, original):
    """Use only an exact successful turn in the Research conversation now attached to this case."""
    row = connection.execute("""SELECT a.detail_json FROM audit_log a
        JOIN specialist_chat_turns t ON t.id=json_extract(a.detail_json,'$.turn_id')
        JOIN specialist_conversations c ON c.id=t.conversation_id
        WHERE a.event_type=? AND a.actor=c.owner_id AND c.case_id=? AND c.capability='research'
          AND t.intent='sourcing' AND t.status='succeeded' AND t.message=? AND t.case_context_id IS NULL
        ORDER BY t.rowid DESC LIMIT 1""", (EVENT, case_id, original)).fetchone()
    if row:
        detail = read_json(row['detail_json'])
        if detail.get('message_digest') == json_digest(original):
            try:
                subject = validate_subject(original, detail['subject'])
                return subject, validate_items(original, subject, detail.get('items', []))
            except (ValueError, KeyError):
                pass  # Invalid or stale hints never replace the original request.
    return original, [original]


def case_subject(connection, case_id, original):
    return _case_hint(connection, case_id, original)[0]


def case_items(connection, case_id, original):
    subject, items = _case_hint(connection, case_id, original)
    # A shared public search modifier is a routing hint, not a confirmed requirement.
    prefix = re.match(r'^(branded|custom|customized|customised|printed|promotional|personalized|personalised)\s+', subject)
    if len(items) > 1 and prefix:
        qualifier = prefix[0]
        items = [item if item.startswith(qualifier) else qualifier + item for item in items]
    return items
