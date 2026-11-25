"""Goal-first routes use native authentication, case rights and command validation."""
from fastapi import BackgroundTasks, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from saqr.contracts.money import HEADER as MONEY_HEADER, VERSION as MONEY_VERSION, require_version, project as project_money

from saqr.contracts.goal_first import AdoptCase, Answer, CloseDelegation, Confirm, ConfirmationProposal, DraftPatch, Prepare, SettleInputs, SourcingCreate, Statement, GoalControl, ResearchScope, PreparationRecovery, DelegateCase
from saqr.storage.goal_first import SourcingEntry
from saqr.storage.working_brief import BriefConflict, WorkingBrief, workspace
from saqr.workflows.goal_first import GoalPreparation
from saqr.workflows.specialist_chat import Specialist, SpecialistTurn, turn as specialist_turn
from saqr.contracts.document_coverage import CoverageConfirmation, CoverageDraft
from saqr.storage.document_coverage import confirm as confirm_coverage, projection as coverage_projection, save_draft as save_coverage_draft


def guarded_goal_action(database, method, path):
    """Old endpoints cannot bypass the strict new-mode state/command boundary."""
    if method in {'GET', 'HEAD', 'OPTIONS'}:
        return None
    parts = path.split('/')
    if len(parts) < 5 or parts[1:3] != ['api', 'cases']:
        return None
    case_id, suffix = parts[3], '/'.join(parts[4:])
    state = workspace(database, case_id)
    if not state:
        return None
    if suffix == 'requirements' or suffix.startswith('questions/'):
        return 'Use the version-bound working-brief commands for this goal-first case.'
    if suffix in {'messages', 'agents/research/collection-jobs'}:
        return 'Supplier dispatch and external collection remain disabled.'
    local = (suffix.startswith(('working-brief', 'documents', 'provider-data', 'operating-budget/'))
             or suffix in {'authority', 'stop', 'category'})
    if not local and (state['input_state'] != 'ready' or state['control_state'] != 'active'):
        return 'Settle selected inputs and resume this case before starting work.'
    if suffix in {'qualify', 'compare', 'controller'}:
        current = database.fetch_one('SELECT active_requirement_version FROM cases WHERE id=?', (case_id,))
        if state['confirmed_requirement_version'] is None or state['confirmed_requirement_version'] != current['active_requirement_version']:
            return 'Confirm the current working constraints before this action.'
    return None


