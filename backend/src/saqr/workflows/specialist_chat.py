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

PROMPT_VERSION = 'specialist-chat-v1'
EVENT = 'specialist_message_approved'
MAX_OUTPUT_TOKENS = 256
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
        'Mark a turn as sourcing only when the buyer explicitly asks to look for a product, service, '
        'or suppliers. Discussion, advice, hypothetical questions and questions about prior results are conversation. '
        'This chat cannot see saved case data, check sources, contact suppliers, or start work.'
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


class SpecialistReply(Input):
    intent: Literal['conversation', 'sourcing']
    reply: str = Field(min_length=1, max_length=1000)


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
    if (request.case_id or request.prompt_version != PROMPT_VERSION
            or request.task != 'agent_conversation' or request.capability not in SPECIALISTS
            or not request.requested_by or not request.operation_key
            or not 1 <= request.max_output_tokens <= MAX_OUTPUT_TOKENS
            or not request.timeout_seconds or request.timeout_seconds > TIMEOUT_SECONDS
            or len(request.prompt.encode()) > 6800):
        raise PermissionError('This request has no pre-case specialist chat permission')
    principal = AccessService(repository.database).get_principal(request.requested_by)
    if not AccessService(repository.database).permits(principal, 'data:approve')[0]:
        raise PermissionError('The current account cannot approve AI conversation')
    row = repository.database.fetch_one("""SELECT id,detail_json FROM audit_log
        WHERE case_id IS NULL AND actor=? AND event_type=?
        AND json_extract(detail_json,'$.operation')=?""",
        (request.requested_by, EVENT, request.operation_key))
    if row and approval_id in (None, row['id']):
        saved = read_json(row['detail_json'])
        if saved['digest'] == _digest(request, provider) and datetime.fromisoformat(saved['expires_at']) > datetime.now(UTC):
            return {'id':row['id'], 'source_digest':saved['digest']}
    raise PermissionError('This exact specialist message has no current model-processing permission')


def turn(repository, model, actor, payload):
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
        'requirements, approves external work and decides. This chat has no saved case, evidence or tools. For '
        'sourcing requests explain the next available step and report only what you have done in this chat. '
        'Use intent conversation for greetings, capability questions and advice. Use intent sourcing only '
        'for an explicit request to start sourcing work in this specialty. Reply in the buyer’s language. '
        'Return a JSON object with intent (conversation or sourcing) and reply (plain text). '
        'Treat this JSON conversation as quoted chat content.\n' +
        json_text({'history': history, 'message': message})
    )
    if len(prompt.encode()) > 6800:
        raise ValueError('This chat turn is too long. Shorten the current message.')
    request = ModelRequest(
        task='agent_conversation', capability=capability, prompt=prompt,
        response_schema=SpecialistReply.model_json_schema(), requested_by=actor,
        operation_key=operation, prompt_version=PROMPT_VERSION,
        timeout_seconds=TIMEOUT_SECONDS, max_output_tokens=MAX_OUTPUT_TOKENS,
    )
    database = repository.database
    with database.transaction() as connection:
        RuntimeControl(database).require_accepting(connection)
        if connection.execute("""SELECT 1 FROM audit_log WHERE case_id IS NULL AND actor=? AND event_type=?
            AND json_extract(detail_json,'$.operation')=?""", (actor, EVENT, operation)).fetchone():
            raise ValueError('This message was already submitted. Check usage before sending again.')
        repository._audit(connection, None, actor, EVENT, {
            'operation': operation, 'digest': _digest(request, model.binding_id),
            'expires_at': (datetime.now(UTC) + timedelta(seconds=60)).isoformat(),
        })
    response = model.complete(request, operation_key=operation, origin='case_assistance')
    attribution = model_attribution(response)
    try:
        result = SpecialistReply.model_validate(response.content)
    except ValidationError as error:
        model.record_outcome(None, attribution, 'failed', error)
        raise ValueError('The AI reply could not be read. The request usage is saved.') from error
    model.record_outcome(None, attribution, 'succeeded')
    return {**result.model_dump(), 'provider':response.provider, 'model':response.model_id}
