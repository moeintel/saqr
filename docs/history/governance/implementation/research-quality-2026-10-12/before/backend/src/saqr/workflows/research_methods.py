"""Source selection and saved questions for one research case.

History is a discovery input, not current supplier truth. Questions use the
existing case question store; no message is sent by this module.
"""
from datetime import UTC, datetime
import hashlib
from saqr.evidence.reuse import find_reusable_knowledge
from saqr.storage.database import json_text, read_json, utc_now


def expired(value):
    if not value:
        return False
    try:
        date = datetime.fromisoformat(value)
        return date.replace(tzinfo=date.tzinfo or UTC) < datetime.now(UTC)
    except (TypeError, ValueError):
        return True


def prepare_records(repository, case_id, goal=""):
    repository.require_case(case_id)
    sources, suppliers = [], []
    current = repository.evidence(case_id)
    # Reuse applies both the source-case access grant and the reuse permission.
    history = find_reusable_knowledge(repository, case_id)
    import re
    terms = set(re.findall(r'[^\W_]{3,}', goal.lower()))
    def relevance(row):
        words = set(re.findall(r'[^\W_]{3,}', (row.get('passage','') + ' ' + row.get('source_label','')).lower()))
        return len(terms & words)
    current = sorted(current, key=relevance, reverse=True)
    history = sorted(history, key=relevance, reverse=True)
    records = [(row, case_id, False) for row in current[:10]]
    for candidate in history[:12]:
        row = repository.database.fetch_one('SELECT * FROM evidence WHERE id=?', (candidate['id'],))
        if row and repository.allows_case(row['case_id']):
            records.append((row, row['case_id'], True))
    for row, origin, historical in records:
        if row['evidence_status'] in {'superseded', 'contradicted'} or not row.get('passage'):
            continue
        supplier = repository.database.fetch_one('SELECT name,website FROM suppliers WHERE id=? AND case_id=?',
            (row.get('supplier_id'), origin)) if row.get('supplier_id') else None
        source = {'id': row['id'], 'url': row.get('source_uri') or '', 'title': row['source_label'],
            'text': row['passage'], 'type': 'historical_record' if historical else 'saved_record',
            'retrieved_at': row.get('observed_at') or row['created_at'],
            'content_hash': hashlib.sha256(row['passage'].encode()).hexdigest(),
            'evidence_status': row['evidence_status'], 'valid_until': row.get('valid_until'),
            'expired': expired(row.get('valid_until')), 'source_case_id': origin,
            'request_conditions_match': not historical, 'supplier_name': supplier['name'] if supplier else None,
            'supplier_website': supplier['website'] if supplier else None}
        sources.append(source)
        if historical and supplier:
            suppliers.append({**supplier, 'source_id': source['id'], 'historical': True, 'requires_recheck': True})
    return sources, suppliers


def source_state(source):
    if source.get('expired') or expired(source.get('valid_until')):
        return 'unresolved'
    if source['type'] == 'page':
        return 'supplier_stated'
    if source['type'] == 'search_excerpt':
        return 'discovery_lead'
    return 'historical_lead' if source['type'] == 'historical_record' else 'unresolved'


def usable_candidate_source(source):
    if source.get('expired') or expired(source.get('valid_until')):
        return False
    return source['type'] == 'page' or (source['type'] in {'saved_record', 'recorded_reply'}
        and source.get('evidence_status') in {'supported', 'supplier_stated'}
        and not expired(source.get('valid_until')))


def ready_supported(state, *, for_answer=False):
    sources = {source['id']:source for source in state.get('sources', [])}
    covered = {item['area'] for item in state.get('coverage', []) if item['status'] != 'open'
        and any(sid in sources and usable_candidate_source(sources[sid]) for sid in item['source_ids'])}
    if not state.get('plan') or set(state['plan']) != covered: return False
    if for_answer:
        return any(item['source_id'] in sources and usable_candidate_source(sources[item['source_id']])
                   for item in state.get('findings', []))
    requirement_keys = {key for area in state.get('coverage', []) if area['area'] in covered for key in area.get('requirement_keys', [])}
    if not set(state.get('mandatory_keys', [])) <= requirement_keys: return False
    return any(item['source_id'] in sources and usable_candidate_source(sources[item['source_id']])
               for item in state.get('candidates', []))


