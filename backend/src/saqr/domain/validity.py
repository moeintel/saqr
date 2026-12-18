"""Deterministic time boundaries. Missing interpretation never grants validity."""
from datetime import UTC, datetime, timedelta, timezone
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


# Capture the entire date/time token before validating its supported grammar.
# A prefix match must not discard an offset or reinterpret a broken timestamp.
ISO_DATE = re.compile(r'\b\d{4}-\d{2}-\d{2}[^\s,;()]*(?: +\d{2}:\d{2}[^\s,;()]*)?')
ISO_EXPIRY = re.compile(r'\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?)?')
EXPIRY_RELATION = re.compile(r'\b(?:valid(?:ity)?\s+(?:until|through)|(?:offer|quotation)\s+expires|expiry(?:\s+date)?)\b', re.I)
VALIDITY_CLAUSE = re.compile(r'(?:^|(?<=[.!?]))[ \t]*[^\n.!?]*\b(?:valid\s+(?:until|through|for|from)|validity|(?:offer|quotation)\s+expires|expiry(?:\s+date)?)\b[^\n]*?(?:\.(?=\s|$)|$)', re.I | re.M)
EXPIRY_PREFIX = re.compile(r'\s*(?:[-*•]\s*)?(?:(?:this|the)\s+)?(?:(?:offer|quotation|quote)\s+(?:is\s+)?)?', re.I)
ZONE_TOKEN = r'(?:UTC|GMT)(?:\s*[+-]\d{2}:\d{2})?|[A-Z][A-Za-z_]+/[A-Za-z0-9_+-]+(?:/[A-Za-z0-9_+-]+)?'
ZONE_LABEL = rf'(?:{ZONE_TOKEN}|\((?:{ZONE_TOKEN})\))'
EXPIRY_SUFFIX = re.compile(rf'\s*(?:{ZONE_LABEL}(?:\s+(?:and\s+)?{ZONE_LABEL})*)?\s*\.?\s*', re.I)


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


def stated_timezone(text, reviewed=None, *, local):
    zones = []
    # Match the whole declared offset. UTC+4 must never degrade to plain UTC.
    for match in re.finditer(r'(?<![\w/])(?:UTC|GMT)\b(\s*[+-][^\s,;.)]*)?', text, re.I):
        offset = (match.group(1) or '').strip()
        if not offset:
            zones.append(UTC)
            continue
        if not re.fullmatch(r'[+-]\d{2}:\d{2}', offset):
            raise ValueError('Validity timezone offset needs explicit +HH:MM or -HH:MM')
        hours, minutes = int(offset[1:3]), int(offset[4:6])
        if hours > 14 or minutes > 59 or hours == 14 and minutes:
            raise ValueError('Validity timezone offset needs clarification')
        zones.append(timezone((1 if offset[0] == '+' else -1) * timedelta(hours=hours, minutes=minutes)))
    regions = re.findall(r'\b[A-Z][A-Za-z_]+/[A-Za-z0-9_+-]+(?:/[A-Za-z0-9_+-]+)?\b', text)
    for region in regions or ([reviewed] if reviewed and not zones else []):
        try:
            zones.append(ZoneInfo(region))
        except (ZoneInfoNotFoundError, ValueError, TypeError) as exc:
            raise ValueError('Validity timezone needs clarification') from exc
    offsets = {local.astimezone(zone).utcoffset() if local.tzinfo
               else local.replace(tzinfo=zone).utcoffset() for zone in zones}
    if len(offsets) > 1:
        raise ValueError('Supplier validity timezone declarations conflict')
    return zones[0] if zones else None


def clause_expiry(text, *, reviewed_timezone=None):
    relation = EXPIRY_RELATION.search(text)
    if not relation or re.search(r'\bvalid(?:ity)?\s+(?:from|for)\b', text, re.I):
        raise ValueError('Validity needs an explicit expiry; start dates and relative terms need clarification')
    dates = list(ISO_DATE.finditer(text))
    if len(dates) != 1:
        raise ValueError('Validity needs one explicit expiry date; relative or ambiguous dates need clarification')
    date = dates[0]
    if (not EXPIRY_PREFIX.fullmatch(text[:relation.start()])
            or not EXPIRY_SUFFIX.fullmatch(text[date.end():])):
        raise ValueError('The complete validity clause needs clarification; negation, conditions and unparsed terms cannot be discarded')
    if date.start() < relation.end() or not re.fullmatch(r'\s*(?:(?:on|at)\b)?\s*:?\s*', text[relation.end():date.start()], re.I):
        raise ValueError('The source date must state the expiry, not an issue date or relative-date basis')
    raw = date.group().rstrip('.')
    if not ISO_EXPIRY.fullmatch(raw):
        raise ValueError('Validity needs a complete supported timestamp; no date or offset prefix is used')
    value = datetime.fromisoformat(raw)
    date_only = len(raw) == 10
    declared = stated_timezone(text, reviewed_timezone, local=value + timedelta(days=1) if date_only else value)
    if value.tzinfo and declared and value.astimezone(declared).utcoffset() != value.utcoffset():
        raise ValueError('Supplier validity timestamp and timezone conflict')
    zone = value.tzinfo or declared
    if zone is None:
        raise ValueError('Confirm the timezone for the supplier validity term')
    if not value.tzinfo and not date_only:
        local = value.replace(tzinfo=zone)
        if (local.utcoffset() != local.replace(fold=1).utcoffset()
                or local.astimezone(UTC).astimezone(zone).replace(tzinfo=None) != value):
            raise ValueError('Supplier validity local time needs an explicit offset at the daylight-saving boundary')
    value = value.replace(tzinfo=zone)
    # A date-only term covers that calendar day, including DST transitions.
    return (value + timedelta(days=1) if date_only else value).astimezone(UTC), date_only


# Only a contiguous certificate identification block with its own date
# qualifies. An isolated date, or a quotation clause on the same page, does not.
CERTIFICATE_DATES = re.compile(
    r'certificate\s+(?:no\.?|number|id)\s*[:| ]+[\w/-]+[ \t]*\n'
    r'(?:issue(?:d)? date\s*[:| ]+[\d./-]+[ \t]*\n)?'
    r'valid until\s*[:| ]+[\d./-]+[ \t]*$', re.I | re.M)


def quotation_validity(quote, *, as_of=None):
    as_of = as_of or clock()
    quote = quote or {}
    clauses = [c for c in (quote.get('commercial') or {}).get('conditions', [])
               if c.get('kind') == 'validity' or (VALIDITY_CLAUSE.search(c.get('text', ''))
                   and not CERTIFICATE_DATES.fullmatch(c['text'].strip()))]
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
        reason = 'Current explicit quotation validity' if boundaries else 'No supported quotation expiry has been verified; review the retained source terms.'
    return {'status': status, 'reason': reason,
            'effective_valid_until': effective.isoformat() if effective else None,
            'sources': sources}
