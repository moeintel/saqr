"""Source-linked commercial offer proposals inside one durable case."""
from __future__ import annotations

import re

from saqr.agents.commercial_analysis import analyse_offer
from saqr.language.extraction.commercial import (obsolete_commercial_review, extract_offer,
    extract_table_offer, validate_sources, CommercialQuestionsWithheld)
from saqr.language.extraction.prose_quote import METHOD as RATE_METHOD, read_rates
from saqr.language.extraction.trade_in import read_trade
from saqr.workflows import quote_results
from saqr.contracts.commercial import CommercialOffer
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.repository import new_id

from saqr.contracts.roles import ROLE_GUIDANCE_LABELS as ROLES, VERSION, OWNERS, capability_of, entry_capability, project

DIAGNOSTIC_BYTES = 1024 * 1024


def get_analysis_diagnostic(repository, case_id, request_key):
    """Never return rejected prose through ordinary case projections or accounting."""
    repository.require_result_read(case_id)
    row = repository.database.fetch_one('SELECT status,diagnostic_json FROM agent_analysis_requests WHERE case_id=? AND request_key=?', (case_id, request_key))
    if not row:
        raise KeyError('Offer review request not found in this case')
    result = {'status': row['status'], 'diagnostic': None,
              'notice': 'Unvalidated private review evidence; never a quotation or financial authority.'}
    diagnostic = read_json(row['diagnostic_json']) if row['diagnostic_json'] else None
    if diagnostic:
        before = repository.context_fingerprint(case_id)
        pages = repository.verified_document_pages(case_id, diagnostic['document_id'])
        if (pages and before == diagnostic['context_fingerprint']
                and json_digest(pages) == diagnostic['pages_digest']
                and repository.context_fingerprint(case_id) == before):
            result['diagnostic'] = diagnostic
        else:
            result['notice'] = 'Review evidence is withheld because current source verification or case context changed.'
    repository.require_result_read(case_id)
    return result



