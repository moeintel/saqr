"""Durable model-attempt records and scoped, deterministic usage projections."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from saqr.storage.database import json_text, read_json, utc_now
from saqr.contracts.roles import VERSION, OWNERS, TASK_CAPABILITIES, identity, capability_of, resolve, validate_request, identity_sql, ALIASES, ROLES

TASK_AGENTS = {task: OWNERS[cap] for task, cap in TASK_CAPABILITIES.items()}


MAX_USAGE_COUNT = (1 << 63) - 1  # SQLite signed INTEGER range.


def valid_count(value):
    return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= MAX_USAGE_COUNT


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
    parent = repository.database.fetch_one('SELECT * FROM model_calls WHERE id=?', (request.retry_of,))
    current_identity = validate_request(request)
    if (not parent or parent['case_id'] != request.case_id or identity(parent) != current_identity or parent['task'] != request.task
            or (not request.case_id and parent['requested_by'] != request.requested_by)
            or parent['status'] not in {'failed','interrupted'}):
        raise ValueError('Retry must refer to a failed attempt of the same agent, task and case')


def begin_attempt(repository, request, model, operation_key, *, origin='case_assistance', reservation=None, fingerprint=None):
    from saqr.model_service.service import ModelUnavailable, ReplayModelService, UnavailableModelService
    case = repository.require_case(request.case_id) if request.case_id else None
    agent, capability = validate_request(request)
    scope = request.case_id or 'owner:' + (request.requested_by or 'unattributed')
    key = operation_key or request.operation_key or 'attempt_' + uuid4().hex
    attempt_id, now = 'model_' + uuid4().hex[:16], utc_now()
    kind = getattr(model, 'kind', 'replay' if isinstance(model, ReplayModelService) else 'unavailable' if isinstance(model, UnavailableModelService) else 'live')
    dispatch = 'local' if kind == 'replay' else 'not_sent' if kind == 'unavailable' else 'attempted'
    with repository.database.transaction() as connection:
        prior = connection.execute('SELECT id FROM model_calls WHERE origin=? AND scope_key=? AND operation_key=?', (origin, scope, key)).fetchone()
        if prior:
            raise ModelUnavailable('This operation already reserved a model attempt; use its saved result instead of calling again',
                                   attribution={'duplicate_attempt': True})
        if request.retry_of:
            parent = connection.execute('SELECT * FROM model_calls WHERE id=?', (request.retry_of,)).fetchone()
            if (not parent or parent['case_id'] != request.case_id or identity(parent) != (agent, capability) or parent['task'] != request.task
                    or (not request.case_id and parent['requested_by'] != request.requested_by)
                    or parent['status'] not in {'failed', 'interrupted'}):
                raise ValueError('Retry must refer to a failed attempt of the same agent, task and case')
        connection.execute('''INSERT INTO model_calls
          (id,case_id,provider,model_id,prompt_version,status,created_at,agent,task,category,requirement_version,
           origin,scope_key,operation_key,requested_by,retry_of,started_at,timeout_seconds,dispatch_state,budget_reservation_id,accounting_version,request_fingerprint,execution_owner_id,role_contract_version,capability)
          VALUES (?,?,?,?,?,'running',?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
          (attempt_id,request.case_id,'development_replay' if dispatch=='local' else 'openai_compatible' if dispatch=='attempted' else 'UnavailableModelService',
           getattr(model,'model_id','fixture' if dispatch=='local' else 'not_configured'),request.prompt_version,now,agent,request.task,
           case['category'] if case else None,case['active_requirement_version'] if case else None,
           origin,scope,key,request.requested_by,request.retry_of,now,request.timeout_seconds or getattr(model,'timeout_seconds',60),dispatch,reservation,2 if fingerprint else 1,fingerprint,getattr(model,'execution_owner_id',None),VERSION,capability))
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


def record_outcome(repository, case_id, data, status, error=None, *, connection=None):
    """Update the single attempt after task validation; preserve legacy/no-call records."""
    if data.get('duplicate_attempt'):
        return
    if data.get('attempt_id'):
        execute=connection.execute if connection is not None else repository.database.execute
        changed=execute('UPDATE model_calls SET status=?,error=COALESCE(error,?) WHERE id=? AND case_id IS ?'+(" AND status='returned'" if connection is not None else ''),
            (status,'task_validation_failed' if error and status=='failed' else None,data['attempt_id'],case_id))
        if connection is not None and changed.rowcount!=1:
            from saqr.model_service.receipts import AccountingUnavailable
            raise AccountingUnavailable('Atomic task publication requires its exact returned model attempt')
        return
    if connection is not None:
        from saqr.model_service.receipts import AccountingUnavailable
        raise AccountingUnavailable('Atomic task publication requires its exact admitted model attempt')
    fields=usage_fields(data)
    dispatch='local' if data.get('provider')=='development_replay' else 'not_sent' if data.get('provider') in {'deterministic_table_extraction','UnavailableModelService'} or data.get('not_sent') else None
    if dispatch is None:
        from saqr.model_service.receipts import AccountingUnavailable, UsageReceipts
        try:
            UsageReceipts(repository).block()
        except Exception as exc:
            raise AccountingUnavailable('Unproven outcome and blocking-marker storage failed') from exc
        raise AccountingUnavailable('Outcome has no admitted attempt or verified local/not-sent provenance')
    agent, capability = resolve(data.get('agent'), data.get('capability'), task=data.get('task'), allow_unassigned=True)
    repository.database.execute('''INSERT INTO model_calls
      (id,case_id,provider,model_id,model_version,prompt_version,status,latency_ms,input_units,output_units,cost,created_at,
       budget_reservation_id,agent,task,requested_by,dispatch_state,usage_state,usage_flags_json,started_at,finished_at,role_contract_version,capability)
      VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
      ('model_'+uuid4().hex[:16],case_id,data.get('provider','not_recorded'),data.get('model_id') or 'not_configured',
       data.get('model_version'),data.get('prompt_version','unknown'),status,data.get('latency_ms'),fields['input_units'],fields['output_units'],data.get('cost'),utc_now(),
       data.get('budget_reservation_id'),agent,data.get('task'),data.get('requested_by'),dispatch,fields['usage_state'],fields['usage_flags_json'],utc_now(),utc_now(),VERSION,capability))


def brief_completion_proof(connection, attempt):
    """Exact committed application evidence; no inference from tokens or a reply."""
    if (attempt['origin'] != 'case_assistance' or capability_of(attempt) != 'brief' or attempt['task'] != 'intake'
            or attempt['scope_key'] != attempt['case_id'] or attempt['accounting_version'] != 2
            or not attempt['request_fingerprint'] or not attempt['usage_receipt_sha256']):
        return None
    preparation = connection.execute('SELECT * FROM sourcing_preparations WHERE id=? AND case_id=?',
                                    (attempt['operation_key'], attempt['case_id'])).fetchone()
    if not preparation and connection.execute("SELECT 1 FROM sqlite_master WHERE name='sourcing_preparation_batches'").fetchone():
        packet = connection.execute('SELECT * FROM sourcing_preparation_batches WHERE id=?', (attempt['operation_key'],)).fetchone()
        if packet and packet['status'] == 'accepted' and packet['result_json']:
            preparation = connection.execute('SELECT * FROM sourcing_preparations WHERE id=? AND case_id=?',
                                            (packet['preparation_id'], attempt['case_id'])).fetchone()
            if preparation:
                summary = read_json(preparation['result_json'], {})
                count = connection.execute("SELECT count(*) FROM sourcing_preparation_batches WHERE preparation_id=? AND status='accepted'", (preparation['id'],)).fetchone()[0]
                if not summary.get('text_traversal_complete') or count != summary.get('packet_count'):
                    return None
    if (not preparation or preparation['status'] != 'succeeded'
            or preparation['actor_id'] != attempt['requested_by']
            or not preparation['owner_id'] or preparation['owner_id'] != attempt['execution_owner_id']):
        return None
    command_key = 'prepared:' + preparation['id']
    command = connection.execute('''SELECT result_json FROM working_brief_commands
        WHERE case_id=? AND actor_id=? AND request_key=? AND kind='patch' ''',
        (attempt['case_id'], preparation['actor_id'], command_key)).fetchone()
    try:
        result = read_json(preparation['result_json'], {})
        committed = read_json(command['result_json'], {}) if command else {}
        version = result.get('draft_version')
        if type(version) is not int or version < 2 or committed.get('draft_version') != version:
            return None
    except (ValueError, TypeError, AttributeError):
        return None
    if not connection.execute('SELECT 1 FROM working_brief_versions WHERE case_id=? AND version=? AND created_by=?',
                              (attempt['case_id'], version, preparation['actor_id'])).fetchone():
        return None
    if not connection.execute('''SELECT 1 FROM audit_log WHERE case_id=? AND actor=? AND event_type='sourcing_prepared'
        AND json_extract(detail_json,'$.id')=? AND json_extract(detail_json,'$.status')='succeeded' ''',
        (attempt['case_id'], preparation['actor_id'], preparation['id'])).fetchone():
        return None
    return dict(preparation_id=preparation['id'], command_request_key=command_key, draft_version=version,
                usage_receipt_sha256=attempt['usage_receipt_sha256'])


def finish_preparation_attempt(repository, connection, case_id, preparation_id, status):
    """Called in the preparation transaction. Never rewrite receipt/usage fields."""
    from saqr.model_service.receipts import AccountingUnavailable
    rows = connection.execute("SELECT * FROM model_calls WHERE case_id=? AND operation_key=? AND origin='case_assistance'",
                              (case_id, preparation_id)).fetchall()
    batched = connection.execute("SELECT 1 FROM sqlite_master WHERE name='sourcing_preparation_batches'").fetchone() and connection.execute(
        'SELECT 1 FROM sourcing_preparation_batches WHERE preparation_id=?', (preparation_id,)).fetchone()
    if batched:
        rows = connection.execute("SELECT m.* FROM model_calls m JOIN sourcing_preparation_batches b ON b.id=m.operation_key WHERE m.case_id=? AND b.preparation_id=? AND m.origin='case_assistance'", (case_id, preparation_id)).fetchall()
    if not rows and status != 'succeeded':
        return  # Setup can fail before a model attempt exists.
    if not rows or (not batched and len(rows) != 1):
        raise AccountingUnavailable('Preparation has no unique admitted model attempt')
    if batched and status == 'succeeded':
        count = connection.execute('SELECT count(*) FROM sourcing_preparation_batches WHERE preparation_id=?', (preparation_id,)).fetchone()[0]
        reused = _reused_preparation_packets(connection, case_id, preparation_id)
        if len(rows) + reused != count or len({row['operation_key'] for row in rows}) != len(rows):
            raise AccountingUnavailable('Every packet requires one unique admitted attempt')
    for raw in rows:
        _finish_preparation_row(repository, connection, case_id, preparation_id, status, dict(raw))


def _reused_preparation_packets(connection, case_id, preparation_id):
    """Validate exact old provenance without rewriting or recharging old attempts."""
    from saqr.model_service.receipts import AccountingUnavailable
    current = connection.execute('SELECT * FROM sourcing_preparations WHERE id=? AND case_id=?', (preparation_id, case_id)).fetchone()
    summary = read_json(current['result_json'], {})
    ids = summary.get('reused_packet_ids', [])
    if not ids:
        return 0
    parent = connection.execute('SELECT * FROM sourcing_preparations WHERE id=? AND case_id=? AND actor_id=?',
        (summary.get('continued_from'), case_id, current['actor_id'])).fetchone()
    if (not parent or parent['status'] != 'fallback' or parent['basis'] != current['basis']
            or read_json(parent['result_json'])['deadline'] != summary['deadline'] or len(set(ids)) != len(ids)):
        raise AccountingUnavailable('Saved packet provenance changed')
    for ident in ids:
        old = connection.execute("SELECT * FROM sourcing_preparation_batches WHERE id=? AND status='accepted'", (ident,)).fetchone()
        ancestor = connection.execute('SELECT * FROM sourcing_preparations WHERE id=? AND case_id=? AND actor_id=?',
            (old['preparation_id'] if old else '', case_id, current['actor_id'])).fetchone()
        if (not ancestor or ancestor['status'] != 'fallback' or ancestor['basis'] != current['basis']
                or read_json(ancestor['result_json'])['deadline'] != summary['deadline']
                or old['preparation_id'] != parent['id'] and ident not in read_json(parent['result_json']).get('reused_packet_ids', [])):
            raise AccountingUnavailable('Saved packet does not belong to the reviewed continuation')
        new = connection.execute("SELECT * FROM sourcing_preparation_batches WHERE preparation_id=? AND ordinal=? AND status='accepted'", (preparation_id, old['ordinal'] if old else -1)).fetchone()
        call = connection.execute('SELECT m.*,b.status budget_status FROM model_calls m JOIN budget_reservations b ON b.id=m.budget_reservation_id WHERE m.operation_key=? AND m.case_id=?', (ident,case_id)).fetchone()
        if (not old or not new or not call or call['usage_state'] != 'reported' or call['budget_status'] != 'settled'
                or call['finish_reason'] != 'stop' or call['provider_outcome'] != 'response'
                or call['requested_by'] != current['actor_id'] or call['execution_owner_id'] != ancestor['owner_id']
                or not call['usage_receipt_sha256'] or old['result_json'] != new['result_json']):
            raise AccountingUnavailable('Saved packet lacks its exact settled original attempt')
    return len(ids)


def _finish_preparation_row(repository, connection, case_id, preparation_id, status, row):
    from saqr.model_service.receipts import AccountingUnavailable
    preparation = connection.execute('SELECT actor_id,owner_id,status FROM sourcing_preparations WHERE id=? AND case_id=?',
                                     (preparation_id, case_id)).fetchone()
    if (not preparation or preparation['status'] != status or row['scope_key'] != case_id
            or capability_of(row) != 'brief' or row['task'] != 'intake'
            or row['requested_by'] != preparation['actor_id'] or row['execution_owner_id'] != preparation['owner_id']):
        raise AccountingUnavailable('Preparation attempt identity does not match its native work')
    if status == 'succeeded' and (row['status'] != 'returned' or row['error'] is not None
                                or not brief_completion_proof(connection, row)):
        raise AccountingUnavailable('Preparation completion lacks its exact native application proof')
    if row['status'] != 'returned':
        return  # A provider failure keeps its original terminal error and accounting.
    target = 'succeeded' if status == 'succeeded' else 'failed'
    connection.execute("UPDATE model_calls SET status=?,error=COALESCE(error,?) WHERE id=? AND status='returned'",
                       (target, None if target == 'succeeded' else 'task_validation_failed', row['id']))
    repository._audit(connection, case_id, 'Model Service', 'brief_model_outcome_recorded',
                      dict(attempt_id=row['id'], preparation_id=preparation_id, previous_status=row['status'],
                           status=target, basis='atomic_preparation_result'))


def recover_interrupted(repository):
    """Called under the receipt lock, after replay; never infer usage or resend."""
    from saqr.model_service.lifecycle import owner_has_exited
    from saqr.model_service.receipts import AccountingUnavailable
    rows = repository.database.fetch_all("SELECT * FROM model_calls WHERE status IN ('running','returned')")
    for row in rows:
        if not repository.allows_case(row['case_id']) or not owner_has_exited(repository.database.path, row['execution_owner_id']):
            continue
        flags = read_json(row['usage_flags_json'], [])
        if not row['usage_receipt_sha256']:
            unobserved = row['status']=='running' and row['finished_at'] is None and row['usage_state']=='unknown' and all(
                row[key] is None for key in ('input_units','output_units','reasoning_units','cached_input_units',
                    'provider_total_units','http_status','provider_request_id','provider_response_id',
                    'provider_outcome','model_version','cost','latency_ms','finish_reason'))
            if not unobserved:
                raise AccountingUnavailable('An observed attempt lacks its durable usage receipt')
            flags = list(dict.fromkeys([*flags, 'response_unobserved']))
        now = utc_now()
        with repository.database.transaction() as connection:
            changed = connection.execute("""UPDATE model_calls SET status='interrupted',interrupted_at=?,
                finished_at=COALESCE(finished_at,?),error=COALESCE(error,'interrupted'),usage_flags_json=?
                WHERE id=? AND status IN ('running','returned')""", (now,now,json_text(flags),row['id'])).rowcount
            if changed:
                repository._audit(connection, row['case_id'], 'Model Service', 'model_attempt_interrupted',
                    {'attempt_id':row['id'],'execution_owner_id':row['execution_owner_id'],'basis':'execution_owner_exited'})


def recover_pending_work(repository):
    """Release pending local artifacts only after failed work or proven exit."""
    from saqr.model_service.lifecycle import owner_has_exited
    for table, pending, message in (
        ('agent_conversations','pending','Reply interrupted. Your message and usage remain saved; retry explicitly.'),
        ('generation_drafts','generating','Generation was interrupted. Accepted text is preserved; retry explicitly.'),
    ):
        rows = repository.database.fetch_all(f"""SELECT t.id,t.case_id,t.model_json,
            m.status attempt_status,m.execution_owner_id attempt_owner FROM {table} t LEFT JOIN model_calls m
            ON m.origin='case_assistance' AND m.scope_key=t.case_id AND m.operation_key=t.id
                AND m.operation_key IS NOT NULL WHERE t.status=?""", (pending,))
        for row in rows:
            if not repository.allows_case(row['case_id']):
                continue
            owner = read_json(row['model_json'],{}).get('execution_owner_id') or row['attempt_owner']
            failed = row['attempt_status'] in {'failed','interrupted'}
            if not failed and not owner_has_exited(repository.database.path, owner):
                continue
            with repository.database.transaction() as connection:
                extra = ',updated_at=?' if table=='generation_drafts' else ''
                params = [message] + ([utc_now()] if extra else []) + [row['id'],pending]
                changed = connection.execute(f"UPDATE {table} SET status='failed',error=?{extra} WHERE id=? AND status=?",params).rowcount
                if changed:
                    repository._audit(connection,row['case_id'],'Model Service','pending_work_interrupted',
                        {'record_id':row['id'],'source_table':table,'basis':'model_attempt_failed' if failed else 'execution_owner_exited'})


def exact_usage_row(row):
    """Decode the aggregate's decimal text before any addition or sorting."""
    return {key: int(value or 0) if key in {'input_units','output_units','failed_units'}
            else value if value is not None or key in {'value','label','day'} else 0
            for key,value in row.items()}


