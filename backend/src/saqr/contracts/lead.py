"""The Lead selects a native option; it never supplies executable arguments."""
from saqr.storage.database import json_digest, json_text

PROMPT_VERSION = 'sourcing-lead-decision-v2'
REVIEW_PROMPT_VERSION = 'sourcing-lead-support-v1'
MAX_OUTPUT_TOKENS = 2048
MAX_TIMEOUT_SECONDS = 60
MAX_OPTIONS = 24


def response_schema(options, sources, basis):
    claim = {'type': 'object', 'additionalProperties': False,
        'required': ['kind', 'text', 'source_refs'], 'properties': {
            'kind': {'enum': ['fact', 'proposal', 'unknown']},
            'text': {'type': 'string', 'minLength': 1, 'maxLength': 1000},
            'source_refs': {'type': 'array', 'maxItems': 8, 'uniqueItems': True,
                            'items': {'enum': sources} if sources else False}},
        'allOf': [{'if': {'properties': {'kind': {'const': 'fact'}}},
                   'then': {'properties': {'source_refs': {'minItems': 1}}}}]}
    return {'type': 'object', 'additionalProperties': False,
        'required': ['kind', 'basis', 'option_id', 'claims', 'buyer_question', 'reason'],
        'properties': {
            'kind': {'enum': ['execute', 'ask_buyer', 'hold', 'summarize', 'strategy']},
            'basis': {'const': basis}, 'option_id': {'enum': [None, *options]},
            'claims': {'type': 'array', 'maxItems': 12, 'items': claim},
            'buyer_question': {'type': ['string', 'null'], 'minLength': 3, 'maxLength': 1000},
            'reason': {'type': 'string', 'minLength': 3, 'maxLength': 1000}},
        'allOf': [
            {'if': {'properties': {'kind': {'const': 'execute'}}},
             'then': {'properties': {'option_id': {'enum': options} if options else False}},
             'else': {'properties': {'option_id': {'type': 'null'}}}},
            {'if': {'properties': {'kind': {'const': 'ask_buyer'}}},
             'then': {'properties': {'buyer_question': {'type': 'string'}}},
             'else': {'properties': {'buyer_question': {'type': 'null'}}}}]}


def bind_options(case_id, run_id, material, options):
    """Caller passes typed native options, without clocks, counters or generated IDs.

    All options participate in the basis. Never truncate a choice set or silently
    drop a permission failure. Final admission separately checks time and rights.
    """
    if len(options) > MAX_OPTIONS:
        raise ValueError('Narrow the delegated scope: more than 24 native options need review')
    ordered = sorted(options, key=json_text)
    if len({json_text(option) for option in ordered}) != len(ordered):
        raise ValueError('Duplicate native option')
    basis = json_digest({'case_id': case_id, 'run_id': run_id, 'material': material, 'options': ordered})
    bound = {'option_' + json_digest([basis, option]): option for option in ordered}
    return basis, bound


def decision_key(case_id, run_id, basis):
    return 'lead_' + json_digest([case_id, run_id, basis])
