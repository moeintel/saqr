"""Generate a display title as part of an already authorized language request."""
from copy import deepcopy
from dataclasses import replace


def with_conversation_title(request):
    schema = deepcopy(request.response_schema)
    schema['properties']['conversation_title'] = {'type': 'string', 'minLength': 3, 'maxLength': 100}
    schema.setdefault('required', []).append('conversation_title')
    instruction = (
        'Also write conversation_title: a short, natural title for the buyer\'s request, usually 3–9 words. '
        'Rephrase the intent rather than copying or truncating the opening message. Correct spelling and grammar; '
        'use sentence case and the buyer\'s main language. Keep important quantities and product names accurate. '
        'Do not invent requirements, locations, deadlines or completed actions. Omit greetings, filler, '
        'quotation marks, markdown and labels such as "Conversation:". If the buyer only greets you, '
        'use a modest getting-started title without inventing a purchase. The title is a label, not a case decision. '
    )
    # Keep the existing instruction/context boundary used by the bounded workflow.
    instructions, context = request.prompt.split('\n', 1)
    return replace(request, prompt=instructions + ' ' + instruction + '\n' + context,
                   response_schema=schema, prompt_version=request.prompt_version + '-title-v1')