def reconcile_usage(totals, groups, daily):
    """Every partition must match the same authorized snapshot, including null buckets."""
    fields = ('calls','input_units','output_units','input_reports','output_reports',
              'reported','partial','unknown','failed','retries','failed_units')
    if any(sum(row[field] for row in partition) != totals[field]
           for partition in [*groups.values(),daily] for field in fields):
        from saqr.model_service.receipts import AccountingUnavailable
        raise AccountingUnavailable('Usage totals failed reconciliation; stored records are unchanged')


def usage_view(repository, *, principal_id=None, development=False, case_id=None, agent=None, capability=None, category=None,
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
    effective_status="m.status"
    if agent in ALIASES:
        legacy_capability = ALIASES[agent]['capability']
        if capability is not None and capability != legacy_capability:
            raise ValueError('Agent filter and capability disagree')
        capability, agent = legacy_capability, ALIASES[agent]['role']
    if agent is not None and agent not in {*ROLES, 'not_recorded'}:
        raise ValueError('Unknown role filter')
    for key,value in [('case_id',case_id),('agent',agent),('capability',capability),('category',category),('task',task),('model_id',model),('status',status),('usage_state',usage_state)]:
        if key=='status' and value in {'succeeded','completed'}:
            clauses.append("m.status IN ('succeeded','completed')")
            continue
        if value is not None:
            column=identity_sql(key) if key in {'agent','capability'} else effective_status if key=='status' else 'm.'+key
            clauses.append(column+' IS NULL' if value=='not_recorded' else column+'=?')
            if value!='not_recorded':params.append(value)
    if days:
        clauses.append('m.created_at>=?');params.append((datetime.now(UTC)-timedelta(days=days)).isoformat())
    scope=' AND '.join(clauses) or '1'
    live=scope+" AND m.dispatch_state NOT IN ('local','not_sent')"
    sums="""COUNT(*) calls, COALESCE(exact_token_sum(m.input_units),'0') input_units, COALESCE(exact_token_sum(m.output_units),'0') output_units,
      COUNT(m.input_units) input_reports, COUNT(m.output_units) output_reports,
      SUM(CASE WHEN m.usage_state='reported' THEN 1 ELSE 0 END) reported,
      SUM(CASE WHEN m.usage_state='partial' THEN 1 ELSE 0 END) partial,
      SUM(CASE WHEN m.usage_state='unknown' THEN 1 ELSE 0 END) unknown,
      SUM(CASE WHEN m.status IN ('failed','interrupted') THEN 1 ELSE 0 END) failed,
      SUM(CASE WHEN m.retry_of IS NOT NULL THEN 1 ELSE 0 END) retries,
      COALESCE(exact_token_sum(CASE WHEN m.status IN ('failed','interrupted') THEN m.input_units END,
          CASE WHEN m.status IN ('failed','interrupted') THEN m.output_units END),'0') failed_units"""
    fields='m.id,m.case_id,c.title case_title,m.agent,m.capability,m.role_contract_version,m.task,m.category,m.requirement_version,m.provider,m.model_id,m.model_version,m.prompt_version,m.status,m.latency_ms,m.input_units,m.output_units,m.created_at,m.started_at,m.finished_at,m.timeout_seconds,m.dispatch_state,m.usage_state,m.retry_of,m.finish_reason,m.reasoning_units,m.cached_input_units,m.provider_total_units,m.usage_flags_json,m.error,m.origin'
    fields+=',m.accounting_version,m.request_fingerprint,m.provider_request_id,m.provider_response_id,m.http_status,m.provider_outcome,m.usage_receipt_sha256,m.interrupted_at'
    fields+=",(m.status IN ('running','returned') AND m.execution_owner_id IS NULL) recovery_unconfirmed"
    fields+=" ,(SELECT json_extract(a.detail_json,'$.basis') FROM audit_log a WHERE a.id='usage_attribution_'||m.id AND a.event_type='usage_agent_recovered') agent_attribution"
    fields+=" ,(SELECT json_extract(a.detail_json,'$.basis') FROM audit_log a WHERE a.case_id=m.case_id AND a.event_type='brief_model_outcome_recovered' AND json_extract(a.detail_json,'$.attempt_id')=m.id ORDER BY a.rowid DESC LIMIT 1) application_recovery"
    sums=sums.replace('m.status',effective_status)
    fields=fields.replace('m.status,',effective_status+' status,')
    with repository.database.read_snapshot():
        total=repository.database.fetch_one(f'SELECT {sums} FROM model_calls m WHERE {live}',params)
        total=exact_usage_row(total)
        total['reported_units']=total['input_units']+total['output_units']
        groups={}
        for key in ('agent','capability','category','case_id','task','model_id'):
            label=',MAX((SELECT title FROM cases WHERE id=m.case_id)) label' if key=='case_id' else ''
            column = identity_sql(key) if key in {'agent','capability'} else 'm.' + key
            groups[key]=[exact_usage_row(row) for row in repository.database.fetch_all(
                f'SELECT {column} value{label},{sums} FROM model_calls m WHERE {live} GROUP BY {column}',params)]
            groups[key].sort(key=lambda row: row['input_units']+row['output_units'],reverse=True)
        daily=[exact_usage_row(row) for row in repository.database.fetch_all(
            f'SELECT substr(m.created_at,1,10) day,{sums} FROM model_calls m WHERE {live} GROUP BY day ORDER BY day',params)]
        reconcile_usage(total,groups,daily)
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
        pending=repository.database.fetch_one(f"SELECT COUNT(*) n FROM model_calls m WHERE {live} AND m.accounting_version=2 AND m.usage_receipt_sha256 IS NULL AND m.interrupted_at IS NULL",params)['n']
        unconfirmed=repository.database.fetch_one(f"SELECT COUNT(*) n FROM model_calls m WHERE {live} AND m.status IN ('running','returned') AND m.execution_owner_id IS NULL",params)['n']
        legacy=repository.database.fetch_one(f"SELECT COUNT(*) count FROM model_calls m WHERE {live} AND m.dispatch_state='legacy'",params)['count']
    for row in records+lineage+([selected] if selected else []):
        row['owner_role'], row['effective_capability'] = identity(row)
        if 'usage_flags_json' in row:
            row['flags']=read_json(row.pop('usage_flags_json'),[])
        if row['error'] and row['error'] not in {'timeout','output_limit','model_request_failed','task_validation_failed','interrupted'}:
            # Old rows may contain raw exception text; keep the new projection safe.
            row['error']='timeout' if 'timeout' in row['error'].casefold() or 'timed out' in row['error'].casefold() else 'model_request_failed'
    return {'scope':'accessible_app','case_id':case_id,'totals':total,'groups':groups,'daily':daily,'calls':records,'selected':selected,'lineage':lineage,
            'pagination':{'offset':offset,'limit':limit,'total':total['calls']},'coverage':{'activation_at':activation['applied_at'] if activation else None,'legacy_calls':legacy,'excluded_local_or_not_sent':excluded,'accounting_pending':pending,'recovery_unconfirmed':unconfirmed,
            'notice':'Reported token subtotals include known components only. Missing usage is not zero. Older discarded counts cannot be reconstructed.'}}
