"""Exact arithmetic and the JSON contract for observed token counts."""
from __future__ import annotations

TOKEN_FIELDS = frozenset({
    'input_units', 'output_units', 'reasoning_units', 'cached_input_units',
    'provider_total_units', 'reported_units', 'failed_units',
})


class ExactTokenSum:
    """Accumulate in Python; return text so SQLite cannot narrow the result."""
    def __init__(self):
        self.total = 0

    def step(self, *values):
        for value in values:
            if value is None:
                continue
            if type(value) is not int or value < 0:
                raise ValueError('Stored token counts must be nonnegative integers or null')
            self.total += value

    def finalize(self):
        return str(self.total)


def token_count_strings(value):
    """Project one known token/attribution record; opaque contents stay untouched."""
    if not isinstance(value, dict):
        return value
    result = {key: str(item) if key in TOKEN_FIELDS and type(item) is int else item
              for key,item in value.items()}
    if 'failed_attempt' in result:
        result['failed_attempt'] = token_count_strings(result['failed_attempt'])
    return result


CASE_TOKEN_PATHS = (
    ('agent_conversations','*','model'), ('drafts','*','model'),
    ('agent_analyses','*','model'), ('research','actions','*','result','model'),
)
API_TOKEN_PATHS = (
    ('totals',), ('groups','*','*'), ('daily','*'), ('calls','*'),
    ('selected',), ('lineage','*'), ('model_calls','*'),
    ('model',), ('attribution',), ('actions','*','result','model'),
    *CASE_TOKEN_PATHS, *(('case',*path) for path in CASE_TOKEN_PATHS),
)


def _project_path(value, path):
    if not path:
        return token_count_strings(value)
    key,*tail = path
    if key == '*':
        if isinstance(value, list):
            return [_project_path(item,tail) for item in value]
        if isinstance(value, dict):
            return {name:_project_path(item,tail) for name,item in value.items()}
    elif isinstance(value, dict) and key in value:
        return {**value,key:_project_path(value[key],tail)}
    return value


def api_token_count_strings(value):
    """Only documented API token DTO paths; buyer/source payloads are opaque.

    Do not recurse through requirement/evidence values, quotation terms, agent
    bodies or research source contents based on coincidentally matching keys.
    Internal/storage types are unchanged; only known token records are projected.
    """
    for path in API_TOKEN_PATHS:
        value = _project_path(value,path)
    return value
