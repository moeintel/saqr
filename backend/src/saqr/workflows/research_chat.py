"""Conversational entry to the first independent, bounded supplier search."""
import re

from pydantic import Field, StrictBool

from saqr.contracts.goal_first import Input
from saqr.contracts.research import ResearchStart
from saqr.contracts.supplier_index import scope_phrase
from saqr.controls.access import AccessService
from saqr.controls.budget import operating_amount, budget_view
from saqr.controls.operations import RuntimeControl
from saqr.controls.provider_data import ProviderDataPermissions, source_digest
from saqr.model_service.readiness import assistance_status, require_assistance
from saqr.storage.database import json_digest, read_json
from saqr.storage.supplier_index import SupplierIndex
from saqr.storage.working_brief import BriefConflict, workspace
from saqr.workflows import research_event
from saqr.workflows.research_intake import area_conflicts
from saqr.workflows.research_online import matching_online_purchases, reviewed_online_scope
from saqr.workflows.unified_research import infer_mode

CAP_AED = '2.00'
TASKS = ('research_plan', 'research_review')
AREAS = ('Abu Dhabi', 'Dubai', 'Sharjah', 'Ajman', 'Fujairah', 'Ras Al Khaimah',
         'Umm Al Quwain', 'Al Ain', 'UAE')
AREA_NAMES = re.compile(r'\b(' + '|'.join(map(re.escape, AREAS)) + r'|United Arab Emirates)\b', re.I)
AREA_LABELS = {**{name.casefold(): name for name in AREAS}, 'united arab emirates': 'UAE'}


class ResearchChatReply(Input):
    message: str = Field(min_length=2, max_length=400)


class ResearchChatApproval(Input):
    expected_basis: str = Field(pattern=r'^[a-f0-9]{64}$')
    terms_confirmed: StrictBool
    saved_records_only: StrictBool = False


def _area(text):
    choices = {AREA_LABELS[match[0].casefold()] for match in AREA_NAMES.finditer(text)}
    if len(choices - {'UAE'}) == 1:
        return next(iter(choices - {'UAE'}))
    return next(iter(choices)) if len(choices) == 1 else ''


def _location_turns(original, reply, area):
    turns = [{'role': 'buyer', 'text': original}]
    if reply or not area:
        turns.append({'role': 'saqr', 'text': 'Where should the suppliers deliver?'})
    if reply:
        turns.append({'role': 'buyer', 'text': reply['message']})
    return turns


def _event_intake(db, case_id, actor, original, reply, area):
    conversation = _location_turns(original, reply, area)
    date = research_event.exact_date(reply['message']) if reply else None
    date = date or research_event.exact_date(original)
    event = {'date': date, 'deferred': False}
    if not area:
        return conversation, event
    records = db.fetch_all("""SELECT detail_json FROM audit_log WHERE case_id=? AND actor=?
                           AND event_type='research_chat_event_date' ORDER BY rowid DESC LIMIT 8""",
                           (case_id, actor))
    if not date or records:
        conversation.append({'role': 'saqr', 'text': research_event.DATE_QUESTION})
    for row in reversed(records):
        answer = read_json(row['detail_json'])
        conversation.append({'role': 'buyer', 'text': answer['message']})
        if answer['date'] or answer['deferred']:
            event = {'date': answer['date'], 'deferred': answer['deferred']}
            if event['deferred']:
                conversation.append({'role': 'saqr', 'text': 'I’ll look for suppliers. We can check availability once you have a date.'})
        else:
            conversation.append({'role': 'saqr', 'text': 'Which date should I use? Please include the day, month and year, or tell me if it isn’t set yet.'})
    return conversation, event


def _scope_pattern(purchase):
    return re.compile(r'\b' + re.escape(scope_phrase(purchase).removesuffix('s')) + r's?\b')


