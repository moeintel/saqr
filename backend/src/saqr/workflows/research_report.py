"""Five-part local report assembly. Private facts never need external synthesis."""
from urllib.parse import urlsplit
import sqlite3
from copy import deepcopy
from saqr.storage.database import json_digest, utc_now, read_json
from saqr.workflows.research_privacy import public_source
from saqr.workflows.research_methods import review_is_current,review_fingerprint,company_website,report_review_enabled
from saqr.workflows.research_order import assessment_current,aggregate_goal,complete_supplier_questions
from saqr.workflows import research_requirements as screening
from saqr.workflows.research_event import follow_up as event_follow_up


def public_collection(row,database=None):
    """Display effective authority separately from immutable historical ceilings."""
    state=row['state'];auth=state['unified']['authorization']
    result={'status':'disabled','attempts_remaining':0,'bytes_remaining':0,
        'reason':'Fresh public collection is disabled for this saved-source run.'}
    if state['source_mode'] not in {'all','public'} or not auth.get('automatic_public'):return result
    if row['status'] not in {'queued','running'} or state['deadline']<=utc_now():
        return {**result,'status':'not_active','reason':'This run is no longer collecting. Earlier allowances and usage remain in its history.'}
    if database is None:return {**result,'status':'unavailable','reason':'Current collection authority has not been checked.'}
    try:
        from saqr.workflows.research_authorization import guard
        from saqr.storage.supplier_index import SupplierIndex
        guard(database,row['case_id'],state['unified']['authorization_hash'],auth['config_id'],'public_index')
        _,config=SupplierIndex(database).configuration()
        profile=next((p for p in config.sources if p.kind=='automatic_wider_web' and p.permission=='permitted'
            and p.fixture==auth['fixture'] and (p.category,p.area,p.language)==(config.category,config.area,config.language)),None)
        if (not config.automatic_discovery.enabled or profile is None
                or (not auth['fixture'] and not (config.enabled and config.collection and config.live_approved))
                or tuple(auth['scope'])!=(config.category,config.purchase,config.area,config.language)):
            return {**result,'status':'unavailable','reason':'Fresh collection is outside the current enabled source scope.'}
        window=[read_json(r['usage_json']) for r in database.fetch_all(
            "SELECT usage_json FROM index_jobs WHERE budget_window=? AND json_extract(input_json,'$.fixture')=?",(config.budget_window,int(auth['fixture'])))]
        current=[read_json(r['usage_json']) for r in database.fetch_all('''SELECT DISTINCT j.id,j.usage_json FROM index_jobs j
            JOIN research_collection_links l ON l.job_id=j.id WHERE l.case_id=? AND l.coverage_hash=?''',
            (row['case_id'],state['unified']['authorization_hash']))]
        used_bytes=lambda values:sum(v.get('bytes',0)+v.get('reserved_bytes',0) for v in values)
        attempts=max(0,min(auth['http_attempts']-sum(v['requests'] for v in current),config.window_requests-sum(v['requests'] for v in window)))
        remaining_bytes=max(0,min(auth['http_bytes']-used_bytes(current),config.window_bytes-used_bytes(window)))
        if attempts==0 or remaining_bytes==0:return {**result,'status':'exhausted','reason':'The remaining public collection allowance is exhausted; earlier and uncertain usage stays counted.'}
        return {'status':'bounded','attempts_remaining':attempts,'bytes_remaining':remaining_bytes,
            'reason':'Upper bounds within the original run; each page still needs current source permission and budget admission.'}
    except (ValueError,PermissionError,KeyError,TypeError,sqlite3.Error):
        return {**result,'status':'unavailable','reason':'Current collection authority changed; review is required before further collection.'}


