"""Deterministic supplier-discovery order. Receipts prove execution, never supplier truth."""
import re
import sqlite3
from time import monotonic
from saqr.storage.database import json_digest as digest, json_text, read_json, utc_now
from saqr.workflows.research_policy import source_check, claim_purpose, regulated_purpose

ORDER_VERSION = 'research-order-v2'
POOL_LIMIT = 8
REQUEST_FACTS_POLICY = 'request-candidate-v1'
SUPPLIER_QUESTION_POLICY = 'supplier-evidence-v1'
SUPPLIER_FOLLOW_UP = 'Ask the supplier to confirm.'


def request_facts_enabled(state):
    return state.get('request_facts_policy')==REQUEST_FACTS_POLICY


def supplier_questions_by_evidence(state):
    return (state.get('unified') or {}).get('authorization', {}).get('supplier_question_policy') == SUPPLIER_QUESTION_POLICY


def confirmed_request_facts(state):
    intake=state.get('intake') or {}
    text='\n'.join(m['text'] for m in state.get('conversation',[]) if m['role']=='buyer')
    facts=[]
    event = state.get('event') or {}
    event_date = event.get('date_passage') or event.get('date')
    details = list(intake.get('known_details', [])) if intake.get('goal') == state['goal'] else []
    if event_date:
        details.append({'role':'buyer_fact','label':'Event date','value':event_date,'passage':event_date})
    for detail in details:
        if detail.get('role','unclassified')=='unclassified' or detail['passage'] not in text or detail['value'] not in detail['passage']:
            raise ValueError('Review a fresh interpretation with quoted buyer facts and supplier requirements before Start')
        if detail['role']!='supplier_requirement':
            facts.append({**detail,'fact_ref':'fact_'+digest(detail)[:20],
                'origin':'confirmed_buying_request','value_state':'unknown' if detail['role']=='buyer_unknown' else 'provided'})
    return facts


class SourceAccessRequired(ValueError):
    """A known website still needs a reviewed public-source admission."""


class EvidenceRuleError(ValueError):
    """A received proposal cited known sources in an unsupported evidence role."""
    def __init__(self, issues):
        super().__init__('Supported coverage requires eligible current source evidence')
        self.issues = issues


def applies(state):
    return state.get('mode', 'suppliers') == 'suppliers'


def conditions(repository, case_id, state):
    items = [{'key': 'goal', 'text': state['goal'], 'buyer_passage': state['goal']}]
    if state.get('target_supplier_count') is not None:items.append({'key':'supplier_target','text':f"At least {state['target_supplier_count']} distinct supplier options",'count':state['target_supplier_count']})
    if state.get('specific_purchase'):items.append({'key':'purchase','text':'Purchasing need: '+state['specific_purchase'],'buyer_passage':state['specific_purchase']})
    if state.get('location'):items.append({'key':'area','text':'Service area: '+state['location'],'buyer_passage':state['location']})
    for r in repository.requirement_versions(case_id)[-1]['requirements']:
        items.append({'key':'req:'+r['key'],'text':r.get('label') or r['key'],'mandatory':bool(r.get('mandatory')),
            **({'expected':r['value'], 'unit':r.get('unit'), 'operator':r.get('operator','equals'),
                'value_type':r.get('value_type'), 'tolerance':r.get('tolerance'),
                'valid_until':r.get('valid_until')} if state.get('unified') and 'value' in r else {}),
            **({'currency':r.get('currency')} if state.get('unified') and r.get('value_type')=='money' and 'value' in r else {})})
    intake=state.get('intake') or {}
    # A direct goal edit must not inherit assertions from a different interpretation.
    if intake.get('goal')==state['goal']:
        for detail in intake.get('known_details',[]):
            if request_facts_enabled(state) and detail['role']!='supplier_requirement':continue
            items.append({'key':'detail:'+digest(detail)[:20],'text':detail['label']+': '+detail['value'],'buyer_passage':detail['passage']})
    from saqr.contracts.research import MAX_RESEARCH_CONDITIONS
    if len(items)>MAX_RESEARCH_CONDITIONS:raise ValueError('Research conditions exceed the bounded native brief envelope; saved requirements remain unchanged.')
    return items