def _summary(repository, case_id, model, actor):
    db = repository.database
    case = repository.require_case(case_id)
    original = workspace(db, case_id)['original_goal']
    reply = db.fetch_one("""SELECT detail_json FROM audit_log WHERE case_id=? AND actor=?
                          AND event_type='research_chat_reply' ORDER BY rowid DESC LIMIT 1""", (case_id, actor))
    reply = read_json(reply['detail_json']) if reply else {}
    area = reply.get('area') or _area(original) or _area(case['jurisdiction'])
    goal = original + ('\nBuyer reply: ' + reply['message'] if reply else '')
    event = None
    conversation = _location_turns(original, reply, area)
    if research_event.event_request(original):
        conversation, event = _event_intake(db, case_id, actor, original, reply, area)
        if event['date'] and event['date'] not in goal:
            goal += '\nEvent date provided by buyer: ' + event['date']
    awaiting_event_date = bool(area and event and not (event['date'] or event['deferred']))
    config_id, index = SupplierIndex(db).configuration()
    from saqr.workflows.research_subject import case_items
    with db.read_snapshot() as connection:
        per_item = len(case_items(connection, case_id, original)) > 1
    conflict = False
    try:
        wanted = infer_mode(goal)
    except ValueError:
        wanted = None
        conflict = True
    source_mode = wanted or 'all'
    scope = _scope_pattern(index.purchase) if index.purchase else None
    request = scope_phrase(goal)
    in_scope = not per_item and index.enabled and bool(area) and area != 'UAE' and not area_conflicts(index.area, area) and (
        scope is not None and scope.search(request) is not None and case['language'] == index.language)
    eligible_public = in_scope and source_mode in {'all', 'saved', 'public'}
    if eligible_public and not wanted and not re.search(r'\b(private|internal|saved|our suppliers)\b', goal, re.I):
        source_mode = 'public'
    # An umbrella term inside the more specific indexed purchase is the same request.
    online_purchases = matching_online_purchases(
        index, area, case['language'], scope.sub(' ', request) if eligible_public else request)
    combined_purchases = online_purchases | ({index.purchase} if eligible_public else set())
    mixed = len(combined_purchases) > 1 and source_mode in {'all', 'public'} and not per_item
    _, reviewed = reviewed_online_scope(SupplierIndex(db), index, area, case['language'], goal)
    index_only = bool(not mixed and not eligible_public and source_mode in {'all', 'saved'} and reviewed)
    provider = None if index_only or mixed else assistance_status(repository, model, case_id, actor=actor, task=TASKS[0])
    permission = provider['permission_review'] if provider else None
    saved_blocked = conflict or mixed or len(original) < 10 or len(goal) > 4000
    blockers = [b['detail'] for b in provider['blockers'] if b['code'] not in {'provider_permission', 'case_budget'}] if provider else []
    if mixed:
        blockers.append('This request matches more than one reviewed purchase. Use New research task for each purchase.')
    elif not index_only and (not permission or not permission['can_approve']):
        blockers.append('The current account needs permission to approve this case for OpenAI.')
    if conflict:
        blockers.append('The source instructions conflict. State which sources I should use in your reply.')
    if len(original) < 10 and not reply:
        blockers.append('Tell me what you need and where it should be delivered.')
    if len(goal) > 4000:
        blockers.append('The request is longer than this chat search can read. Shorten it before starting.')
    if area and not eligible_public and source_mode == 'public':
        blockers.append('The public index has no approved coverage for this purchase and delivery area.')
    if area and not eligible_public and source_mode == 'all':
        source_mode = 'saved'
    documents = []
    if area and eligible_public:
        documents = SupplierIndex(db).search(index.purchase, category=index.category, area=index.area, language=index.language)
        if not documents and source_mode == 'public':
            blockers.append('There is no eligible source evidence in the current index.')
    if area and _area(case['jurisdiction']) and area_conflicts(case['jurisdiction'], area):
        blockers.append('The delivery area differs from the saved case. Review the case area before searching.')
        saved_blocked = True
    binding = json_digest({'config': config_id, 'case': source_digest(repository, case_id),
                           'provider': 'native-index' if index_only else model.binding_id, 'goal': goal, 'area': area, 'mode': source_mode,
                           'public': eligible_public, 'cap_aed': CAP_AED, 'tasks': TASKS,
                           **({'event': event} if event else {}),
                           'index_revision': db.fetch_one("SELECT revision FROM research_corpus_revisions WHERE pool='public_index'"),
                           'sources': [(doc['id'], doc['content_hash'], doc['freshness']) for doc in documents]})
    return {'original': original, 'reply': reply.get('message'), 'area': area, 'goal': goal,
            'basis': binding, 'blockers': blockers, 'source_mode': source_mode, 'index_only': index_only,
            'event': event, 'awaiting_event_date': awaiting_event_date, 'conversation': conversation,
            'can_check_saved': bool(area and not saved_blocked and not awaiting_event_date), 'explicit_source_mode': wanted,
            'model': permission['model'] if permission else None, 'provider': permission['provider'] if permission else None,
            'public_scope': {'purchase': index.purchase, 'area': index.area} if index.enabled else None,
            'purchase': index.purchase if eligible_public else '', 'category': index.category if eligible_public else '',
            'case_allowance_aed': case['mandate'].get('operating_budget', '0'), 'cap_aed': CAP_AED}


def project(repository, case_id, model, actor):
    with repository.database.read_snapshot():
        if repository.database.fetch_one('SELECT 1 FROM market_research WHERE case_id=?', (case_id,)):
            return None
        return _summary(repository, case_id, model, actor)


