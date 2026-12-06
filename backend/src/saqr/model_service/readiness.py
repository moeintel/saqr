"""Local, case-specific AI checks. Reading status never calls or enables a provider."""
from urllib.parse import urlsplit
import logging

from saqr.controls.access import AccessService
from saqr.controls.budget import operating_amount, budget_view
from saqr.controls.operations import ACTOR, actor_for, AdmissionDenied, RuntimeControl
from saqr.controls.provider_data import ProviderDataPermissions, source_digest
from saqr.model_service.service import ModelRequest, configured_prices, request_cost
from saqr.storage.database import read_json, json_text


class AssistanceBlocked(ValueError):
    def __init__(self, status):
        super().__init__(status['blockers'][0]['detail'])
        self.status = status


def execution_blocker(model, *, case_id=None, task=None):
    """Only application-owned codes may leave a local execution wrapper."""
    messages = {
        'session_closed': ('AI session ended', 'The approved AI session has ended. Your message is saved. The on/off switch cannot renew a finished allowance.'),
        'validation_only': ('Test workspace', 'This workspace only permits its scripted AI test. Ordinary chat needs a separately approved interactive session; your message is saved.'),
        'session_inputs_changed': ('AI session needs review', 'The case data is outside this AI session’s approved scope. Your message is saved; no request was sent.'),
        'session_busy': ('AI session busy', 'An earlier request or its usage needs to settle before another request can start.'),
    }
    try:
        check = getattr(model, 'execution_blocker', None)
        code = check(case_id=case_id, task=task) if callable(check) else None
        if code is None:
            return None
        title, detail = messages[code]
    except Exception:
        return dict(code='checks_unavailable', title='AI checks unavailable',
                    detail='The AI session could not be verified. Your saved message is kept; check again before sending.', action='review')
    return dict(code=code, title=title, detail=detail, action='review')


def assistance_status(repository, model, case_id, *, actor=None, task='agent_conversation', request=None):
    # A failed setup inspection must not make the saved case unreadable or permit sending.
    try:
        return _assistance_status(repository, model, case_id, actor=actor, task=task, request=request)
    except Exception as exc:
        logging.getLogger(__name__).warning('AI setup inspection unavailable (%s)', type(exc).__name__)
        return dict(can_send=False, label='AI checks unavailable', task=task, permission_review=None,
                    remaining_aed=None, remote_availability='not_checked', blockers=[dict(
                        code='checks_unavailable', title='AI checks unavailable', action='review',
                        detail='Saqr could not verify AI setup. Your saved case remains available. Check again before sending.')])