def scope_hash(repository, case_id, state):
    case=repository.require_case(case_id)
    return digest({'case':case_id,'requirement_version':case['active_requirement_version'],
        'actor':state.get('directory_actor_id'),'data_class':case['data_label'],
        **{k:state.get(k) for k in ('goal','location','mode','category_group','specific_purchase','language','target_supplier_count')},
        'conditions':state.get('research_conditions',[]),'order_version':ORDER_VERSION,
        **({'request_facts_policy':state['request_facts_policy'],'confirmed_request_facts':state['confirmed_request_facts']} if request_facts_enabled(state) else {}),
        **({'source_mode':state['source_mode'],'authorization':state['unified']['authorization']} if state.get('unified') else {})})


def binding(database, state, connection=None):
    rows=connection.execute('SELECT pool,revision FROM research_corpus_revisions').fetchall() if connection else database.fetch_all('SELECT pool,revision FROM research_corpus_revisions')
    from saqr.storage.supplier_index import SupplierIndex
    from saqr.storage.vector_index import binding as retrieval_binding
    return {'retrieval':retrieval_binding(database,connection),'scope_hash':(state.get('order') or {}).get('confirmed_scope_hash'),
        'revisions':{r['pool']:r['revision'] for r in rows},
        'configuration':SupplierIndex(database).configuration(connection)[0],
        'source_policy':(state.get('source_policy') or {}).get('digest'),'version':ORDER_VERSION,
        **({'matching_policy':'meaningful-native-service-clues-v4-evidence-roles',
            'requirement_screening':'requirement-screen-v1'} if state.get('unified') else {})}


def receipt(database, case_id, state, connection=None):
    order=state.get('order') or {};ident=order.get('retrieval_action_id')
    if order.get('confirmed') is not True:return None
    sql="SELECT * FROM research_actions WHERE id=? AND case_id=? AND kind='search' AND status='completed'"
    row=connection.execute(sql,(ident,case_id)).fetchone() if connection else database.fetch_one(sql,(ident,case_id))
    if not row:return None
    result=read_json(row['result_json'],{}).get('retrieval')
    if not result or result.get('context_binding')!=binding(database,state,connection):return None
    if read_json(row['input_json'],{}).get('scope_hash')!=order.get('confirmed_scope_hash'):return None
    if result.get('exploratory') or row['request_key']!=order.get('investigation_key'):return None
    if state.get('unified'):
        from saqr.workflows.research_requirements import enabled, current, POLICY
        screen=result.get('requirement_screening') or {}
        if not enabled(state) or screen.get('policy_version')!=POLICY:return None
        if screen.get('requirement_version')!=state['requirement_version'] or screen.get('confirmed_scope_hash')!=order.get('confirmed_scope_hash'):return None
        if screen.get('status')=='complete' and not current(screen):return None
    return result


def source_fingerprint(state):
    return digest([{**{k:s.get(k) for k in ('id','content_hash','directory_binding','retrieved_at','expired','type','valid_until')},
                    **({'quotation_origin':s['quotation_origin']} if s.get('quotation_origin') else {})} for s in state.get('sources',[])])


def condition_source_check(state,condition,source):
    key=condition['key'];purpose=claim_purpose(state,key.removeprefix('req:'),condition['text'])
    if state.get('unified') and source.get('source_family')=='directory' and (key in {'purchase','area'} or key.startswith(('req:','detail:'))):
        return {'status':'lead_only','reason':'Directory category or address is a starting clue, not company-specific condition evidence'}
    return source_check(source,purpose)


def condition_evidence(state, sources):
    """Compact, deterministic projection of the same rules used at acceptance."""
    groups={}
    for condition in state.get('research_conditions',[]):
        checks=tuple((s['id'],condition_source_check(state,condition,s)['status']) for s in sources)
        group=groups.setdefault(checks,{'request_keys':[], 'eligible_source_ids':[],
            'lead_only_source_ids':[], 'other_source_states':[]})
        if not group['request_keys']:
            for ident,status in checks:
                if status=='usable':group['eligible_source_ids'].append(ident)
                elif status=='lead_only':group['lead_only_source_ids'].append(ident)
                else:group['other_source_states'].append({'source_id':ident,'state':status})
        group['request_keys'].append(condition['key'])
    return list(groups.values())


