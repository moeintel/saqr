"""Source selection and saved questions for one research case.

History is a discovery input, not current supplier truth. Questions use the
existing case question store; no message is sent by this module.
"""
from datetime import UTC, datetime
from contextlib import nullcontext
import hashlib
import json
from saqr.evidence.controlled_reuse import find_reusable_knowledge
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.workflows.research_quotation_source import projection as quotation_source_projection

REVIEW_PROMPT_VERSION = 'market-research-review-v11-ifm-gateway'
REPORT_REVIEW_POLICY = 'complete-report-review-v17-native-completion'


def report_review_enabled(state):
    return state.get('unified', {}).get('authorization', {}).get('report_review') == REPORT_REVIEW_POLICY
from saqr.workflows.research_policy import source_check, policy_checks, claim_purpose, POLICY_VERSION


def research_item_id(collection, item):
    return collection + '_' + json_digest(item)[:24]


def evidence_reference(source, passage):
    return 'e_' + json_digest([source['id'], hashlib.sha256(source['text'].encode()).hexdigest(), passage])[:24]


def evidence_packet(source, passage):
    if not passage or passage not in source['text'] or (source.get('expired') or expired(source.get('valid_until'))):
        raise ValueError('Evidence reference must resolve to a current exact passage')
    # Review the complete retained source once per batch: distant conditions matter.
    context = source['text']
    return {'evidence_ref': evidence_reference(source, passage), 'source_id': source['id'],
            'url': source.get('url', ''), 'title': source.get('title', ''), 'type': source['type'],
            'retrieved_at': source.get('retrieved_at'), 'valid_until': source.get('valid_until'),
            'source_family':source.get('source_family'), 'checked_at':source.get('checked_at'),
            'evidence_status': source.get('evidence_status'), 'passage': passage, 'context': context}


def source_finding(state, source, passage, interpretation):
    """Keep exact single-source evidence separate from an unreviewed model reading."""
    if not passage or len(passage)>1600 or passage not in source['text']:
        raise ValueError('Finding needs an exact bounded passage from its own source')
    if not state.get('unified'):
        return {'statement':interpretation,'source_id':source['id'],'passage':passage}
    return {'statement':passage,'source_id':source['id'],'passage':passage,
        'interpretation':interpretation,'attribution':'exact_source_quote'}


def review_fingerprint(state):
    fields = ('goal', 'location', 'mode', 'plan', 'coverage', 'findings', 'candidates', 'gaps',
              'open_points', 'mandatory_keys', 'resolution_history',
              'requirement_version', 'runtime_model', 'model_binding', 'draft_changed', 'source_policy',
              'order', 'research_conditions', 'retrieval_assessment', 'assessment_source_hash')
    data = {key: state.get(key) for key in fields}
    if state.get('report_retrieval',{}).get('requirement_screening'):
        data['requirement_screening']=state['report_retrieval']['requirement_screening']
    if state.get('request_facts_policy')=='request-candidate-v1':
        data.update(request_facts_policy=state['request_facts_policy'],
            confirmed_request_facts=state.get('confirmed_request_facts',[]),assessment_basis=state.get('assessment_basis'),
            completion_proposal=state.get('completion_proposal'),
            candidate_history=state.get('candidate_history',[]))
    data['recorded_answers'] = [{key: item.get(key) for key in ('question', 'answer', 'answer_supported',
        'answer_evidence_id', 'requirement_version')} for item in state.get('supplier_questions', []) if item.get('answer')]
    data['sources'] = [{**{key: source.get(key) for key in ('id', 'url', 'title', 'type', 'retrieved_at',
        'valid_until', 'expired', 'evidence_status', 'supplier_name', 'supplier_website', 'request_conditions_match', 'source_family', 'checked_at', 'index_document_id', 'index_supplier_id', 'index_content_hash', 'source_profile_id', 'source_profile_version', 'captured_at', 'discovery_route', 'freshness', 'discovery', 'scope_hint', 'service_area_evidence', 'directory_record_id', 'directory_binding', 'directory_actor_id', 'directory_case_id', 'directory_kind', 'directory_scope')},
        **({'quotation_origin':source['quotation_origin']} if source.get('quotation_origin') else {}),
        'text_hash': hashlib.sha256(source['text'].encode()).hexdigest()} for source in state.get('sources', [])]
    data['review_prompt'] = REVIEW_PROMPT_VERSION
    return json_digest(data)