def save_questions(repository, case_id, supplier_id, candidate, version, request_key):
    ids = []
    with repository.database.transaction() as connection:
        case = connection.execute('SELECT status,active_requirement_version FROM cases WHERE id=?', (case_id,)).fetchone()
        if case['status'] == 'stopped' or case['active_requirement_version'] != version:
            raise ValueError('Review the current brief before saving supplier questions')
        for item in candidate.get('questions', []):
            question_id = 'research_q_' + hashlib.sha256(
                f"{case_id}:{version}:{supplier_id}:{item['question']}".encode()).hexdigest()[:24]
            connection.execute('''INSERT OR IGNORE INTO unresolved_questions
                (id,case_id,supplier_id,question,materiality,status,created_at)
                VALUES (?,?,?,?,'material','open',?)''',
                (question_id, case_id, supplier_id, item['question'], utc_now()))
            ids.append({**item, 'id': question_id, 'supplier_id': supplier_id, 'requirement_version': version})
        row = connection.execute('SELECT state_json,request_key,requirement_version FROM market_research WHERE case_id=?', (case_id,)).fetchone()
        if not row or row['request_key'] != request_key or row['requirement_version'] != version:
            raise ValueError('Research changed while saving supplier questions')
        state = read_json(row['state_json'], {})
        saved = {q['id']: q for q in state.get('supplier_questions', [])}
        saved.update({q['id']: {**saved.get(q['id'], {}), **q} for q in ids})
        state['supplier_questions'] = list(saved.values())
        connection.execute('UPDATE market_research SET state_json=?,updated_at=? WHERE case_id=?', (json_text(state), utc_now(), case_id))
    return ids


def refresh_answers(repository, case_id, state):
    # Saved records retain their original dates and are rechecked before use.
    retained = []
    target = repository.require_case(case_id)
    state['mandatory_keys'] = [item['key'] for item in repository.requirement_versions(case_id)[-1]['requirements'] if item.get('mandatory')]
    for source in state.get('sources', []):
        if source['type'] in {'saved_record', 'historical_record', 'recorded_reply'}:
            evidence = repository.database.fetch_one('SELECT * FROM evidence WHERE id=?', (source['id'],))
            if not evidence or not repository.allows_case(evidence['case_id']):
                continue
            if source['type'] == 'historical_record':
                origin = repository.database.fetch_one('SELECT category,jurisdiction FROM cases WHERE id=?', (evidence['case_id'],))
                if evidence['confidentiality'] != 'reusable' or not origin or any(origin[key] != target[key] for key in ('category','jurisdiction')):
                    continue
            source.update(evidence_status=evidence['evidence_status'], valid_until=evidence.get('valid_until'),
                expired=expired(evidence.get('valid_until')) or evidence['evidence_status'] in {'superseded', 'contradicted'})
        retained.append(source)
    state['sources'] = retained
    source_ids = {source['id'] for source in retained}
    state['findings'] = [item for item in state.get('findings', []) if item['source_id'] in source_ids]
    state['historical_suppliers'] = [s for s in state.get('historical_suppliers', []) if s['source_id'] in source_ids]
    state['candidates'] = [c for c in state.get('candidates', []) if c['source_id'] in source_ids]
    for candidate in state['candidates']:
        candidate['claims'] = [c for c in candidate.get('claims', []) if c['source_id'] in source_ids]
    for area in state.get('coverage', []):
        area['source_ids'] = [sid for sid in area['source_ids'] if sid in source_ids]
        if not area['source_ids']:
            area['status'] = 'open'
    for question in state.get('supplier_questions', []):
        for key in ('answer', 'answered_at', 'answer_supported'):
            question.pop(key, None)
        row = repository.database.fetch_one('SELECT * FROM unresolved_questions WHERE id=? AND case_id=? AND supplier_id=?',
            (question['id'], case_id, question['supplier_id']))
        if not row:
            continue
        question['status'] = row['status']
        if row.get('answer') and row['answered_requirement_version'] == question['requirement_version']:
            question['answer'] = row['answer'][:4000]
            question['answered_at'] = row['resolved_at']
            source_id = question.get('answer_evidence_id')
            evidence = next((e for e in repository.evidence(case_id) if e['id'] == source_id
                and e['supplier_id'] == question['supplier_id']), None) if source_id else None
            question['answer_supported'] = bool(evidence and evidence['evidence_status'] in {'supported', 'supplier_stated'}
                and not expired(evidence.get('valid_until')))
            # An unsourced manually recorded answer is visible but remains unverified.
            if evidence and question['answer_supported'] and not any(s['id'] == evidence['id'] for s in state['sources']):
                state['sources'].append({'id': evidence['id'], 'url': evidence.get('source_uri') or '',
                    'title': evidence['source_label'], 'text': evidence['passage'][:4000], 'type': 'recorded_reply',
                    'retrieved_at': evidence.get('observed_at') or evidence['created_at'],
                    'content_hash': hashlib.sha256(evidence['passage'].encode()).hexdigest(),
                    'evidence_status': evidence['evidence_status'], 'valid_until': evidence.get('valid_until'),
                    'supplier_id': question['supplier_id']})