def get_analysis(repository, case_id, analysis_id, *, review_prices=False, prime_pack=False, display=False):
    repository.require_result_read(case_id)
    repository.require_case(case_id)
    row = repository.database.fetch_one('SELECT * FROM agent_analyses WHERE id=? AND case_id=?',(analysis_id,case_id))
    if not row:
        raise KeyError('Agent analysis not found in this case')
    row['body'] = read_json(row.pop('body_json'))
    stored = quote_results.project_run(row)
    row['model'] = read_json(row.pop('model_json'))
    row['is_stale'] = row['context_fingerprint'] != repository.context_fingerprint(case_id)
    if capability_of(row) == 'comparison' and obsolete_commercial_review(row['model'],row['body'].get('offer')):
        row['is_stale'] = True
    if not row['is_stale'] and capability_of(row) == 'comparison':
        # Before any quotation is recorded, case freshness deliberately retains
        # its existing nonfinancial/typed-Money identity. Re-evaluate this saved
        # assessment through the shared source rule instead of changing every
        # supplier-document qualification fingerprint or rewriting its body.
        sources = repository.financial_source_contexts(case_id)
        context = sources.get(row['document_id'], {})
        try:
            offer = CommercialOffer.model_validate(row['body']['offer'])
            # An advisory draft can be current while financial applicability
            # remains unresolved. Verify its complete native original without
            # manufacturing the separate financial context or clearing HOLD.
            original_review = (display and not stored and not row['body'].get('pdf_review')
                and not row['body'].get('visual_review') and row['status']=='proposed'
                and row['model'].get('fact_method')=='explicit_table'
                and re.fullmatch(r'pair-[a-f0-9-]{36}-[01]', row['request_key'] or ''))
            pack_review = (review_prices or prime_pack) and row['body'].get('pdf_review')
            if not context and (original_review or pack_review):
                from saqr.workflows.pack_cache import pages as pack_pages
                context = {'pages': pack_pages(repository, case_id, row['document_id'], reuse=bool(review_prices or original_review))}
            pages = context['pages'] if context else repository.verified_document_pages(case_id, row['document_id'])
            if not pages:
                raise ValueError('The complete original is no longer verified')
            reading = row['model'].get('question_review', {})
            if reading.get('source_pages_sha256') and reading['source_pages_sha256'] != json_digest(pages):
                raise ValueError('Question review source context changed')
            if row['body'].get('visual_review'):
                from saqr.integrations.documents.images import document_images
                current_images=[image.metadata() for image in document_images(repository,case_id,row['document_id'])]
                if current_images != row['body']['visual_review']['images']:
                    raise ValueError('The original image representation changed')
                if row['body']['visual_review']['status'] != 'not_read':
                    from saqr.language.extraction.commercial_images import IMAGE_VERSION, IMAGE_REVIEW_VERSION
                    if (row['model'].get('prompt_version') != IMAGE_VERSION
                            or reading.get('version') != IMAGE_REVIEW_VERSION
                            or reading.get('visual_findings_sha256') != json_digest(row['body']['visual_review']['readings'])
                            or reading.get('image_inputs_sha256') != json_digest(current_images)):
                        raise ValueError('The complete original image review binding changed')
            validate_sources(offer, pages)
            if 'pdf_review' in row['body']:
                from saqr.language.extraction.pdf_quote import preview
                owner = repository.require_supplier(case_id,row['supplier_id'])
                original = repository.database.fetch_one('SELECT extracted_text,sha256 FROM documents WHERE case_id=? AND id=?',(case_id,row['document_id']))
                if preview(offer,pages,owner['name'],original['extracted_text']) != row['body']['pdf_review']:
                    raise ValueError('The complete PDF review changed')
                if 'trade_review' in row['body'] and read_trade(pages, owner['name']) != row['body']['trade_review']:
                    raise ValueError('The equipment schedule changed')
                if review_prices:
                    verified = quote_results.reading(row['body'], pages, owner['name'], offer, original['sha256'])
                    if stored and any(stored.get(k) != v for k,v in verified.items()):
                        raise ValueError('Saved reader results no longer match the source.')
                    if verified.get('price_review'):
                        row['body']['price_review'] = (stored or verified)['price_review']
                    if stored and 'comparison' in stored:
                        row['_saved_comparison'] = stored['comparison']
            if row['model'].get('fact_method') == RATE_METHOD:
                parsed = read_rates(pages)
                if not parsed or parsed[0] != offer or parsed[1] != row['body'].get('rate_review'):
                    raise ValueError('The original rate review changed')
            # Page verification is never a financial source or recording permission.
            current = analyse_offer(offer, repository.evidence(case_id),
                financial_source_contexts=sources, source_context=sources.get(row['document_id'], {}), review_pages=pages)
            row['is_stale'] = current != row['body']['assessment']
            if stored and row['status'] == 'proposed' and not row['is_stale']:
                if stored['pages_digest'] != json_digest(pages):
                    raise ValueError('The reader source changed.')
                row['nlp_run']['counts'] = stored['counts']
        except (ValueError, TypeError, KeyError):
            row['is_stale'] = True
    if not row['is_stale']:
        row['is_stale'] = row['context_fingerprint'] != repository.context_fingerprint(case_id)
    repository.require_result_read(case_id)
    return project(row)


def get_pdf_pair(repository, case_id, first_id, second_id, *, version=None):
    from saqr.workflows import pack_cache
    return pack_cache.read(repository, case_id, first_id, second_id, version=version)