def assemble(row,database=None):
    state=row['state'];u=state['unified'];sources=state.get('sources',[]);by_id={s['id']:s for s in sources}
    current_assessment=assessment_current(state)
    screen=state.get('report_retrieval',{}).get('requirement_screening')
    screen_current=bool(screening.enabled(state) and screening.current(screen) and state.get('order',{}).get('receipt_current'))
    assessed=(state.get('retrieval_assessment') or {}).get('conditions',[]) if current_assessment else []
    reviewed=report_review_enabled(state) and review_is_current(state)
    review=state.get('review') or {}
    rejected=bool(review.get('complete') and review.get('fingerprint')==review_fingerprint(state)
        and any(r.get('text_support')!='supported' for r in review.get('results',{}).values()))
    review_state='reviewed' if reviewed else 'rejected' if rejected else 'incomplete'
    review_message=('Every material statement passed current text-support and consistency review; supplier confirmation remains separate.' if reviewed else
        'Complete review found unsupported, conflicting or unclear wording. Proposed judgments remain unverified.' if review_state=='rejected' else
        'Complete current text-support and consistency review is unfinished. Proposed judgments remain unverified.')
    from saqr.workflows.research_review import progress
    review_progress=progress(review)
    if not reviewed and review_progress['block_reason']:review_message=review_progress['block_reason']
    assessment={c['request_key']:c for c in assessed}
    assessment['goal']=aggregate_goal(state,assessed)
    def project(condition):
        finding=assessment.get(condition['key'],{})
        return {'key':condition['key'],'requirement':'Overall coverage of tracked requirements' if condition['key']=='goal' else condition['text'],
            'status':finding.get('status','unknown') if reviewed else 'unreviewed',
            'sources':[i for i in finding.get('source_refs',[]) if i in by_id],
            'owner':finding.get('gap_owner','public_source') if reviewed else 'public_source',
            'reason':finding.get('reason','Current supporting evidence has not been established') if reviewed else review_message,
            'proposed_status':finding.get('status','unknown'),'proposed_reason':finding.get('reason','No model judgment recorded'),
            'review_status':'reviewed' if reviewed else 'provisional'}
    requirements=[project(c) for c in state.get('research_conditions',[])]
    draft_state={**state,'candidates':deepcopy(state.get('candidates',[]))}
    question_error=''
    try:complete_supplier_questions(draft_state,assessed)
    except ValueError as exc:question_error=str(exc)
    seen={};suppliers=[];candidate_sources=set();candidate_hosts=set()
    def add(source,candidate=None):
        if source.get('expired'):return
        screened=screening.selected_check(state,source)
        if screen_current and screened is None:return
        if candidate and not screening.identity_matches(source,candidate):screened=None
        private=bool(source.get('directory_record_id'));saved=bool(source.get('source_case_id'))
        family=source.get('source_family','supplier');directory=family=='directory'
        if not (private or saved or family=='supplier' or candidate):return
        name=(candidate or {}).get('name') or source.get('supplier_name') or (urlsplit(source.get('url','')).hostname if not private and not saved else source['title'])
        if not name:return
        website=company_website(source,(candidate or {}).get('website') or (source.get('supplier_website') if not candidate or source.get('supplier_name')==name else ''))
        identity=source.get('directory_supplier_id') or source.get('case_supplier_id') or (source.get('index_supplier_id') if not candidate or source.get('supplier_name')==name else None)
        origin='private' if private else 'case' if saved else 'public'
        fallback=('name',' '.join(name.casefold().split())) if candidate else ('site',urlsplit(source.get('url','')).hostname) if origin=='public' else ('record',source.get('directory_record_id') or source['id'])
        key=(origin,identity or fallback)
        quote=(candidate or {}).get('passage') or (source.get('retrieval_passage') or {}).get('text') or source['text'][:1600]
        if quote not in source['text']:return
        evidence={'source_id':source['id'],'url':source.get('url'),'passage':quote}
        if key in seen:
            row=seen[key]
            if evidence not in row['evidence_sources']:row['evidence_sources'].append(evidence)
            return
        status='Directory lead — needs company confirmation' if directory else 'Possible lead — needs review' if private or saved else 'Supplier-stated evidence — qualification remains separate' if candidate or identity else 'Website lead — identity and service need review'
        if origin=='public' and not reviewed and not directory:status='Public lead — needs evidence review'
        own_sources={source['id'], *(c['source_id'] for c in (candidate or {}).get('claims',[]))}
        row={'reference':source.get('supplier_reference') or identity or ('lead_'+json_digest(key)[:16] if candidate else source.get('retrieval_ref') or source['id']),
            'name':name,'website':website,'origin':origin,'source_id':source['id'],'source_family':family,'evidence_sources':[evidence],
            'reason':'Public source retrieved for this request; inspect the exact service evidence.' if origin=='public' else 'Saved local record matched this request; capability and coverage still need confirmation.',
            'proposed_summary':(candidate or {}).get('summary') or '', 'summary_review_status':'reviewed' if reviewed and candidate else 'provisional',
            'service_evidence':quote,'area':'Unknown — current service coverage is not established for this supplier',
            'area_evidence':[deepcopy(c) for c in requirements if c['key']=='area' and candidate and own_sources.intersection(c['sources'])],
            'observed_at':source.get('retrieved_at'),'checked_at':source.get('checked_at'),'url':source.get('url'),'status':status,
            'gaps':['Confirm current service, service area, date availability, capacity, price and identity as applicable'],
            'questions':deepcopy((candidate or {}).get('questions',[])),'questions_sent':False,
            'requirement_checks':deepcopy(screened['checks']) if screened else [screening.unknown_check(c,
                'Current complete screening is unavailable; this fact remains unknown') for c in state.get('research_conditions',[]) if c['key'].startswith('req:')],
            'ranking':'Local retrieval/order signal; neither confidence nor qualification'}
        if row['area_evidence']:
            finding=row['area_evidence'][0]
            label={'supported':'Text-supported; supplier confirmation remains separate',
                'needs_supplier':'Needs supplier confirmation','unreviewed':'Unreviewed — coverage is not established'}.get(finding['status'],'Not established — '+finding['status'])
            row['area']=state['location']+' · '+label
        seen[key]=row;suppliers.append(row)
    for candidate in draft_state['candidates']:
        source=by_id.get(candidate['source_id'])
        if not source or source.get('expired'):continue
        add(source,candidate);candidate_sources.add(source['id'])
        if source.get('source_family','supplier')=='supplier' and not source.get('directory_record_id') and not source.get('source_case_id'):candidate_hosts.add(urlsplit(source.get('url','')).hostname)
    for source in sources:
        if source['id'] in candidate_sources:continue
        if source.get('source_family')=='supplier' and not source.get('directory_record_id') and not source.get('source_case_id') and urlsplit(source.get('url','')).hostname in candidate_hosts:continue
        add(source)
    ready=row['status']=='ready_for_qualification' and reviewed and not question_error and screen_current
    public_candidates=[c for c in state.get('candidates',[]) if c['source_id'] in by_id and public_source(by_id[c['source_id']]) and screening.handover_allowed(state,by_id[c['source_id']],c)]
    target=state.get('target_supplier_count') if 'goal_control_version' in state else state.get('target_supplier_count') or 5
    correction=state.get('evidence_correction') or {}
    correction_blocked=bool(correction and correction.get('status')!='corrected' and row['status'] not in {'queued','running'})
    status='Ready' if ready and bool(public_candidates) and (target is None or len(public_candidates)>=target) and not any(s['origin']!='public' for s in suppliers) else 'Blocked' if correction_blocked or row['status'] in {'needs_review','failed','changed','unavailable'} else 'Partial'
    count_basis=f"against {target} requested" if target is not None else "with no requested supplier count"
    reasons=[f"{len(public_candidates)} public candidate(s) {count_basis}; {sum(s['origin']!='public' for s in suppliers)} saved local lead(s).",review_message]
    unresolved=sum(c['status']!='supported' for c in requirements)
    reasons.append(f'{unresolved} tracked requirement(s) remain unresolved or unreviewed. Prepared questions are unsent.')
    if row['status'] in {'needs_review','failed','changed','unavailable','limit','needs_detail','paused','stopped'}:
        reasons.append(row['reason'])
    allowance=deepcopy(u['authorization'])
    for key in ('limits','deadline'):
        if key in state:
            allowance[key]=deepcopy(state[key])
    event_point = event_follow_up(state['event'], supplier_found=bool(state.get('candidates'))) if state.get('event') else None
    return {'version':3,'status':status,'review':{'status':review_state,'reason':review_message,**review_progress},'request':{'goal':state['goal'],'service':state.get('specific_purchase'),
        'area':state['location'],'target':target,'source_mode':state['source_mode'],'brief_version':row['requirement_version'],
        'case_id':row['case_id'],'as_of':utc_now(),
        'allowance':allowance,
        'public_collection':public_collection(row,database),'unknowns':(state.get('intake') or {}).get('unknowns',[]),
        **({'confirmed_facts':state.get('confirmed_request_facts',[])} if state.get('request_facts_policy')=='request-candidate-v1' else {})},
        'suppliers':suppliers,'requirements':requirements,
        **({'event_follow_up': event_point} if event_point in state.get('open_points', []) else {}),
        'requirement_screening':{'status':'current' if screen_current else 'incomplete' if screen and screen.get('status')=='incomplete' else 'needs_review',
            'confirmed_rules':sum(c['key'].startswith('req:') for c in state.get('research_conditions',[])),
            'confirmed_must_haves':sum(c['key'].startswith('req:') and bool(c.get('mandatory')) for c in state.get('research_conditions',[])),
            'reason':screen.get('reason') if screen and screen.get('reason') else 'Native structured screening does not establish qualification.' if screen_current else 'Run a fresh confirmed search for current requirement screening; saved history remains inspectable.',
            'excluded_sources':sum(p['excluded_sources'] for p in screen['pools'].values()) if screen_current else None,
            'excluded':[{'pool':pool,**item} for pool,p in screen['pools'].items() for item in p['excluded']] if screen_current else [],
            'exclusions_cutoff':any(p['exclusions_cutoff'] for p in screen['pools'].values()) if screen_current else False},
        'question_pack':{'status':'blocked' if question_error else 'draft','reason':question_error or 'Prepared questions are drafts; none have been sent.'},
        'findings':[{'source_id':f['source_id'],'quotation':f['passage'],
            'interpretation':f.get('interpretation',f['statement'] if f['statement']!=f['passage'] else ''),
            'interpretation_status':'reviewed' if reviewed else 'unreviewed'}
            for f in state.get('findings',[]) if f['source_id'] in by_id and not by_id[f['source_id']].get('expired') and f['passage'] in by_id[f['source_id']]['text']],
        'draft_format_correction':({'status':state['draft_format_correction'].get('status'),'maximum':1,
            'count':int(state['draft_format_correction'].get('status')!='pending'),
            'message':'Format validation does not establish factual support; complete current evidence review is required.'}
            if state.get('draft_format_correction') else None),
        'evidence_correction':({'status':correction.get('status'),'maximum':1,'message':
            'The single evidence correction passed validation; sourcing gaps and final review still govern readiness.' if correction.get('status')=='corrected' else row['reason']} if correction else None),
        'coverage':{'checkpoint':state.get('report_retrieval',{}),'activities':u.get('outcomes',[]),
            'limitations':['The permitted collection does not establish market completeness.','Private ERP records remain Needs review; office city is not service coverage.','Authored acceptance cases do not prove independent ranking quality.'],
            'evidence':[{'source_id':s['id'],'origin':'private' if s.get('directory_record_id') else 'case' if s.get('source_case_id') else 'public',
                'url':s.get('url'),'observed_at':s.get('retrieved_at'),'checked_at':s.get('checked_at'),'content_hash':s.get('content_hash'),
                'source_version':s.get('source_profile_version'),'expired':bool(s.get('expired'))} for s in sources]},
        'recommendation':{'next_step':'Select reviewed public leads to save. Qualification checks the saved evidence separately.' if ready else 'Review the possible leads and unresolved requirements. Additional evidence or a material decision is still needed.',
            'reason':' '.join(reasons),'handover_available':ready,'review_fingerprint':review_fingerprint(state) if ready else None,
            'qualification_package':[{'name':c['name'],'website':c['website'],'source_id':c['source_id'],'passage':c['passage'],
                'claims':c.get('claims',[]),'questions':c.get('questions',[])} for c in public_candidates] if ready else [],
            'supplier_messages':False,'purchases':False}}
