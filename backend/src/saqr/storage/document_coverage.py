"""Buyer-reviewed coverage of immutable extracted text, with no model dispatch."""
from __future__ import annotations

import hashlib
import sqlite3

from saqr.controls.access import AccessService
from saqr.controls.operations import actor_for
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.repository import new_id

CHUNK_CHARS = 1200
MAX_TEXT_BYTES = 2_000_000
MAX_SEGMENTS = 2000
MAX_LINK_CHECKS = 200_000


def linked_facts(segments, facts):
    if len(segments) * sum(len(fact.get('sources', [])) for fact in facts) > MAX_LINK_CHECKS:
        raise ValueError('Document-to-requirement review exceeds the bounded link-check limit')
    pages = {}
    for segment in segments:
        pages.setdefault((segment['document_id'], segment['page_index']), []).append(segment['text'])
    pages = {key: ''.join(parts) for key, parts in pages.items()}
    linked = {}
    for segment in segments:
        page_text = pages[(segment['document_id'], segment['page_index'])]
        ids = []
        for fact in facts:
            for source in fact.get('sources', []):
                if source.get('kind') != 'document' or source.get('id') != segment['document_id'] or source.get('page') != segment['page']:
                    continue
                passage = source.get('passage', '')
                if not passage:
                    continue
                start = page_text.find(passage, max(0, segment['start'] - len(passage) + 1), segment['end'] + len(passage) - 1)
                if start >= 0 and start < segment['end'] and start + len(passage) > segment['start']:
                    ids.append(fact['id'])
                    break
        linked[segment['id']] = ids
    return linked