def reply(repository, case_id, model, actor, message, *, require_current_actor=False):
    area = _area(message)
    with repository.database.transaction() as connection:
        if connection.execute('SELECT 1 FROM market_research WHERE case_id=?', (case_id,)).fetchone():
            raise BriefConflict('Research has already started. Review the saved run.')
        with repository.database.bind_reads(connection):
            if require_current_actor:
                from saqr.controls.operations import actor_for
                actor_for(repository, case_id, actor)
            case = repository.require_case(case_id)
            if case['status'] == 'stopped':
                raise BriefConflict('This case is stopped.')
            RuntimeControl(repository.database).require_accepting(connection)
            current = _summary(repository, case_id, model, actor)
            date = research_event.exact_date(message) if current['awaiting_event_date'] else None
            if current['awaiting_event_date'] and (date or not area):
                repository._audit(connection, case_id, actor, 'research_chat_event_date', {
                    'message': message, 'date': date,
                    'deferred': not date and research_event.date_is_open(message),
                })
            elif area:
                repository._audit(connection, case_id, actor, 'research_chat_reply', {'message': message, 'area': area})
            else:
                raise ValueError('Include one delivery area in your reply, for example “Deliver in Abu Dhabi.”')
            return _summary(repository, case_id, model, actor)


def approve(flow, case_id, actor, payload):
    repository = flow.repository
    db = repository.database
    with db.transaction() as connection, db.bind_reads(connection):
        started = connection.execute('SELECT status,request_key FROM market_research WHERE case_id=?', (case_id,)).fetchone()
        request_key = 'chat-' + payload.expected_basis
        if started and started['request_key'] == request_key:
            return {'status': started['status'], 'idempotent': True}
        if started:
            raise BriefConflict('Research has already started. Review the saved run.')
        RuntimeControl(db).require_accepting(connection)
        setup = _summary(repository, case_id, flow.model, actor)
        if setup['basis'] != payload.expected_basis:
            raise BriefConflict('Your request, model or sources changed. Review the updated approval in chat.')
        if setup['awaiting_event_date']:
            raise BriefConflict('Reply with the event date or say it isn’t set yet.')
        if payload.saved_records_only:
            if not setup['can_check_saved']:
                raise ValueError('Confirm the sourcing request and delivery area before checking saved records.')
        elif setup['blockers'] or not setup['area']:
            raise ValueError(setup['blockers'][0] if setup['blockers'] else 'Confirm the delivery area in chat.')
        case = repository.require_case(case_id)
        access = AccessService(db)
        if not access.permits(access.get_principal(actor), 'case:control', case_id)[0]:
            raise PermissionError('The case owner must approve this run.')
        index_only = setup['index_only'] or payload.saved_records_only
        if not index_only:
            if not payload.terms_confirmed:
                raise ValueError('Confirm that you reviewed the OpenAI use before starting.')
            budget = budget_view(connection, case_id)
            if budget['accounting_status']!='supported' or budget['needs_reconciliation'] or operating_amount(budget['committed_aed'],derived=True) != 0:
                raise ValueError('This chat approval is for a fresh run. Review the case’s existing AI usage and limits.')
            reason = f'Buyer approved OpenAI supplier research and evidence review for this case, up to AED {CAP_AED}.'
            if operating_amount(setup['case_allowance_aed']) < operating_amount(CAP_AED):
                repository.revise_authority(case_id, {**case['mandate'], 'operating_budget': CAP_AED},
                                            case['completion'], reason, case['active_authority_version'],
                                            _connection=connection)
            ProviderDataPermissions(repository).approve(
                case_id=case_id, provider_binding=flow.model.binding_id, tasks=list(TASKS),
                approved_by=actor, reason=reason, hours=1, terms_confirmed=True, _connection=connection)
            for task in TASKS:
                require_assistance(repository, flow.model, case_id, actor=actor, task=task)
        source_mode = setup['source_mode']
        if payload.saved_records_only:
            source_mode = setup['explicit_source_mode'] or 'saved'
            if source_mode == 'all':
                source_mode = 'saved'
        request = ResearchStart(goal=setup['goal'], location=setup['area'], category_group=setup['category'],
                                specific_purchase=setup['purchase'], source_mode=source_mode,
                                automatic_public=False, max_requests=20, minutes=30,
                                max_cost_aed=None if index_only else CAP_AED, request_key=request_key)
        return flow.research.start(case_id, {**request.model_dump(), '_chat_turns': setup['conversation'],
                                             '_index_only': index_only, '_event': setup['event']},
                                   principal_id=actor, _connection=connection)
