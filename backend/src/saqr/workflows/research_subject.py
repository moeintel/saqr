"""A public search subject is a literal buyer phrase, never a confirmed requirement."""
import re

from saqr.storage.database import json_digest, read_json

EVENT = 'research_public_subject'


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


def case_subject(connection, case_id, original):
    """Use only an exact successful turn in the Research conversation now attached to this case."""
    row = connection.execute("""SELECT a.detail_json FROM audit_log a
        JOIN specialist_chat_turns t ON t.id=json_extract(a.detail_json,'$.turn_id')
        JOIN specialist_conversations c ON c.id=t.conversation_id
        WHERE a.event_type=? AND a.actor=c.owner_id AND c.case_id=? AND c.capability='research'
          AND t.intent='sourcing' AND t.status='succeeded' AND t.message=?
        ORDER BY t.rowid DESC LIMIT 1""", (EVENT, case_id, original)).fetchone()
    if row:
        detail = read_json(row['detail_json'])
        if detail.get('message_digest') == json_digest(original):
            try:
                return validate_subject(original, detail['subject'])
            except (ValueError, KeyError):
                pass  # Invalid or stale hints never replace the original request.
    return original
