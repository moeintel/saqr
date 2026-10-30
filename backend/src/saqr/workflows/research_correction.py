"""One counted correction of a known public-evidence error; never a tool retry."""
from copy import deepcopy
from saqr.contracts.roles import capability_of
from saqr.storage.database import read_json
from saqr.workflows import research_order as order
from saqr.workflows.research_privacy import public_source

POLICY = 'public-evidence-correction-v1'


def rejection_message(state, issues):
    conditions={c['key']:c['text'] for c in state.get('research_conditions',[])}
    label=conditions.get(issues[0]['request_key'],'a research condition')[:160]
    return 'The answer used ineligible sources for “'+label+'”. It was rejected; saved leads and gaps remain available.'


def active(state):
    return (state.get('evidence_correction') or {}).get('status') in {'pending','dispatched'}


def _references(value):
    refs=set()
    if isinstance(value,dict):
        for key,item in value.items():
            if key=='source_id' and isinstance(item,str):refs.add(item)
            elif key in {'source_ids','source_refs'} and isinstance(item,list):refs.update(item)
            else:refs.update(_references(item))
    elif isinstance(value,list):
        for item in value:refs.update(_references(item))
    return refs


def queue(database, state, action_id, decision, issues, model_binding):
    """Prepare state only. Publication and dispatch still require native guards."""
    if (state.get('unified',{}).get('authorization',{}).get('evidence_correction')!=POLICY
            or state.get('evidence_correction')):return False
    selected=set(state.get('selected_source_ids',[]))
    public={s['id'] for s in state['sources'] if public_source(s)}
    proposal=decision.model_dump()
    if not selected or not selected<=public or not _references(proposal)<=selected:return False
    if any(not set(i['rejected_source_ids'])<=selected for i in issues):return False
    state['evidence_correction']={'version':POLICY,'status':'pending','rejected_action_id':action_id,
        'investigation_key':state['order']['investigation_key'], 'issues':deepcopy(issues),
        'selected_source_ids':list(state['selected_source_ids']), 'proposal_digest':order.digest(proposal),
        'context_binding':order.binding(database,state), 'source_fingerprint':order.source_fingerprint(state),
        'model_binding':model_binding, 'deadline':state['deadline'],
        'authorization_hash':state['unified']['authorization_hash']}
    state['pending']=None
    return True


def guard(database, case_id, state, model_binding, connection=None, *, publication=False):
    record=state.get('evidence_correction') or {}
    if not record:return
    get=lambda sql,args: connection.execute(sql,args).fetchone() if connection else database.fetch_one(sql,args)
    current=get('SELECT m.request_key,m.requirement_version,c.active_requirement_version,c.status FROM market_research m JOIN cases c ON c.id=m.case_id WHERE m.case_id=?',(case_id,))
    if (record.get('version')!=POLICY or state.get('unified',{}).get('authorization',{}).get('evidence_correction')!=POLICY
            or not current or current['request_key']!=record.get('investigation_key')
            or current['status']=='stopped' or current['requirement_version']!=current['active_requirement_version']
            or record.get('investigation_key')!=state.get('order',{}).get('investigation_key')
            or record.get('deadline')!=state.get('deadline')
            or record.get('authorization_hash')!=state.get('unified',{}).get('authorization_hash')
            or record.get('model_binding')!=model_binding
            or record.get('context_binding')!=order.binding(database,state,connection)
            or record.get('source_fingerprint')!=order.source_fingerprint(state)):
        raise ValueError('Evidence correction context changed; review the current investigation.')
    if not publication and record.get('status')!='pending':
        raise ValueError('The single evidence correction is already used; review the saved result.')
    parent=get('SELECT request_key,status,input_json,result_json FROM research_actions WHERE id=? AND case_id=?',
        (record['rejected_action_id'],case_id))
    result=read_json(parent['result_json'],{}) if parent else {}
    rejected=result.get('rejected_proposal')
    if (not parent or parent['request_key']!=record['investigation_key'] or parent['status']!='failed'
            or not result.get('received_evidence_error') or rejected is None
            or order.digest(rejected)!=record['proposal_digest']
            or result.get('evidence_issues')!=record['issues']
            or read_json(parent['input_json'],{}).get('source_ids')!=record['selected_source_ids']):
        raise ValueError('Evidence correction has no matching received, rejected action.')
    public={s['id'] for s in state['sources'] if public_source(s)}
    if not set(record['selected_source_ids'])<=set(public) or not order.receipt(database,case_id,state,connection):
        raise ValueError('Evidence correction sources or search receipt changed.')
    spent=get("SELECT COUNT(*) n FROM research_actions WHERE case_id=? AND request_key=? AND json_extract(input_json,'$.evidence_correction_of') IS NOT NULL",
        (case_id,record['investigation_key']))['n']
    expected=0 if record['status']=='pending' else 1
    if spent!=expected:raise ValueError('The single evidence correction is already used; no replay is allowed.')