def record_answer(repository, case_id, question_id, evidence_id):
    case = repository.require_case(case_id)
    if case['status'] == 'stopped':
        raise ValueError('Stopped cases cannot record research answers')
    row = repository.database.fetch_one('SELECT * FROM market_research WHERE case_id=?', (case_id,))
    if not row or row['requirement_version'] != case['active_requirement_version']:
        raise ValueError('Review research against the current brief before recording an answer')
    if row['status'] in {'queued', 'running'} or (row['lease_until'] and row['lease_until'] > datetime.now(UTC).isoformat()):
        raise ValueError('Pause research before recording an answer')
    state = read_json(row['state_json'], {})
    question = next((q for q in state.get('supplier_questions', []) if q['id'] == question_id), None)
    evidence = next((e for e in repository.evidence(case_id) if e['id'] == evidence_id), None)
    if not question or not evidence or evidence['supplier_id'] != question['supplier_id']:
        raise ValueError('The answer must reference evidence for this case and supplier')
    if evidence['evidence_status'] not in {'supported', 'supplier_stated'} or expired(evidence.get('valid_until')):
        raise ValueError('Use current supported or supplier-stated evidence for the answer')
    question['answer_evidence_id'] = evidence_id
    with repository.database.transaction() as connection:
        latest = connection.execute('SELECT status,active_requirement_version FROM cases WHERE id=?', (case_id,)).fetchone()
        current = connection.execute('SELECT updated_at FROM market_research WHERE case_id=?', (case_id,)).fetchone()
        if latest['status'] == 'stopped' or latest['active_requirement_version'] != row['requirement_version'] or current['updated_at'] != row['updated_at']:
            raise ValueError('The case or research changed while recording this answer')
        connection.execute('''UPDATE unresolved_questions SET status='resolved',answer=?,resolved_at=?,answered_requirement_version=?
            WHERE id=? AND case_id=? AND supplier_id=?''',
            (evidence['passage'], utc_now(), row['requirement_version'], question_id, case_id, question['supplier_id']))
        connection.execute('UPDATE market_research SET state_json=?,updated_at=? WHERE case_id=?', (json_text(state), utc_now(), case_id))
        repository._audit(connection, case_id, 'buyer', 'research_answer_recorded', {'question_id': question_id, 'evidence_id': evidence_id})
    return {'question_id': question_id, 'evidence_id': evidence_id}