def inventory(connection, case_id):
    state = connection.execute('SELECT * FROM working_briefs WHERE case_id=?', (case_id,)).fetchone()
    if not state:
        return {'required': False, 'segments': [], 'basis': None}
    state = dict(state)
    if 'input_manifest_json' not in state:
        return {'required': False, 'segments': [], 'basis': None}
    manifest = read_json(state['input_manifest_json'], {})
    selected = [entry for entry in manifest.get('documents', []) if entry.get('included')]
    if not selected:
        return {'required': False, 'segments': [], 'basis': None}
    if state['input_state'] != 'ready':
        raise ValueError('Settle selected documents before reviewing coverage')
    if len(selected) != len({item['id'] for item in selected}):
        raise ValueError('The selected document manifest contains duplicate identities')
    segments, docs, total = [], [], 0
    for item in selected:
        row = connection.execute('SELECT id,filename,sha256,extraction_status,pages_json,extracted_text FROM documents WHERE id=? AND case_id=?', (item['id'], case_id)).fetchone()
        if not row or row['sha256'] != item['sha256'] or row['extraction_status'] != 'extracted':
            raise ValueError('A selected document changed or is unreadable')
        pages = read_json(row['pages_json'], []) or [{'page': None, 'text': row['extracted_text']}]
        if not pages:
            raise ValueError('A selected document has no readable extracted text')
        page_records = []
        for number, page in enumerate(pages):
            text = page.get('text')
            if not isinstance(text, str) or not text.strip():
                raise ValueError('A selected document has an unreadable page; text-only coverage cannot be complete')
            total += len(text.encode('utf-8'))
            if total > MAX_TEXT_BYTES:
                raise ValueError('Selected extracted text exceeds the coverage inventory limit')
            page_id = str(page['page']) if page.get('page') is not None else None
            page_hash = hashlib.sha256(text.encode()).hexdigest()
            page_record = {'page': page_id, 'index': number, 'sha256': page_hash}
            if page.get('reading') is not None:
                page_record['reading_sha256'] = json_digest(page['reading'])
            page_records.append(page_record)
            start = 0
            while start < len(text):
                end = min(start + CHUNK_CHARS, len(text))
                if end < len(text):
                    boundary = max(text.rfind('\n', start + CHUNK_CHARS // 2, end),
                                   text.rfind(' ', start + CHUNK_CHARS // 2, end))
                    if boundary >= 0:
                        end = boundary + 1
                chunk = text[start:end]
                ident = json_digest({'document': row['id'], 'page_index': number, 'start': start,
                                     'text': hashlib.sha256(chunk.encode()).hexdigest()})
                segments.append({'id': ident, 'document_id': row['id'], 'filename': row['filename'],
                                 'page': page_id, 'location_label': page.get('label') or (f'Page {page_id}' if page_id else 'Document text'),
                                 'page_index': number, 'start': start, 'end': start + len(chunk),
                                 'text': chunk})
                if len(segments) > MAX_SEGMENTS:
                    raise ValueError('Selected extracted text exceeds the coverage segment limit')
                start = end
        docs.append({'id': row['id'], 'sha256': row['sha256'], 'pages': page_records})
    case = connection.execute('SELECT active_requirement_version FROM cases WHERE id=?', (case_id,)).fetchone()
    has_statements = connection.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='working_statements'").fetchone()
    statements = [dict(row) for row in connection.execute(
        'SELECT id,body FROM working_statements WHERE case_id=? ORDER BY rowid', (case_id,))] if has_statements else []
    questions = [dict(row) for row in connection.execute(
        'SELECT question_id,version,status,detail_json FROM working_question_versions WHERE case_id=? ORDER BY question_id,version', (case_id,))]
    basis = json_digest({'case': case_id, 'documents': docs, 'inventory_policy':'extracted-text-v2-line-aware',
                         'review_policy':'buyer-source-review-v2-original-attestation',
                         'segment_ids':[segment['id'] for segment in segments], 'input_version': state['input_version'],
                         'draft_version': state['draft_version'], 'confirmed_requirement_version': state['confirmed_requirement_version'],
                         'active_requirement_version': case['active_requirement_version'],
                         'original_goal': state['original_goal'], 'statements': statements, 'questions': questions})
    return {'required': True, 'segments': segments, 'basis': basis}


def status(connection, case_id):
    try:
        data = inventory(connection, case_id)
        if not data['required']:
            return {'required': False, 'complete': True, 'basis': None, 'review_id': None, 'protocol': 2}
        try:
            row = connection.execute('SELECT id,basis FROM document_coverage_reviews WHERE case_id=? ORDER BY rowid DESC LIMIT 1', (case_id,)).fetchone()
        except sqlite3.OperationalError as exc:
            if 'no such table' not in str(exc):
                raise
            row = None
        return {'required': True, 'complete': bool(row and row['basis'] == data['basis']),
                'basis': data['basis'], 'review_id': row['id'] if row and row['basis'] == data['basis'] else None, 'protocol': 2}
    except (ValueError, KeyError, TypeError):
        return {'required': True, 'complete': False, 'basis': None, 'review_id': None, 'protocol': 2}


def projection(repository, case_id, actor):
    access = AccessService(repository.database)
    if not access.permits(access.get_principal(actor), 'case:view', case_id)[0]:
        raise PermissionError('Current case access is required')
    repository.require_case(case_id)
    with repository.database.read_snapshot() as con:
        result = inventory(con, case_id)
        current = status(con, case_id)
        state = con.execute('SELECT draft_version,confirmed_requirement_version FROM working_briefs WHERE case_id=?', (case_id,)).fetchone()
        result.update(current)
        if state:
            row = con.execute('SELECT facts_json FROM working_brief_versions WHERE case_id=? AND version=?', (case_id, state['draft_version'])).fetchone()
            result['confirmed_facts'] = [f for f in read_json(row['facts_json'], []) if f.get('state') == 'confirmed' and f.get('role') == 'supplier_requirement']
        else:
            result['confirmed_facts'] = []
        links = linked_facts(result['segments'], result['confirmed_facts'])
        for segment in result['segments']:
            segment['linked_fact_ids'] = links[segment['id']]
        saved = con.execute('SELECT basis,version,decisions_json FROM document_coverage_drafts WHERE case_id=? AND actor_id=?', (case_id, actor)).fetchone()
        result['draft_version'] = saved['version'] if saved else 0
        result['draft_decisions'] = read_json(saved['decisions_json'], []) if saved and saved['basis'] == result['basis'] else []
        return result


def save_draft(repository, case_id, payload, actor):
    from saqr.storage.working_brief import BriefConflict
    body = payload.model_dump(mode='json')
    with repository.database.transaction() as con:
        actor = actor_for(repository, case_id, actor)
        access = AccessService(repository.database)
        if not access.permits(access.get_principal(actor), 'case:control', case_id)[0]:
            raise PermissionError('Current buyer control is required')
        case = con.execute('SELECT status FROM cases WHERE id=?', (case_id,)).fetchone()
        state = con.execute('SELECT * FROM working_briefs WHERE case_id=?', (case_id,)).fetchone()
        if not case or not state or case['status'] == 'stopped' or state['control_state'] != 'active':
            raise BriefConflict('The case is unavailable or paused')
        data = inventory(con, case_id)
        if not data['required'] or data['basis'] != body['expected_basis']:
            raise BriefConflict('The documents or requirements changed; review the current inventory')
        old = con.execute('SELECT * FROM document_coverage_drafts WHERE case_id=? AND actor_id=?', (case_id, actor)).fetchone()
        version = old['version'] if old else 0
        decisions = body['decisions']
        if version != body['expected_version']:
            if old and version == body['expected_version'] + 1 and old['basis'] == data['basis'] and read_json(old['decisions_json']) == decisions:
                return {'draft_version': version, 'basis': data['basis']}
            raise BriefConflict('Saved review progress changed. Reload before saving it again')
        if len({d['segment_id'] for d in decisions}) != len(decisions):
            raise ValueError('A segment cannot be reviewed twice')
        known = {s['id'] for s in data['segments']}
        if any(d['segment_id'] not in known for d in decisions):
            raise ValueError('Review progress must refer to the current selected text')
        row = con.execute('SELECT facts_json FROM working_brief_versions WHERE case_id=? AND version=?', (case_id, state['draft_version'])).fetchone()
        facts = [f for f in read_json(row['facts_json'], []) if f.get('state') == 'confirmed' and f.get('role') == 'supplier_requirement']
        links = linked_facts(data['segments'], facts)
        for decision in decisions:
            ids = decision['fact_ids']; expected = links[decision['segment_id']]
            if len(ids) != len(set(ids)) or set(ids) != set(expected):
                raise ValueError('Link every current confirmed requirement citing this passage')
            if decision['disposition'] != ('requirement' if expected else 'context'):
                raise ValueError('Choose a disposition consistent with the linked requirements')
        new_version = version + 1
        con.execute('''INSERT INTO document_coverage_drafts(case_id,actor_id,basis,version,decisions_json,updated_at)
            VALUES (?,?,?,?,?,?) ON CONFLICT(case_id,actor_id) DO UPDATE SET
            basis=excluded.basis,version=excluded.version,decisions_json=excluded.decisions_json,updated_at=excluded.updated_at''',
            (case_id,actor,data['basis'],new_version,json_text(decisions),utc_now()))
        repository._audit(con,case_id,actor,'document_coverage_progress_saved',{'basis':data['basis'],'version':new_version,'segments':len(decisions)})
        return {'draft_version':new_version,'basis':data['basis']}


def confirm(repository, case_id, payload, actor):
    from saqr.storage.working_brief import BriefConflict
    body = payload.model_dump(mode='json')
    digest = json_digest(body)
    with repository.database.transaction() as con:
        actor = actor_for(repository, case_id, actor)
        principal = AccessService(repository.database).get_principal(actor)
        if not AccessService(repository.database).permits(principal, 'case:control', case_id)[0]:
            raise PermissionError('Current buyer control is required')
        case = con.execute('SELECT status,active_requirement_version FROM cases WHERE id=?', (case_id,)).fetchone()
        state = con.execute('SELECT * FROM working_briefs WHERE case_id=?', (case_id,)).fetchone()
        if not case or not state or case['status'] == 'stopped' or state['control_state'] != 'active':
            raise BriefConflict('The case is unavailable or paused')
        old = con.execute('SELECT * FROM document_coverage_reviews WHERE case_id=? AND actor_id=? AND request_key=?', (case_id, actor, body['request_key'])).fetchone()
        if old:
            if old['payload_digest'] != digest:
                raise BriefConflict('This review key belongs to different decisions')
            return {'id': old['id'], 'basis': old['basis']}
        data = inventory(con, case_id)
        if not data['required'] or data['basis'] != body['expected_basis']:
            raise BriefConflict('The documents or confirmed requirements changed; review the current inventory')
        if state['confirmed_requirement_version'] is None or state['confirmed_requirement_version'] != case['active_requirement_version']:
            raise ValueError('Confirm current supplier requirements before completing document review')
        draft = con.execute('SELECT version FROM document_coverage_drafts WHERE case_id=? AND actor_id=?', (case_id, actor)).fetchone()
        draft_version = draft['version'] if draft else 0
        if draft_version != body['expected_progress_version']:
            raise BriefConflict('Saved review progress changed. Reload before confirming it')
        facts_row = con.execute('SELECT facts_json FROM working_brief_versions WHERE case_id=? AND version=?', (case_id, state['draft_version'])).fetchone()
        all_facts = read_json(facts_row['facts_json'], [])
        selected_documents = {segment['document_id'] for segment in data['segments']}
        if any(f.get('role') == 'supplier_requirement' and f.get('state') != 'confirmed' for f in all_facts):
            raise ValueError('Review all proposed supplier requirements before completing document review')
        if any(f.get('state') == 'unknown' and any(s.get('kind') == 'document' and s.get('id') in selected_documents
               for s in f.get('sources', [])) for f in all_facts):
            raise ValueError('Resolve document-sourced unknowns before completing document review')
        facts = {f['id']: f for f in all_facts if f.get('state') == 'confirmed' and f.get('role') == 'supplier_requirement'}
        decisions = body['decisions']
        if len({d['segment_id'] for d in decisions}) != len(decisions) or {d['segment_id'] for d in decisions} != {s['id'] for s in data['segments']}:
            raise ValueError('Review every extracted text segment exactly once')
        by_id = {s['id']: s for s in data['segments']}
        links = linked_facts(data['segments'], list(facts.values()))
        for decision in decisions:
            segment = by_id[decision['segment_id']]
            ids = decision['fact_ids']
            if len(ids) != len(set(ids)):
                raise ValueError('A segment cannot repeat a requirement')
            if decision['disposition'] == 'requirement' and not ids:
                raise ValueError('Link the confirmed requirement for this segment')
            if decision['disposition'] == 'context' and ids:
                raise ValueError('Context segments cannot claim a linked requirement')
            for ident in ids:
                if ident not in links[segment['id']]:
                    raise ValueError('Each linked requirement must cite an exact passage in this segment')
            linked = set(links[segment['id']])
            if not linked.issubset(ids):
                raise ValueError('Link every confirmed requirement citing this segment')
        ident = new_id('coverage')
        con.execute('INSERT INTO document_coverage_reviews VALUES (?,?,?,?,?,?,?,?)', (ident, case_id, actor, body['request_key'], digest, data['basis'], json_text(decisions), utc_now()))
        con.execute('''INSERT INTO document_coverage_drafts(case_id,actor_id,basis,version,decisions_json,updated_at)
            VALUES (?,?,?,?,?,?) ON CONFLICT(case_id,actor_id) DO UPDATE SET
            basis=excluded.basis,version=excluded.version,decisions_json=excluded.decisions_json,updated_at=excluded.updated_at''',
            (case_id,actor,data['basis'],draft_version+1,json_text(decisions),utc_now()))
        repository._audit(con, case_id, actor, 'document_coverage_reviewed', {'id': ident, 'basis': data['basis'], 'segments': len(decisions), 'original_documents_reviewed': True})
        return {'id': ident, 'basis': data['basis']}
