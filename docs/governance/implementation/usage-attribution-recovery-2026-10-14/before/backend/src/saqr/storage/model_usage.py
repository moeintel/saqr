"""Durable model-attempt records and scoped, deterministic usage projections."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from saqr.storage.database import json_text, read_json, utc_now

AGENTS = ('brief', 'research', 'qualification', 'outreach', 'comparison')
TASK_AGENTS = {'brief': 'brief', 'intake': 'brief', 'rfq': 'outreach',
               'assessment': 'qualification', 'clarification': 'outreach', 'decision': 'comparison',
               'commercial_review': 'comparison', 'commercial_extraction': 'comparison',
               'research_plan': 'research', 'research_intake': 'research', 'research_review': 'research'}


def valid_count(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def usage_fields(data):
    """Missing or invalid components stay null; subsets never increase totals."""
    keys = ('input_units', 'output_units', 'reasoning_units', 'cached_input_units', 'provider_total_units')
    fields = {key: data.get(key) if valid_count(data.get(key)) else None for key in keys}
    flags = [f'invalid_{key}' for key in keys if data.get(key) is not None and fields[key] is None]
    known = [fields[key] is not None for key in ('input_units', 'output_units')]
    fields['usage_state'] = 'reported' if all(known) else 'partial' if any(known) else 'unknown'
    if all(known) and fields['provider_total_units'] is not None and fields['provider_total_units'] != fields['input_units'] + fields['output_units']:
        flags.append('provider_total_mismatch')
    if fields['reasoning_units'] is not None and fields['output_units'] is not None and fields['reasoning_units'] > fields['output_units']:
        flags.append('reasoning_exceeds_output')
    if fields['cached_input_units'] is not None and fields['input_units'] is not None and fields['cached_input_units'] > fields['input_units']:
        flags.append('cached_input_exceeds_input')
    if data.get('reasoning_accounting_anomaly'):
        flags.append('reasoning_present_but_reported_zero')
    fields['usage_flags_json'] = json_text(flags)
    return fields


def validate_retry(repository, request):
    if not request.retry_of:
        return
    parent = repository.database.fetch_one('SELECT case_id,agent,task,requested_by,status FROM model_calls WHERE id=?', (request.retry_of,))
    agent = request.agent or TASK_AGENTS.get(request.task)
    if (not parent or parent['case_id'] != request.case_id or parent['agent'] != agent or parent['task'] != request.task
            or (not request.case_id and parent['requested_by'] != request.requested_by)
            or parent['status'] not in {'failed','interrupted'}):
        raise ValueError('Retry must refer to a failed attempt of the same agent, task and case')


def begin_attempt(repository, request, model, operation_key, *, origin='case_assistance', reservation=None):
    from saqr.model_service.service import ModelUnavailable, ReplayModelService, UnavailableModelService
    case = repository.require_case(request.case_id) if request.case_id else None
    agent = request.agent or TASK_AGENTS.get(request.task)
    if agent is not None and agent not in AGENTS:
        raise ValueError('Unknown usage agent')
    scope = request.case_id or 'owner:' + (request.requested_by or 'unattributed')
    key = operation_key or request.operation_key or 'attempt_' + uuid4().hex
    attempt_id, now = 'model_' + uuid4().hex[:16], utc_now()
    dispatch = 'local' if isinstance(model, ReplayModelService) else 'not_sent' if isinstance(model, UnavailableModelService) else 'attempted'
    with repository.database.transaction() as connection:
        prior = connection.execute('SELECT id FROM model_calls WHERE origin=? AND scope_key=? AND operation_key=?', (origin, scope, key)).fetchone()
        if prior:
            raise ModelUnavailable('This operation already reserved a model attempt; use its saved result instead of calling again',
                                   attribution={'duplicate_attempt': True})
        if request.retry_of:
            parent = connection.execute('SELECT * FROM model_calls WHERE id=?', (request.retry_of,)).fetchone()
            if (not parent or parent['case_id'] != request.case_id or parent['agent'] != agent or parent['task'] != request.task
                    or (not request.case_id and parent['requested_by'] != request.requested_by)
                    or parent['status'] not in {'failed', 'interrupted'}):
                raise ValueError('Retry must refer to a failed attempt of the same agent, task and case')
        connection.execute('''INSERT INTO model_calls
          (id,case_id,provider,model_id,prompt_version,status,created_at,agent,task,category,requirement_version,
           origin,scope_key,operation_key,requested_by,retry_of,started_at,timeout_seconds,dispatch_state,budget_reservation_id)
          VALUES (?,?,?,?,?,'running',?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
          (attempt_id,request.case_id,'development_replay' if dispatch=='local' else 'openai_compatible' if dispatch=='attempted' else type(model).__name__,
           getattr(model,'model_id','fixture' if dispatch=='local' else 'not_configured'),request.prompt_version,now,agent,request.task,
           case['category'] if case else None,case['active_requirement_version'] if case else None,
           origin,scope,key,request.requested_by,request.retry_of,now,request.timeout_seconds or getattr(model,'timeout_seconds',60),dispatch,reservation))
    return attempt_id


def finish_attempt(repository, attempt_id, data, *, status, error=None):
    fields = usage_fields(data)
    fields.update(model_version=data.get('model_version'),latency_ms=data.get('latency_ms'),
                  finish_reason=data.get('finish_reason'),cost=data.get('cost'),status=status,finished_at=utc_now())
    if data.get('provider'):
        fields['provider'] = data['provider']
    if data.get('model_id'):
        fields['model_id'] = data['model_id']
    if data.get('provider') == 'development_replay':
        fields['dispatch_state'] = 'local'
    # Fixed error categories only: do not copy provider URLs, prompts or returned prose.
    if error:
        fields['error'] = 'timeout' if 'timeout' in str(error).casefold() or 'timed out' in str(error).casefold() else 'output_limit' if data.get('finish_reason')=='length' else 'model_request_failed'
    assignments = ','.join(f'{key}=?' for key in fields)
    repository.database.execute(f'UPDATE model_calls SET {assignments} WHERE id=?', (*fields.values(),attempt_id))


def record_outcome(repository, case_id, data, status, error=None):
    """Update the single attempt after task validation; preserve legacy/no-call records."""
    if data.get('duplicate_attempt'):
        return
    if data.get('attempt_id'):
        repository.database.execute('UPDATE model_calls SET status=?,error=COALESCE(error,?) WHERE id=? AND case_id IS ?',
            (status,'task_validation_failed' if error and status=='failed' else None,data['attempt_id'],case_id))
        return
    fields=usage_fields(data)
    dispatch='local' if data.get('provider')=='development_replay' else 'not_sent' if data.get('provider') in {'deterministic_table_extraction','UnavailableModelService'} or data.get('not_sent') else 'legacy'
    repository.database.execute('''INSERT INTO model_calls
      (id,case_id,provider,model_id,model_version,prompt_version,status,latency_ms,input_units,output_units,cost,created_at,
       budget_reservation_id,agent,task,requested_by,dispatch_state,usage_state,usage_flags_json,started_at,finished_at)
      VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
      ('model_'+uuid4().hex[:16],case_id,data.get('provider','not_recorded'),data.get('model_id') or 'not_configured',
       data.get('model_version'),data.get('prompt_version','unknown'),status,data.get('latency_ms'),fields['input_units'],fields['output_units'],data.get('cost'),utc_now(),
       data.get('budget_reservation_id'),data.get('agent'),data.get('task'),data.get('requested_by'),dispatch,fields['usage_state'],fields['usage_flags_json'],utc_now(),utc_now()))


def usage_view(repository, *, principal_id=None, development=False, case_id=None, agent=None, category=None,
               task=None, model=None, status=None, usage_state=None, days=30, offset=0, limit=50, call_id=None):
    """All aggregates use the same authorized scope; pagination applies only to detail."""
    if case_id and case_id != 'not_recorded':
        repository.require_case(case_id)
    clauses, params = [], []
    allowed = repository.allowed_case_ids
    if allowed is not None:
        ordered=sorted(allowed)
        case_clause='m.case_id IN ('+','.join('?' for _ in ordered)+')' if ordered else '0'
        clauses.append('('+case_clause+' OR (m.case_id IS NULL AND (m.requested_by=?'+(' OR m.requested_by IS NULL' if development else '')+')))')
        params.extend(ordered);params.append(principal_id)
    access_scope=' AND '.join(clauses) or '1'
    access_params=tuple(params)
    effective_status="CASE WHEN m.status IN ('running','returned') AND julianday(m.started_at)+MAX(120,COALESCE(m.timeout_seconds,60)+60)/86400.0<julianday('now') THEN 'interrupted' ELSE m.status END"
    for key,value in [('case_id',case_id),('agent',agent),('category',category),('task',task),('model_id',model),('status',status),('usage_state',usage_state)]:
        if value is not None:
            column=effective_status if key=='status' else 'm.'+key
            clauses.append(column+' IS NULL' if value=='not_recorded' else column+'=?')
            if value!='not_recorded':params.append(value)
    if days:
        clauses.append('m.created_at>=?');params.append((datetime.now(UTC)-timedelta(days=days)).isoformat())
    scope=' AND '.join(clauses) or '1'
    live=scope+" AND m.dispatch_state NOT IN ('local','not_sent')"
    sums="""COUNT(*) calls, COALESCE(SUM(m.input_units),0) input_units, COALESCE(SUM(m.output_units),0) output_units,
      COUNT(m.input_units) input_reports, COUNT(m.output_units) output_reports,
      SUM(CASE WHEN m.usage_state='reported' THEN 1 ELSE 0 END) reported,
      SUM(CASE WHEN m.usage_state='partial' THEN 1 ELSE 0 END) partial,
      SUM(CASE WHEN m.usage_state='unknown' THEN 1 ELSE 0 END) unknown,
      SUM(CASE WHEN m.status IN ('failed','interrupted') THEN 1 ELSE 0 END) failed,
      SUM(CASE WHEN m.retry_of IS NOT NULL THEN 1 ELSE 0 END) retries,
      SUM(CASE WHEN m.status IN ('failed','interrupted') THEN COALESCE(m.input_units,0)+COALESCE(m.output_units,0) ELSE 0 END) failed_units"""
    fields='m.id,m.case_id,c.title case_title,m.agent,m.task,m.category,m.requirement_version,m.provider,m.model_id,m.model_version,m.prompt_version,m.status,m.latency_ms,m.input_units,m.output_units,m.created_at,m.started_at,m.finished_at,m.timeout_seconds,m.dispatch_state,m.usage_state,m.retry_of,m.finish_reason,m.reasoning_units,m.cached_input_units,m.provider_total_units,m.usage_flags_json,m.error,m.origin'
    sums=sums.replace('m.status',effective_status)
    fields=fields.replace('m.status,',effective_status+' status,')
    with repository.database.read_snapshot():
        total=repository.database.fetch_one(f'SELECT {sums} FROM model_calls m WHERE {live}',params)
        total={k:v or 0 for k,v in total.items()}
        total['reported_units']=total['input_units']+total['output_units']
        groups={}
        for key in ('agent','category','case_id','task','model_id'):
            label=',MAX((SELECT title FROM cases WHERE id=m.case_id)) label' if key=='case_id' else ''
            groups[key]=repository.database.fetch_all(f'SELECT m.{key} value{label},{sums} FROM model_calls m WHERE {live} GROUP BY m.{key} ORDER BY COALESCE(SUM(m.input_units),0)+COALESCE(SUM(m.output_units),0) DESC',params)
        daily=repository.database.fetch_all(f'SELECT substr(m.created_at,1,10) day,{sums} FROM model_calls m WHERE {live} GROUP BY day ORDER BY day',params)
        records=repository.database.fetch_all(f'SELECT {fields} FROM model_calls m LEFT JOIN cases c ON c.id=m.case_id WHERE {live} ORDER BY m.created_at DESC,m.id DESC LIMIT ? OFFSET ?',(*params,limit,offset))
        selected=records[0] if records else None;lineage=[]
        if call_id:
            selected=repository.database.fetch_one(f'SELECT {fields} FROM model_calls m LEFT JOIN cases c ON c.id=m.case_id WHERE {live} AND m.id=?',(*params,call_id))
            if not selected:
                raise KeyError('Call not found in the selected usage scope')
        if selected:
            lineage=repository.database.fetch_all(f'''WITH RECURSIVE family(id) AS (
                SELECT ? UNION SELECT m.retry_of FROM model_calls m JOIN family f ON m.id=f.id WHERE m.retry_of IS NOT NULL
                UNION SELECT m.id FROM model_calls m JOIN family f ON m.retry_of=f.id)
                SELECT {fields} FROM model_calls m LEFT JOIN cases c ON c.id=m.case_id
                WHERE {access_scope} AND m.id IN (SELECT id FROM family) ORDER BY m.created_at,m.id''',(selected['id'],*access_params))
        excluded=repository.database.fetch_one(f"SELECT COUNT(*) count FROM model_calls m WHERE {scope} AND m.dispatch_state IN ('local','not_sent')",params)['count']
        activation=repository.database.fetch_one("SELECT applied_at FROM schema_migrations WHERE version='016_model_usage'")
        legacy=repository.database.fetch_one(f"SELECT COUNT(*) count FROM model_calls m WHERE {live} AND m.dispatch_state='legacy'",params)['count']
    for row in records+lineage+([selected] if selected else []):
        if 'usage_flags_json' in row:
            row['flags']=read_json(row.pop('usage_flags_json'),[])
        if row['error'] and row['error'] not in {'timeout','output_limit','model_request_failed','task_validation_failed'}:
            # Old rows may contain raw exception text; keep the new projection safe.
            row['error']='timeout' if 'timeout' in row['error'].casefold() or 'timed out' in row['error'].casefold() else 'model_request_failed'
    return {'scope':'accessible_app','case_id':case_id,'totals':total,'groups':groups,'daily':daily,'calls':records,'selected':selected,'lineage':lineage,
            'pagination':{'offset':offset,'limit':limit,'total':total['calls']},'coverage':{'activation_at':activation['applied_at'] if activation else None,'legacy_calls':legacy,'excluded_local_or_not_sent':excluded,
            'notice':'Reported token subtotals include known components only. Missing usage is not zero. Older discarded counts cannot be reconstructed.'}}
