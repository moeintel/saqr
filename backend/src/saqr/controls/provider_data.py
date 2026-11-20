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

    def require(self, request, binding, *, approval_id=None):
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