def _assistance_status(repository, model, case_id, *, actor=None, task='agent_conversation', request=None):
    """Advisory snapshot; native transport, money and permission guards still recheck.

    With a prepared request, check its exact conservative price before a chat turn
    is created. Without one, report setup only, never promise provider availability.
    """
    case = repository.require_case(case_id)
    actor = actor or ACTOR.get()
    blocks = []

    def block(code, title, detail, action='review'):
        blocks.append(dict(code=code, title=title, detail=detail, action=action))

    if case['status'] == 'stopped':
        block('case_stopped', 'Case stopped', 'This case is stopped. Saved work remains available.')
    else:
        try:
            actor = actor_for(repository, case_id, actor)
        except (ValueError, KeyError, PermissionError):
            block('case_access', 'Read-only access', 'Your account cannot start AI work in this case.')
    try:
        with repository.database.read_snapshot() as con:
            RuntimeControl(repository.database).require_case_available(con, case_id)
    except AdmissionDenied as exc:
        block('case_uncertain', 'Case work needs review', str(exc), 'operations')
    restriction = execution_blocker(model, case_id=case_id, task=task)
    if restriction:
        blocks.append(restriction)
    control = repository.database.fetch_one('SELECT state,policy_json FROM runtime_control WHERE id=1')
    if control and control['state'] != 'accepting':
        block('dispatch_paused', 'AI work paused', 'New AI work is off. A workspace owner can use AI work above Settings to turn it on; case approvals and valid allowances still apply.', 'operations')
    if model.accounting_blocked:
        block('accounting', 'Usage needs review', 'Saved AI usage needs recovery before another request can run.', 'operations')
    if model.kind not in {'live', 'replay'}:
        block('model_setup', 'AI needs setup', getattr(model._provider,'reason',None) or 'The model connection is not ready. Ask the workspace administrator to review AI setup.', 'integrations')

    permission = None
    budget = None
    if model.kind == 'live':
        prices = None
        try:
            from saqr.contracts.roles import TASK_CAPABILITIES
            prices = configured_prices(research=True) if TASK_CAPABILITIES.get(task)=='research' else configured_prices()
        except ValueError:
            block('model_pricing', 'AI prices need setup', 'Input and output prices must be recorded before Saqr can check this case’s spending limit. Ask the workspace administrator to review AI setup.', 'integrations')
        parsed = urlsplit(str(getattr(model._provider, 'base_url', '')))
        recipient = parsed.hostname or 'Configured model service'
        if parsed.port:
            recipient += ':' + str(parsed.port)
        can_approve = False
        if actor:
            access = AccessService(repository.database)
            try:
                principal = access.get_principal(actor)
                can_approve = access.permits(principal, 'data:approve')[0] and access.permits(principal, 'case:view', case_id)[0]
            except KeyError:
                pass
        permission = dict(provider=recipient, model=model.model_id, provider_binding=model.binding_id,
                          source_digest=source_digest(repository, case_id), task=task, can_approve=can_approve)
        try:
            ProviderDataPermissions(repository).require(request or ModelRequest(task, '', {}, case_id=case_id), model.binding_id)
        except PermissionError:
            block('provider_permission', 'Case data needs approval', 'A Data Owner must approve this case’s current data for this task and receiving AI service. An older approval may have expired or no longer match.', 'permission')
        with repository.database.read_snapshot() as con:
            budget = budget_view(con, case_id)
        if budget['accounting_status']!='supported':
            block('accounting','Accounting unavailable','Review original financial history and receipts before new AI work.','budget')
        elif prices and any(prices):
            uncertain = budget['legacy_usage_unknown'] or any(r['status'] in {'uncertain', 'overrun'} for r in budget['reservations'])
            if uncertain:
                block('budget_uncertain', 'Earlier charges need review', 'Resolve this case’s uncertain AI charges before spending again.', 'budget')
            elif operating_amount(budget['remaining_aed'],derived=True) <= 0 or (request and request_cost(request, prices) > operating_amount(budget['remaining_aed'],derived=True)):
                block('case_budget', 'Case allowance too low', 'This case needs enough remaining operating allowance for the next reply. Review its limits; no money has been spent on this check.', 'budget')
        # Do not expose other cases or their owners. Final admission remains atomic.
        if control:
            units = len(request.prompt.encode()) + len(json_text(request.response_schema).encode()) + 2048 + request.max_output_tokens if request else 0
            try:
                with repository.database.read_snapshot() as con:
                    RuntimeControl(repository.database).check_capacity(con, actor, 'model', units, read_json(control['policy_json']))
            except AdmissionDenied as exc:
                block('capacity', 'AI capacity needs review', str(exc) + '. Review Operations before sending again.', 'operations')


    return dict(can_send=not blocks, label=blocks[0]['title'] if blocks else 'Development replay' if model.kind == 'replay' else 'Setup checked',
                blockers=blocks, task=task, permission_review=permission,
                remaining_aed=budget['remaining_aed'] if budget else None,
                remote_availability='not_checked')


def require_assistance(repository, model, case_id, *, actor=None, task='agent_conversation', request=None):
    status = assistance_status(repository, model, case_id, actor=actor, task=task, request=request)
    if not status['can_send']:
        raise AssistanceBlocked(status)
    return status
