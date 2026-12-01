"""Operational review choices; the financial offer contract stays unchanged."""
from typing import Literal
from pydantic import Field, BaseModel, ConfigDict
from saqr.contracts.commercial import AgentAnalysisInput


class AgentAnalysisRunInput(AgentAnalysisInput):
    method: Literal['ai', 'deterministic'] = 'ai'
    retain_diagnostics: bool = Field(default=False, strict=True)


class ReplyOfferReviewInput(BaseModel):
    model_config=ConfigDict(extra='forbid')
    request_key: str = Field(min_length=3,max_length=160)
    method: Literal['ai','deterministic'] = 'ai'