def admit(database, case_id, state, latest, action_input, model_binding, connection):
    guard(database,case_id,state,model_binding,connection)
    record=deepcopy(state['evidence_correction']);record['status']='dispatched'
    action_input['evidence_correction_of']=record['rejected_action_id']
    state['evidence_correction']=record;latest['evidence_correction']=record


def feedback(state):
    """No proposal text, private references, native bindings or model reasoning."""
    record=state.get('evidence_correction') or {}
    if record.get('status')!='pending':return None
    public={s['id'] for s in state['sources'] if public_source(s)}
    issues=record.get('issues',[])
    if not issues or any(not set(i['rejected_source_ids'])<=public for i in issues):return None
    return {'issues':deepcopy(issues),'instruction':
        'Correct the cited evidence roles or mark unsupported conditions unresolved. Use only the current eligible sources. Return finish or clarify; no new tools. This is the single correction, not permission to change the request or claim readiness.'}


REVIEW_FORMAT_POLICY = 'public-review-format-correction-v1'
REVIEW_FORMAT_INSTRUCTION = ('Regenerate this one review response using the same complete supplied saved public evidence and exact requested item IDs. '
    'Use exactly the currently declared response wire and unchanged full schema, with every required item. '
    'For JSON Lines return one complete compact object per line without a wrapper; otherwise close the single JSON object completely. '
    'Do not add, omit or change item IDs or evidence references. Judge the evidence anew; do not assume support. '
    'This is the single counted response-format correction, not authority to search, change requirements or declare readiness.')

FORMAT_POLICY = 'public-draft-format-correction-v1'
FORMAT_INSTRUCTION = ('Regenerate the initial draft using only the same supplied saved public evidence. '
    'Follow exactly the currently declared response wire and full canonical schema. For draft records, emit one '
    'complete object per line and the fixed end marker; otherwise return one complete JSON object. '
    'Return finish or clarify only. This single counted correction grants no evidence '
    'authority, collection, changed requirements or readiness. Every accepted draft still needs complete review.')


def format_active(state):
    return (state.get('draft_format_correction') or {}).get('status') in {'pending','dispatched'}


def queue_format(database, state, action_id, attribution, model_binding, *, constrained=False, task='research_plan'):
    """One known received draft/review format failure, never an uncertain retry."""
    from saqr.workflows.research_methods import report_review_enabled
    reviewing=task=='research_review'
    quantity_unknown_allowed=reviewing or order.request_facts_enabled(state)
    if (task not in {'research_plan','research_review'} or not constrained or not report_review_enabled(state)
            or state.get('phase')!=('review' if reviewing else 'research')
            or state.get('draft_format_correction') or state.get('evidence_correction')
            or attribution.get('provider_outcome')!='response' or attribution.get('http_status')!=200
            or attribution.get('finish_reason')!='stop' or not attribution.get('attempt_id')
            or attribution.get('not_sent') or not any(attribution.get(k) for k in ('response_json_failed','response_schema_failed'))
            or any((attribution.get(k) is None and not quantity_unknown_allowed) or attribution.get(k) is not None and
                (not isinstance(attribution[k],int) or isinstance(attribution[k],bool) or attribution[k]<0)
                for k in ('input_units','output_units'))):return False
    if reviewing:
        from saqr.workflows.research_methods import review_fingerprint
        review=state.get('review') or {};pending=state.get('pending') or {};batch=pending.get('batch')
        if (pending.get('action')!='review' or type(batch) is not int or review.get('complete')
                or review.get('fingerprint')!=review_fingerprint(state)
                or not 0<=batch<len(review.get('plan',{}).get('steps',[]))):return False
    selected=list(state.get('selected_source_ids',[]));public={s['id'] for s in state['sources'] if public_source(s)}
    if (not selected and not reviewing) or not set(selected)<=public:return False
    state['draft_format_correction']={'version':REVIEW_FORMAT_POLICY if reviewing else FORMAT_POLICY,'task':task,'status':'pending','rejected_action_id':action_id,
        'attempt_id':attribution['attempt_id'],'failure_code':'invalid_json' if attribution.get('response_json_failed') else 'response_schema',
        'investigation_key':state['order']['investigation_key'],'selected_source_ids':selected,
        'quote_map_digest':order.digest(state.get('evidence_refs',{})),
        'context_binding':order.binding(database,state),'source_fingerprint':order.source_fingerprint(state),
        'model_binding':model_binding,'deadline':state['deadline'],'authorization_hash':state['unified']['authorization_hash']}
    if not reviewing and any(attribution.get(k) is None for k in ('input_units','output_units')):
        state['draft_format_correction']['usage_policy']='current-draft-full-reservation-v1'
    if reviewing:
        state['draft_format_correction'].update(review_batch=batch,review_fingerprint=review['fingerprint'],
            review_plan_digest=order.digest(review['plan']))
    else:state['pending']=None
    return True