def _verify_pdf_pair(repository, case_id, first_id, second_id):
    """Compute a read-only price ranking only after both original checks."""
    pair = [get_analysis(repository, case_id, key, review_prices=True) for key in (first_id, second_id)]
    first, second = pair
    case = repository.get_case_view(case_id)
    from saqr.storage.working_brief import material_binding
    goal = material_binding(repository.database, case_id) or {}
    manifest = read_json(goal.get('input_manifest_json'), {}) or {}
    selected = {d['id']: d['sha256'] for d in manifest.get('documents', [])
                if d.get('included')}
    documents = {d['id']: d for d in case['documents']}
    key = re.fullmatch(r'(pair-[a-f0-9-]{36})-0', first['request_key'])
    if (not key or second['request_key'] != key[1]+'-1' or first['supplier_id'] == second['supplier_id']
            or first['document_id'] == second['document_id'] or len(selected) != 2
            or len(set(selected.values())) != 2 or set(selected) != set(documents)
            or case['status'] == 'stopped' or case['quotations'] or goal.get('input_state') != 'ready'
            or goal.get('control_state') != 'active' or goal.get('confirmed_requirement_version')
            or any(a['is_stale'] or a['status'] != 'proposed' or not a['body'].get('pdf_review')
                   or a['model'].get('fact_method') != 'explicit_table'
                   or a['context_fingerprint'] != case['context_fingerprint']
                   or a['document_id'] not in selected
                   or documents[a['document_id']]['sha256'] != selected[a['document_id']]
                   or documents[a['document_id']]['supplier_id'] != a['supplier_id'] for a in pair)):
        raise ValueError('The original quote pair changed. Review the current documents before comparing.')
    comparison = quote_results.compare_readings(first['body'],second['body'])
    saved = '_saved_comparison' in second
    if saved:
        if (second['nlp_run']['first_id'] != first_id or not first.get('nlp_run')
                or second['_saved_comparison'] != comparison):
            raise ValueError('The saved pair no longer matches the verified results.')
        comparison = second.pop('_saved_comparison')
    repository.require_result_read(case_id)
    if (repository.context_fingerprint(case_id) != case['context_fingerprint']
            or material_binding(repository.database, case_id) != goal):
        raise ValueError('Case changed during the price comparison.')
    return {'pair': pair, 'comparison': comparison, 'saved': saved}


def _reserve_analysis_request(repository, case_id, agent, supplier_id, document_id, request_key, fingerprint, input_fingerprint):
    now = utc_now()
    with repository.database.transaction() as connection:
        reserved = connection.execute('SELECT status,input_fingerprint FROM agent_analysis_requests WHERE case_id=? AND request_key=?', (case_id, request_key)).fetchone()
        if reserved and reserved['input_fingerprint'] != input_fingerprint:
            raise ValueError('Request key was already used for different agent inputs')
        prior = connection.execute('SELECT * FROM agent_analyses WHERE case_id=? AND request_key=?', (case_id, request_key)).fetchone()
        if prior:
            if capability_of(prior) != agent or prior['document_id'] != document_id or prior['supplier_id'] != supplier_id:
                raise ValueError('Request key was already used for different agent inputs')
            return prior['id']
        if reserved:
            if reserved['status'] == 'pending':
                raise ValueError('This analysis request is already running or was interrupted. Check the saved reviews before explicitly starting a new request.')
            saved = connection.execute('SELECT diagnostic_json FROM agent_analysis_requests WHERE case_id=? AND request_key=?', (case_id, request_key)).fetchone()
            diagnostic = read_json(saved['diagnostic_json'], {}) if saved and saved['diagnostic_json'] else {}
            if diagnostic.get('state') == 'withheld':
                raise CommercialQuestionsWithheld(diagnostic['reason'])
            raise ValueError('This analysis request failed. Review the failure before explicitly starting a new request.')
        case = connection.execute('SELECT status FROM cases WHERE id=?', (case_id,)).fetchone()
        if case['status'] == 'stopped' or fingerprint != repository.context_fingerprint(case_id):
            raise ValueError('Case changed before analysis. Run the agent with current inputs.')
        connection.execute("INSERT INTO agent_analysis_requests(case_id,request_key,input_fingerprint,status,created_at,updated_at) VALUES (?,?,?,'pending',?,?)", (case_id, request_key, input_fingerprint, now, now))
    return None


