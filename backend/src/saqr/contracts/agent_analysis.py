"""Operational review choices; the financial offer contract stays unchanged."""
from typing import Literal
from pydantic import Field
from saqr.contracts.commercial import AgentAnalysisInput


class AgentAnalysisRunInput(AgentAnalysisInput):
    method: Literal['ai', 'deterministic'] = 'ai'
    retain_diagnostics: bool = Field(default=False, strict=True)