def format_guard(database, case_id, state, model_binding, connection=None, *, publication=False, explicit_resume=False):
    from saqr.storage.database import utc_now
    from saqr.workflows.research_methods import report_review_enabled
    from saqr.workflows.research_policy import source_check
    record=state.get('draft_format_correction') or {}
    if not record:return
    task=record.get('task','research_plan');reviewing=task=='research_review'
    quantity_unknown_allowed=reviewing or (order.request_facts_enabled(state) and record.get('usage_policy')=='current-draft-full-reservation-v1')
    expected_policy=REVIEW_FORMAT_POLICY if reviewing else FORMAT_POLICY
    if task not in {'research_plan','research_review'}:raise ValueError('Invalid format correction task')
    if reviewing:
        from saqr.workflows.research_methods import review_fingerprint
        review=state.get('review') or {};pending=state.get('pending') or {}
        if (record.get('review_fingerprint')!=review.get('fingerprint')
                or record.get('review_fingerprint')!=review_fingerprint(state)
                or record.get('review_plan_digest')!=order.digest(review.get('plan'))
                or record.get('status')!='validated' and (state.get('phase')!='review'
                    or pending.get('action')!='review' or pending.get('batch')!=record.get('review_batch'))):
            raise ValueError('Review-format correction items, plan or batch changed')
    get=lambda sql,args:connection.execute(sql,args).fetchone() if connection else database.fetch_one(sql,args)
    current=get('SELECT m.request_key,m.requirement_version,m.status,c.active_requirement_version,c.status case_status FROM market_research m JOIN cases c ON c.id=m.case_id WHERE m.case_id=?',(case_id,))
    if (record.get('version')!=expected_policy or not report_review_enabled(state) or not current
            or (current['status'] not in {'queued','running'} and not (explicit_resume and current['status']=='failed' and (record.get('unsent_recovery_action_id') or record.get('wire_upgrade')))) or current['case_status']=='stopped'
            or current['requirement_version']!=current['active_requirement_version']
            or current['request_key']!=record.get('investigation_key')
            or record.get('investigation_key')!=state.get('order',{}).get('investigation_key')
            or record.get('deadline')!=state.get('deadline') or state['deadline']<=utc_now()
            or record.get('authorization_hash')!=state.get('unified',{}).get('authorization_hash')
            or record.get('model_binding')!=model_binding
            or record.get('context_binding')!=order.binding(database,state,connection)
            or record.get('source_fingerprint')!=order.source_fingerprint(state)
            or record.get('quote_map_digest')!=order.digest(state.get('evidence_refs',{}))
            or record.get('selected_source_ids')!=state.get('selected_source_ids')):
        raise ValueError('Draft-format correction context changed; no correction can run or publish.')
    if not publication and record.get('status')!='pending':
        raise ValueError('The single draft-format correction is already used; no replay is allowed.')
    parent=get('SELECT * FROM research_actions WHERE id=? AND case_id=?',(record['rejected_action_id'],case_id))
    result=read_json(parent['result_json'],{}) if parent else {};inputs=read_json(parent['input_json'],{}) if parent else {}
    call=get('SELECT * FROM model_calls WHERE id=?',(record['attempt_id'],))
    if (not parent or parent['request_key']!=record['investigation_key'] or parent['status']!='failed'
            or parent['kind']!='model' or inputs.get('task')!=task
            or inputs.get('source_ids')!=record['selected_source_ids']
            or inputs.get('requirement_version')!=current['requirement_version']
            or inputs.get('scope_hash')!=state['order'].get('confirmed_scope_hash')
            or parent['model_call_id']!=record['attempt_id'] or not result.get('received_response')
            or result.get('validation_stage')!=record['failure_code']
            or (result.get('model') or {}).get('attempt_id')!=record['attempt_id']
            or not call or call['operation_key']!=parent['id'] or call['case_id']!=case_id
            or call['task']!=task or capability_of(call)!='research' or call['status']!='failed'
            or call['requirement_version']!=current['requirement_version']
            or call['usage_state'] not in ({'reported','unknown'} if quantity_unknown_allowed else {'reported'})
            or call['usage_state']=='unknown' and (parent['usage_state']!='estimated'
                or parent['reserved_units']<=0 or parent['charged_units']<parent['reserved_units'])
            or call['provider_outcome']!='response' or call['http_status']!=200 or call['finish_reason']!='stop'
            or call['error']!=record['failure_code']):
        raise ValueError('Draft-format correction requires its exact known received failed action and model receipt.')
    public={s['id']:s for s in state['sources'] if public_source(s)}
    if (not set(record['selected_source_ids'])<=set(public) or not order.receipt(database,case_id,state,connection)
            or any(source_check(public[sid])['status']!='usable' for sid in record['selected_source_ids'])):
        raise ValueError('Draft-format correction sources, freshness or receipt changed.')
    if record.get('wire_upgrade'):
        history=state.get('draft_format_history',[]);previous=history[0] if len(history)==1 else {}
        if (record['wire_upgrade']!={'from':'records-v1','to':'records-v2','previous_model_binding':previous.get('model_binding')}
                or previous.get('status')!='blocked' or inputs.get('draft_format_correction_of')!=previous.get('rejected_action_id')
                or call['prompt_version']!='market-research-structured-v7-records-native'):
            raise ValueError('The single declared draft-wire successor lost its exact failed parent history')
    recovered=_proven_unsent_format(get,case_id,record) if record.get('unsent_recovery_action_id') else False
    spent=get("SELECT COUNT(*) n FROM research_actions WHERE case_id=? AND request_key=? AND json_extract(input_json,'$.draft_format_correction_of')=?",(case_id,record['investigation_key'],record['rejected_action_id']))['n']
    if spent!=(int(recovered)+(0 if record['status']=='pending' else 1)):
        raise ValueError('The single draft-format correction is already used; no replay is allowed.')