def assessment_current(state):
    a=state.get('retrieval_assessment')
    if not (a and state.get('assessment_source_hash')==source_fingerprint(state)
            and a['retrieval_action_id']==(state.get('order') or {}).get('retrieval_action_id')):return False
    sources={s['id']:s for s in state.get('sources',[])}
    expected={c['key']:c for c in state.get('research_conditions',[])}
    # Time can invalidate a condition without changing the source bytes or corpus.
    for c in a['conditions']:
        if c['request_key'] not in expected:return False
        if state.get('unified') and c['request_key']=='goal':continue
        purpose=claim_purpose(state,c['request_key'].removeprefix('req:'),expected[c['request_key']]['text'])
        if c['status']=='supported' and (not c['source_refs'] or any(
                condition_source_check(state,expected[c['request_key']],sources.get(ref,{}))['status']!='usable' for ref in c['source_refs'])):return False
    return True


def condition_keys(state,key):
    bare=key.removeprefix('req:')
    native={c['key'] for c in state.get('research_conditions',[])}
    return {key,bare} if bare==key or bare not in native else {key}


def supplier_questions_linked(state,condition):
    keys=condition_keys(state,condition['request_key'])
    candidates=state.get('candidates',[])
    return bool(candidates) and all(any(q.get('requirement_key') in keys for q in candidate.get('questions',[]))
                                    for candidate in candidates)


def aggregate_goal(state, conditions):
    """The overall row summarizes tracked conditions; a model cannot certify it."""
    expected={c['key'] for c in state.get('research_conditions',[]) if c['key']!='goal'}
    children=[c for c in conditions if c['request_key'] in expected]
    supported=sum(c['status']=='supported' for c in children)
    unresolved=[c for c in children if c['status']!='supported']
    choice=next((c for status in ('conflict','outside_scope','missing','stale','needs_supplier')
        for c in unresolved if c['status']==status),None)
    complete=bool(expected) and len(children)==len(expected)
    status=choice['status'] if complete and choice else 'supported' if complete and not unresolved else 'missing'
    return {'request_key':'goal','area':next((c['area'] for c in conditions if c['request_key']=='goal'),
            next(iter(state.get('plan',[])),'Overall coverage')),'status':status,'source_refs':[],
        'gap_owner':choice['gap_owner'] if complete and choice else 'none' if status=='supported' else 'public_source',
        'reason':f'{supported} of {len(expected)} tracked conditions have current support. '
            +('All tracked conditions are supported; final review and qualification remain separate.' if status=='supported'
              else 'The overall request remains incomplete; individual gaps are listed below.')}


def complete_supplier_questions(state, conditions):
    """Prepare missing drafts from the confirmed brief; never answer or send them."""
    from saqr.workflows.research_requirements import identity_matches

    expected={c['key']:c for c in state['research_conditions']}
    by_evidence = supplier_questions_by_evidence(state)
    sources = {source['id']: source for source in state.get('sources', [])}
    for candidate in state.get('candidates',[]):
        questions=candidate.setdefault('questions',[])
        own_refs = {candidate['source_id'], *(claim['source_id'] for claim in candidate.get('claims', []))} if by_evidence else set()
        for assessment in conditions:
            key = assessment['request_key']
            if key == 'goal':
                continue
            condition = expected[key]
            needs_question = assessment['status'] == 'needs_supplier'
            if by_evidence and assessment['status'] == 'supported' and key.startswith(('req:', 'detail:')):
                purpose = claim_purpose(state, key.removeprefix('req:'), condition['text'])
                if not regulated_purpose(purpose):
                    needs_question = not any(
                        ref in own_refs and ref in sources and company_key(sources[ref])
                        and identity_matches(sources[ref], candidate)
                        and condition_source_check(state, condition, sources[ref])['status'] == 'usable'
                        for ref in assessment['source_refs'])
            if not needs_question:
                continue
            keys=condition_keys(state,key)
            if any(q.get('requirement_key') in keys for q in questions):continue
            label=condition['text'];value=condition.get('expected')
            monetary=condition.get('value_type')=='money'
            if value is not None and (monetary or str(value).casefold() not in label.casefold()):
                currency=(condition.get('currency') or 'currency unknown')+' ' if monetary else ''
                unit=(' / ' if monetary else ' ')+condition['unit'] if condition.get('unit') else ''
                comparison={'gte':'at least ','lte':'at most ','equals':'exactly ','contains':'contains ','true':'required '}.get(condition.get('operator'),'')
                label+=' ('+comparison+currency+str(value)+unit
                if condition.get('tolerance') is not None:label+='; absolute tolerance '+str(condition['tolerance'])+('' if monetary else unit)
                label+=')'
            question=(f'Can you confirm {label} for the requested purchase?' if by_evidence
                      else f'Can you confirm this requirement for the requested event: {label}?')
            if len(question)>600:
                # Link the complete native condition rather than slicing away
                # its constraints. It remains fully visible in the request.
                question=f'Can you confirm the full condition "{condition["text"]}" ({key}) in the confirmed request, including every stated value, unit, qualifier, dependency and exclusion?'
            questions.append({'question':question,
                'reason':'Unconfirmed requirement; draft prepared from the confirmed buying request.',
                'requirement_key':key})
        from saqr.contracts.research import MAX_RESEARCH_CONDITIONS
        if len(questions)>MAX_RESEARCH_CONDITIONS or any(len(q['question'])>600 for q in questions):
            raise ValueError('The complete supplier question pack exceeds its bound; narrow the request without dropping questions')


