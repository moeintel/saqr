"""Strict additive commands. Legacy case/intake contracts retain their behavior."""
from typing import Literal
import json

from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

from saqr.contracts.schemas import PublicResearchLimits, RequirementInput

MAX_WORKING_FACTS = 512
RESEARCH_DEFAULTS_VERSION = 'new-case-public-research-v1'


def default_public_research():
    """Buyer-approved finite defaults for a newly created sourcing case only."""
    return PublicResearchLimits(discover_web=True, max_requests=20, minutes=30,
                                max_cost_aed='0').model_dump(mode='json')

Action = Literal['edit_brief', 'parse_attachment', 'summarize_attachment', 'lookup_records', 'explore_records',
                 'check_availability', 'check_affordability', 'qualify_supplier',
                 'draft_outreach', 'draft_clarification', 'compare_offers', 'save_candidates']


# Same explicit unknown markers rejected by native intake, plus the UI deferral wording.
UNKNOWN_VALUES = frozenset({'unknown', 'unconfirmed', 'unspecified', 'not specified',
                            'tbd', 'to be confirmed', 'not decided'})


def require_known_value(value):
    if isinstance(value, str) and (not value.strip() or value.strip().casefold() in UNKNOWN_VALUES):
        raise ValueError('Keep unknown values null with a linked question; use Not decided only where offered')
    return value


# Read-only context, never a mandate or a confirmed supplier condition. Match
# explicit keys, not labels/prose; disagreements require review rather than a pick.
CONTEXT_KEYS = {
    'research_area': frozenset({'location', 'city', 'jurisdiction', 'research_area', 'delivery_location', 'delivery_area', 'event_city', 'event_location'}),
    'purchase_budget': frozenset({'purchase_budget', 'budget', 'event_budget'}),
}


def brief_context(facts):
    result = {}
    for name, keys in CONTEXT_KEYS.items():
        matches = [f for f in facts if f['key'].casefold() in keys and f['role'] != 'research_instruction']
        values = {json.dumps([f['value'], f.get('value_type'), f.get('currency'), f.get('unit')], sort_keys=True, allow_nan=False) for f in matches}
        known = bool(matches) and all(
            f['state'] != 'unknown' and (f.get('value_type') != 'money' or f.get('currency') is not None) and type(f['value']) in (str, int, float)
            and (name != 'research_area' or isinstance(f['value'], str))
            and (not isinstance(f['value'], str) or
                 bool(f['value'].strip()) and f['value'].strip().casefold() not in UNKNOWN_VALUES)
            for f in matches)
        status = 'conflict' if len(values) > 1 else 'known' if known else 'unknown'
        result[name] = {'status': status, 'value': matches[0]['value'] if status == 'known' else None,
                        'fact_ids': [f['id'] for f in matches]}
        if matches and matches[0].get('value_type') == 'money':
            result[name].update(value_type='money', currency=matches[0].get('currency'), unit=matches[0].get('unit'))
    return result


class Input(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, str_strip_whitespace=True, allow_inf_nan=False)


class Command(Input):
    request_key: str = Field(min_length=3, max_length=160)
    expected_draft_version: int = Field(ge=1)


class SourcingCreate(Input):
    goal: str = Field(min_length=3, max_length=10000)
    language: str = Field(default='en', min_length=2, max_length=12)
    request_key: str = Field(min_length=3, max_length=160)
    has_initial_attachments: bool = False
    initial_attachment_count: int = Field(default=0, ge=0, le=8)
    entry_intent: Literal['brief_only', 'specialist_task', 'lead_requested'] = 'brief_only'
    entry_capability: Literal['brief', 'research', 'qualification', 'comparison', 'outreach'] = 'brief'
    retain_conversation: bool = False
    conversation_id: str | None = Field(default=None, pattern=r'^conversation_[a-f0-9]{16}$')

    @model_validator(mode='after')
    def file_count(self):
        if self.conversation_id and not self.retain_conversation:
            raise ValueError('Retain the conversation when attaching its sourcing case')
        if self.entry_intent != 'specialist_task' and self.entry_capability != 'brief':
            raise ValueError('Choose independent specialist use for a specialist entry')
        if self.has_initial_attachments != (self.initial_attachment_count > 0):
            raise ValueError('Record the number of selected initial attachments')
        return self