def _proven_unsent_format(get, case_id, record):
    """A native unsent result is execution proof; unknown quantities stay unknown."""
    action=get('SELECT * FROM research_actions WHERE id=? AND case_id=?',(record['unsent_recovery_action_id'],case_id))
    inputs=read_json(action['input_json'],{}) if action else {};result=read_json(action['result_json'],{}) if action else {}
    metadata=result.get('model') or {};call=get('SELECT * FROM model_calls WHERE id=?',(action['model_call_id'],)) if action and action['model_call_id'] else None
    if (not action or action['kind']!='model' or action['status']!='failed' or action['request_key']!=record['investigation_key']
            or action['usage_state']!='reported' or action['charged_units']!=0 or action['charged_credits']!=0
            or inputs.get('draft_format_correction_of')!=record['rejected_action_id'] or inputs.get('task')!='research_plan'
            or metadata.get('not_sent') is not True or metadata.get('attempt_id')!=action['model_call_id']
            or result.get('received_response') or not call or call['case_id']!=case_id or call['operation_key']!=action['id']
            or call['task']!='research_plan' or capability_of(call)!='research' or call['status']!='failed'
            or call['prompt_version'] not in {'market-research-structured-v7-records-native','market-research-structured-v8-records-native'}
            or not call['usage_receipt_sha256'] or call['interrupted_at'] is not None
            or any(call[k] is not None for k in ('http_status','finish_reason','provider_outcome','provider_request_id','provider_response_id','input_units','output_units'))):
        raise ValueError('Format correction recovery requires one exact zero-charge proven-unsent native action')
    return True


def resume_unsent_format(database, case_id, state, model_binding, connection):
    """Only an explicit native Resume can recover one unsent format dispatch."""
    record=state.get('draft_format_correction') or {}
    if (not order.request_facts_enabled(state) or record.get('version')!=FORMAT_POLICY
            or record.get('task')!='research_plan' or state.get('phase')!='research'
            or record.get('status')!='blocked' or record.get('unsent_recovery_action_id')):return False
    latest=connection.execute("SELECT * FROM research_actions WHERE case_id=? AND request_key=? ORDER BY rowid DESC LIMIT 1",(case_id,record['investigation_key'])).fetchone()
    if not latest or read_json(latest['result_json'],{}).get('model',{}).get('not_sent') is not True:return False
    candidate=deepcopy(state);candidate['draft_format_correction'].update(status='pending',unsent_recovery_action_id=latest['id'])
    # Full original parent, source, quote, scope, access, model and deadline guards
    # still run. Earlier actions/receipts are never edited or reclassified.
    format_guard(database,case_id,candidate,model_binding,connection,explicit_resume=True)
    state['draft_format_correction']=candidate['draft_format_correction'];state['pending']=None
    return True