def execution_guard(repository, case_id, state, kind, connection=None):
    if not applies(state) or (state.get('pending') or {}).get('action')=='intake':return
    order=state.get('order') or {}
    if order.get('version')!=ORDER_VERSION:raise ValueError('Research order changed. Confirm a new investigation; earlier usage is retained.')
    if order.get('confirmed_scope_hash')!=scope_hash(repository,case_id,state):raise ValueError('Confirmed research scope changed; start a newly reviewed investigation')
    if state.get('unified'):
        if repository.require_case(case_id)['data_label']!='development_fixture' and not request_facts_enabled(state):
            raise ValueError('Confirm a fresh investigation under the supplier-correction and buyer-fact policy; earlier history and usage remain saved')
        from saqr.workflows.research_requirements import enabled
        if not enabled(state):raise ValueError('Confirm a fresh investigation under the current requirement-screening policy; earlier history and usage remain saved')
        from saqr.workflows.research_methods import report_review_enabled
        if not report_review_enabled(state):raise ValueError('Confirm a fresh investigation under the complete report-review policy; earlier history and usage remain saved')
    if kind=='search':return
    if order.get('confirmed') is not True:raise ValueError('Confirm the research goal before discovery planning')
    if not receipt(repository.database,case_id,state,connection):raise ValueError('Local search is missing or changed. Explicitly resume to search again.')
    if kind in {'read','map'}:
        if state.get('unified'):raise ValueError('Unified current-site reads must use the authorized finite collection ledger')
        current=receipt(repository.database,case_id,state,connection)
        if current['pools']['public_index']['status'] not in {'results','zero'}:raise ValueError('Complete an in-scope permitted public-index lookup before supplier-discovery website inspection')
        if not assessment_current(state) or state['retrieval_assessment']['next_step']!='inspect_current':raise ValueError('Website inspection needs a current, receipt-linked coverage decision')
        if not any(c['status'] in {'missing','stale','conflict'} and c['gap_owner']=='public_source' for c in state['retrieval_assessment']['conditions']):raise ValueError('Website inspection needs a recorded public evidence question')


def ready(state):
    if not applies(state):return True
    if state.get('unified'):
        from saqr.workflows.research_requirements import enabled, current
        if not enabled(state) or not current(state.get('report_retrieval',{}).get('requirement_screening')):return False
    order=state.get('order') or {}
    return bool(order.get('version')==ORDER_VERSION and order.get('confirmed') is True and order.get('receipt_current') is True
        and assessment_current(state) and order.get('public_search_completed') is True
        and (not state.get('unified') or any(c['request_key']!='goal' for c in state['retrieval_assessment']['conditions']))
        and all(c['status']=='supported' or c['status']=='needs_supplier' and supplier_questions_linked(state,c)
                for c in state['retrieval_assessment']['conditions'] if not (state.get('unified') and c['request_key']=='goal')))


def company_key(source):
    from saqr.storage.repository import normalize_identity,supplier_website
    name=source.get('supplier_name');website=supplier_website(source.get('supplier_website'))
    return digest([normalize_identity(name),website]) if name and website else None


def company_keys(sources):
    """Keep ambiguous names on a shared website inspectable, outside confirmed counts."""
    from saqr.storage.repository import supplier_website
    groups={}
    for source in sources:
        key=company_key(source)
        if key:groups.setdefault(supplier_website(source.get('supplier_website')),set()).add(key)
    return {next(iter(keys)) for keys in groups.values() if len(keys)==1}


