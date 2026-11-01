"""Deterministic time boundaries. Missing interpretation never grants validity."""
from datetime import UTC, datetime, timedelta, timezone
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


ISO_DATE = re.compile(r'\b\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:\d{2})?)?\b')
VALIDITY_CLAUSE = re.compile(r'\b(?:valid\s+(?:until|through|for)|validity|(?:offer|quotation)\s+expires|expiry(?:\s+date)?)\b[^\n]*?(?:\.(?=\s|$)|$)', re.I | re.M)


def clock():
    return datetime.now(UTC)


def expired(value, *, as_of=None):
    if not value:
        return False
    try:
        parsed = datetime.fromisoformat(value)
        return parsed.replace(tzinfo=parsed.tzinfo or UTC) < (as_of or clock())
    except (ValueError, TypeError):
        return True


def stated_timezone(text, reviewed=None):
    utc = re.search(r'\b(?:UTC|GMT)([+-]\d{2}:\d{2})?\b', text)
    if utc:
        offset = utc.group(1)
        if not offset:
            return UTC
        hours, minutes = int(offset[1:3]), int(offset[4:6])
        if hours > 14 or minutes > 59 or hours == 14 and minutes:
            raise ValueError('Validity timezone offset needs clarification')
        return timezone((1 if offset[0] == '+' else -1) * timedelta(hours=hours, minutes=minutes))
    region = re.search(r'\b[A-Z][A-Za-z_]+/[A-Za-z_]+(?:/[A-Za-z_]+)?\b', text)
    if region or reviewed:
        try:
            return ZoneInfo(region.group() if region else reviewed)
        except (ZoneInfoNotFoundError, ValueError, TypeError) as exc:
            raise ValueError('Validity timezone needs clarification') from exc
    return None


def clause_expiry(text, *, reviewed_timezone=None):
    dates = ISO_DATE.findall(text)
    if len(dates) != 1:
        raise ValueError('Validity needs one explicit expiry date; relative or ambiguous dates need clarification')
    raw = dates[0]
    value = datetime.fromisoformat(raw)
    zone = value.tzinfo or stated_timezone(text, reviewed_timezone)
    if zone is None:
        raise ValueError('Confirm the timezone for the supplier validity term')
    value = value.replace(tzinfo=zone)
    date_only = len(raw) == 10
    # A date-only term covers that calendar day, including DST transitions.
    return (value + timedelta(days=1) if date_only else value).astimezone(UTC), date_only


def quotation_validity(quote, *, as_of=None):
    as_of = as_of or clock()
    quote = quote or {}
    clauses = [c for c in (quote.get('commercial') or {}).get('conditions', [])
               if c.get('kind') == 'validity' or VALIDITY_CLAUSE.search(c.get('text', ''))]
    sources = [c.get('source') for c in clauses if c.get('source')]
    boundaries, problems = [], []
    flat = quote.get('valid_until')
    if flat:
        try:
            value = datetime.fromisoformat(flat)
            boundaries.append((value.replace(tzinfo=value.tzinfo or UTC).astimezone(UTC), False))
        except (ValueError, TypeError):
            problems.append('Recorded quotation validity needs review')
    for clause in clauses:
        try:
            boundaries.append(clause_expiry(clause['text'], reviewed_timezone=(quote.get('terms') or {}).get('validity_timezone')))
        except (ValueError, TypeError, OverflowError) as exc:
            problems.append(str(exc))
    effective = min((d for d, _exclusive in boundaries), default=None)
    if any(as_of >= d if exclusive else as_of > d for d, exclusive in boundaries):
        status, reason = 'expired', 'Quotation validity has expired; request current terms'
    elif problems:
        status, reason = 'unresolved', '; '.join(dict.fromkeys(problems))
    elif len(set(boundaries)) > 1:
        status, reason = 'unresolved', 'Recorded and supplier-stated validity dates conflict; confirm current terms'
    else:
        status = 'valid' if boundaries else 'unspecified'
        reason = 'Current explicit quotation validity' if boundaries else 'No validity term is stated'
    return {'status': status, 'reason': reason,
            'effective_valid_until': effective.isoformat() if effective else None,
            'sources': sources}
