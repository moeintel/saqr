"""Current Research dates from an exact native quotation origin, never its upload."""
from datetime import UTC, datetime
import re

from saqr.domain.validity import VALIDITY_CLAUSE, quotation_validity
from saqr.storage.database import json_digest

READ_TIMEOUT = .05


def projection(repository, evidence, *, principal_id=None):
    """The caller resolves source/destination rights before reading this origin.

    This is a current derived projection. It never changes saved evidence dates,
    quotation history, or the separate financial/qualification contracts.
    """
    from saqr.controls.operations import ACTOR, acting_as
    with repository.database.read_snapshot(timeout=READ_TIMEOUT):
        if ACTOR.get() is None and principal_id is not None:
            # Native worker/checkpoint callers supply their real saved Operator.
            # An established API actor is never replaced by a source label.
            with acting_as(principal_id):
                return _projection(repository, evidence)
        return _projection(repository, evidence)


def _projection(repository, evidence):
    case_id = evidence['case_id']
    repository.require_result_read(case_id, timeout=READ_TIMEOUT)
    evidence = repository.database.fetch_one('SELECT * FROM evidence WHERE id=? AND case_id=?',
                                              (evidence['id'], case_id))
    if not evidence:
        raise ValueError('The native source evidence changed during Research source review')
    rows = repository.database.fetch_all(
        'SELECT * FROM quotations WHERE case_id=? AND source_evidence_id=?',
        (case_id, evidence['id']))
    if not rows and evidence.get('scope') not in {'quotation', 'supplier_reply'}:
        return {}
    result = {'retrieved_at': None, 'quotation_origin': {
        'status': 'unresolved', 'reason': 'The exact native quotation origin needs review.',
        'binding': json_digest(rows)}}
    if len(rows) != 1 or not evidence.get('supplier_id'):
        return result
    quote = repository._decode_json_fields(rows[0], 'terms_json', 'commercial_json')
    latest = repository.database.fetch_one(
        'SELECT id FROM quotations WHERE case_id=? AND supplier_id=? ORDER BY revision DESC LIMIT 1',
        (case_id, evidence['supplier_id']))
    origin = repository.retained_financial_source(case_id, evidence, quote=quote)
    if origin and origin.get('document_id'):
        if repository.verified_document_pages(case_id, origin['document_id'], read_timeout=READ_TIMEOUT) is None:
            origin = None
    binding = json_digest({'quote': quote, 'latest': latest,
                           'origin': origin, 'evidence': dict(evidence)})
    metadata = result['quotation_origin']
    metadata.update(quotation_id=quote['id'], revision=quote['revision'], binding=binding)
    if not origin:
        return result
    if quote.get('commercial'):
        from saqr.contracts.commercial import CommercialOffer
        from saqr.language.extraction.commercial import validate_sources
        try:
            validate_sources(CommercialOffer.model_validate(quote['commercial']), origin['pages'])
        except (ValueError, TypeError):
            return result
    # Same bounded ISO declaration contract as native financial source review.
    # A date-only declaration retains its date precision; no upload time or
    # free-text/publication-date inference fills an absent or ambiguous date.
    dates = re.findall(r'^(Observed at|Quotation date|Issued at): ([^\n]+)$', origin['text'], re.M)
    if len(dates) == 1:
        try:
            value = dates[0][1]
            observed = datetime.fromisoformat(value)
            if observed.tzinfo is not None or re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', value):
                if observed.replace(tzinfo=observed.tzinfo or UTC) <= datetime.now(UTC):
                    result['retrieved_at'] = value
        except (ValueError, TypeError):
            pass
    # Flat predecessors have no structured condition list. Their native field
    # cannot mask an expiry retained in the complete original, or manufacture a
    # source validity term when none is stated there.
    clauses = [match.group() for match in VALIDITY_CLAUSE.finditer(origin['text'])]
    conditions = list((quote.get('commercial') or {}).get('conditions', []))
    conditions += [{'kind':'validity', 'text':text} for text in clauses
                   if not any(c.get('text') == text for c in conditions)]
    validity = quotation_validity({**quote, 'commercial':{'conditions':conditions}})
    if not clauses and validity['status'] == 'valid':
        validity.update(status='unspecified', reason='No supported quotation expiry has been verified; review the retained source terms.')
    until = validity['effective_valid_until']
    existing = evidence.get('valid_until')
    if until:
        if existing:
            try:
                a, b = datetime.fromisoformat(existing), datetime.fromisoformat(until)
                until = min(a.replace(tzinfo=a.tzinfo or UTC), b.replace(tzinfo=b.tzinfo or UTC)).isoformat()
            except (ValueError, TypeError):
                until = existing  # Existing malformed expiry remains unresolved.
        result['valid_until'] = until
    if not latest or latest['id'] != quote['id']:
        metadata.update(status='superseded', reason='A newer native quotation revision requires current source review.')
    elif validity['status'] != 'valid':
        metadata.update(status=validity['status'], reason=validity['reason'])
    elif result['retrieved_at'] is None:
        metadata.update(status='date_unknown', reason='The verified quotation has no single supported source observation date.')
    else:
        metadata.update(status='current', reason='Exact native origin, source observation date and quotation validity are verified.')
    repository.require_result_read(case_id, timeout=READ_TIMEOUT)
    return result
