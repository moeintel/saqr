"""One current role contract; explicit decoding of immutable historical identity.

Capabilities describe native work. Roles own capabilities. Neither grants actor,
source, provider or execution permission.
"""
from __future__ import annotations

import hashlib
import json
from importlib.resources import files
from typing import Literal

_SOURCE = files('saqr.contracts').joinpath('agent_roles.json').read_bytes()
CONTRACT = json.loads(_SOURCE)
CONTRACT_SHA256 = hashlib.sha256(_SOURCE).hexdigest()
VERSION = CONTRACT['version']
ROLES = tuple(CONTRACT['roles'])
OWNERS = CONTRACT['capability_owner']
CAPABILITIES = tuple(OWNERS)
LABELS = CONTRACT['labels']
TASK_CAPABILITIES = CONTRACT['task_capability']
ALIASES = CONTRACT['legacy_aliases']
CONVERSATION_CAPABILITIES = frozenset(CONTRACT['conversation_table_capabilities'])
ROLE_GUIDANCE_LABELS = {cap: LABELS[role] for cap, role in OWNERS.items()}
CAPABILITY_SQL = 'CASE WHEN role_contract_version=1 THEN agent ELSE capability END'


def identity_sql(column, alias='m'):
    """SQL display projection from the same closed contract as the row decoder."""
    if column == 'capability':
        return f'CASE WHEN {alias}.role_contract_version=1 THEN {alias}.agent ELSE {alias}.capability END'
    if column != 'agent':
        raise ValueError('Unknown identity projection')
    mappings = ' '.join(f"WHEN '{old}' THEN '{value['role']}'" for old, value in ALIASES.items())
    return f'CASE WHEN {alias}.role_contract_version=1 THEN CASE {alias}.agent {mappings} END ELSE {alias}.agent END'

Role = Literal[*ROLES]
Capability = Literal[*CAPABILITIES]
AgentSelector = Literal[*ROLES, *ALIASES]


def resolve(agent=None, capability=None, *, task=None, allow_unassigned=False):
    """Normalize known input aliases once, then validate the complete tuple."""
    if agent in ALIASES:
        alias = ALIASES[agent]
        if capability is not None and capability != alias['capability']:
            raise ValueError('Agent alias and capability disagree')
        agent, capability = alias['role'], alias['capability']
    expected = TASK_CAPABILITIES.get(task)
    if expected is not None:
        if capability is not None and capability != expected:
            raise ValueError('Task and capability disagree')
        capability = expected
    if capability is not None:
        if capability not in OWNERS or (agent is not None and agent != OWNERS[capability]):
            raise ValueError('Choose a valid role and capability')
        agent = OWNERS[capability]
    elif agent is not None:
        if agent not in ROLES:
            raise ValueError('Unknown sourcing role')
        choices = CONTRACT['roles'][agent]
        if len(choices) != 1:
            raise ValueError('Choose the specific capability for this role')
        capability = choices[0]
    if agent is None and capability is None:
        if allow_unassigned:
            return None, None
        raise ValueError('A role and capability are required')
    if task is not None:
        if task in CONTRACT['explicit_capability_tasks']:
            if capability not in CONTRACT['explicit_capability_tasks'][task]:
                raise ValueError('This capability does not support the task')
        elif task not in TASK_CAPABILITIES:
            raise ValueError('Unknown model task')
    return agent, capability


def entry_capability(agent, capability=None):
    """Lead opens its brief/advisory tool; Supplier Intelligence stays explicit."""
    if agent == 'lead' and capability is None:
        capability = 'brief'
    return resolve(agent, capability)[1]


def identity(record):
    """Decode a saved row without rewriting its original attribution."""
    row = dict(record)
    version = row.get('role_contract_version', 1)
    if version == 1:
        alias = ALIASES.get(row.get('agent'))
        return (alias['role'], alias['capability']) if alias else (None, None)
    if version != VERSION:
        raise ValueError('Unsupported stored role contract')
    if row.get('agent') in ALIASES:
        raise ValueError('Current records require canonical role identity')
    return resolve(row.get('agent'), row.get('capability'), allow_unassigned=True)


def capability_of(record):
    return identity(record)[1]


def project(record):
    """Add current display identity while retaining every stored identity field."""
    result = dict(record)
    result['owner_role'], result['effective_capability'] = identity(result)
    return result


def validate_request(request):
    if request.role_contract_version != VERSION:
        raise ValueError('New model requests require the current role contract')
    role, capability = resolve(request.agent, request.capability, task=request.task)
    if role != request.agent or capability != request.capability:
        raise ValueError('Model request identity was not normalized before admission')
    return role, capability
