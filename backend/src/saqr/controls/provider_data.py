"""Recorded permission for a named receiving service, purpose and current case.

Native case access never supplies third-party processing permission. Approval is
an explicit Data Owner statement, not a software certification of legal terms.
"""
from contextlib import nullcontext
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from saqr.storage.database import json_digest, json_text, read_json
from saqr.controls.access import AccessService
from saqr.controls.operations import timestamp


def source_material(repository, case_id):
    case=repository.require_case(case_id)
    fields={k:case.get(k) for k in ('id','title','description','category','jurisdiction','language','active_requirement_version','active_authority_version','mandate','completion')}
    records={}
    # Bind exact native rows, not only IDs or a last-updated timestamp. Generated
    # prose and usage are excluded: they do not change permission for the inputs.
    for table in ('requirement_versions','evidence','quotations','documents','messages','unresolved_questions'):
        records[table]=repository.database.fetch_all(f'SELECT * FROM {table} WHERE case_id=? ORDER BY id',(case_id,))
        if table == 'documents':
            for document in records[table]:
                document.pop('upload_request_key', None)  # Transport deduplication is not source material.
                document.pop('role_contract_version', None)
                document.pop('capability', None)
    from saqr.storage.working_brief import workspace
    if workspace(repository.database, case_id) is not None:
        tables = ['working_briefs','working_brief_versions','working_question_versions','working_decisions']
        if repository.database.fetch_one("SELECT name FROM sqlite_master WHERE type='table' AND name='working_statements'"):
            tables.append('working_statements')
        for table in tables:
            records[table] = repository.database.fetch_all(f'SELECT * FROM {table} WHERE case_id=? ORDER BY rowid', (case_id,))
    return {'case':fields,'records':records}


def source_digest(repository, case_id):
    return json_digest({**source_material(repository, case_id),
                        'time_sensitive_context':repository.context_fingerprint(case_id)})


