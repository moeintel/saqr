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
from saqr.storage.database import json_digest, read_json, utc_now
from saqr.workflows.research_subject import DETAIL, case_search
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
    if not choices and re.search(r'(?:^|\b(?:in|to)\s+)ad[.!]?\s*$', text.strip(), re.I):
        return 'Abu Dhabi'
    return next(iter(choices)) if len(choices) == 1 else ''


def _delivery_question(original):
    """Offer useful details in one turn. Only the search area is required."""
    question = 'Where should the suppliers deliver?'
    day = research_event.exact_date(original)
    other = original.replace(day, '') if day else original
    quantity = re.search(r'\b(?:\d[\d,]*|one|two|three|four|five|six|seven|eight|nine|ten|dozen|hundred|thousand)\b', other, re.I)
    timing = day or re.search(r'\b(?:today|tomorrow|next week|next month|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b', original, re.I)
    optional = [label for label, known in [('quantity', quantity), ('delivery date', timing)] if not known]
    if optional:
        question += ' You can include the ' + ' and '.join(optional) + ' if you know ' + ('them.' if len(optional) == 2 else 'it.')
    return question


def _location_turns(original, reply, area):
    turns = [{'role': 'buyer', 'text': original}]
    if reply or not area:
        turns.append({'role': 'saqr', 'text': _delivery_question(original)})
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


def _detail_answer(pending, message, stamp):
    """Only a direct reply to an open question may change the pending scope."""
    text = message.strip().casefold().rstrip('.!')
    if not pending or '?' in message or re.match(r'^(?:why|who|where|what|how|can|could|would|is|are|do)\b', text):
        return {}
    answer = {}
    if pending.get('spelling'):
        suggested = ', '.join(pending['spelling'])
        if text in (suggested, 'use ' + suggested, 'use the suggested spelling', 'yes', 'yes please'):
            answer['spelling'] = 'accept'
        elif text in ('keep my spelling', 'keep original spelling', 'use my spelling'):
            answer['spelling'] = 'keep'
    if 'spelling' in answer:
        return answer
    if pending.get('area') and not re.search(r"\b(?:not|except|or|avoid|maybe|possibly|don['’]t)\b", text):
        place = _area(message)
        if place:
            answer['area'] = place
    if pending.get('date'):
        chosen = research_event.schedule(message, stamp)
        if chosen:
            answer['event'] = chosen
        elif research_event.date_is_open(message) and not re.search(r'\b(?:time|hours|timing)\b', text):
            answer['event'] = {'date': None, 'deferred': True}
    if pending.get('hours') and (research_event.has_hours(message, reply=True) or
            re.search(r"\b(?:time|hours|timing|schedule)\b.*\b(?:open|flexible|unknown|undecided|tbd|not set)\b", text)):
        answer['hours_answered'] = True
    return answer