def pool_result(sources, query, revision, *, status=None, reason='', limit=POOL_LIMIT):
    refs=[{'source_id':s.get('directory_record_id') or s.get('index_document_id') or s.get('id') or 'result_'+digest([s.get('url'),s.get('text')])[:24],
        'content_hash':s.get('content_hash') or s.get('index_content_hash') or digest(s.get('text','')),
        'bm25_rank':s.get('bm25_rank'),'supplier_ref':company_key(s),'source_date':s.get('retrieved_at')} for s in sources]
    identified=company_keys(sources)
    return {'status':status or ('results' if sources else 'zero'),'query':query,
        'terms':list(dict.fromkeys(re.findall(r'[^\W_]{3,}',query.casefold())))[:32],'revision':revision,
        'result_refs':refs,'records_returned':len(refs),'known_suppliers':len(identified),
        'unknown_identity_records':sum(r['supplier_ref'] not in identified for r in refs),'limit':limit,
        'cutoff':len(sources)>=limit,'reason':reason}


def has_search_terms(query):
    return bool(re.search(r'[^\W_]{3,}',query))


def local_search(flow, case_id, state, query, *, exploratory=False, reranking_work=None):
    if state.get('unified'):
        from saqr.workflows.unified_retrieval import search
        return search(flow,case_id,state,query,exploratory=exploratory,reranking_work=reranking_work)
    from saqr.workflows.research_methods import prepare_records, directory_scope
    from saqr.storage.directory import InternalDirectory
    from saqr.integrations.search.replay import DisabledSearchAdapter,ReplaySearchAdapter
    from saqr.storage.vector_index import configuration
    from saqr.workflows.hybrid_retrieval import HybridRetrieval
    from saqr.model_service.embeddings import EncoderUnavailable
    begin=monotonic();stamp=utc_now();db=flow.database
    with db.read_snapshot():
        context=binding(db,state);case=flow.repository.require_case(case_id);actor=state.get('directory_actor_id')
        if actor and case_id not in InternalDirectory(db,actor)._case_ids(actor,operate=True):raise PermissionError('Research operator access changed')
        saved,_=prepare_records(flow.repository,case_id,query,actor,scope=directory_scope(case,state),include_directory=False)
        _,control=configuration(db)
        common=control.mode!='bm25' or control.context_policy=='retrieval_windows'
        depth=control.candidate_depth if common or control.reranking.mode!='off' else POOL_LIMIT
        directory=InternalDirectory(db,actor)
        internal=directory.research_sources(case_id,query,limit=depth,**directory_scope(case,state)) if actor else []
        from saqr.storage.supplier_index import SupplierIndex
        _,index_control=SupplierIndex(db).configuration()
        reviewed_scope=(index_control.category,index_control.area,index_control.language)
        actual_scope=directory_scope(case,state)
        supported=(actual_scope['category'],actual_scope['area'],state.get('language') or case['language'])==reviewed_scope
        hybrid=HybridRetrieval(db,control,fixture=case['data_label']=='development_fixture',encoder=getattr(flow,'embedding_encoder',None),scope_supported=supported)
        internal_channel=None
        if actor and has_search_terms(query):
            internal,internal_channel=hybrid.pool('internal_directory',query,internal,lambda:directory.research_inventory(case_id=case_id,fixture=case['data_label']=='development_fixture',category=directory_scope(case,state)['category'],area=directory_scope(case,state)['area']))
        revisions=context['revisions'];has_terms=bool(re.search(r'[^\W_]{3,}',query))
        pools={'saved_case':pool_result(saved,query,revisions['saved_case'],limit=22),
            'internal_directory':pool_result(internal,query,revisions['internal_directory'],status='denied' if not actor else 'blocked' if not has_terms else None,reason='No active directory operator' if not actor else 'No searchable terms' if not has_terms else '')}
        external={'sources':[],'links':[],'credits':0};status=None;reason=''
        fixture=bool(getattr(flow.search,'fixture',False)) or isinstance(flow.search,ReplaySearchAdapter)
        if isinstance(flow.search,DisabledSearchAdapter):status,reason='disabled','Public supplier index is disabled; no public search ran.'
        elif fixture!=(case['data_label']=='development_fixture'):status,reason='denied','Public index data class does not match this case.'
        elif not has_terms:status,reason='blocked','No searchable query terms.'
        else:
            try:
                options={'limit':depth,'full_text':common and control.mode!='hybrid_shadow'} if hasattr(flow.search,'inventory') else {}
                external=flow.search.execute('search',query=query,case_id=case_id,**options)
                status=external.get('search_status')
                reason=external.get('notice','')
            except (ValueError,PermissionError,sqlite3.Error) as exc:
                status,reason='failed','Public index lookup failed: '+type(exc).__name__
        public=external.get('sources',[])[:depth]
        public_channel=None
        if status and status not in {'results','zero'}:public=[]
        else:
            def inventory():
                if not hasattr(flow.search,'inventory'):raise EncoderUnavailable('This offline adapter has no native vector inventory')
                return flow.search.inventory()
            public,public_channel=hybrid.pool('public_index',query,public,inventory)
        reranked=hybrid.rerank_pools(query,[('internal_directory',internal,internal_channel),('public_index',public,public_channel)],
            work=reranking_work,scorer=getattr(flow,'reranker',None))
        (_,internal,internal_channel),(_,public,public_channel)=reranked
        pools['public_index']=pool_result(public,query,revisions['public_index'],status=status,reason=reason)
        pools['internal_directory']['retrieval']=internal_channel
        # Internal receipt must describe the final selected records, not the deeper candidate list.
        pools['internal_directory'].update(pool_result(internal,query,revisions['internal_directory'],status=pools['internal_directory']['status'],reason=pools['internal_directory']['reason']))
        pools['public_index']['retrieval']=public_channel
        # Preserve all bounded hits in the receipt; select a separate six-source tool context.
        selected=internal[:max(3,6-len(public))];selected+=public[:6-len(selected)]
        if not selected:selected=saved[:6]
        r={'context_binding':context,'started_at':stamp,'completed_at':utc_now(),'duration_ms':round((monotonic()-begin)*1000,3),
            'pools':pools,'exploratory':exploratory,'context_selection':[s.get('directory_record_id') or s.get('index_document_id') or s.get('id') or 'result_'+digest([s.get('url'),s.get('text')])[:24] for s in selected],
            'context_limit':6,'known_suppliers':len(company_keys([*saved,*internal,*public])),
            'collection_return':digest(collection_links(db,case_id,state)),
            'limitation':'Counts describe permitted bounded retrieval, not market completeness. Unknown identities are not merged.'}
        from saqr.contracts.research import RetrievalReceipt
        r=RetrievalReceipt.model_validate(r).model_dump()
        return {**external,'sources':selected,'retrieval':r,'credits':0,'notice':reason or 'Local searches saved; coverage still needs assessment.'}