def without_passages(value):
    if isinstance(value, dict): return {key: without_passages(item) for key, item in value.items() if key not in {'passage', 'text', 'original_text'}}
    if isinstance(value, list): return [without_passages(item) for item in value]
    return value


def final_review_items(state):
    """Enumerate final assertions, not just the nested supplier claim list."""
    sources = {source['id']: source for source in state.get('sources', [])}
    packets, items = {}, []

    def packet(source_id, passage):
        value = evidence_packet(sources[source_id], passage)
        packets[value['evidence_ref']] = value
        return value['evidence_ref']

    def add(kind, statement, entity, refs, **conditions):
        item = {'kind': kind, 'statement': statement, 'entity': entity,
                'evidence_refs': sorted(set(refs)), 'conditions': without_passages(conditions)}
        item['item_id'] = research_item_id('review', item)
        if not any(old['item_id'] == item['item_id'] for old in items): items.append(item)

    if state.get('request_facts_policy')=='request-candidate-v1':
        if state.get('completion_proposal'):
            rationale_refs=[packet(item['source_id'],item['passage']) for c in state.get('candidates',[]) for item in [c,*c.get('claims',[])]]
            rationale_refs += [packet(f['source_id'],f['passage']) for f in state.get('findings',[])]
            add('completion_rationale',state['completion_proposal']['rationale'],'',rationale_refs,
                check='Review this proposed completion explanation too. Execution facts establish operations only. Saved-only mode does not attempt new collection; a cutoff never proves collection or market exhaustion. Supplier claims still require exact source evidence.')
        for fact in state.get('confirmed_request_facts',[]):
            add('request_fact','Buyer-provided '+fact['label']+': '+fact['value'],'',[],
                request_fact=fact,check='Verify the quoted buyer request only. This is not supplier evidence; unknown values stay unknown.')
    for finding in state.get('findings', []):
        quoted=state.get('unified')
        statement=finding['passage'] if quoted else finding['statement']
        add('finding', statement, '', [packet(finding['source_id'], finding['passage'])])
        interpretation=finding.get('interpretation',finding['statement'] if quoted else '')
        if interpretation and interpretation!=statement:
            add('finding_interpretation',interpretation,'',
                [packet(finding['source_id'],finding['passage'])],requires_text_support=True)
    for candidate in state.get('candidates', []):
        entity = {'name': candidate['name'], 'website': candidate['website']}
        refs = [packet(candidate['source_id'], candidate['passage'])]
        refs += [packet(claim['source_id'], claim['passage']) for claim in candidate.get('claims', [])]
        add('identity', candidate['name'] + ' — ' + candidate['website'], entity, refs[:1])
        add('candidate_summary', candidate['summary'], entity, refs, fit=candidate.get('fit'),
            evidence_state=candidate.get('evidence_state'), questions=candidate.get('questions', []))
        if report_review_enabled(state):
            # The same subject must be visible in one review item, even when the
            # standalone summary and condition land in different prompt batches.
            own_sources = {candidate['source_id'], *(c['source_id'] for c in candidate.get('claims', []))}
            linked = [c for c in (state.get('retrieval_assessment') or {}).get('conditions', [])
                      if own_sources.intersection(c['source_refs']) and c['request_key'] not in {'goal', 'supplier_target'}]
            labels = {c['key']: c['text'] for c in state.get('research_conditions', [])}
            joint_refs = refs + [packet(sid, sources[sid]['text']) for c in linked for sid in c['source_refs'] if sid in sources]
            add('report_consistency', candidate['summary'], entity, joint_refs,
                linked_conditions=[{'key': c['request_key'], 'requirement': labels.get(c['request_key'], c['request_key']),
                                    'status': c['status'], 'owner': c['gap_owner'], 'reason': c['reason']} for c in linked],
                check='Summary and linked coverage judgments must agree about this supplier; broad geography is not explicit local coverage.')
        for claim in candidate.get('claims', []):
            add('candidate_claim', claim['statement'], entity, [packet(claim['source_id'], claim['passage'])],
                claim_key=claim['claim_key'], evidence_state=claim.get('evidence_state'))
    for area in state.get('coverage', []):
        refs = []
        for source_id in area['source_ids']:
            existing = [key for key, value in packets.items() if value['source_id'] == source_id]
            refs += existing or [packet(source_id, sources[source_id]['text'])]
        progress = {
            'open': 'remains open: relevant requirements are unresolved. This does not establish supplier fit or show that no suitable suppliers exist.',
            'needs_supplier': 'needs supplier confirmation: relevant supplier-only facts remain unconfirmed. This does not establish current availability or supplier fit.',
            'investigated': 'has been investigated using the cited sources. Research activity does not establish that every requirement is met or that suppliers are qualified.',
        }[area['status']]
        add('coverage', f'Research area {json.dumps(area["area"], ensure_ascii=False)} {progress}', '', refs,
            status=area['status'], requirement_keys=area['requirement_keys'])
    for condition in (state.get('retrieval_assessment') or {}).get('conditions',[]):
        refs=[packet(sid,sources[sid]['text']) for sid in condition['source_refs'] if sid in sources]
        derived=[]
        if state.get('unified') and condition['request_key']=='goal':
            children=[c for c in state['retrieval_assessment']['conditions'] if c['request_key']!='goal']
            refs=[packet(sid,sources[sid]['text']) for c in children for sid in c['source_refs'] if sid in sources]
            derived=[{'key':c['request_key'],'status':c['status'],'owner':c['gap_owner']} for c in children]
        original=next((c['text'] for c in state.get('research_conditions',[]) if c['key']==condition['request_key']),condition['request_key'])
        statement = original+' — '+condition['status']+': '+condition['reason']
        if condition['status']=='needs_supplier':
            statement = (f'Requirement {json.dumps(original, ensure_ascii=False)} remains unconfirmed and needs supplier confirmation. '
                f'Recorded reason: {json.dumps(condition["reason"], ensure_ascii=False)}. '
                'This records uncertainty; it does not establish supplier fit, availability or absence.')
        add('retrieval_condition',statement,'',refs,
            status=condition['status'],owner=condition['gap_owner'], request_key=condition['request_key'],
            request_origin='confirmed_buying_request',
            **({'derived_conditions':derived} if derived else {}),
            retrieval_action_id=state['retrieval_assessment']['retrieval_action_id'])
    for point in state.get('open_points', []):
        if point.get('material', True):
            add('open_point', point['question'], '', [], owner=point['owner'], next_action=point['next_action'])
    for resolution in state.get('resolution_history', []):
        refs = [packet(value['source_id'], value['passage']) for value in resolution.get('evidence', [])]
        for value in (resolution.get('previous'), resolution.get('replacement')):
            if isinstance(value, dict) and value.get('source_id') and value.get('passage'):
                refs.append(packet(value['source_id'], value['passage']))
        add('resolution', resolution['reason'], '', refs, collection=resolution.get('collection'),
            previous=resolution.get('previous'), replacement=resolution.get('replacement'))
    return items, packets


