"""Finite buyer authority inside the existing Engagement capability."""
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from saqr.contracts.market_feed import zoned_timestamp
from saqr.controls.budget import operating_amount

NON_COMMITMENT = 'Request only. This message accepts no offer, changes no buyer requirement or contract, and authorizes no award, purchase, signature or payment.'


class Record(BaseModel):
    model_config = ConfigDict(extra='forbid')


class Position(Record):
    id: str = Field(pattern=r'^[A-Za-z0-9_-]{1,60}$')
    action: Literal['clarify_terms', 'follow_up', 'request_revision']
    purpose: str = Field(min_length=3, max_length=500)
    subject: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=3, max_length=10000)

    @field_validator('subject', 'body', 'purpose')
    @classmethod
    def literal_text(cls, value):
        if not value.strip() or any(ord(c) < 32 and c not in '\n\t' for c in value):
            raise ValueError('Approve complete readable wording without control characters')
        return value

    @field_validator('subject')
    @classmethod
    def single_subject(cls, value):
        if '\n' in value or '\t' in value:
            raise ValueError('The subject must be one line')
        return value

    @field_validator('body')
    @classmethod
    def non_binding_wording(cls, value):
        if not value.startswith(NON_COMMITMENT + '\n\n'):
            raise ValueError('The complete approved message must begin with the mandatory request-only statement')
        return value


class EngagementMandate(Record):
    request_key: str = Field(pattern=r'^[A-Za-z0-9_-]{1,100}$')
    mode: Literal['conversation', 'negotiation']
    delivery_mode: Literal['sandbox','approved_mailbox'] = Field(default='sandbox',exclude_if=lambda value:value=='sandbox')
    recipient: str = Field(min_length=3, max_length=254)
    objective: str = Field(min_length=3, max_length=2000)
    deadline: datetime
    max_turns: int = Field(strict=True, ge=1, le=10)
    max_model_calls: int = Field(strict=True, ge=1, le=10)
    max_cost_aed: str = Field(strict=True, max_length=100)
    follow_up_after_minutes: int = Field(strict=True, ge=1, le=1440)
    positions: list[Position] = Field(min_length=1, max_length=10)
    approved_context: str = Field(pattern=r'^[a-f0-9]{64}$')
    exact_recipient_and_wording_approved: Literal[True]

    @field_validator('deadline', mode='before')
    @classmethod
    def explicit_time(cls, value):
        return zoned_timestamp(value)

    @field_validator('recipient')
    @classmethod
    def one_address(cls, value):
        import re
        if not re.fullmatch(r'[A-Za-z0-9.!#$%&\x27*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?\.[A-Za-z]{2,63}', value):
            raise ValueError('Approve one exact recipient address, without display names or extra recipients')
        return value

    @field_validator('max_cost_aed')
    @classmethod
    def exact_budget(cls, value):
        operating_amount(value, common=True)
        return value

    @field_validator('exact_recipient_and_wording_approved', mode='before')
    @classmethod
    def explicit_approval(cls, value):
        if value is not True:
            raise ValueError('Explicit approval of this recipient and every complete message is required')
        return value

    @model_validator(mode='after')
    def distinct_positions(self):
        if len({p.id for p in self.positions}) != len(self.positions):
            raise ValueError('Approved message IDs must be unique')
        if self.mode == 'conversation' and any(p.action == 'request_revision' for p in self.positions):
            raise ValueError('Price or term revision requests need a negotiation mandate')
        return self


class EngagementControl(Record):
    expected_version: int = Field(strict=True, ge=1)
    action: Literal['pause', 'resume', 'take_over', 'stop', 'recheck']
    reason: str = Field(min_length=3, max_length=1000)
    approve_current_context: bool = Field(default=False, strict=True)


class TurnSelection(Record):
    decision: Literal['send', 'wait', 'complete', 'escalate', 'terms_changed']
    position_id: str | None
    source_slots: list[Annotated[int, Field(strict=True)]] = Field(max_length=20)