def install_goal_first_routes(app):
    repository = app.state.repository
    from saqr.workflows.goal_runner import GoalRunner

    def drive(case_id):
        # The native worker owns continuing recovery; each wake is finite too.
        for _ in range(4):
            if app.state.flow.advance(case_id).get('status') != 'queued':
                break

    def kick(background, case_id, result):
        background.add_task(drive, case_id)
        return result

    @app.exception_handler(BriefConflict)
    async def conflict(request, error):
        from fastapi.responses import JSONResponse
        return JSONResponse(status_code=409, content={'code': 'brief_conflict', 'detail': str(error)})

    @app.get('/api/sourcing-capabilities')
    def capabilities():
        return {'goal_first_entry': app.state.settings.goal_first_enabled(), 'external_actions': 'disabled'}

    @app.post('/api/specialists/chat')
    def specialist_message(payload: SpecialistTurn, request: Request):
        if not app.state.settings.goal_first_enabled():
            raise HTTPException(status_code=409, detail='Specialist chat is unavailable.')
        return specialist_turn(repository, app.state.flow.model, request.state.principal.id, payload)

    @app.get('/api/specialists/conversations/{conversation_id}')
    def specialist_conversation(conversation_id: str, request: Request, before: str | None = None):
        from saqr.storage.specialist_conversations import SpecialistConversations
        return project_money(SpecialistConversations(repository).project(request.state.principal.id, conversation_id, before=before), request.headers.get(MONEY_HEADER))

    @app.get('/api/specialists/conversations')
    def specialist_drafts(request: Request, capability: Specialist = 'research', before: str | None = None):
        from saqr.storage.specialist_conversations import SpecialistConversations
        return project_money(SpecialistConversations(repository).recent(request.state.principal.id, capability, before), request.headers.get(MONEY_HEADER))

    @app.post('/api/sourcing-tasks', status_code=201)
    def create(payload: SourcingCreate, request: Request):
        if not app.state.settings.goal_first_enabled():
            raise HTTPException(status_code=409, detail='Goal-first entry is not active. Existing cases remain available.')
        local_intake = app.state.local_fixture_intake
        if local_intake and payload.has_initial_attachments:
            raise HTTPException(status_code=422, detail='This local workspace can save text requests only.')
        ident = SourcingEntry(repository).create(
            payload, request.state.principal.id, local_fixture_intake=local_intake,
        )
        view = repository.get_case_view(ident)
        view['goal_first'] = SourcingEntry(repository).projection(ident)
        from saqr.storage.specialist_conversations import SpecialistConversations
        view['specialist_chats'] = SpecialistConversations(repository).for_case(request.state.principal.id, ident)
        return project_money(view, request.headers.get(MONEY_HEADER))

    @app.get('/api/cases/{case_id}/working-brief')
    def projection(case_id: str, request: Request):
        return project_money(GoalRunner(app.state.flow).project(case_id, request.state.principal.id), request.headers.get(MONEY_HEADER))

    @app.get('/api/cases/{case_id}/working-brief/document-coverage')
    def document_coverage(case_id: str, request: Request):
        return project_money(coverage_projection(repository, case_id, request.state.principal.id), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/working-brief/document-coverage')
    def review_document_coverage(case_id: str, payload: CoverageConfirmation, request: Request):
        return project_money(confirm_coverage(repository, case_id, payload, request.state.principal.id), request.headers.get(MONEY_HEADER))

    @app.put('/api/cases/{case_id}/working-brief/document-coverage')
    def save_document_review_progress(case_id: str, payload: CoverageDraft, request: Request):
        return project_money(save_coverage_draft(repository, case_id, payload, request.state.principal.id), request.headers.get(MONEY_HEADER))

    @app.patch('/api/cases/{case_id}/working-brief')
    def patch(case_id: str, payload: dict, request: Request, background: BackgroundTasks):
        try:
            result = WorkingBrief(repository).patch(case_id, payload, request.state.principal.id, _precondition=lambda:require_version(request.headers.get(MONEY_HEADER)))
        except ValidationError as exc:
            raise RequestValidationError([{**error, 'loc':('body',*error['loc'])} for error in exc.errors()]) from exc
        return project_money(kick(background, case_id, result), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/working-brief/statements')
    def statement(case_id: str, payload: Statement, request: Request, background: BackgroundTasks):
        return project_money(kick(background, case_id, WorkingBrief(repository).statement(case_id, payload, request.state.principal.id)), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/working-brief/questions/{question_id}/answer')
    def answer(case_id: str, question_id: str, payload: Answer, request: Request, background: BackgroundTasks):
        return project_money(kick(background, case_id, WorkingBrief(repository).answer(case_id, question_id, payload, request.state.principal.id, _precondition=lambda:require_version(request.headers.get(MONEY_HEADER)))), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/working-brief/decisions')
    def decision(case_id: str, payload: ConfirmationProposal, request: Request):
        return project_money(WorkingBrief(repository).propose_confirmation(case_id, payload, request.state.principal.id, _precondition=lambda:require_version(request.headers.get(MONEY_HEADER))), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/working-brief/confirm')
    def confirm(case_id: str, payload: Confirm, request: Request, background: BackgroundTasks):
        return project_money(kick(background, case_id, WorkingBrief(repository).confirm(case_id, payload, request.state.principal.id, _precondition=lambda:require_version(request.headers.get(MONEY_HEADER)))), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/working-brief/inputs/finalize')
    def finalize(case_id: str, payload: SettleInputs, request: Request, background: BackgroundTasks):
        return project_money(kick(background, case_id, SourcingEntry(repository).settle(case_id, payload, request.state.principal.id)), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/working-brief/prepare')
    def prepare(case_id: str, payload: Prepare, request: Request, background: BackgroundTasks):
        return project_money(kick(background, case_id, GoalPreparation(repository, app.state.flow.model).prepare(case_id, payload, request.state.principal.id, **({} if request.headers.get(MONEY_HEADER) == MONEY_VERSION else {'_precondition':lambda:require_version(request.headers.get(MONEY_HEADER))}))), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/working-brief/control')
    def control(case_id: str, payload: GoalControl, request: Request, background: BackgroundTasks):
        if payload.action != 'pause':
            require_version(request.headers.get(MONEY_HEADER))
        return project_money(kick(background, case_id, GoalRunner(app.state.flow).control(case_id, payload, request.state.principal.id)), request.headers.get(MONEY_HEADER), safety=True)

    @app.post('/api/cases/{case_id}/working-brief/research-scope')
    def scope(case_id: str, payload: ResearchScope, request: Request, background: BackgroundTasks):
        result = GoalRunner(app.state.flow).scope(case_id, payload, request.state.principal.id)
        if payload.execution == 'independent':
            background.add_task(app.state.flow.research.drive, case_id)
            return project_money(result, request.headers.get(MONEY_HEADER))
        return project_money(kick(background, case_id, result), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/working-brief/delegate')
    def delegate(case_id: str, payload: DelegateCase, request: Request, background: BackgroundTasks):
        from saqr.workflows.coordination import delegate as delegate_case
        return project_money(kick(background, case_id, delegate_case(repository, case_id, payload, request.state.principal.id)), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/working-brief/adopt')
    def adopt(case_id: str, payload: AdoptCase, request: Request):
        if not app.state.settings.goal_first_enabled():
            raise HTTPException(status_code=409, detail='Goal-first entry is not active.')
        return project_money(WorkingBrief(repository).adopt(case_id, payload, request.state.principal.id), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/working-brief/close-delegation')
    def close_delegation(case_id: str, payload: CloseDelegation, request: Request, background: BackgroundTasks):
        from saqr.workflows.coordination import close
        return project_money(kick(background, case_id, close(repository, case_id, payload, request.state.principal.id)), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/working-brief/recover-preparation')
    def recover_preparation(case_id: str, payload: PreparationRecovery, request: Request, background: BackgroundTasks):
        return project_money(kick(background, case_id, GoalRunner(app.state.flow).recover_preparation(case_id, payload, request.state.principal.id)), request.headers.get(MONEY_HEADER), safety=True)