def review_is_current(state):
    review = state.get('review') or {}
    if not review.get('complete') or review.get('fingerprint') != review_fingerprint(state): return False
    try:
        items, evidence = final_review_items(state)
        from saqr.workflows.research_review import settled_scans
        settled_scans(review,items,evidence,{s['id']:s for s in state.get('sources',[])},complete=True)
    except (KeyError, ValueError): return False
    results = review.get('results', {})
    return bool(items) and set(results) == {item['item_id'] for item in items} and all(
        result['text_support'] == 'supported' for result in results.values())


def merge_research_updates(state, decision):
    """Explicit patches; legacy snapshot fields retain their distinct semantics."""
    refs = state.get('evidence_refs', {})
    sources = {source['id']: source for source in state['sources']}

    def resolve(ref):
        value = refs.get(ref)
        source = sources.get(value['source_id']) if value else None
        if not source or evidence_reference(source, value['passage']) != ref or source.get('expired'):
            raise ValueError('Update references missing or stale evidence')
        return source, value['passage']

    for removal in decision.removals:
        collection = state.setdefault(removal.collection, [])
        old = next((item for item in collection if research_item_id(removal.collection, item) == removal.item_id), None)
        if old is None: raise ValueError('Removal references an unknown saved item')
        evidence = [{'source_id': source['id'], 'passage': passage}
                    for source, passage in (resolve(ref) for ref in removal.evidence_refs)]
        state.setdefault('resolution_history', []).append({**removal.model_dump(), 'previous': old, 'evidence': evidence})
        collection.remove(old)
    if decision.findings and decision.finding_updates: raise ValueError('Use a findings snapshot or explicit updates, not both')
    for update in decision.finding_updates:
        source, passage = resolve(update.evidence_ref)
        passage = update.passage or passage
        if len(passage) > 1600 or passage not in source['text']:
            raise ValueError('Update needs an exact bounded passage; retain its conditions')
        finding = source_finding(state,source,passage,update.statement)
        old = next((item for item in state.get('findings', []) if research_item_id('findings', item) == update.item_id), None)
        if update.item_id and old is None: raise ValueError('Update references an unknown saved finding')
        if old:
            state.setdefault('resolution_history', []).append({'collection': 'findings', 'previous': old,
                'replacement': finding, 'reason': 'Explicit finding update', 'evidence_refs': [update.evidence_ref],
                'evidence': [{'source_id': source['id'], 'passage': passage}]})
            state['findings'].remove(old)
        if finding not in state.setdefault('findings', []): state['findings'].append(finding)
    if decision.coverage and decision.coverage_updates: raise ValueError('Use a coverage snapshot or explicit updates, not both')
    for update in decision.coverage_updates:
        previous = next((area for area in state['coverage'] if area['area'] == update.area), None)
        if previous and not set(previous['requirement_keys']) <= set(update.requirement_keys):
            raise ValueError('Coverage update cannot discard mapped mandatory conditions')
        state['coverage'] = [area for area in state['coverage'] if area['area'] != update.area] + [update.model_dump()]
    for point in decision.open_point_updates:
        value = point.model_dump()
        if value not in state.setdefault('open_points', []): state['open_points'].append(value)
    if len(state.get('findings', [])) > 10 or len(state['coverage']) > 5 or len(state.get('open_points', [])) > 12:
        raise ValueError('Saved research updates exceed the existing result bounds')


