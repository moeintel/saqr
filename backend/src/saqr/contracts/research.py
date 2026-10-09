"""Bounded inputs for one case's supplier investigation."""
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class ResearchStart(BaseModel):
    model_config = ConfigDict(extra='forbid')
    goal: str = Field(min_length=10, max_length=4000)
    location: str = Field(min_length=2, max_length=160)
    depth: Literal['quick', 'standard', 'deep'] = 'standard'
    request_key: str = Field(min_length=3, max_length=160)
    max_requests: int = Field(default=12, ge=4, le=200)
    minutes: int = Field(default=5, ge=1, le=15)
    max_cost_aed: Decimal | None = Field(default=None, gt=0, le=100)


class ResearchControl(BaseModel):
    model_config = ConfigDict(extra='forbid')
    action: Literal['pause', 'resume', 'stop', 'increase']
    reason: str = Field(default='', max_length=500)
    max_requests: int | None = Field(default=None, ge=4, le=200)
    additional_minutes: int = Field(default=0, ge=0, le=15)
    max_cost_aed: Decimal | None = Field(default=None, gt=0, le=500)


class ResearchClaim(BaseModel):
    model_config = ConfigDict(extra='forbid')
    claim_key: str = Field(min_length=2, max_length=120)
    statement: str = Field(min_length=3, max_length=600)
    source_id: str = Field(max_length=160)
    passage: str = Field(min_length=10, max_length=1600)


class ResearchQuestion(BaseModel):
    model_config = ConfigDict(extra='forbid')
    question: str = Field(min_length=10, max_length=600)
    reason: str = Field(min_length=3, max_length=400)
    requirement_key: str = Field(default='', max_length=120)


class ResearchAnswer(BaseModel):
    model_config = ConfigDict(extra='forbid')
    evidence_id: str = Field(min_length=3, max_length=160)


class ResearchCandidate(BaseModel):
    model_config = ConfigDict(extra='forbid')
    name: str = Field(min_length=2, max_length=200)
    website: str = Field(max_length=2000)
    source_id: str = Field(max_length=160)
    passage: str = Field(min_length=10, max_length=1600)
    summary: str = Field(min_length=3, max_length=800)
    fit: Literal['potential', 'partial'] = 'partial'
    claims: list[ResearchClaim] = Field(default_factory=list, max_length=8)
    questions: list[ResearchQuestion] = Field(default_factory=list, max_length=5)


class ResearchCoverage(BaseModel):
    model_config = ConfigDict(extra='forbid')
    area: str = Field(min_length=3, max_length=240)
    status: Literal['investigated', 'needs_supplier', 'open']
    source_ids: list[str] = Field(default_factory=list, max_length=8)


class ResearchDecision(BaseModel):
    model_config = ConfigDict(extra='forbid')
    action: Literal['search', 'read', 'map', 'finish', 'clarify']
    rationale: str = Field(min_length=3, max_length=600)
    query: str = Field(default='', max_length=2000)
    url: str = Field(default='', max_length=2000)
    plan: list[str] = Field(default_factory=list, max_length=5)
    coverage: list[ResearchCoverage] = Field(default_factory=list, max_length=5)
    candidates: list[ResearchCandidate] = Field(default_factory=list, max_length=8)
    gaps: list[str] = Field(default_factory=list, max_length=12)
    outcome: Literal['ready_for_qualification', 'diminishing_returns', 'no_candidates'] = 'diminishing_returns'