def apply_assessment(repository, case_id, state, decision):
    if not applies(state):return
    a=decision.retrieval_assessment
    if a is None:
        if decision.action in {'search','clarify'}:return
        raise ValueError('Provide a receipt-linked assessment of every confirmed research condition')
    if a.retrieval_action_id!=(state.get('order') or {}).get('retrieval_action_id'):raise ValueError('Coverage references a different search receipt')
    expected={c['key']:c for c in state['research_conditions']}
    if len(a.conditions)!=len(expected) or {c.request_key for c in a.conditions}!=set(expected):raise ValueError('Coverage must preserve every confirmed research condition exactly once')
    sources={s['id']:s for s in state['sources']}
    mapping={'search_more':{'search'},'inspect_current':{'read','map'},'clarify_buyer':{'clarify'},'supplier_questions':{'finish'},'collection_gap':{'finish'},'review_findings':{'finish'},'partial':{'finish'}}
    if decision.action not in mapping[a.next_step]:raise ValueError('Research action does not match the coverage decision')
    evidence_issues=[]
    for c in a.conditions:
        if c.area not in state['plan'] or not set(c.source_refs)<=set(sources):raise ValueError('Coverage needs a current plan area and source references')
        if state.get('unified') and c.request_key=='goal':continue
        if request_facts_enabled(state) and c.request_key=='supplier_target' and (c.status=='needs_supplier' or c.gap_owner!=('none' if c.status=='supported' else 'public_source')):
            raise ValueError('The supplier-count target is research coverage, not a supplier-only question; an unresolved target belongs to public_source')
        purpose=claim_purpose(state,c.request_key.removeprefix('req:'),expected[c.request_key]['text'])
        if c.status=='supported':
            if c.gap_owner!='none' or not c.source_refs:raise ValueError('Supported coverage requires eligible current source evidence')
            rejected=[r for r in c.source_refs if condition_source_check(state,expected[c.request_key],sources[r])['status']!='usable']
            if rejected:evidence_issues.append({'request_key':c.request_key,'rejected_source_ids':rejected})
        elif c.status=='needs_supplier':
            if c.gap_owner!='supplier' or regulated_purpose(purpose):raise ValueError('Supplier-only gaps cannot replace required authority evidence')
            if not state.get('unified') and decision.outcome=='ready_for_qualification' and decision.action=='finish' and not supplier_questions_linked(state,c.model_dump()):
                raise ValueError('Every candidate needs a saved condition-linked supplier question for each supplier-only gap')
        elif c.gap_owner=='none':raise ValueError('Unresolved coverage needs a named gap owner')
    if evidence_issues:raise EvidenceRuleError(evidence_issues)
    if a.next_step=='inspect_current' and not any(c.gap_owner=='public_source' and c.status in {'missing','stale','conflict'} for c in a.conditions):raise ValueError('Current-site reading needs a public evidence gap')
    if a.next_step=='clarify_buyer' and not any(c.gap_owner=='buyer' for c in a.conditions):raise ValueError('Buyer clarification needs a buyer-owned gap')
    if a.next_step=='supplier_questions' and not any(c.status=='needs_supplier' for c in a.conditions):raise ValueError('Supplier questions need a supplier-only gap')
    if a.next_step in {'collection_gap','partial'} and decision.outcome in {'ready_for_qualification','answer_ready'}:raise ValueError('Partial coverage cannot claim readiness')
    assessed=a.model_dump()
    if state.get('unified'):
        complete_supplier_questions(state,assessed['conditions'])
        goal=aggregate_goal(state,assessed['conditions'])
        assessed['conditions']=[goal if c['request_key']=='goal' else c for c in assessed['conditions']]
    state['retrieval_assessment']=assessed;state['assessment_source_hash']=source_fingerprint(state)
    if request_facts_enabled(state):
        from saqr.workflows.research_privacy import public_source
        selected=[s for s in state['sources'] if s['id'] in state.get('selected_source_ids',[]) and public_source(s)]
        state['assessment_basis']={'origin':'native_selected_public_source_eligibility',
            'source_ids':[s['id'] for s in selected],'conditions':condition_evidence(state,selected),
            'limitation':'Eligibility of exactly these selected public sources is not textual support or market coverage.'}
    state['order']['coverage_hash']=digest([assessed,state['assessment_source_hash']])
    state['coverage']=[]
    for area in state['plan']:
        group=[c for c in assessed['conditions'] if c['area']==area]
        if not group:raise ValueError('Every plan area needs an assessed condition')
        refs=list(dict.fromkeys(r for c in group for r in c['source_refs']))
        if len(refs)>8:raise ValueError('Coverage references exceed the bounded area limit')
        status='open' if any(c['status'] not in {'supported','needs_supplier'} for c in group) else 'needs_supplier' if any(c['status']=='needs_supplier' for c in group) else 'investigated'
        state['coverage'].append({'area':area,'status':status,'source_ids':refs,'requirement_keys':[c['request_key'][4:] for c in group if c['request_key'].startswith('req:')]})
    state['order']['stage']={'inspect_current':'inspect_current','collection_gap':'collection_gap','supplier_questions':'supplier_questions','clarify_buyer':'needs_detail','review_findings':'review','partial':'partial','search_more':'search_local'}[a.next_step]
    if a.next_step=='collection_gap':
        gaps=[c for c in assessed['conditions'] if c['gap_owner']=='public_source' and c['status'] in {'missing','stale','conflict'} and not (state.get('unified') and c['request_key']=='goal')]
        public=(receipt(repository.database,case_id,state) or {}).get('pools',{}).get('public_index',{})
        if not gaps or public.get('status') not in {'zero','results'}:raise ValueError('Collection requires an actual public coverage gap, not a disabled or failed search')
        state['collection_gaps']=[{'id':'gap_'+digest([state['order']['confirmed_scope_hash'],c['request_key']])[:24],
            'request_key':c['request_key'],'reason':c['reason'],'coverage_hash':state['order']['coverage_hash']} for c in gaps]
    else:state['collection_gaps']=[]