def protect_snapshot(previous, replacement, collection):
    if previous and not all(item in replacement for item in previous):
        raise ValueError('A snapshot cannot silently remove saved work; use explicit updates or sourced removals')


def expired(value):
    if not value:
        return False
    try:
        date = datetime.fromisoformat(value)
        return date.replace(tzinfo=date.tzinfo or UTC) < datetime.now(UTC)
    except (TypeError, ValueError):
        return True


def directory_scope(case,state):
    return {'category':state.get('category_group') or case['category'],'area':state.get('location') or case['jurisdiction']}


def internal_case_source_allowed(database,principal_id,origin,target):
    from saqr.controls.access import AccessService
    try:
        if origin not in AccessService(database).reusable_case_ids(principal_id,target):return False
    except (KeyError,PermissionError):return False
    source=database.fetch_one('SELECT data_label FROM cases WHERE id=?',(origin,))
    destination=database.fetch_one('SELECT data_label FROM cases WHERE id=?',(target,))
    if not source or not destination or (source['data_label']=='development_fixture')!=(destination['data_label']=='development_fixture'):return False
    return True


def prepare_records(repository, case_id, goal="", principal_id=None, scope=None, include_directory=True, full_inventory=False, this_case_only=False, include_saved=True):
    if principal_id:
        from saqr.storage.directory import InternalDirectory
        from saqr.storage.repository import CaseRepository
        directory=InternalDirectory(repository.database,principal_id)
        repository=CaseRepository(repository.database,allowed_case_ids=directory._case_ids(principal_id))
    case=repository.require_case(case_id)
    scope=scope or directory_scope(case,{})
    fixture=case['data_label']=='development_fixture'
    sources, suppliers = [], []
    current = repository.evidence(case_id) if include_saved else []
    # Reuse applies both the source-case access grant and the reuse permission.
    history = [] if this_case_only or not include_saved else find_reusable_knowledge(repository, case_id, principal_id=principal_id, **({'category':scope['category'],'jurisdiction':scope['area']} if full_inventory else {}))
    import re
    terms = set(re.findall(r'[^\W_]{3,}', goal.lower()))
    def relevance(row):
        words = set(re.findall(r'[^\W_]{3,}', (row.get('passage','') + ' ' + row.get('source_label','')).lower()))
        return len(terms & words)
    current = sorted(current, key=relevance, reverse=True)
    history = sorted(history, key=relevance, reverse=True)
    if principal_id:
        history=[r for r in history if internal_case_source_allowed(repository.database,principal_id,r['source_case_id'],case_id)]
    records = [(row, case_id, False) for row in (current if full_inventory else current[:10])]
    for candidate in (history if full_inventory else history[:12]):
        row = repository.database.fetch_one('SELECT * FROM evidence WHERE id=?', (candidate['id'],))
        if row and repository.allows_case(row['case_id']):
            records.append((row, row['case_id'], True))
    for row, origin, historical in records:
        if principal_id and not internal_case_source_allowed(repository.database,principal_id,origin,case_id):continue
        if row['evidence_status'] in {'superseded', 'contradicted'} or not row.get('passage'):
            continue
        supplier = repository.database.fetch_one('SELECT name,website,data_label FROM suppliers WHERE id=? AND case_id=?',
            (row.get('supplier_id'), origin)) if row.get('supplier_id') else None
        if supplier and supplier['data_label']=='development_fixture' and not fixture:continue
        source = {'id': row['id'],'fixture':fixture, 'url': row.get('source_uri') or '', 'title': row['source_label'],
            'text': row['passage'], 'type': 'historical_record' if historical else 'saved_record',
            'retrieved_at': row.get('observed_at') or None,
            'content_hash': hashlib.sha256(row['passage'].encode()).hexdigest(),
            'evidence_status': row['evidence_status'], 'valid_until': row.get('valid_until'),
            'case_evidence_id':row['id'], 'case_supplier_id':row.get('supplier_id'), 'case_evidence_binding':json_digest(dict(row)),
            'expired': expired(row.get('valid_until')), 'source_case_id': origin,
            'request_conditions_match': not historical and scope==directory_scope(case,{}), 'supplier_name': supplier['name'] if supplier else None,
            'supplier_website': supplier['website'] if supplier else None}
        source.update(quotation_source_projection(repository, row, principal_id=principal_id))
        if source.get('quotation_origin'):
            source['case_evidence_binding'] = json_digest([row['id'], source['quotation_origin']])
            source['expired'] = expired(source.get('valid_until'))
        sources.append(source)
        if historical and supplier:
            suppliers.append({**supplier, 'source_id': source['id'], 'historical': True, 'requires_recheck': True})
    if principal_id and include_directory:
        sources.extend(directory.research_sources(case_id,goal,**scope))
    return sources, suppliers