def upgrade_format_wire(database, case_id, state, model_binding, connection, *, wire, model_id):
    """One explicit v1→v2 wire successor; never a v2 retry or history reset."""
    previous=state.get('draft_format_correction') or {}
    if (wire!='records-v2' or not order.request_facts_enabled(state) or state.get('phase')!='research'
            or previous.get('version')!=FORMAT_POLICY or previous.get('task')!='research_plan'
            or previous.get('status')!='blocked' or previous.get('wire_upgrade') or state.get('draft_format_history')):return False
    if (previous.get('model_binding')!=model_binding or previous.get('deadline')!=state.get('deadline')
            or previous.get('authorization_hash')!=state.get('unified',{}).get('authorization_hash')
            or previous.get('context_binding')!=order.binding(database,state,connection)
            or previous.get('source_fingerprint')!=order.source_fingerprint(state)
            or previous.get('quote_map_digest')!=order.digest(state.get('evidence_refs',{}))
            or previous.get('selected_source_ids')!=state.get('selected_source_ids')):
        raise ValueError('Draft-wire successor context changed; confirm a fresh investigation')
    parent=connection.execute("SELECT * FROM research_actions WHERE case_id=? AND request_key=? ORDER BY rowid DESC LIMIT 1",(case_id,previous['investigation_key'])).fetchone()
    result=read_json(parent['result_json'],{}) if parent else {};inputs=read_json(parent['input_json'],{}) if parent else {};meta=result.get('model') or {}
    call=connection.execute('SELECT * FROM model_calls WHERE id=?',(parent['model_call_id'],)).fetchone() if parent and parent['model_call_id'] else None
    if (not parent or parent['kind']!='model' or parent['status']!='failed'
            or inputs.get('draft_format_correction_of')!=previous['rejected_action_id']
            or inputs.get('task')!='research_plan' or inputs.get('source_ids')!=previous['selected_source_ids']
            or not result.get('received_response') or result.get('validation_stage')!='response_schema'
            or meta.get('not_sent') or meta.get('attempt_id')!=parent['model_call_id']
            or not call or call['operation_key']!=parent['id'] or call['case_id']!=case_id
            or call['model_id']!=model_id or capability_of(call)!='research' or call['task']!='research_plan'
            or call['prompt_version']!='market-research-structured-v7-records-native'
            or call['status']!='failed' or call['usage_state']!='reported' or not call['usage_receipt_sha256']
            or call['http_status']!=200 or call['provider_outcome']!='response' or call['finish_reason']!='stop'
            or call['error']!='response_schema' or call['interrupted_at'] is not None):return False
    candidate=deepcopy(state);candidate['draft_format_history']=[deepcopy(previous)];candidate.pop('draft_format_correction')
    if not queue_format(database,candidate,parent['id'],{**meta,'response_schema_failed':True},model_binding,constrained=True):return False
    candidate['draft_format_correction']['wire_upgrade']={'from':'records-v1','to':'records-v2','previous_model_binding':previous['model_binding']}
    format_guard(database,case_id,candidate,model_binding,connection,explicit_resume=True)
    state['draft_format_history']=candidate['draft_format_history'];state['draft_format_correction']=candidate['draft_format_correction'];state['pending']=None
    return True


def admit_format(database, case_id, state, latest, action_input, model_binding, connection):
    format_guard(database,case_id,state,model_binding,connection)
    record=deepcopy(state['draft_format_correction']);record['status']='dispatched'
    action_input['draft_format_correction_of']=record['rejected_action_id']
    state['draft_format_correction']=record;latest['draft_format_correction']=record


def format_feedback(database, case_id, state, model_binding):
    if not format_active(state) or state['draft_format_correction'].get('task','research_plan')!='research_plan':return None
    format_guard(database,case_id,state,model_binding)
    return {'version':FORMAT_POLICY,'code':state['draft_format_correction']['failure_code'],
        'instruction':FORMAT_INSTRUCTION}


def review_format_feedback(database,case_id,state,model_binding,batch,*,capacity=False):
    record=state.get('draft_format_correction') or {}
    if (not format_active(state) or record.get('task')!='research_review'
            or type(batch) is not int or record.get('review_batch')!=batch):return None
    if not capacity:format_guard(database,case_id,state,model_binding)
    return {'version':REVIEW_FORMAT_POLICY,'code':record['failure_code'],'instruction':REVIEW_FORMAT_INSTRUCTION}