class SettleInputs(Command):
    expected_input_version: int = Field(ge=1)
    document_ids: list[str] = Field(max_length=8)
    skipped_document_ids: list[str] = Field(default_factory=list, max_length=8)
    failed_uploads: list[str] = Field(default_factory=list, max_length=8)
    continue_without_failed: bool = False


class Prepare(Command):
    expected_input_version: int = Field(ge=1)
    continue_from: str | None = Field(default=None, min_length=3, max_length=160)


class Statement(Command):
    message: str = Field(min_length=1, max_length=4000)


class GoalControl(Command):
    action: Literal['pause', 'resume']
    reason: str = Field(min_length=3, max_length=500)


class ResearchScope(Command):
    expected_native_requirement_version: int = Field(ge=1)
    goal: str = Field(min_length=10, max_length=4000)
    location: str = Field(min_length=2, max_length=160)
    source_mode: Literal['case', 'saved'] = 'case'
    max_requests: int = Field(default=12, ge=4, le=40)
    minutes: int = Field(default=5, ge=1, le=15)
    execution: Literal['independent', 'delegated'] = 'independent'


class DelegateCase(Command):
    expected_input_version: int = Field(ge=1)
    expected_control_version: int = Field(ge=1)
    expected_native_requirement_version: int = Field(ge=1)
    expected_authority_version: int = Field(ge=1)
    scope: str = Field(min_length=10, max_length=2000)
    actions: list[Literal['research', 'save_candidates', 'qualify_supplier', 'compare_offers',
                          'draft_outreach', 'draft_clarification']] = Field(min_length=1, max_length=6)
    deadline: str = Field(min_length=20, max_length=40)
    max_decisions: int = Field(ge=1, le=40)
    max_work_items: int = Field(ge=1, le=40)
    replaces_run_id: str | None = Field(default=None, min_length=3, max_length=160)

    @field_validator('actions')
    @classmethod
    def unique_actions(cls, value):
        if len(value) != len(set(value)):
            raise ValueError('Choose each delegated action once')
        return value


class AdoptCase(Input):
    request_key: str = Field(min_length=3, max_length=160)
    expected_context_fingerprint: str = Field(min_length=64, max_length=64)
    expected_native_requirement_version: int = Field(ge=1)
    expected_authority_version: int = Field(ge=1)


class CloseDelegation(Command):
    run_id: str = Field(min_length=3, max_length=160)
    expected_control_version: int = Field(ge=1)
    reason: str = Field(min_length=3, max_length=500)


class PreparationRecovery(Command):
    preparation_id: str = Field(min_length=3, max_length=160)
    reason: str = Field(min_length=10, max_length=500)


class Source(Input):
    kind: Literal['goal', 'answer', 'document', 'evidence', 'statement', 'requirement']
    id: str = Field(min_length=3, max_length=160)
    passage: str = Field(min_length=1, max_length=2000)
    page: str | None = Field(default=None, max_length=80)


