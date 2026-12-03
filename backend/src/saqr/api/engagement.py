"""The existing supplier thread owns its finite conversation mandates."""
from fastapi import Request, Response
import hashlib

from saqr.contracts.engagement import EngagementControl, EngagementMandate
from saqr.contracts.mailbox import MailboxRelease, MailboxRunPermission
from saqr.controls.mailbox import MailboxPermissions
from saqr.workflows.case_flow import CaseFlow
from saqr.workflows.engagement import EngagementRuns


def install_engagement_routes(app):
    def store(request):
        actor = request.state.principal
        repository = app.state.repository.scoped(app.state.access.allowed_case_ids(actor, 'case:view'))
        return EngagementRuns(CaseFlow(repository, model=app.state.flow.model, mailbox=app.state.mailbox))

    @app.post('/api/settings/mailbox/releases',status_code=201)
    def approve_mail_release(payload:MailboxRelease,request:Request):
        return MailboxPermissions(app.state.repository).approve_release(payload,request.state.principal.id)

    @app.post('/api/settings/mailbox/releases/{approval_id}/revoke')
    def revoke_mail_release(approval_id:str,request:Request):
        return MailboxPermissions(app.state.repository).revoke(approval_id,request.state.principal.id)

    @app.get('/api/cases/{case_id}/engage/{supplier_id}/runs')
    def runs(case_id: str, supplier_id: str, request: Request):
        result = store(request).view(case_id, supplier_id)
        result['can_control'] = app.state.access.permits(request.state.principal, 'case:control', case_id)[0]
        result['can_operate'] = app.state.access.permits(request.state.principal, 'case:operate', case_id)[0]
        return result

    @app.post('/api/cases/{case_id}/engage/{supplier_id}/runs', status_code=201)
    def start(case_id: str, supplier_id: str, payload: EngagementMandate, request: Request):
        return store(request).start(case_id, supplier_id, payload)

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