def company_website(source, value):
    """A third-party listing is evidence, never the company's own website."""
    if not value or source.get('source_family')=='directory':return ''
    from saqr.integrations.search.public_web import public_url
    return public_url(value)


def indexed_source_current(database, source):
    """Revalidate the exact native page; a former expiry flag is not authority."""
    from saqr.storage.supplier_index import SupplierIndex
    row=database.fetch_one('SELECT * FROM index_documents WHERE id=?',(source.get('index_document_id'),))
    if not row or (row['source_id'],row['source_version'])!=(source.get('source_profile_id'),source.get('source_profile_version')):return False
    document=read_json(row['document_json'])
    if source.get('text')!=document['text'] or source.get('source_family')!=document['family']:return False
    if (source.get('discovery') or {}).get('admission_version')!=(document.get('discovery') or {}).get('admission_version'):return False
    index=SupplierIndex(database)
    try:profile=index.profile(row['source_id'],version=row['source_version']).model_dump()
    except ValueError:return False
    return bool(not expired(source.get('valid_until')) and index.admission_current(source,profile)
        and index.document_current(row['id'],source.get('index_content_hash'),require_current_check=source['type']=='page'))


def source_state(source):
    if source.get('expired') or expired(source.get('valid_until')):
        return 'unresolved'
    if source['type'] == 'page':
        if source.get('source_family')=='directory':return 'directory_lead'
        return 'supplier_stated'
    if source['type'] == 'search_excerpt':
        return 'discovery_lead'
    return 'historical_lead' if source['type'] == 'historical_record' else 'unresolved'


