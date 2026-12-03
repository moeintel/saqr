"""The existing supplier thread owns its finite conversation mandates."""
from fastapi import Request, Response
import hashlib

from saqr.contracts.engagement import EngagementControl, EngagementMandate, EngagementProcessingInput
from saqr.contracts.mailbox import MailboxProfile,MailboxRelease, MailboxRunPermission,MailboxConfigurationDraft,MailboxSettings,MailboxReconcileInput
from saqr.controls.mailbox import MailboxPermissions
from saqr.controls.provider_data import ProviderDataPermissions
from saqr.workflows.case_flow import CaseFlow
from saqr.workflows.engagement import EngagementRuns


def install_engagement_routes(app):
    def store(request):
        actor = request.state.principal
        repository = app.state.repository.scoped(app.state.access.allowed_case_ids(actor, 'case:view'))
        return EngagementRuns(CaseFlow(repository, model=app.state.flow.model, mailbox=app.state.mailbox))

    @app.post('/api/settings/mailbox/preview')
    def preview_mail_profile(payload:MailboxProfile,request:Request):
        from saqr.storage.database import json_digest
        profile=payload.model_dump(mode='json')
        return {'profile':profile,'binding':json_digest(profile),'notice':'Validation only. No account connection, permission or configuration change was made.'}

    @app.post('/api/settings/mailbox/configurations',status_code=201)
    def draft_mail_configuration(payload:MailboxConfigurationDraft,request:Request):
        from copy import deepcopy
        from saqr.contracts.schemas import OperatingConfigInput
        from saqr.storage.database import read_json
        current=app.state.settings.configuration(payload.expected_config_id)
        if current['status']!='active':raise ValueError('Refresh and review the current active configuration first')
        mailbox=MailboxSettings()
        if payload.release_id:
            row=app.state.repository.database.fetch_one('SELECT profile_json FROM mailbox_releases WHERE id=?',(payload.release_id,))
            if not row:raise KeyError('The reviewed mail profile approval is unavailable')
            _,profile=MailboxPermissions(app.state.repository).require_release(read_json(row['profile_json']),payload.release_id)
            mailbox=MailboxSettings(provider='smtp_imap',enabled=True,profile=profile,release_id=payload.release_id)
        config=deepcopy(current['config'])
        config['integrations']['mailbox']=mailbox.model_dump(mode='json')
        return app.state.settings.create_draft(request.state.principal.id,OperatingConfigInput.model_validate(config),payload.reason,expected_active_id=payload.expected_config_id)

    @app.post('/api/settings/mailbox/releases',status_code=201)
    def approve_mail_release(payload:MailboxRelease,request:Request):
        return MailboxPermissions(app.state.repository).approve_release(payload,request.state.principal.id)

    @app.post('/api/settings/mailbox/releases/{approval_id}/revoke')
    def revoke_mail_release(approval_id:str,request:Request):
        return MailboxPermissions(app.state.repository).revoke(approval_id,request.state.principal.id)

    @app.get('/api/cases/{case_id}/engage/{supplier_id}/runs')
    def runs(case_id: str, supplier_id: str, request: Request):
        runs=store(request)
        result = runs.view(case_id, supplier_id)
        result['can_control'] = app.state.access.permits(request.state.principal, 'case:control', case_id)[0]
        result['can_operate'] = app.state.access.permits(request.state.principal, 'case:operate', case_id)[0]
        result['can_recover']=app.state.access.permits(request.state.principal,'recovery:run')[0]
        result['can_approve_data']=app.state.access.permits(request.state.principal,'data:approve')[0]
        model=app.state.flow.model
        result['model']={'kind':model.kind,'model_id':model.model_id,'binding':model.binding_id}
        from saqr.controls.mailbox import active_mailbox
        from saqr.storage.database import json_digest
        settings=active_mailbox(runs.db)
        if settings.profile and settings.enabled and settings.provider=='smtp_imap':
            profile=settings.profile
            result['mail_account']={'sender':profile.sender,'smtp_host':profile.smtp_host,'imap_host':profile.imap_host,
                'binding':json_digest(profile.model_dump(mode='json')),'send_cost_aed':profile.send_cost_aed,'read_cost_aed':profile.read_cost_aed}
            try:
                release,_=MailboxPermissions(runs.repo).require_release(profile,settings.release_id)
                result['mail_account'].update(status='current',expires_at=release['expires_at'])
            except (ValueError,KeyError,PermissionError) as exc:result['mail_account'].update(status='blocked',reason=str(exc))
        for run in result['runs']:
            native=runs._row(case_id,supplier_id,run['id'])
            run['processing_permissions']=ProviderDataPermissions(runs.repo).engagement_view(native,model.binding_id)
            run['mail_operations']=runs.db.fetch_all('''SELECT id,kind,status,outbox_id,owner_id,resolution_operation_id,reserved_aed,charged_aed,
                json_extract(request_json,'$.original_operation_id') AS original_operation_id,
                json_extract(receipt_json,'$.status') AS lookup_status FROM mailbox_operations WHERE run_id=? ORDER BY rowid LIMIT 101''',(run['id'],))
            if len(run['mail_operations'])>100:raise ValueError('The complete retained mail operation display bound is exceeded')
            from saqr.model_service.lifecycle import owner_has_exited
            for operation in run['mail_operations']:
                operation['owner_exit_confirmed']=owner_has_exited(runs.db.path,operation.pop('owner_id')) if operation['status']=='uncertain' and not operation['resolution_operation_id'] else False
            try:
                MailboxPermissions(runs.repo).require_run(run['id'],recovery=True)
                run['mail_recovery_permission']={'status':'current'}
            except (ValueError,KeyError,PermissionError) as exc:run['mail_recovery_permission']={'status':'blocked','reason':str(exc)}
            run['mailbox_permissions']=runs.db.fetch_all('''SELECT id,expires_at,revoked_at,max_operations,max_cost_aed,
                (SELECT count(*) FROM mailbox_operations o WHERE o.permission_id=p.id) AS operations
                FROM mailbox_run_permissions p WHERE run_id=? ORDER BY rowid DESC LIMIT 101''',(run['id'],))
            if len(run['mailbox_permissions'])>100:raise ValueError('The complete retained mail-permission display bound is exceeded')
        return result

    @app.post('/api/cases/{case_id}/engage/{supplier_id}/runs/{run_id}/reconcile')
    def reconcile_mail(case_id:str,supplier_id:str,run_id:str,payload:MailboxReconcileInput,request:Request):
        from saqr.workflows.mailbox import MailboxOperations
        from saqr.integrations.mailbox.smtp_imap import SMTPIMAPMailbox
        runs=store(request)
        runs._row(case_id,supplier_id,run_id)
        result=MailboxOperations(runs.repo,adapter_factory=getattr(app.state.mailbox,'adapter_factory',SMTPIMAPMailbox)).reconcile(run_id,payload,request.state.principal.id)
        runs.repo.require_result_read(case_id)
        return result

    @app.post('/api/cases/{case_id}/engage/{supplier_id}/runs', status_code=201)
    def start(case_id: str, supplier_id: str, payload: EngagementMandate, request: Request):
        return store(request).start(case_id, supplier_id, payload)

    @app.post('/api/cases/{case_id}/engage/{supplier_id}/runs/{run_id}/processing-permission',status_code=201)
    def approve_processing(case_id:str,supplier_id:str,run_id:str,payload:EngagementProcessingInput,request:Request):
        runs=store(request)
        return ProviderDataPermissions(runs.repo).approve_engagement(case_id,supplier_id,run_id,payload,
            provider_binding=app.state.flow.model.binding_id,approved_by=request.state.principal.id)

    @app.post('/api/cases/{case_id}/engage/{supplier_id}/runs/{run_id}/processing-permissions/{approval_id}/revoke')
    def revoke_processing(case_id:str,supplier_id:str,run_id:str,approval_id:str,request:Request):
        runs=store(request)
        runs._row(case_id,supplier_id,run_id)
        if not runs.db.fetch_one('SELECT id FROM engagement_processing_permissions WHERE id=? AND run_id=?',(approval_id,run_id)):
            raise KeyError('AI processing permission not found in this supplier conversation')
        ProviderDataPermissions(runs.repo).revoke_engagement(approval_id,request.state.principal.id)
        return {'id':approval_id,'status':'revoked'}

    @app.post('/api/cases/{case_id}/engage/{supplier_id}/runs/{run_id}/mailbox-permission',status_code=201)
    def approve_mail_use(case_id:str,supplier_id:str,run_id:str,payload:MailboxRunPermission,request:Request):
        return MailboxPermissions(store(request).repo).approve_run(case_id,supplier_id,run_id,payload,request.state.principal.id)

    @app.post('/api/cases/{case_id}/engage/{supplier_id}/runs/{run_id}/mailbox-permissions/{approval_id}/revoke')
    def revoke_mail_use(case_id:str,supplier_id:str,run_id:str,approval_id:str,request:Request):
        runs=store(request)
        runs._row(case_id,supplier_id,run_id)
        permission=runs.db.fetch_one('SELECT id FROM mailbox_run_permissions WHERE id=? AND run_id=?',(approval_id,run_id))
        if not permission:raise KeyError('Mail source/use permission not found in this supplier conversation')
        return MailboxPermissions(runs.repo).revoke(approval_id,request.state.principal.id,case_id=case_id)

    @app.get('/api/cases/{case_id}/engage/{supplier_id}/runs/{run_id}/mail-sources/{source_id}/original')
    def original_email(case_id:str,supplier_id:str,run_id:str,source_id:str,request:Request):
        runs=store(request)
        runs.repo.require_result_read(case_id)
        runs._row(case_id,supplier_id,run_id)
        header=runs.db.fetch_one('SELECT length(original_rfc822) AS size FROM mailbox_messages WHERE id=? AND run_id=?',(source_id,run_id))
        if not header:raise KeyError('Original email source not found in this supplier conversation')
        if not 0<header['size']<=262144:raise ValueError('The complete original email exceeds its retained source bound')
        source=runs.db.fetch_one('SELECT original_rfc822,sha256 FROM mailbox_messages WHERE id=? AND run_id=?',(source_id,run_id))
        if hashlib.sha256(source['original_rfc822']).hexdigest()!=source['sha256']:raise ValueError('The original email no longer matches its immutable source hash')
        runs.repo.require_result_read(case_id)
        return Response(source['original_rfc822'],media_type='message/rfc822',headers={'Content-Disposition':'attachment; filename="original-email.eml"','X-Content-Type-Options':'nosniff','Content-Security-Policy':'sandbox','Cache-Control':'private, no-store'})

    @app.get('/api/cases/{case_id}/engage/{supplier_id}/runs/{run_id}/mail-sources/{source_id}/parts/{part_id}')
    def email_attachment(case_id:str,supplier_id:str,run_id:str,source_id:str,part_id:str,request:Request):
        from email import policy
        from email.parser import BytesParser
        from saqr.integrations.mailbox.mime import attachment_bytes, project
        runs=store(request)
        runs.repo.require_result_read(case_id)
        runs._row(case_id,supplier_id,run_id)
        source=runs.db.fetch_one('SELECT original_rfc822,sha256 FROM mailbox_messages WHERE id=? AND run_id=?',(source_id,run_id))
        if not source:raise KeyError('Original email source not found in this supplier conversation')
        raw=source['original_rfc822']
        if not 0<len(raw)<=262144 or hashlib.sha256(raw).hexdigest()!=source['sha256']:
            raise ValueError('The complete original email no longer matches its retained source hash')
        mail=BytesParser(policy=policy.default).parsebytes(raw)
        manifest=project(mail)
        if not manifest['complete_inventory']:raise ValueError('Inspect the complete original email; its MIME inventory is not supported')
        data=attachment_bytes(mail,part_id)
        runs.repo.require_result_read(case_id)
        return Response(data,media_type='application/octet-stream',headers={'Content-Disposition':'attachment; filename="email-attachment.bin"','X-Content-Type-Options':'nosniff','Content-Security-Policy':'sandbox','Cache-Control':'private, no-store'})

    @app.post('/api/cases/{case_id}/engage/{supplier_id}/runs/{run_id}/control')
    def control(case_id: str, supplier_id: str, run_id: str, payload: EngagementControl, request: Request):
        return store(request).control(case_id, supplier_id, run_id, payload)

    @app.post('/api/cases/{case_id}/engage/{supplier_id}/runs/{run_id}/step')
    def step(case_id: str, supplier_id: str, run_id: str, request: Request):
        runs = store(request)
        outcome = runs.step(case_id, supplier_id, run_id)
        if outcome.get('turn_id'):
            from saqr.workflows.outbox import deliver_pending
            outcome['delivery'] = deliver_pending(runs.repo, app.state.mailbox, intent_key=outcome['turn_id'])
        runs.repo.require_result_read(case_id)
        return outcome