class Fact(Input):
    @model_validator(mode='before')
    @classmethod
    def exact_money_input(cls, value):
        if isinstance(value, dict) and value.get('value_type') == 'money':
            from saqr.contracts.money import decimal_string, currency_code
            if value.get('value') is not None: decimal_string(value['value'])
            currency_code(value.get('currency'))
        return value

    value_type: Literal['money'] | None = Field(default=None, exclude_if=lambda value: value is None)
    currency: str | None = Field(default=None, exclude_if=lambda value: value is None)
    unit: str | None = Field(default=None, max_length=100, exclude_if=lambda value: value is None)
    id: str | None = Field(default=None, min_length=3, max_length=160)
    key: str = Field(min_length=1, max_length=80, pattern=r'^[a-zA-Z0-9_.-]+$')
    label: str = Field(min_length=1, max_length=160)
    role: Literal['buyer_fact', 'buyer_unknown', 'research_instruction', 'supplier_requirement']
    value: JsonValue
    state: Literal['proposed', 'unknown'] = 'proposed'
    origin: Literal['buyer_statement', 'document_extraction', 'existing_record']
    sources: list[Source] = Field(min_length=1, max_length=8)
    requirement: RequirementInput | None = None

    @field_validator('value')
    @classmethod
    def bounded_value(cls, value):
        if len(json.dumps(value, allow_nan=False).encode()) > 4000:
            raise ValueError('One working value must fit 4000 UTF-8 bytes')
        def depth(item):
            if isinstance(item, dict): return 1 + max((depth(v) for v in item.values()), default=0)
            if isinstance(item, list): return 1 + max((depth(v) for v in item), default=0)
            return 0
        if depth(value) > 4:
            raise ValueError('Working values cannot exceed four nested levels')
        return value

    @field_validator('requirement', mode='before')
    @classmethod
    def strict_native_rule(cls, value):
        return RequirementInput.model_validate(value, strict=True) if value is not None else None

    @model_validator(mode='after')
    def consistent(self):
        if (self.value is None) != (self.state == 'unknown'):
            raise ValueError('Unknown facts need null; proposed facts need a value')
        if self.state == 'proposed':
            require_known_value(self.value)
        if self.value_type == 'money':
            from saqr.contracts.money import decimal_string, currency_code
            if self.value is not None: decimal_string(self.value)
            self.currency = currency_code(self.currency)
        elif self.currency is not None:
            raise ValueError('Currency requires an explicit Money fact')
        if self.requirement:
            if (self.value_type == 'money' or self.requirement.value_type == 'money') and (
                    self.value_type != self.requirement.value_type or self.currency != self.requirement.currency
                    or self.unit != self.requirement.unit):
                raise ValueError('Fact and requirement monetary type, currency and basis must agree')
            if self.requirement.operator == 'true' and self.value is not True:
                raise ValueError('Required true conditions need Boolean true')
            if (self.role != 'supplier_requirement' or self.state == 'unknown'
                    or self.requirement.key != self.key or self.requirement.value != self.value):
                raise ValueError('Requirement mapping must match this proposed supplier requirement')
        return self


class Question(Input):
    id: str | None = Field(default=None, min_length=3, max_length=160)
    fact_key: str = Field(min_length=1, max_length=80)
    text: str = Field(min_length=3, max_length=600)
    reason: str = Field(min_length=3, max_length=400)
    kind: Literal['clarification', 'constraint_confirmation', 'operational_approval'] = 'clarification'
    blocks: list[Action] = Field(min_length=1, max_length=12)
    deferrable: bool = False

    @model_validator(mode='after')
    def valid_deferral(self):
        # These claims remain hard-gated by their native date/budget proof. Deferral
        # cannot bypass a lookup, qualification, handoff or operational approval.
        if self.deferrable and (self.kind != 'clarification' or
                not set(self.blocks) <= {'check_availability', 'check_affordability'}):
            raise ValueError('Only optional date or affordability clarifications may be deferred')
        return self


class DraftPatch(Command):
    facts: list[Fact] = Field(max_length=MAX_WORKING_FACTS)
    questions: list[Question] = Field(default_factory=list, max_length=20)


class Answer(Command):
    @model_validator(mode='before')
    @classmethod
    def exact_money_input(cls, value):
        if isinstance(value, dict) and value.get('value_type') == 'money':
            from saqr.contracts.money import decimal_string, currency_code
            if value.get('value') is not None: decimal_string(value['value'])
            currency_code(value.get('currency'))
        return value

    value_type: Literal['money'] | None = Field(default=None, exclude_if=lambda value: value is None)
    currency: str | None = Field(default=None, exclude_if=lambda value: value is None)
    unit: str | None = Field(default=None, max_length=100, exclude_if=lambda value: value is None)
    expected_question_version: int = Field(ge=1)
    answer: str = Field(min_length=1, max_length=2000)
    value: JsonValue = None
    defer: bool = False

    @model_validator(mode='after')
    def known_answer(self):
        if not self.defer:
            require_known_value(self.value if 'value' in self.model_fields_set else self.answer)
        return self


class ConfirmationProposal(Command):
    expected_confirmed_requirement_version: int | None = Field(ge=1)
    expected_native_requirement_version: int = Field(ge=1)
    selected_fact_ids: list[str] = Field(min_length=1, max_length=MAX_WORKING_FACTS)


class Confirm(ConfirmationProposal):
    decision_id: str = Field(min_length=3, max_length=160)
    expected_decision_version: int = Field(ge=1)
    correction_note: str = Field(min_length=3, max_length=500)
