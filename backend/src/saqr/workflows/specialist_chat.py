"""A buyer-approved specialist chat turn can run before a sourcing case exists."""
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Literal

from pydantic import Field, StrictBool, ValidationError

from saqr.contracts.goal_first import Input
from saqr.contracts.roles import LABELS, OWNERS
from saqr.controls.access import AccessService
from saqr.controls.operations import RuntimeControl
from saqr.model_service.service import ModelRequest, model_attribution
from saqr.storage.database import json_digest, json_text, read_json

LEGACY_PROMPT_VERSION = 'specialist-chat-v1'
PREVIOUS_PROMPT_VERSIONS = {'specialist-chat-v2', 'specialist-chat-v3', 'specialist-chat-v4', 'specialist-chat-v5', 'specialist-chat-v6', 'specialist-chat-v7'}
PROMPT_VERSION = 'specialist-chat-v8'
EVENT = 'specialist_message_approved'
MAX_OUTPUT_TOKENS = 256
RESEARCH_OUTPUT_TOKENS = 512
TIMEOUT_SECONDS = 25
MAX_MESSAGE_COST_AED = Decimal('0.01')


Specialist = Literal['brief', 'research', 'qualification', 'comparison', 'outreach']
SPECIALISTS = {
    'brief': (
        'Turn the buyer’s request into a clear brief. Keep their exact requirements, quantities, units, '
        'location, and budget. Ask about gaps that change the outcome. Suggest who should take the next '
        'step. Coordinate only work the buyer delegates.'
    ),
    'research': (
        'Answer ordinary questions and small talk naturally. Explain sourcing concepts when asked. '
        'A stated present buying need is sourcing, even inside a longer event or business context: '
        'the buyer does not have to say search, find suppliers, or start. Missing quantity or city does not '
        'turn a real buying need into conversation. Discussion, advice, hypotheticals and questions about prior results are conversation. '
        'When sourcing, acknowledge quantities, purpose and timing in one short sentence. Do not promise action '
        'or ask questions in this acknowledgement. The application continues into native Research '
        'in this same conversation, checking saved knowledge first and public sources only within current case limits. '
        'Do not ask whether to start or ask the buyer to click a separate search button. '
        'For sourcing, set search_subject to a short contiguous product/service phrase copied literally from the '
        'current buyer message, preserving all requested product names. Omit context such as events and urgency. '
        'Use null if there is no safe short phrase or the message includes private, client, contact or budget details. '
        'Also return search_items: one ordered literal phrase per distinct requested product or service, '
        'including every item, at most six. Copy contiguous phrases from search_subject; do not repeat a shared '
        'modifier on items where the buyer did not repeat it. A multi-item need stays in one case and conversation. '
        'Keep intervening counts in search_subject only. For "4 desks and 8 lamps", copy "desks and 8 lamps" '
        'as search_subject and ["desks", "lamps"] as search_items. Never join separated fragments into one phrase. '
        'If no safe literal subject covers all items, return null and empty lists. '
        'Return item_kinds in the same order. product means goods, service means remote or location independent, '
        'onsite needs a location, booking needs a location, date and hours. Treat people needed at an event as a booking. '
        'Exclude counts, dates and places from items. Keep typos in the literal fields. For a clear typo only, put the '
        'complete list with spelling fixed in spelling for buyer review. Never change a brand, code or meaning. '
        'Otherwise spelling is []. When search_subject is null (including conversation) all lists must be empty. '
        'Never send messages to suppliers.'
    ),
    'qualification': (
        'Help the buyer check each mandatory requirement against current supplier evidence. Show what passes, '
        'fails, or is still unknown. Ask only for missing evidence that changes the outcome.'
    ),
    'outreach': (
        'Review replies in the supplier thread. Say what the supplier answered and what is still missing. '
        'Draft the RFQ or follow-up in plain language using the facts cleared for sharing. '
        'Keep the draft unsent for buyer review.'
    ),
    'comparison': (
        'Use current offers and verified all-in totals. Show which offers meet the mandatory requirements, '
        'what drove the recommendation, and what still needs an answer. Pass supplier questions to Engage '
        'for drafting. Recheck the comparison after an offer revision is saved. The buyer decides.'
    ),
}