class ProviderDataPermissions:
    def __init__(self, repository):
        self.repository=repository;self.database=repository.database

    def require_publication(self, case_id, model, attribution, *, tasks):
        """Recheck the actual dispatch permission under the caller's writer lock."""
        from saqr.model_service.service import accounted_model, ModelRequest
        service=accounted_model(model,self.repository)
        if service.kind!='live':return
        if (attribution.get('provider')=='deterministic_table_extraction'
                and attribution.get('fact_method')=='explicit_table' and not attribution.get('attempt_id')):
            return  # Only native fallback facts are being published.
        proof=attribution.get('publication_permission')
        if (not isinstance(proof,dict) or set(proof)!={'id','source_digest','provider_binding','task'}
                or any(not isinstance(value,str) or not value for value in proof.values())
                or proof['provider_binding']!=service.binding_id or proof['task'] not in tasks):
            raise PermissionError('The original model-processing permission is unavailable for publication')
        attempt=self.database.fetch_one('SELECT case_id,task,origin FROM model_calls WHERE id=?',
                                       (attribution.get('attempt_id'),))
        if (not attempt or attempt['case_id']!=case_id or attempt['task']!=proof['task']
                or attempt['origin']!='case_assistance'):
            raise PermissionError('The model reply does not match its native case and task')
        current=self.require(ModelRequest(proof['task'],'',{},case_id=case_id),service.binding_id,
                             approval_id=proof['id'])
        if current!={'id':proof['id'],'source_digest':proof['source_digest']}:
            raise PermissionError('The original model-processing permission changed before publication')

    def approve(self, *, case_id, provider_binding, tasks, approved_by, reason, hours=24, terms_confirmed=False,
                expected_source_digest=None, expected_provider_binding=None, _connection=None):
        access=AccessService(self.database);principal=access.get_principal(approved_by)
        from saqr.storage.model_usage import TASK_AGENTS
        if not access.permits(principal,'data:approve')[0] or not access.permits(principal,'case:view',case_id)[0]:
            raise PermissionError('A current Data Owner with case access must record provider permission')
        if (terms_confirmed is not True or not isinstance(reason,str) or len(reason.strip())<30
                or not isinstance(provider_binding,str) or len(provider_binding)!=64 or any(c not in '0123456789abcdef' for c in provider_binding)
                or not isinstance(tasks,list) or not tasks or len(tasks)>20
                or any(not isinstance(t,str) or t not in {*TASK_AGENTS,'agent_conversation'} for t in tasks)
                or type(hours) is not int or not 1<=hours<=168):
            raise ValueError('Name the receiving service, exact tasks, data/use/terms and a finite expiry')
        digest=source_digest(self.repository,case_id)
        if ((expected_source_digest is not None and expected_source_digest != digest)
                or (expected_provider_binding is not None and expected_provider_binding != provider_binding)):
            raise ValueError('Case data or receiving service changed. Reopen AI setup and review the current details before approving.')
        ident='processing_'+uuid4().hex;expires=(datetime.now(UTC)+timedelta(hours=hours)).isoformat()
        with (nullcontext(_connection) if _connection is not None else self.database.transaction()) as con:
            principal=access.get_principal(approved_by)
            if not access.permits(principal,'data:approve')[0] or not access.permits(principal,'case:view',case_id)[0]:
                raise PermissionError('Data Owner or case access changed during approval')
            if source_digest(self.repository,case_id)!=digest:raise ValueError('Case sources changed during approval')
            con.execute('INSERT INTO provider_data_approvals VALUES (?,?,?,?,?,?,?,?,?,NULL)',
                        (ident,case_id,provider_binding,json_text(sorted(set(tasks))),digest,approved_by,reason,expires,timestamp()))
            self.repository._audit(con,case_id,approved_by,'provider_data_approved',{'approval_id':ident,'provider_binding':provider_binding,'tasks':tasks,'source_digest':digest,'expires_at':expires})
            from saqr.workflows.goal_runner import source_changed
            source_changed(self.repository, con, case_id, approved_by)
        return {'id':ident,'case_id':case_id,'tasks':tasks,'source_digest':digest,'expires_at':expires}

    def revoke(self, ident, actor):
        access=AccessService(self.database);principal=access.get_principal(actor)
        row=self.database.fetch_one('SELECT * FROM provider_data_approvals WHERE id=?',(ident,))
        if not row or not access.permits(principal,'data:approve')[0] or not access.permits(principal,'case:view',row['case_id'])[0]:
            raise PermissionError('Current Data Owner and case access are required')
        with self.database.transaction() as con:
            principal=access.get_principal(actor)
            if not access.permits(principal,'data:approve')[0] or not access.permits(principal,'case:view',row['case_id'])[0]:
                raise PermissionError('Current Data Owner and case access are required')
            con.execute('UPDATE provider_data_approvals SET revoked_at=? WHERE id=?',(timestamp(),ident))
            self.repository._audit(con,row['case_id'],actor,'provider_data_revoked',{'approval_id':ident})
            from saqr.workflows.goal_runner import source_changed
            source_changed(self.repository, con, row['case_id'], actor)

    def approve_engagement(self,case_id,supplier_id,run_id,payload,*,provider_binding,approved_by):
        """Explicit finite permission for an exact conversation projection.

        Mail-thread scope prospectively covers only records admitted from the
        approved account, sender and native reply chain. It does not cover
        arbitrary case uploads, directory records, manual events or evaluations.
        """
        from saqr.workflows.engagement import mandate_actor,material_context
        from saqr.language.engagement import VERSION
        access=AccessService(self.database)
        def actor():
            owner=access.get_principal(approved_by)
            if not access.permits(owner,'data:approve')[0] or not access.permits(owner,'case:view',case_id)[0]:raise PermissionError('A current Data Owner with case access must approve this conversation use')
        actor();self.repository.require_supplier(case_id,supplier_id)
        with self.database.transaction() as con,self.database.bind_reads(con):
            actor()
            run=self.database.fetch_one('SELECT * FROM engagement_runs WHERE id=? AND case_id=? AND supplier_id=?',(run_id,case_id,supplier_id))
            if not run:raise KeyError('The finite conversation is not in this supplier thread')
            mandate_actor(self.repository,run)
            plan=read_json(run['plan_json'])
            if run['status'] not in {'queued','waiting','paused','escalated'}:raise ValueError('Approve processing for a current finite conversation before its next request')
            if payload.expected_plan_digest!=run['plan_digest'] or payload.expected_provider_binding!=provider_binding:
                raise ValueError('The receiving AI service or exact disclosure mandate changed before approval')
            if not datetime.now(UTC)<payload.expires_at<=datetime.fromisoformat(plan['deadline']):raise ValueError('Processing permission cannot extend the original conversation deadline')
            if run['material_context']!=material_context(self.repository,case_id,supplier_id):raise ValueError('Review current case terms and recheck Qualification and Comparison first')
            scope={'prompt_version':VERSION,'material_context':run['material_context'],'max_calls':plan['max_model_calls'],
                   'deadline':plan['deadline'],'recipient':plan['recipient'],'projection':'engagement-only-v2'}
            if payload.scope=='saved_snapshot':
                scope['case_source_digest']=source_digest(self.repository,case_id)
            else:
                from saqr.controls.mailbox import MailboxPermissions
                _,_,mail_permission,profile=MailboxPermissions(self.repository).require_run(run_id,for_approval=True)
                if payload.expires_at>datetime.fromisoformat(mail_permission['expires_at']):raise ValueError('AI processing permission cannot outlive current mail source/use permission')
                scope['mail_profile_binding']=json_digest(profile.model_dump(mode='json'))
            raw=payload.model_dump(mode='json')
            prior=con.execute('SELECT * FROM engagement_processing_permissions WHERE approved_by=? AND request_key=?',(approved_by,payload.request_key)).fetchone()
            if prior:
                if prior['run_id']!=run_id or read_json(prior['approval_json'])!=raw:raise ValueError('This processing request already belongs to different reviewed inputs')
                return {'id':prior['id'],'scope':prior['scope'],'expires_at':prior['expires_at']}
            if con.execute('SELECT count(*) FROM engagement_processing_permissions WHERE run_id=?',(run_id,)).fetchone()[0]>=100:
                raise ValueError('This conversation has reached its complete retained AI-permission bound')
            ident='engagement_processing_'+uuid4().hex
            con.execute('''INSERT INTO engagement_processing_permissions(id,run_id,provider_binding,plan_digest,scope,scope_json,approved_by,request_key,approval_json,expires_at,created_at)
                           VALUES (?,?,?,?,?,?,?,?,?,?,?)''',(ident,run_id,provider_binding,run['plan_digest'],payload.scope,json_text(scope),approved_by,payload.request_key,json_text(raw),payload.expires_at.astimezone(UTC).isoformat(),timestamp()))
            self.repository._audit(con,case_id,approved_by,'engagement_processing_approved',{'approval_id':ident,'run_id':run_id,'provider_binding':provider_binding,'plan_digest':run['plan_digest'],'scope':payload.scope,'expires_at':payload.expires_at.isoformat()})
        return {'id':ident,'scope':payload.scope,'expires_at':payload.expires_at.isoformat()}

    def revoke_engagement(self,ident,actor):
        access=AccessService(self.database)
        with self.database.transaction() as con,self.database.bind_reads(con):
            row=self.database.fetch_one('''SELECT p.*,r.case_id FROM engagement_processing_permissions p JOIN engagement_runs r ON r.id=p.run_id WHERE p.id=?''',(ident,))
            if not row:raise KeyError('Conversation processing permission not found')
            owner=access.get_principal(actor)
            if not access.permits(owner,'data:approve')[0] or not access.permits(owner,'case:view',row['case_id'])[0]:raise PermissionError('Current Data Owner and case access are required')
            con.execute('UPDATE engagement_processing_permissions SET revoked_at=coalesce(revoked_at,?) WHERE id=?',(timestamp(),ident))
            self.repository._audit(con,row['case_id'],actor,'engagement_processing_revoked',{'approval_id':ident,'run_id':row['run_id']})

    def engagement_view(self,run,binding):
        """Current source/use receipts, without publishing prompts or account secrets."""
        from saqr.workflows.engagement import conversation_context
        self.repository.require_result_read(run['case_id'])
        rows=self.database.fetch_all('SELECT * FROM engagement_processing_permissions WHERE run_id=? ORDER BY rowid DESC LIMIT 101',(run['id'],))
        if len(rows)>100:raise ValueError('The complete retained AI-permission display bound is exceeded')
        context=None;context_error=None
        if rows:
            try:context=conversation_context(self.repository,run)
            except (ValueError,PermissionError,KeyError) as exc:context_error=str(exc)
        result=[]
        for permit in rows:
            item={key:permit[key] for key in ('id','scope','expires_at','revoked_at')}
            try:
                if context_error:raise PermissionError(context_error)
                self._require_engagement_grant(permit,run,context,binding,for_approval=True)
                item['status']='current'
            except (ValueError,PermissionError,KeyError) as exc:
                item.update(status='blocked',reason=str(exc))
            result.append(item)
        return result

    def _require_engagement_grant(self,permit,run,context,binding,*,for_approval=False):
        from saqr.language.engagement import VERSION
        from saqr.workflows.engagement import mandate_actor,material_context
        mandate_actor(self.repository,run)
        plan=read_json(run['plan_json'])
        if (permit['revoked_at'] or permit['provider_binding']!=binding or permit['plan_digest']!=run['plan_digest']
                or datetime.fromisoformat(permit['expires_at'])<=datetime.now(UTC)):
            raise PermissionError('This AI permission was revoked, expired or names a different service or mandate')
        if (datetime.fromisoformat(plan['deadline'])<=datetime.now(UTC)
                or run['material_context']!=material_context(self.repository,run['case_id'],run['supplier_id'])):
            raise PermissionError('The original conversation deadline or current case terms require review')
        access=AccessService(self.database)
        owner=access.get_principal(permit['approved_by'])
        if not access.permits(owner,'data:approve')[0] or not access.permits(owner,'case:view',run['case_id'])[0]:
            raise PermissionError('The approving Data Owner no longer has current case access')
        scope=read_json(permit['scope_json'])
        if scope.get('prompt_version')!=VERSION:
            raise PermissionError('Conversation instructions changed; approve the current AI source/use scope. Original limits and history remain.')
        if (scope.get('material_context')!=run['material_context']
                or scope.get('max_calls')!=plan['max_model_calls'] or scope.get('deadline')!=plan['deadline'] or scope.get('recipient')!=plan['recipient']):
            raise PermissionError('The original AI processing scope no longer matches this conversation')
        if permit['scope']=='saved_snapshot':
            if scope.get('case_source_digest')!=source_digest(self.repository,run['case_id']):
                raise PermissionError('Case sources changed after the saved-snapshot permission')
        else:self._require_mail_projection(run,context,scope,for_approval=for_approval)

    def require_engagement(self,request,binding,*,approval_id=None):
        from saqr.workflows.engagement import mandate_actor,material_context,request_identity,validate_conversation_context
        from saqr.language.engagement import VERSION
        if (request.prompt_version!=VERSION or request.task!='clarification' or request.agent!='supplier_engagement' or request.capability!='outreach'
                or not request.session_id or not request.operation_key or request.retry_of):raise PermissionError('This request is not the exact finite Engagement operation')
        self.repository.require_case(request.case_id)
        run=self.database.fetch_one('SELECT * FROM engagement_runs WHERE id=? AND case_id=?',(request.session_id,request.case_id))
        if not run:raise PermissionError('The source conversation is unavailable in this case')
        mandate_actor(self.repository,run)
        if run['status']!='planning' or not run['lease_token'] or datetime.fromisoformat(run['lease_until'])<=datetime.now(UTC):raise PermissionError('The original conversation planning lease is no longer active')
        turn=self.database.fetch_one("SELECT * FROM engagement_turns WHERE id=? AND run_id=? AND status='planning'",(request.operation_key,run['id']))
        if (not turn or turn['request_digest']!=json_digest(request_identity(request)) or read_json(turn['request_json'])!=request_identity(request)):
            raise PermissionError('The complete AI request differs from the original sealed conversation operation')
        plan=read_json(run['plan_json'])
        if (datetime.fromisoformat(plan['deadline'])<=datetime.now(UTC) or run['model_calls']>plan['max_model_calls']
                or run['material_context']!=material_context(self.repository,run['case_id'],run['supplier_id'])):raise PermissionError('The original conversation authority, deadline or call limit changed')
        context=read_json(turn['context_json'])
        if not context or turn['context_digest']!=json_digest(context):raise PermissionError('The complete source conversation seal is unavailable')
        validate_conversation_context(self.repository,run,context)
        rows=self.database.fetch_all('SELECT * FROM engagement_processing_permissions WHERE run_id=? AND provider_binding=? AND revoked_at IS NULL AND (? IS NULL OR id=?) ORDER BY rowid DESC',(run['id'],binding,approval_id,approval_id))
        for permit in rows:
            try:self._require_engagement_grant(permit,run,context,binding)
            except (ValueError,PermissionError,KeyError):continue
            return {'id':permit['id'],'source_digest':turn['context_digest']}
        raise PermissionError('No current permission covers this exact conversation input and receiving AI service')

    def _require_mail_projection(self,run,context,scope,*,for_approval=False):
        from saqr.controls.mailbox import MailboxPermissions
        import hashlib
        _,plan,_,profile=MailboxPermissions(self.repository).require_run(run['id'],for_approval=for_approval)
        if json_digest(profile.model_dump(mode='json'))!=scope.get('mail_profile_binding'):raise PermissionError('The approved mail account changed before AI processing')
        for message in context['inbound']:
            source=self.database.fetch_one('''SELECT s.*,o.profile_digest,o.request_json,o.status AS operation_status FROM mailbox_messages s JOIN mailbox_operations o ON o.id=s.operation_id
                WHERE s.run_id=? AND s.native_message_id=? AND s.status='recorded' ''',(run['id'],message['id']))
            if not source or source['profile_digest']!=scope['mail_profile_binding'] or source['operation_status']!='completed':raise PermissionError('A supplier input has no completed source receipt in the approved native mail thread')
            parsed=read_json(source['parsed_json']);query=read_json(source['request_json'])
            from saqr.integrations.mailbox.smtp_imap import incoming
            original=incoming(source['original_rfc822'],maximum=262144,expected_sender=plan['recipient'],
                              own_address=profile.sender,reply_ids=query.get('reply_ids',[]))
            if (parsed.get('source_review_required') is not False or parsed.get('from')!=plan['recipient'] or profile.sender not in parsed.get('to',[])
                    or parsed.get('text')!=message['body'] or parsed.get('subject')!=message['subject']
                    or original['source_review_required'] or original['text']!=message['body'] or original['subject']!=message['subject']
                    or parsed.get('message_id')!=source['message_id'] or hashlib.sha256(source['original_rfc822']).hexdigest()!=source['sha256']
                    or query.get('recipient')!=plan['recipient'] or not set(parsed.get('references',[])).intersection(query.get('reply_ids',[]))):
                raise PermissionError('The exact sender, whole original source and native reply-chain proof must match before AI processing')
        for message in context['outbound']:
            turn=self.database.fetch_one('''SELECT t.message_json,o.payload_json FROM engagement_turns t JOIN outbox o ON o.intent_key=t.intent_key
                JOIN messages m ON m.dedupe_key=t.intent_key AND m.case_id=o.case_id AND m.direction='outbound'
                WHERE t.run_id=? AND m.id=? AND o.case_id=? AND o.supplier_id=?''',(run['id'],message['id'],run['case_id'],run['supplier_id']))
            sealed=read_json(turn['message_json']) if turn else None
            payload=read_json(turn['payload_json']) if turn else None
            if (not sealed or not payload or payload.get('to')!=plan['recipient']
                    or any(message[key]!=sealed[key] or payload.get(key)!=sealed[key] for key in ('subject','body'))
                    or message['action']!=sealed['action']):
                raise PermissionError('A prior outgoing source no longer matches its sealed buyer-approved message')

    def require(self, request, binding, *, approval_id=None):
        from saqr.language.engagement import VERSION as ENGAGEMENT_VERSION
        if request.prompt_version==ENGAGEMENT_VERSION:
            return self.require_engagement(request,binding,approval_id=approval_id)
        from saqr.workflows.specialist_chat import PROMPT_VERSION, LEGACY_PROMPT_VERSION, require_permission
        if request.prompt_version in {PROMPT_VERSION, LEGACY_PROMPT_VERSION}:
            return require_permission(self.repository, request, binding, approval_id=approval_id)
        if not request.case_id:
            raise PermissionError('External intake without a case has no recorded data-processing permission; use direct intake')
        case=self.repository.require_case(request.case_id)
        if case['data_label']=='development_fixture':
            if approval_id not in (None, 'constructed-fixture'):
                raise PermissionError('The original data-processing permission no longer applies')
            return {'id':'constructed-fixture','source_digest':source_digest(self.repository,request.case_id)}
        digest=source_digest(self.repository,request.case_id)
        rows=self.database.fetch_all('SELECT * FROM provider_data_approvals WHERE case_id=? AND provider_binding=? AND revoked_at IS NULL AND (? IS NULL OR id=?) ORDER BY created_at DESC, rowid DESC',
                                     (request.case_id, binding, approval_id, approval_id))
        access=AccessService(self.database)
        for row in rows:
            if row['source_digest']!=digest or request.task not in read_json(row['tasks_json']) or datetime.fromisoformat(row['expires_at'])<=datetime.now(UTC):continue
            try:owner=access.get_principal(row['approved_by'])
            except KeyError:continue
            if access.permits(owner,'data:approve')[0] and access.permits(owner,'case:view',request.case_id)[0]:
                return {'id':row['id'],'source_digest':digest}
        raise PermissionError('No current permission names this case data, task and receiving model service')