def usable_candidate_source(source):
    if source.get('expired') or expired(source.get('valid_until')):
        return False
    return source_check(source)['status'] == 'usable'


def ready_supported(state, *, for_answer=False):
    from saqr.workflows.research_order import ready
    if not ready(state):return False
    if state.get('source_policy') and state['source_policy'].get('version')!=POLICY_VERSION:return False
    if state.get('source_policy') and any(c['status'] != 'usable' for c in policy_checks(state)):
        return False
    sources = {source['id']:source for source in state.get('sources', [])}
    covered = {item['area'] for item in state.get('coverage', []) if item['status'] != 'open'
        and any(sid in sources and usable_candidate_source(sources[sid]) for sid in item['source_ids'])}
    if not state.get('plan') or set(state['plan']) != covered: return False
    if for_answer:
        purpose=(state.get('source_policy') or {}).get('answer_purpose','')
        return bool(state.get('findings')) and all(item['source_id'] in sources and source_check(sources[item['source_id']],purpose+' '+item['statement'])['status']=='usable'
                   for item in state.get('findings', []))
    requirement_keys = {key for area in state.get('coverage', []) if area['area'] in covered for key in area.get('requirement_keys', [])}
    if not set(state.get('mandatory_keys', [])) <= requirement_keys: return False
    return any(item['source_id'] in sources and usable_candidate_source(sources[item['source_id']])
               for item in state.get('candidates', []))


def save_questions(repository, case_id, supplier_id, candidate, version, request_key, *, connection=None):
    ids = []
    with (repository.database.transaction() if connection is None else nullcontext(connection)) as connection:
        case = connection.execute('SELECT status,active_requirement_version FROM cases WHERE id=?', (case_id,)).fetchone()
        if case['status'] == 'stopped' or case['active_requirement_version'] != version:
            raise ValueError('Review the current brief before saving supplier questions')
        row = connection.execute('SELECT state_json,request_key,requirement_version FROM market_research WHERE case_id=?', (case_id,)).fetchone()
        if not row or row['request_key'] != request_key or row['requirement_version'] != version:
            raise ValueError('Research changed while saving supplier questions')
        state = read_json(row['state_json'], {})
        for item in candidate.get('questions', []):
            identity=f"{case_id}:{version}:{supplier_id}:{item['question']}"
            if state.get('unified') and item.get('requirement_key'):
                from saqr.workflows.research_order import condition_keys
                key=item['requirement_key']
                canonical=next((c['key'] for c in state['research_conditions'] if key in condition_keys(state,c['key'])),key)
                identity+=':'+canonical
            question_id = 'research_q_' + hashlib.sha256(
                identity.encode()).hexdigest()[:24]
            connection.execute('''INSERT OR IGNORE INTO unresolved_questions
                (id,case_id,supplier_id,question,materiality,status,created_at)
                VALUES (?,?,?,?,'material','open',?)''',
                (question_id, case_id, supplier_id, item['question'], utc_now()))
            ids.append({**item, 'id': question_id, 'supplier_id': supplier_id, 'requirement_version': version})
        saved = {q['id']: q for q in state.get('supplier_questions', [])}
        saved.update({q['id']: {**saved.get(q['id'], {}), **q} for q in ids})
        state['supplier_questions'] = list(saved.values())
        connection.execute('UPDATE market_research SET state_json=?,updated_at=? WHERE case_id=?', (json_text(state), utc_now(), case_id))
    return ids