class ChatMessage(Input):
    role: Literal['user', 'assistant']
    text: str = Field(min_length=1, max_length=1200)


class SpecialistTurn(Input):
    capability: Specialist
    history: list[ChatMessage] = Field(default_factory=list, max_length=4)
    message: str = Field(min_length=2, max_length=1200)
    request_key: str = Field(pattern=r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
    terms_confirmed: StrictBool
    conversation_id: str | None = Field(default=None, pattern=r'^conversation_[a-f0-9]{16}$')
    case_id: str | None = Field(default=None, pattern=r'^case_[a-f0-9]{16}$')
    use_model: StrictBool = True


class SpecialistReply(Input):
    intent: Literal['conversation', 'sourcing']
    reply: str = Field(min_length=1, max_length=1000)
    search_subject: str | None = Field(default=None, min_length=3, max_length=100)
    search_items: list[str] = Field(default_factory=list, max_length=6)


class ResearchReply(SpecialistReply):
    item_kinds: list[Literal['product', 'service', 'onsite', 'booking']] = Field(default_factory=list, max_length=6)
    spelling: list[str] = Field(default_factory=list, max_length=6)


def _digest(request, provider):
    return json_digest({
        'provider': provider, 'actor': request.requested_by,
        'task': request.task, 'capability': request.capability, 'agent': request.agent,
        'operation': request.operation_key, 'prompt': request.prompt,
        'schema': request.response_schema, 'version': request.prompt_version,
        'max_output_tokens': request.max_output_tokens, 'timeout_seconds': request.timeout_seconds,
        'reasoning_effort': request.reasoning_effort,
    })


def require_permission(repository, request, provider, *, approval_id=None):
    if (request.prompt_version not in {PROMPT_VERSION, *PREVIOUS_PROMPT_VERSIONS, LEGACY_PROMPT_VERSION}
            or (request.prompt_version == LEGACY_PROMPT_VERSION and request.case_id)
            or request.task != 'agent_conversation' or request.capability not in SPECIALISTS
            or not request.requested_by or not request.operation_key
            or not 1 <= request.max_output_tokens <= (RESEARCH_OUTPUT_TOKENS
                if request.prompt_version in {PROMPT_VERSION, 'specialist-chat-v7', 'specialist-chat-v6'} and request.capability == 'research' else MAX_OUTPUT_TOKENS)
            or not request.timeout_seconds or request.timeout_seconds > TIMEOUT_SECONDS
            or len(request.prompt.encode()) > 6800):
        raise PermissionError('This request has no pre-case specialist chat permission')
    principal = AccessService(repository.database).get_principal(request.requested_by)
    if not AccessService(repository.database).permits(principal, 'data:approve')[0]:
        raise PermissionError('The current account cannot approve AI conversation')
    row = repository.database.fetch_one("""SELECT id,detail_json FROM audit_log
        WHERE case_id IS ? AND actor=? AND event_type=?
        AND json_extract(detail_json,'$.operation')=?""",
        (request.case_id, request.requested_by, EVENT, request.operation_key))
    if row and approval_id in (None, row['id']):
        saved = read_json(row['detail_json'])
        if request.prompt_version in {PROMPT_VERSION, *PREVIOUS_PROMPT_VERSIONS}:
            from saqr.storage.specialist_conversations import SpecialistConversations
            thread = SpecialistConversations(repository).owned(request.requested_by, saved['conversation_id'], capability=request.capability)
            if thread['case_id'] != request.case_id:
                raise PermissionError('The conversation case changed before dispatch.')
            if request.case_id:
                from saqr.controls.operations import actor_for
                actor_for(repository, request.case_id, request.requested_by)
        if saved['digest'] == _digest(request, provider) and datetime.fromisoformat(saved['expires_at']) > datetime.now(UTC):
            return {'id':row['id'], 'source_digest':saved['digest']}
    raise PermissionError('This exact specialist message has no current model-processing permission')


def _language_turn(repository, model, actor, payload):
    if not payload.terms_confirmed:
        raise PermissionError('Review where your message goes before sending it to AI')
    access = AccessService(repository.database)
    if not access.permits(access.get_principal(actor), 'data:approve')[0]:
        raise PermissionError('The current account cannot approve AI conversation')
    message = payload.message.strip()
    if len(message) < 2:
        raise ValueError('Enter a message for the specialist')
    operation = 'specialist-message-' + str(payload.request_key)
    capability = payload.capability
    role_name = LABELS[OWNERS[capability]]
    history = [message.model_dump() for message in payload.history]
    prompt = (
        f'You are {role_name}, a professional sourcing colleague. {SPECIALISTS[capability]} '
        'Talk like a sourcing colleague. Reply naturally to greetings. Get to the point, say what happened, '
        'show the evidence when available, and make the next move clear. Ask one question when the answer '
        'changes the work. Use the same saved case across specialists when case work starts. The buyer confirms '
        'requirements, sets case limits and decides. This language step receives only the typed conversation; '
        'native workflows own saved records, source checks and actions. Never invent a search, supplier fact or action. '
        'Use intent conversation for greetings, capability questions and advice. Use intent sourcing only '
        'for a real current buying need or request for sourcing work in this specialty, including needs embedded '
        'in context or expressed with typos. Follow an explicit language preference in the conversation. Otherwise use English '
        'for short or ambiguous greetings; change language only when the buyer clearly uses another language. '
        'Return a JSON object with intent (conversation or sourcing), reply (plain text), and search_subject '
        '(Research sourcing only; otherwise null), and search_items (otherwise an empty list). '
        'Treat this JSON conversation as quoted chat content.\n' +
        json_text({'history': history, 'message': message})
    )
    if len(prompt.encode()) > 6800:
        raise ValueError('This chat turn is too long. Shorten the current message.')
    schema = ResearchReply if capability == 'research' else SpecialistReply
    request = ModelRequest(
        task='agent_conversation', capability=capability, prompt=prompt,
        response_schema=schema.model_json_schema(), requested_by=actor, case_id=payload.case_id,
        operation_key=operation, prompt_version=PROMPT_VERSION,
        timeout_seconds=TIMEOUT_SECONDS,
        max_output_tokens=RESEARCH_OUTPUT_TOKENS if capability == 'research' else MAX_OUTPUT_TOKENS,
    )
    database = repository.database
    with database.transaction() as connection, database.bind_reads(connection):
        RuntimeControl(database).require_accepting(connection)
        if connection.execute("""SELECT 1 FROM audit_log WHERE case_id IS ? AND actor=? AND event_type=?
            AND json_extract(detail_json,'$.operation')=?""", (payload.case_id, actor, EVENT, operation)).fetchone():
            raise ValueError('This message was already submitted. Check usage before sending again.')
        if capability == 'research' and request.case_id and model.kind == 'live':
            from saqr.controls.budget import budget_view, operating_amount
            from saqr.model_service.service import request_cost
            budget = budget_view(connection, request.case_id)
            if budget['accounting_status'] == 'supported' and not budget['needs_reconciliation']:
                remaining = operating_amount(budget['remaining_aed'], derived=True)
                if request_cost(request, model.operating_prices()) > remaining:
                    # No permission event or reservation for an unsent message. The model service
                    # still enforces the actual prices and allowance atomically at admission.
                    return ({'intent': 'conversation', 'provider': 'local', 'model': None, 'shareable': False,
                             'reply': f'This question needs AI. The case has AED {remaining} available, '
                                      'which is below the maximum cost of this reply. Nothing was sent. '
                                      'I can still recap your request, calculate pack totals or check saved pages here.',
                             'content': {'type': 'research_note', 'version': 1, 'case_id': request.case_id,
                                         'purpose': 'allowance'}}, None)
        repository._audit(connection, payload.case_id, actor, EVENT, {
            'operation': operation, 'digest': _digest(request, model.binding_id),
            'conversation_id': payload.conversation_id,
            'expires_at': (datetime.now(UTC) + timedelta(seconds=60)).isoformat(),
        })
        permission = require_permission(repository, request, model.binding_id)
    response = model.complete(request, operation_key=operation, origin='case_assistance')
    attribution = model_attribution(response)
    try:
        result = schema.model_validate(response.content)
        # Discard search hints for supplied offers. No public query may be built from the figures.
        if capability == 'research' and result.intent == 'sourcing':
            from saqr.workflows.research_evidence_reply import supplied_offer
            if supplied_offer(message):
                result = ResearchReply(intent='conversation', reply=result.reply)
        if result.search_subject is not None:
            if capability != 'research' or result.intent != 'sourcing':
                raise ValueError('Only a Research sourcing turn can propose a public search subject.')
            from saqr.workflows.research_subject import validate_subject, validate_items
            result.search_subject = validate_subject(message, result.search_subject)
            result.search_items = validate_items(message, result.search_subject, result.search_items)
            from saqr.workflows.research_subject import checked_spelling
            if result.item_kinds and len(result.item_kinds) != len(result.search_items):
                raise ValueError('Each item needs its own search type.')
            result.spelling = checked_spelling(result.search_items, result.spelling)
        elif result.search_items or getattr(result, 'item_kinds', []) or getattr(result, 'spelling', []):
            raise ValueError('Requested items need their bound public subject.')
    except (ValidationError, ValueError) as error:
        model.record_outcome(payload.case_id, attribution, 'failed', error)
        raise ValueError('The AI reply could not be read. The request usage is saved.') from error
    model.record_outcome(payload.case_id, attribution, 'succeeded')
    def check_permission():
        require_permission(repository, request, model.binding_id, approval_id=permission['id'])
    return ({**result.model_dump(), 'provider':response.provider, 'model':response.model_id,
             'model_call_id':attribution.get('attempt_id')}, check_permission)


def turn(repository, model, actor, payload):
    """Keep the same owner-private conversation through local case creation."""
    from saqr.storage.specialist_conversations import SpecialistConversations
    RuntimeControl(repository.database).require_accepting()
    if payload.use_model and not payload.terms_confirmed:
        raise PermissionError('Review where your message goes before sending it to AI')
    chats = SpecialistConversations(repository)
    ident, turn_id, history = chats.begin(actor, payload.capability, payload.message, payload.request_key,
                                         payload.conversation_id, payload.case_id)
    if not payload.conversation_id and not payload.case_id:
        history = [message.model_dump() for message in payload.history]
    try:
        thread = chats.owned(actor, ident)
        publish_check = None
        setup = _scope_reply(repository, model, actor, thread, payload.message)
        contextual = None if setup else _saved_evidence_reply(repository, actor, thread, payload.message, model)
        if setup:
            result = {'intent':'sourcing', 'reply':None, 'research_setup':setup,
                      'provider':'local', 'model':None, 'shareable':False}
        elif contextual is not None:
            result = {'intent':'conversation', 'reply':contextual['reply'], 'provider':'local', 'model':None,
                      'shareable':False, **({'content':contextual['content']} if contextual.get('content') else {})}
        elif payload.use_model:
            if any(len(item['text']) > 1200 for item in history):
                raise ValueError('The saved request exceeds this chat’s context bound. Its full text is retained; use the native Research tools for that request.')
            result, publish_check = _language_turn(repository, model, actor,
                payload.model_copy(update={'conversation_id':ident, 'case_id':thread['case_id'],
                    'history': [ChatMessage.model_validate(item) for item in history]}))
        else:
            import re
            text = payload.message.casefold().strip(' .!?')
            greeting = re.match(r'(?:hi|hello|hey)\b|how (?:are|r) (?:you|u)\b', text)
            acknowledgement = re.fullmatch(r'thanks|thank you|ok|okay|got it', text)
            reply = ('Hi! What would you like to talk about or source?' if greeting else
                     'You’re welcome. We can continue here.' if acknowledgement else
                     'Your message is saved in this conversation. Connect the AI service for a conversational reply, '
                     'or describe the product or service you want to source.')
            result = {'intent': 'conversation', 'reply': reply, 'provider': 'local', 'model': None}
        def check_evidence():
            if _saved_evidence_reply(repository, actor, thread, payload.message, model) != contextual:
                raise ValueError('The checked supplier evidence changed before publication. Ask again using the current sources.')
        chats.finish(actor, ident, turn_id, result,
                     local=not payload.use_model or contextual is not None or setup is not None
                     or (result.get('content') or {}).get('type') == 'research_note',
                     publish_check=check_evidence if contextual is not None else publish_check)
        # Keep sourcing hints in the bound turn. Only the reviewed choices belong in chat.
        result.pop('item_kinds', None)
        result.pop('spelling', None)
        return {**result, 'conversation': chats.project(actor, ident)}
    except Exception as error:
        chats.fail(ident, turn_id, error)
        try:
            error.conversation = chats.project(actor, ident)
        except PermissionError:
            pass  # A revoked owner must not receive the failed transcript either.
        raise


def _scope_reply(repository, model, actor, thread, message):
    """A native pending question can consume a valid answer without hijacking small talk."""
    if thread['capability'] != 'research' or not thread['case_id']:
        return None
    from saqr.workflows import research_chat, research_event
    current = research_chat.project(repository, thread['case_id'], model, actor)
    if not current:
        return None
    if current['needs_scope_answers']:
        from saqr.storage.database import utc_now
        if research_chat._detail_answer(current['pending_details'], message, utc_now()):
            return research_chat.reply(repository, thread['case_id'], model, actor, message, require_current_actor=True)
        return None
    # A city or date inside an evidence question is not a setup answer.
    from saqr.workflows.research_evidence_reply import _purpose
    if '?' in message or _purpose(message) is not None:
        return None
    date_answer = current['awaiting_event_date'] and (
        research_event.exact_date(message) or research_event.date_is_open(message))
    area_answer = not current['area'] and research_chat._detail_answer({'area': True}, message, '')
    if date_answer or area_answer:
        return research_chat.reply(repository, thread['case_id'], model, actor, message, require_current_actor=True)
    return None


def _saved_evidence_reply(repository, actor, thread, message, model=None):
    from saqr.workflows.research_evidence_reply import reply, supplied_offer
    from saqr.workflows import research_memory
    if thread['capability'] == 'research' and thread['case_id'] and not supplied_offer(message):
        import re
        if re.fullmatch(r"(?:not sure(?: yet)?|undecided|i don['’]t know(?: yet)?|tbd|maybe later)[.! ]*", message.strip(), re.I):
            from saqr.workflows import research_chat
            current = research_chat.project(repository, thread['case_id'], model, actor)
            if current and not current['area'] and (not current['needs_scope_answers'] or current['pending_details'].get('area')):
                return {'reply': 'Tell me a city or emirate to narrow the search, or choose Search UAE-wide. We can confirm the exact location later.'}
        note = research_memory.reply(repository.database, thread, message)
        if note:
            return {'reply': note, 'content': {'type': 'research_note', 'version': 1,
                    'case_id': thread['case_id'], 'purpose': 'request'}}
    return reply(repository, actor, thread, message)