def authorize_collection(flow,case_id,payload,actor):
    """Explicit operator entry point; the research planner/worker never calls this."""
    from saqr.storage.directory import InternalDirectory
    from saqr.controls.access import ROLE_PERMISSIONS
    from saqr.workflows.supplier_collection import SupplierCollection
    from saqr.storage.supplier_index import SupplierIndex
    from saqr.storage.repository import new_id
    db=flow.database
    with db.transaction() as connection:
        directory=InternalDirectory(db,actor)
        roles=connection.execute("SELECT r.role FROM workspace_roles r JOIN principals p ON p.id=r.principal_id WHERE p.id=? AND p.status='active'",(actor,)).fetchall()
        if not any('collection:operate' in ROLE_PERMISSIONS[r['role']] for r in roles) or case_id not in directory._case_ids(actor,operate=True):raise PermissionError('Collection authorization needs Operator responsibility and case access')
        row=connection.execute('SELECT * FROM market_research WHERE case_id=?',(case_id,)).fetchone()
        if not row:raise ValueError('No current research collection gap')
        state=read_json(row['state_json']);case=flow.repository.require_case(case_id)
        if case['status']=='stopped' or row['requirement_version']!=case['active_requirement_version']:raise ValueError('Research brief or case changed')
        if row['status'] in {'running','queued'} or row['lease_until'] and row['lease_until']>utc_now():raise ValueError('Pause research and wait for its current action before collection review')
        if not applies(state) or not assessment_current(state):raise ValueError('Review a current supplier-discovery coverage gap first')
        execution_guard(flow.repository,case_id,state,'authorize',connection)
        if payload.expected_coverage_hash!=state['order'].get('coverage_hash'):raise ValueError('Coverage changed; review the current gap')
        gap=next((g for g in state.get('collection_gaps',[]) if g['id']==payload.gap_key),None)
        if not gap:raise ValueError('Collection must address a current public-information gap')
        job=payload.job
        if job.archive_manifest:raise ValueError('Case-linked discovery never accepts manually chosen archive files')
        if job.fixture!=(case['data_label']=='development_fixture'):raise ValueError('Collection data class does not match the case')
        index=SupplierIndex(db);config_id,config=index.configuration(connection)
        purchase=' '.join((state.get('specific_purchase') or '').casefold().split())
        if purchase!=' '.join(config.purchase.casefold().split()):raise ValueError('Confirm the canonical purchasing need covered by this recipe before collection; the detailed goal stays separate')
        scope=state.get('category_group') or case['category'],state.get('location') or case['jurisdiction']
        if scope!=(config.category,config.area) or state.get('language',case['language'])!=config.language:raise ValueError('Collection recipe is outside this confirmed research scope')
        # Only the public recipe/limits enter collection. Case scope and gap text stay here.
        result=SupplierCollection(db).start(job.model_dump(),actor=actor,connection=connection)
        if result['config_id']!=config_id or result['source_version']!=index.profile(job.source_id,connection).version:raise ValueError('Job belongs to an older source/configuration; review a new authorization key')
        existing=connection.execute('SELECT * FROM research_collection_links WHERE case_id=? AND investigation_key=? AND gap_key=? AND authorization_request_key=?',(case_id,state['order']['investigation_key'],gap['id'],job.request_key)).fetchone()
        if existing and (existing['coverage_hash']!=payload.expected_coverage_hash or existing['job_id']!=result['id']):raise ValueError('Authorization key belongs to different reviewed work')
        if not existing:
            connection.execute('INSERT INTO research_collection_links VALUES (?,?,?,?,?,?,?,?,?,?,?)',(new_id('research_collection'),case_id,state['order']['investigation_key'],gap['id'],job.request_key,state['order']['confirmed_scope_hash'],payload.expected_coverage_hash,config_id,actor,result['id'],utc_now()))
        return {'job_id':result['id'],'status':result['status'],'notice':'Separate finite job authorized. Explicitly refresh/resume research after useful publication; search and review remain required.'}


def collection_links(database,case_id,state):
    rows=database.fetch_all('''SELECT l.job_id,l.gap_key,l.scope_hash,l.config_id,j.status,j.reason,j.usage_json,j.updated_at
        FROM research_collection_links l JOIN index_jobs j ON j.id=l.job_id
        WHERE l.case_id=? AND l.investigation_key=? ORDER BY l.created_at''',(case_id,(state.get('order') or {}).get('investigation_key','')))
    return [{**{k:v for k,v in row.items() if k!='usage_json'},'usage':read_json(row['usage_json'])} for row in rows]
