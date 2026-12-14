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


def _minor_edit(before, after):
    """One insertion, deletion, substitution or neighbouring transposition in a word."""
    if not (before.isalpha() and after.isalpha() and min(len(before), len(after)) >= 5):
        return False
    if len(before) > len(after):
        before, after = after, before
    i = next((i for i, pair in enumerate(zip(before, after)) if pair[0] != pair[1]), len(before))
    if len(after) == len(before) + 1:
        return before[i:] == after[i + 1:]
    return len(before) == len(after) and (
        before[i + 1:] == after[i + 1:] or
        (before[i:i + 2] == after[i:i + 2][::-1] and before[i + 2:] == after[i + 2:]))


def checked_spelling(items, proposed):
    """An optional suggestion can never replace the literal item without an explicit buyer answer."""
    if not proposed or len(items) != len(proposed):
        return []
    try:
        clean = [validate_subject(item, item) for item in proposed]
    except ValueError:
        return []
    if clean == items or len(set(clean)) != len(items):
        return []
    for old, new in zip(items, clean, strict=True):
        if len(old.split()) != len(new.split()):
            return []
        edits = [(a, b) for a, b in zip(old.split(), new.split()) if a != b]
        if len(edits) > 1 or any(not _minor_edit(a, b) for a, b in edits):
            return []
    return clean


DETAIL = 'research_chat_detail'


def case_search(connection, case_id, original):
    """Use only an exact successful turn in the Research conversation now attached to this case."""
    row = connection.execute("""SELECT a.detail_json,t.created_at,c.owner_id FROM audit_log a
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
                items = validate_items(original, subject, detail.get('items', []))
                kinds = detail.get('item_kinds') or ['product'] * len(items)
                if len(kinds) != len(items) or any(k not in ('product','service','onsite','booking') for k in kinds):
                    raise ValueError('Invalid item types')
                spelling = checked_spelling(items, detail.get('spelling', []))
                decision = None
                if spelling:
                    decision = connection.execute("""SELECT json_extract(detail_json,'$.spelling') AS choice
                        FROM audit_log WHERE case_id=? AND actor=? AND event_type=?
                        AND json_extract(detail_json,'$.turn_id')=?
                        AND json_extract(detail_json,'$.spelling') IN ('accept','keep')
                        ORDER BY rowid LIMIT 1""", (case_id, row['owner_id'], DETAIL, detail['turn_id'])).fetchone()
                return {'subject': subject, 'items': spelling if decision and decision['choice']=='accept' else items,
                        'kinds': kinds, 'typed': bool(detail.get('item_kinds')),
                        'spelling': [] if decision else spelling,
                        'turn_id': detail['turn_id'], 'created_at': row['created_at'], 'owner': row['owner_id'],
                        'suggestion': spelling}
            except (ValueError, KeyError):
                pass  # Invalid or stale hints never replace the original request.
    return {'subject': original, 'items': [original], 'kinds': ['product'], 'spelling': []}


def case_subject(connection, case_id, original):
    return case_search(connection, case_id, original)['subject']


def case_items(connection, case_id, original):
    plan = case_search(connection, case_id, original)
    return routed_items(plan)


def routed_items(plan):
    subject, items = plan['subject'], plan['items']
    # A shared public search modifier is a routing hint, not a confirmed requirement.
    prefix = re.match(r'^(branded|custom|customized|customised|printed|promotional|personalized|personalised)\s+', subject)
    if len(items) > 1 and prefix:
        qualifier = prefix[0]
        items = [item if kind != 'product' or item.startswith(qualifier) else qualifier + item
                 for item, kind in zip(items, plan['kinds'], strict=True)]
    return items