def refresh_answers(repository, case_id, state):
    # Saved records retain their original dates and are rechecked before use.
    retained = []
    actor=state.get('directory_actor_id')
    if actor:
        from saqr.storage.directory import InternalDirectory
        directory=InternalDirectory(repository.database,actor)
    target = repository.require_case(case_id)
    state['mandatory_keys'] = [item['key'] for item in repository.requirement_versions(case_id)[-1]['requirements'] if item.get('mandatory')]
    for source in state.get('sources', []):
        if source.get('directory_record_id'):
            if state.get('unified'):source['directory_meaningful_lead']=True
            if not actor or source.get('directory_case_id')!=case_id or not directory.source_current(source,**directory_scope(target,state)):
                state['directory_invalidated']=True
                continue
            retained.append(source)
            continue
        if source.get('source_profile_id'):
            from saqr.storage.supplier_index import SupplierIndex
            try:
                index=SupplierIndex(repository.database)
                profile=index.profile(source['source_profile_id'],version=source.get('source_profile_version'))
                if source['type']=='page' and not index.admission_current(source,profile.model_dump()):source['expired']=True
            except ValueError:source['expired']=True
        if source.get('index_document_id'):
            from saqr.storage.supplier_index import SupplierIndex
            source['expired'] = not indexed_source_current(repository.database,source)
        if source['type'] in {'saved_record', 'historical_record', 'recorded_reply'}:
            evidence = repository.database.fetch_one('SELECT * FROM evidence WHERE id=?', (source['id'],))
            if not evidence or not repository.allows_case(evidence['case_id']):
                continue
            if actor and not internal_case_source_allowed(repository.database,actor,evidence['case_id'],case_id):
                state['directory_invalidated']=True
                continue
            parent=repository.database.fetch_one('SELECT data_label FROM suppliers WHERE id=?',(evidence['supplier_id'],)) if evidence['supplier_id'] else None
            if parent and parent['data_label']=='development_fixture' and target['data_label']!='development_fixture':
                if actor:state['directory_invalidated']=True
                continue
            if source['type'] == 'historical_record':
                origin = repository.database.fetch_one('SELECT category,jurisdiction FROM cases WHERE id=?', (evidence['case_id'],))
                if evidence['confidentiality'] != 'reusable' or not origin or any(origin[key] != ({'category':directory_scope(target,state)['category'],'jurisdiction':directory_scope(target,state)['area']} if state.get('unified') else target)[key] for key in ('category','jurisdiction')):
                    if actor:state['directory_invalidated']=True
                    continue
            source.update(text=evidence['passage'], title=evidence['source_label'], url=evidence.get('source_uri') or '',
                retrieved_at=evidence.get('observed_at') or None,
                evidence_status=evidence['evidence_status'], valid_until=evidence.get('valid_until'),
                expired=expired(evidence.get('valid_until')) or evidence['evidence_status'] in {'superseded', 'contradicted'})
            previous_origin = source.get('quotation_origin')
            source.update(quotation_source_projection(repository, evidence, principal_id=actor))
            if source.get('quotation_origin'):
                if source['quotation_origin'] != previous_origin:
                    state['directory_invalidated'] = True
                source['expired'] = expired(source.get('valid_until')) or evidence['evidence_status'] in {'superseded', 'contradicted'}
                source['case_evidence_binding'] = json_digest([evidence['id'], source['quotation_origin']])
        retained.append(source)
    state['sources'] = retained
    source_ids = {source['id'] for source in retained}
    state['findings'] = [item for item in state.get('findings', []) if item['source_id'] in source_ids]
    state['historical_suppliers'] = [s for s in state.get('historical_suppliers', []) if s['source_id'] in source_ids]
    state['candidates'] = [c for c in state.get('candidates', []) if c['source_id'] in source_ids]
    for candidate in state['candidates']:
        origin=next((s for s in retained if s['id']==candidate['source_id']),None)
        if origin and origin.get('source_family')=='directory':
            candidate['website']='';candidate['evidence_state']='directory_lead'
        candidate['claims'] = [c for c in candidate.get('claims', []) if c['source_id'] in source_ids]
        for claim in candidate['claims']:
            origin=next(s for s in retained if s['id']==claim['source_id'])
            if origin.get('source_family')=='directory':
                claim['evidence_state']='directory_lead';claim['source_relationship']='third_party_or_record'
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
            question['answer_supported'] = bool(evidence and source_check(answer_source(evidence, repository, principal_id=actor),claim_purpose(state,question.get('requirement_key',''),question['question']))['status']=='usable')
            if not question['answer_supported']:question['status']='needs_review'
            # Preserve the recorded resolution as history, never current support.
            if evidence and question['answer_supported'] and not any(s['id'] == evidence['id'] for s in state['sources']):
                state['sources'].append({'id': evidence['id'], 'url': evidence.get('source_uri') or '',
                    'title': evidence['source_label'], 'text': evidence['passage'][:4000], 'type': 'recorded_reply',
                    'retrieved_at': evidence.get('observed_at') or None,
                    'content_hash': hashlib.sha256(evidence['passage'].encode()).hexdigest(),
                    'evidence_status': evidence['evidence_status'], 'valid_until': evidence.get('valid_until'),
                    'supplier_id': question['supplier_id'],
                    **quotation_source_projection(repository, evidence, principal_id=actor)})


