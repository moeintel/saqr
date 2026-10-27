"""Strict additive commands. Legacy case/intake contracts retain their behavior."""
from typing import Literal
import json

from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

from saqr.contracts.schemas import RequirementInput

Action = Literal['edit_brief', 'parse_attachment', 'summarize_attachment', 'lookup_records', 'explore_records',
                 'check_availability', 'check_affordability', 'qualify_supplier',
                 'draft_outreach', 'compare_offers', 'save_candidates']


# Same explicit unknown markers rejected by native intake, plus the UI deferral wording.
UNKNOWN_VALUES = frozenset({'unknown', 'unconfirmed', 'unspecified', 'not specified',
                            'tbd', 'to be confirmed', 'not decided'})


def require_known_value(value):
    if isinstance(value, str) and (not value.strip() or value.strip().casefold() in UNKNOWN_VALUES):
        raise ValueError('Keep unknown values null with a linked question; use Not decided only where offered')
    return value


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

    @model_validator(mode='after')
    def file_count(self):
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


class PreparationRecovery(Command):
    preparation_id: str = Field(min_length=3, max_length=160)
    reason: str = Field(min_length=10, max_length=500)


class Source(Input):
    kind: Literal['goal', 'answer', 'document', 'evidence', 'statement']
    id: str = Field(min_length=3, max_length=160)
    passage: str = Field(min_length=1, max_length=2000)
    page: str | None = Field(default=None, max_length=80)


class Fact(Input):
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
        if self.requirement:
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
    blocks: list[Action] = Field(min_length=1, max_length=11)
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
    facts: list[Fact] = Field(max_length=40)
    questions: list[Question] = Field(default_factory=list, max_length=20)


class Answer(Command):
    expected_question_version: int = Field(ge=1)
    answer: str = Field(min_length=1, max_length=2000)
    value: JsonValue = None
    defer: bool = False


class ConfirmationProposal(Command):
    expected_confirmed_requirement_version: int | None = Field(ge=1)
    expected_native_requirement_version: int = Field(ge=1)
    selected_fact_ids: list[str] = Field(min_length=1, max_length=40)


class Confirm(ConfirmationProposal):
    decision_id: str = Field(min_length=3, max_length=160)
    expected_decision_version: int = Field(ge=1)
    correction_note: str = Field(min_length=3, max_length=500)