def analyse_document(repository, model, case_id, agent, payload):
    agent = entry_capability(agent, payload.get('capability'))
    if agent != 'comparison':
        raise ValueError('Offer analysis belongs to Commercial Intelligence; use the other agents for their own jobs')
    case = repository.require_case(case_id)
    if case['status'] == 'stopped':
        raise ValueError('Stopped cases cannot run an agent')
    supplier_id = payload.get('supplier_id')
    if supplier_id:
        repository.require_supplier(case_id,supplier_id)
    if agent in {'qualification','outreach','comparison'} and not supplier_id:
        raise ValueError('Choose the supplier this document belongs to')
    document = repository.database.fetch_one('SELECT * FROM documents WHERE id=? AND case_id=?',(payload['document_id'],case_id))
    if not document:
        raise KeyError('Document not found in this case')
    if document.get('supplier_id') and document['supplier_id'] != supplier_id:
        raise PermissionError('Document belongs to another supplier; choose its owner')
    input_fingerprint = json_digest({'agent':agent, 'supplier_id':supplier_id,
        'document_id':document['id'], 'instruction':payload.get('instruction',''),
        **({'method':payload['method']} if payload.get('method', 'ai') != 'ai' else {}),
        **({'retain_diagnostics':True} if payload.get('retain_diagnostics') else {})})
    reserved = repository.database.fetch_one('SELECT input_fingerprint FROM agent_analysis_requests WHERE case_id=? AND request_key=?', (case_id, payload['request_key']))
    if reserved and reserved['input_fingerprint'] != input_fingerprint:
        raise ValueError('Request key was already used for different agent inputs')
    prior = repository.database.fetch_one('SELECT * FROM agent_analyses WHERE case_id=? AND request_key=?',(case_id,payload['request_key']))
    if prior:
        if not reserved and (payload.get('method','ai')!='ai' or payload.get('retain_diagnostics')):
            raise ValueError('This historical review has no binding for the selected method or retention choice; start a new review')
        if capability_of(prior) != agent or prior['document_id'] != document['id'] or prior['supplier_id'] != supplier_id:
            raise ValueError('Request key was already used for different agent inputs')
        return get_analysis(repository,case_id,prior['id'])
    pages = read_json(document['pages_json'],[])
    from saqr.integrations.documents.images import document_images
    from saqr.model_service.images import require_current_images
    images = document_images(repository,case_id,document['id']) if any(p.get('reading',{}).get('image_input') for p in pages) else ()
    if images and repository.verified_document_pages(case_id,document['id']) != pages:
        raise ValueError('The complete selected image source is no longer verified')
    if not pages or not any(p['text'].strip() for p in pages) and not images:
        raise ValueError('Document has no readable source pages. Use a text-bearing PDF, DOCX, XLSX, CSV or text file.')
    if sum(len(p['text']) for p in pages) > 150000:
        raise ValueError('Document exceeds this analysis budget. Split it into coherent sections with their conditions.')
    fingerprint = repository.context_fingerprint(case_id)
    view = repository.get_case_view(case_id)
    requirements = view['requirements']['requirements']
    prior_id = _reserve_analysis_request(repository, case_id, agent, supplier_id, document['id'], payload['request_key'], fingerprint, input_fingerprint)
    if prior_id:
        return get_analysis(repository, case_id, prior_id)
    local_attribution = ({'provider':'deterministic_table_extraction', 'model_id':None,
        'prompt_version':'commercial-deterministic-v1', 'fact_method':'explicit_table',
        'label':'Buyer-selected deterministic fallback · review required', 'not_sent':True}
        if payload.get('method','ai')=='deterministic' else {})
    def retain_response(content, attribution):
        import hashlib
        question_stage = (str(attribution.get('prompt_version','')).startswith('commercial-review-')
            or isinstance(content,dict) and bool(content.get('observations')))
        if not payload.get('retain_diagnostics') and not question_stage:
            return  # Preserve the financial-only non-table diagnostic choice.
        diagnostic = {'version':2, 'state':'received_unvalidated', 'document_id':document['id'],
            'context_fingerprint':fingerprint, 'pages_digest':json_digest(pages),
            'attempt_id':attribution.get('attempt_id'), 'prompt_version':attribution.get('prompt_version'),
            'created_at':utc_now()}
        stage = {'stage':attribution.get('review_stage', 'draft'), 'attempt_id':attribution.get('attempt_id'),
                 'prompt_version':attribution.get('prompt_version'),
                 'content_sha256':hashlib.sha256(json_text(content).encode()).hexdigest()}
        if attribution.get('response_schema_failed'):
            diagnostic.update(state='rejected', error_type='response_schema',
                error=attribution.get('error','Response schema rejected the structured draft')[:2000])
        denied = None
        capacity_denied = False
        with repository.database.transaction() as connection, repository.database.bind_reads(connection):
            saved = connection.execute('SELECT diagnostic_json FROM agent_analysis_requests WHERE case_id=? AND request_key=?', (case_id, payload['request_key'])).fetchone()
            if saved and saved['diagnostic_json']:
                diagnostic = read_json(saved['diagnostic_json'])
            try:
                repository.require_result_publication(case_id, connection)
                if (fingerprint != repository.context_fingerprint(case_id)
                        or connection.execute('SELECT status FROM cases WHERE id=?', (case_id,)).fetchone()[0] == 'stopped'):
                    raise ValueError('Case changed before private review evidence could be retained')
            except Exception as exc:
                denied = exc
            if payload.get('retain_diagnostics') and denied is None:
                stage['raw_retention'] = 'retained'
                stage['content'] = content
                if stage['stage'] == 'draft':
                    diagnostic['content'] = content  # Preserve the existing opt-in diagnostic projection.
            else:
                stage['raw_retention'] = 'withheld' if payload.get('retain_diagnostics') else 'not_requested'
            diagnostic.setdefault('stages', []).append(stage)
            raw = json_text(diagnostic)
            if len(raw.encode('utf-8')) + 8192 > DIAGNOSTIC_BYTES:
                stage.pop('content', None)
                stage['raw_retention'] = 'withheld_capacity'
                if stage['stage']=='draft':
                    diagnostic.pop('content', None)
                raw = json_text(diagnostic)
                capacity_denied = True
                if len(raw.encode('utf-8')) + 8192 > DIAGNOSTIC_BYTES:
                    raise ValueError('The private diagnostic exceeds its one MiB bound; no partial draft was saved')
            if 'content' in stage:
                try:
                    require_current_images(repository,case_id,images)
                    repository.require_result_publication(case_id, connection)
                    if (fingerprint != repository.context_fingerprint(case_id)
                            or connection.execute('SELECT status FROM cases WHERE id=?',(case_id,)).fetchone()[0]=='stopped'):
                        raise ValueError('Case changed before private review evidence could be retained')
                    from saqr.controls.provider_data import ProviderDataPermissions
                    # All source/context work and raw serialization precede this
                    # exact original-permit check, immediately before the write.
                    ProviderDataPermissions(repository).require_publication(case_id,model,attribution,
                        tasks={'commercial_review','commercial_extraction'})
                except Exception as exc:
                    denied = exc
                    stage.pop('content', None)
                    if stage['stage']=='draft':
                        diagnostic.pop('content', None)
                    stage['raw_retention'] = 'withheld'
                    raw = json_text(diagnostic)  # Only safe metadata/new hashes remain.
            connection.execute('UPDATE agent_analysis_requests SET diagnostic_json=? WHERE case_id=? AND request_key=?', (raw, case_id, payload['request_key']))
        if capacity_denied:
            raise ValueError('The private diagnostic exceeds its one MiB bound; only its safe hash was saved')
        if denied is not None:
            if attribution.get('response_schema_failed') and not attribution.get('publication_permission'):
                return  # No original proof: safe hash only, never guessed raw-retention authority.
            raise CommercialQuestionsWithheld('verification_unavailable',
                attempts=[{'attribution':attribution,'status':'succeeded'}]) from denied
    reading = None
    try:
        try:
            if payload.get('method', 'ai') == 'deterministic':
                if not images and document['filename'].lower().endswith('.txt'):
                    reading = read_rates(pages)
                offer = reading[0] if reading else extract_table_offer(pages)
                validate_sources(offer, pages)
                attribution = local_attribution
                if reading:
                    attribution = {**local_attribution, 'fact_method': RATE_METHOD,
                                   'label': 'Local rate and service extraction · review required'}
            else:
                offer, attribution = extract_offer(model,pages,case_id,requirements=requirements,
                    buyer_questions=[q['question'] for q in view['questions'] if q['status'] == 'open' and not q['supplier_id']],
                    buyer_instruction=payload.get('instruction',''), repository=repository, operation_key='commercial:'+payload['request_key'], retry_of=payload.get('retry_of'),
                    response_observer=retain_response,images=images)
        except CommercialQuestionsWithheld as exc:
            for attempt in exc.attempts:
                _record_model_call(repository, case_id, attempt['attribution'], attempt['status'],
                    'Question batch withheld' if attempt['status'] == 'failed' else None, model=model)
            raise
        except Exception as exc:
            attribution = getattr(exc, 'model_attribution', {}) or getattr(exc, 'attribution', {}) or local_attribution
            if not attribution:
                # Recover only an exact admitted operation, never a likely timestamp/text match.
                admitted = repository.database.fetch_one("SELECT id FROM model_calls WHERE origin='case_assistance' AND scope_key=? AND operation_key=?", (case_id,'commercial:'+payload['request_key']))
                attribution = {'attempt_id':admitted['id']} if admitted else {
                    'provider':type(model).__name__, 'model_id':getattr(model,'model_id','unknown'),
                    'agent':agent, 'not_sent':True, 'prompt_version':'commercial-extraction-v3-shared-pages'}
            _record_model_call(repository, case_id, attribution, 'failed', str(exc), model=model)
            raise
        financial_sources = repository.financial_source_contexts(case_id)
        if images:
            from saqr.language.extraction.commercial_images import IMAGE_HOLD
            if IMAGE_HOLD not in offer.unresolved:offer.unresolved.append(IMAGE_HOLD)
        body = {'offer':offer.model_dump(),'assessment':analyse_offer(offer,repository.evidence(case_id), financial_source_contexts=financial_sources, source_context=financial_sources.get(document['id'], {}), review_pages=pages)}
        if reading:
            body['rate_review'] = reading[1]
            # Only the initial reviews for the explicitly selected classroom
            # brief may offer the combined confirmation in Commercial chat.
            pair = re.fullmatch(r'(pair-[a-f0-9-]{36})-[01]', payload['request_key'])
            body['classroom_pair'] = bool(pair and repository.database.fetch_one(
                'SELECT 1 FROM sourcing_create_requests WHERE case_id=? AND request_key=?',
                (case_id, pair[1] + '-r6-case')))
        if not images and document['filename'].lower().endswith('.pdf') and payload.get('method') == 'deterministic':
            from saqr.language.extraction.pdf_quote import preview
            owner = repository.require_supplier(case_id,supplier_id)
            body['pdf_review'] = preview(offer,pages,owner['name'],document['extracted_text'])
            pair = re.fullmatch(r'(pair-[a-f0-9-]{36})-[01]',payload['request_key'])
            body['pdf_pair'] = bool(pair and repository.database.fetch_one(
                'SELECT 1 FROM sourcing_create_requests WHERE case_id=? AND request_key=?',
                (case_id,pair[1] + '-pdf-case')))
            # Saved-document comparisons have a fresh request key. Keep pdf_pair
            # exclusive to the original brief, but read both kinds of paired PDF.
            if pair and (schedule := read_trade(pages, owner['name'])):
                body['trade_review'] = schedule
        if images:
            body['visual_review']=attribution.get('visual_review') or {
                'status':'not_read','images':[image.metadata() for image in images],'readings':[],
                'notice':'Deterministic fallback does not interpret pixels. Review the selected complete original images manually; missing text is not proof that the original lacks a term.'}
        if any(p.get('reading',{}).get('method')=='local_ocr'
               or p.get('reading',{}).get('original_review_required') is True for p in pages):
            body['source_reading_notice']='This source has machine-read or unread image content. Complete the existing original-document and extracted-text review before relying on its money values; unclear text needs a readable successor source. Unread images are not proof that the original lacks information.'
            if any(p.get('reading',{}).get('alternate_readings') for p in pages):
                body['source_reading_notice']+=' OCR layout readings also disagree on some word regions. Inspect the original and alternative readings; no alternate figure is adopted automatically.'
        snapshot = quote_results.reading(body, pages, owner['name'] if body.get('pdf_review') else '',
                                         offer, document['sha256'])
        now, analysis_id = utc_now(),new_id('analysis')
        # Preserve the configured attempt separately from a local table fallback.
        if attribution.get('failed_attempt'):
            _record_model_call(repository, case_id, attribution['failed_attempt'], 'failed', attribution['failed_attempt']['error'], model=model)
        _record_model_call(repository, case_id, attribution,
            'fallback' if attribution['provider'] == 'deterministic_table_extraction' else 'succeeded', model=model)
        verification = attribution.get('question_review', {}).get('attribution')
        if verification:
            _record_model_call(repository, case_id, verification, 'succeeded', model=model)
        with repository.database.transaction() as connection, repository.database.bind_reads(connection):
            repository.require_result_publication(case_id, connection)
            # Bind both reviews in this transaction, before the final checks.
            body['nlp_snapshot'] = snapshot
            quote_results.bind_pair(repository, case_id, payload['request_key'], body, document,
                                    supplier_id, fingerprint, view)
            body_json, model_json = json_text(body), json_text(attribution)
            if (connection.execute('SELECT status FROM cases WHERE id=?',(case_id,)).fetchone()[0] == 'stopped'
                    or fingerprint != repository.context_fingerprint(case_id)
                    or financial_sources != repository.financial_source_contexts(case_id)):
                raise ValueError('Case changed during analysis. Run the agent with current inputs.')
            existing = connection.execute('SELECT * FROM agent_analyses WHERE case_id=? AND request_key=?',(case_id,payload['request_key'])).fetchone()
            from saqr.controls import provider_data
            from saqr.model_service.service import accounted_model

            def require_original_permits():
                require_current_images(repository,case_id,images)
                originals = [attribution] + ([verification] if verification else [])
                for original in originals:
                    provider_data.ProviderDataPermissions(repository).require_publication(case_id,model,original,
                        tasks={'commercial_extraction','commercial_review'})
                if accounted_model(model,repository).kind != 'live':
                    return
                ids = {original['publication_permission']['id'] for original in originals
                       if original.get('publication_permission')}
                if ids:
                    # Deep checks above own every permission/exemption. Under
                    # this same transaction, recheck all native deadlines once
                    # after the second proof's source/context work has finished.
                    permits = connection.execute('SELECT expires_at,revoked_at FROM provider_data_approvals '
                        f'WHERE case_id=? AND id IN ({",".join("?" for _ in ids)})', (case_id,*ids)).fetchall()
                    final_now = provider_data.datetime.now(provider_data.UTC)
                    if any(permit['revoked_at'] is not None
                           or provider_data.datetime.fromisoformat(permit['expires_at']) <= final_now for permit in permits):
                        raise PermissionError('An original model-processing permission expired or was revoked before publication')

            if existing:
                if capability_of(existing) != agent or existing['document_id'] != document['id'] or existing['supplier_id'] != supplier_id:
                    raise ValueError('Request key was already used for different agent inputs')
                require_original_permits()
                connection.execute("UPDATE agent_analysis_requests SET status='completed',updated_at=? WHERE case_id=? AND request_key=?", (now, case_id, payload['request_key']))
                return get_analysis(repository,case_id,existing['id'])
            require_original_permits()
            connection.execute('''INSERT INTO agent_analyses(id,case_id,agent,supplier_id,document_id,request_key,context_fingerprint,body_json,model_json,status,created_at,role_contract_version,capability)
            VALUES (?,?,?,?,?,?,?,?,?,'proposed',?,?,?)''',(analysis_id,case_id,OWNERS[agent],supplier_id,document['id'],payload['request_key'],fingerprint,body_json,model_json,now,VERSION,agent))
            connection.execute("UPDATE agent_analysis_requests SET status='completed',updated_at=? WHERE case_id=? AND request_key=?", (now, case_id, payload['request_key']))
            diagnostic = connection.execute('SELECT diagnostic_json FROM agent_analysis_requests WHERE case_id=? AND request_key=?', (case_id,payload['request_key'])).fetchone()
            if diagnostic and diagnostic['diagnostic_json']:
                saved = read_json(diagnostic['diagnostic_json'])
                if saved['state']=='rejected':
                    saved['fallback_analysis_id']=analysis_id
                else:
                    saved.update(state='validated_proposal', analysis_id=analysis_id)
                connection.execute('UPDATE agent_analysis_requests SET diagnostic_json=? WHERE case_id=? AND request_key=?', (json_text(saved),case_id,payload['request_key']))
            repository._audit(connection,case_id,ROLES[agent],'agent_document_analysed',{'analysis_id':analysis_id,'document_id':document['id'],'provider':attribution.get('provider')})
    except Exception as exc:
        row = repository.database.fetch_one('SELECT diagnostic_json FROM agent_analysis_requests WHERE case_id=? AND request_key=?', (case_id, payload['request_key']))
        if row and row['diagnostic_json']:
            diagnostic = read_json(row['diagnostic_json'])
            if isinstance(exc, CommercialQuestionsWithheld):
                diagnostic.update(state='withheld', reason=exc.reason, error_type='commercial_questions_withheld')
                diagnostic.setdefault('stages', []).extend(exc.stage_hashes)
            else:
                diagnostic.update(state='rejected', error_type=type(exc).__name__, error=str(exc)[:512],
                                  error_truncated=len(str(exc))>512)
            repository.database.execute('UPDATE agent_analysis_requests SET diagnostic_json=? WHERE case_id=? AND request_key=?', (json_text(diagnostic), case_id, payload['request_key']))
        repository.database.execute("UPDATE agent_analysis_requests SET status='failed',updated_at=? WHERE case_id=? AND request_key=? AND status='pending'", (utc_now(), case_id, payload['request_key']))
        # Validation errors can quote rejected private fields too. Recheck the
        # reader before returning those errors, just as for successful output.
        repository.require_result_read(case_id)
        raise
    if body.get('pdf_review') and payload['request_key'].startswith('pair-'):
        return get_analysis(repository, case_id, analysis_id, prime_pack=True)
    return get_analysis(repository, case_id, analysis_id)


def _record_model_call(repository, case_id, attribution, status, error=None, *, model=None):
    if model is not None:
        from saqr.model_service.service import accounted_model
        return accounted_model(model, repository).record_outcome(case_id, attribution, status, error)
    from saqr.storage.model_usage import record_outcome
    return record_outcome(repository, case_id, attribution, status, error)