def answer_source(evidence, repository=None, *, principal_id=None):
    return {'type':'recorded_reply','text':evidence['passage'],'retrieved_at':evidence.get('observed_at') or None,
            'valid_until':evidence.get('valid_until'),'evidence_status':evidence['evidence_status'],
            'source_family':evidence.get('source_family','supplier'),
            **(quotation_source_projection(repository, evidence, principal_id=principal_id) if repository is not None else {})}


def record_answer(repository, case_id, question_id, evidence_id):
    repository.require_case(case_id)  # Grant check precedes the transaction.
    with repository.database.transaction() as connection:
        case = connection.execute('SELECT status,active_requirement_version FROM cases WHERE id=?', (case_id,)).fetchone()
        row = connection.execute('SELECT * FROM market_research WHERE case_id=?', (case_id,)).fetchone()
        if case['status'] == 'stopped':
            raise ValueError('Stopped cases cannot record research answers')
        if not row or row['requirement_version'] != case['active_requirement_version']:
            raise ValueError('Review research against the current brief before recording an answer')
        if row['status'] in {'queued', 'running'} or (row['lease_until'] and row['lease_until'] > datetime.now(UTC).isoformat()):
            raise ValueError('Pause research before recording an answer')
        state = read_json(row['state_json'], {})
        question = next((q for q in state.get('supplier_questions', []) if q['id'] == question_id), None)
        evidence = connection.execute('SELECT * FROM evidence WHERE id=? AND case_id=?', (evidence_id, case_id)).fetchone()
        saved_question = connection.execute('SELECT * FROM unresolved_questions WHERE id=? AND case_id=?', (question_id, case_id)).fetchone()
        if not question or not saved_question or not evidence or evidence['supplier_id'] != question['supplier_id'] or saved_question['supplier_id'] != question['supplier_id']:
            raise ValueError('The answer must reference evidence for this case and supplier')
        if question['requirement_version'] != row['requirement_version']:
            raise ValueError('The question belongs to an earlier brief')
        current_source = answer_source(dict(evidence), repository)
        purpose = claim_purpose(state,question.get('requirement_key',''),question['question'])
        if source_check(current_source,purpose)['status']!='usable':
            raise ValueError('Use current supported or supplier-stated evidence for the answer')
        question['answer_evidence_id'] = evidence_id
        connection.execute("UPDATE unresolved_questions SET status='resolved',answer=?,resolved_at=?,answered_requirement_version=? WHERE id=? AND case_id=? AND supplier_id=?",
            (evidence['passage'], utc_now(), row['requirement_version'], question_id, case_id, question['supplier_id']))
        connection.execute('UPDATE market_research SET state_json=?,updated_at=? WHERE case_id=?', (json_text(state), utc_now(), case_id))
        repository._audit(connection, case_id, 'buyer', 'research_answer_recorded', {'question_id': question_id, 'evidence_id': evidence_id})
        latest_source = answer_source(dict(evidence), repository)
        if latest_source != current_source or source_check(latest_source,purpose)['status']!='usable':
            raise ValueError('The source changed or expired before recording the research answer')
    return {'question_id': question_id, 'evidence_id': evidence_id}
