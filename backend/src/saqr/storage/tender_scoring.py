"""Append-only native buyer assessments; no model or supplier action."""
from saqr.contracts.tender import TenderAssessment, technical_result
from saqr.controls.access import AccessService
from saqr.controls.operations import actor_for
from saqr.domain.validity import expired, clock, quotation_validity
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.repository import new_id
from saqr.storage.working_brief import BriefConflict


def records(repository, case_id, supplier_id=None):
    repository.require_case(case_id)
    if not repository.database.fetch_one("SELECT 1 FROM sqlite_master WHERE name='tender_assessments'"):
        return []
    return repository.database.fetch_all('''SELECT * FROM tender_assessments
        WHERE case_id=? AND (? IS NULL OR supplier_id=?) ORDER BY rowid''',
        (case_id, supplier_id, supplier_id))


def valid_sources(criteria, evidence, supplier_id, *, as_of):
    by_id = {e['id']: e for e in evidence}
    for item in criteria:
        for source in item['sources']:
            row = by_id.get(source['evidence_id'])
            if (not row or row.get('supplier_id') not in (None, supplier_id)
                    or row['evidence_status'] not in {'supported', 'supplier_stated'}
                    or expired(row.get('valid_until'), as_of=as_of)
                    or source['excerpt'] not in row['passage']):
                raise ValueError('Each assessment source must quote current applicable case evidence exactly')


def projection(repository, case_id, *, as_of=None):
    case = repository.require_case(case_id)
    policy = case['completion'].get('tender_scoring')
    if not policy:
        return None
    as_of = as_of or clock()
    history = records(repository, case_id)
    latest = {row['supplier_id']: row for row in history}
    evidence, result = repository.evidence(case_id), []
    for supplier in repository.suppliers(case_id):
        row = latest.get(supplier['id'])
        body = read_json(row['body_json']) if row else None
        stale = bool(row and row['source_fingerprint'] != repository.context_fingerprint(
            case_id, supplier['id'], as_of=as_of, _include_tender=False))
        if row and not stale:
            try:
                valid_sources(body['criteria'], evidence, supplier['id'], as_of=as_of)
            except ValueError:
                stale = True
        current = row is not None and not stale
        result.append({'supplier_id': supplier['id'], 'supplier_name': supplier['name'],
            'assessment_id': row['id'] if row else None, 'quotation_id': row['quotation_id'] if row else None,
            'reviewed_by': row['reviewed_by'] if row else None, 'reviewed_at': row['created_at'] if row else None,
            'is_stale': stale, 'assessment': body,
            'history': [{'id': item['id'], 'quotation_id': item['quotation_id'],
                'reviewed_by': item['reviewed_by'], 'created_at': item['created_at'],
                'assessment': read_json(item['body_json'])} for item in history if item['supplier_id'] == supplier['id']],
            **technical_result(policy, body if current else None)})
    return {'policy': policy, 'suppliers': result,
            'commercial_method': 'Lowest eligible comparable cost / this cost × 100; zero cost scores 100',
            'tie_rule': 'Equal highest overall scores require a buyer decision; no supplier is selected automatically.'}


def record(repository, case_id, payload, actor):
    body = TenderAssessment.model_validate(payload).model_dump(mode='json')
    digest = json_digest(body)
    with repository.database.transaction() as con, repository.database.bind_reads(con):
        actor = actor_for(repository, case_id, actor)
        access = AccessService(repository.database)
        if not access.permits(access.get_principal(actor), 'case:control', case_id)[0]:
            raise PermissionError('Buyer control is required to record a tender assessment')
        repository.require_result_publication(case_id, con)
        old = con.execute('SELECT * FROM tender_assessments WHERE case_id=? AND reviewed_by=? AND request_key=?',
                          (case_id, actor, body['request_key'])).fetchone()
        if old:
            if old['payload_digest'] != digest:
                raise BriefConflict('This assessment request key belongs to different scores or sources')
            ident = old['id']
        else:
            case = repository.require_case(case_id)
            policy = case['completion'].get('tender_scoring')
            if not policy:
                raise ValueError('Review and activate the case tender matrix before recording scores')
            repository.require_supplier(case_id, body['supplier_id'])
            if repository.context_fingerprint(case_id) != body['expected_context_fingerprint']:
                raise BriefConflict('Case inputs changed. Review current scores, sources and offer before saving')
            prior = records(repository, case_id, body['supplier_id'])
            if (prior[-1]['id'] if prior else None) != body['expected_assessment_id']:
                raise BriefConflict('Another assessment was saved. Reload before revising it')
            quote = next((q for q in repository.latest_quotations(case_id) if q['supplier_id'] == body['supplier_id']), None)
            if not quote or quote['id'] != body['quotation_id']:
                raise ValueError('Assess the exact latest quotation belonging to this supplier and case')
            as_of = clock()
            if quotation_validity(quote, as_of=as_of)['status'] in {'expired', 'unresolved'}:
                raise ValueError('Clarify or renew the quotation validity before recording a tender assessment')
            evidence = repository.evidence(case_id)
            quote_source = next((e for e in evidence if e['id'] == quote.get('source_evidence_id')), None)
            if (not quote_source or quote_source.get('supplier_id') != body['supplier_id']
                    or quote_source['evidence_status'] not in {'supported', 'supplier_stated'}
                    or expired(quote_source.get('valid_until'), as_of=as_of)):
                raise ValueError('The current quotation needs a supported, unexpired native source')
            keys = [c['key'] for c in body['criteria']]
            if len(keys) != len(set(keys)) or set(keys) != {c['key'] for c in policy['criteria']}:
                raise ValueError('Assess every configured technical criterion exactly once; missing scores stay null')
            valid_sources(body['criteria'], evidence, body['supplier_id'], as_of=as_of)
            basis = repository.context_fingerprint(case_id, body['supplier_id'], as_of=as_of, _include_tender=False)
            # Recheck control at the writer immediately before appending the review.
            if not access.permits(access.get_principal(actor), 'case:control', case_id)[0]:
                raise PermissionError('Buyer control changed before assessment publication')
            repository.require_result_publication(case_id, con)
            ident = new_id('tender')
            con.execute('INSERT INTO tender_assessments VALUES (?,?,?,?,?,?,?,?,?,?)',
                (ident, case_id, body['supplier_id'], body['quotation_id'], body['request_key'],
                 digest, basis, json_text({'criteria': body['criteria'], 'policy': policy}), actor, utc_now()))
            repository._audit(con, case_id, actor, 'tender_assessment_recorded',
                {'assessment_id': ident, 'supplier_id': body['supplier_id'], 'quotation_id': body['quotation_id'],
                 'pending_criteria': sum(c['score'] is None for c in body['criteria'])})
            from saqr.workflows.goal_runner import source_changed
            source_changed(repository, con, case_id)
    result = {'id': ident, 'case': repository.get_case_view(case_id)}
    repository.require_result_read(case_id)
    return result
