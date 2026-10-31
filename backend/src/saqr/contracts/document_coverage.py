"""Explicit buyer disposition for every segment of the selected extracted text."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from saqr.contracts.goal_first import MAX_WORKING_FACTS


class SegmentDecision(BaseModel):
    model_config = ConfigDict(extra='forbid')
    segment_id: str = Field(min_length=64, max_length=64)
    disposition: Literal['requirement', 'context']
    fact_ids: list[str] = Field(default_factory=list, max_length=MAX_WORKING_FACTS)
    note: str = Field(min_length=3, max_length=500)


class CoverageConfirmation(BaseModel):
    model_config = ConfigDict(extra='forbid')
    request_key: str = Field(min_length=3, max_length=160)
    expected_basis: str = Field(min_length=64, max_length=64)
    expected_progress_version: int = Field(ge=0)
    decisions: list[SegmentDecision] = Field(min_length=1, max_length=2000)
    original_documents_reviewed: Literal[True]


class CoverageDraft(BaseModel):
    model_config = ConfigDict(extra='forbid')
    expected_basis: str = Field(min_length=64, max_length=64)
    expected_version: int = Field(ge=0)
    decisions: list[SegmentDecision] = Field(default_factory=list, max_length=2000)