def _details(db, case, actor, original, area, plan, booking):
    """Replay only locally recorded answers to this exact buyer request."""
    stamp = plan.get('created_at') or case['created_at']
    turn_id = plan.get('turn_id') or json_digest(original)
    event = research_event.schedule(original, stamp) if booking or research_event.event_request(original) else None
    if booking and not event:
        event = {'date': None, 'deferred': False}
    needs_hours = booking and not research_event.has_hours(original)
    needs_place = booking or any(kind in {'product', 'onsite'} for kind in plan['kinds'])
    spelling = plan.get('suggestion', [])
    turns = [{'role': 'buyer', 'text': original}]
    goal = original
    rows = db.fetch_all("""SELECT detail_json FROM audit_log WHERE case_id=? AND actor=? AND event_type=?
        AND json_extract(detail_json,'$.turn_id')=? ORDER BY rowid""", (case['id'], actor, DETAIL, turn_id))
    for record in [*rows, None]:
        pending = {}
        questions = []
        if spelling:
            pending['spelling'] = spelling
            questions.append('Did you mean “' + ', '.join(spelling) + '”?')
        if needs_place and not area:
            pending['area'] = True
        if event and not (event['date'] or event['deferred']):
            pending['date'] = True
        if needs_hours:
            pending['hours'] = True
        gaps = [label for key,label in [('area','city'),('date','date'),('hours','hours')] if key in pending]
        if gaps:
            when = ' for ' + event['date'] if event and event.get('date_passage') else ''
            fields = ', '.join(gaps[:-1]) + ' and ' + gaps[-1] if len(gaps) > 1 else gaps[0]
            if gaps == ['city'] and set(plan['kinds']) == {'product'}:
                questions.append(_delivery_question(original))
            else:
                questions.append(f'Which {fields} should I use{when}?')
        if questions:
            turns.append({'role':'saqr', 'text':' '.join(questions)})
        if not record:
            if not questions and booking:
                when = ' for ' + event['date'] if event['date'] else ''
                turns.append({'role': 'saqr', 'text': f'Supplier availability{when} still needs confirmation.'})
            break
        reply = read_json(record['detail_json'])
        turns.append({'role':'buyer', 'text':reply['message']})
        goal += '\nBuyer reply: ' + reply['message']
        if reply.get('spelling'):
            spelling = []
        area = reply.get('area') or area
        event = reply.get('event') or event
        if reply.get('hours_answered'):
            needs_hours = False
    if event and event.get('date_passage'):
        goal += '\nCalendar date in Dubai: ' + event['date']
    if not pending and not area and not needs_place:
        area = 'UAE'
    return turns, event, goal, area, pending, turn_id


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
    with db.read_snapshot() as connection:
        plan = case_search(connection, case_id, original)
    per_item = len(plan['items']) > 1
    pending, detail_turn = {}, None
    occasion = research_event.event_request(original)
    booking = 'booking' in plan['kinds'] or (occasion and 'onsite' in plan['kinds'])
    if any(kind != 'product' for kind in plan['kinds']) or plan.get('suggestion') or (occasion and plan.get('typed')):
        conversation, event, goal, area, pending, detail_turn = _details(
            db, case, actor, original, area, plan, booking)
        if plan.get('owner', actor) != actor:
            pending = {'owner': True}
            conversation = [{'role': 'buyer', 'text': original},
                            {'role':'saqr', 'text':'The original buyer needs to complete this request.'}]
    elif occasion:
        conversation, event = _event_intake(db, case_id, actor, original, reply, area)
        if event['date'] and event['date'] not in goal:
            goal += '\nEvent date provided by buyer: ' + event['date']
    awaiting_event_date = bool(area and event and not (event['date'] or event['deferred']))
    config_id, index = SupplierIndex(db).configuration()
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
    saved_blocked = bool(pending) or conflict or mixed or len(original) < 10 or len(goal) > 4000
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
                           **({'turn': detail_turn, 'items': plan['items'], 'pending': pending} if detail_turn else {}),
                           'index_revision': db.fetch_one("SELECT revision FROM research_corpus_revisions WHERE pool='public_index'"),
                           'sources': [(doc['id'], doc['content_hash'], doc['freshness']) for doc in documents]})
    return {'original': original, 'reply': reply.get('message'), 'area': area, 'goal': goal,
            'basis': binding, 'blockers': blockers, 'source_mode': source_mode, 'index_only': index_only,
            'pending_details': pending, 'needs_scope_answers': bool(detail_turn),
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
            if current['needs_scope_answers']:
                if current['pending_details'].get('owner'):
                    raise PermissionError('Only the original buyer can answer this request.')
                answer = _detail_answer(current['pending_details'], message, utc_now())
                if not answer or len(message) > 400:
                    raise ValueError('Please answer the open question in a short reply.')
                if len(current['goal']) + len(message) + 64 > 4000:
                    raise ValueError('Shorten your reply to stay within the research request limit.')
                plan = case_search(connection, case_id, current['original'])
                turn_id = plan.get('turn_id') or json_digest(current['original'])
                repository._audit(connection, case_id, actor, DETAIL, {
                    'turn_id': turn_id, 'message': message, **answer})
                return _summary(repository, case_id, model, actor)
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
        if setup['pending_details']:
            raise BriefConflict('Answer the open research question before starting.')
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
