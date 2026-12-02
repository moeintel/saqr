"""The existing supplier thread owns its finite conversation mandates."""
from fastapi import Request

from saqr.contracts.engagement import EngagementControl, EngagementMandate
from saqr.workflows.case_flow import CaseFlow
from saqr.workflows.engagement import EngagementRuns


def install_engagement_routes(app):
    def store(request):
        actor = request.state.principal
        repository = app.state.repository.scoped(app.state.access.allowed_case_ids(actor, 'case:view'))
        return EngagementRuns(CaseFlow(repository, model=app.state.flow.model, mailbox=app.state.mailbox))

    @app.get('/api/cases/{case_id}/engage/{supplier_id}/runs')
    def runs(case_id: str, supplier_id: str, request: Request):
        result = store(request).view(case_id, supplier_id)
        result['can_control'] = app.state.access.permits(request.state.principal, 'case:control', case_id)[0]
        result['can_operate'] = app.state.access.permits(request.state.principal, 'case:operate', case_id)[0]
        return result

    @app.post('/api/cases/{case_id}/engage/{supplier_id}/runs', status_code=201)
    def start(case_id: str, supplier_id: str, payload: EngagementMandate, request: Request):
        return store(request).start(case_id, supplier_id, payload)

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
