"""Buyer-defined tender criteria and source-linked human assessments."""
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Score = Annotated[str, Field(pattern=r'^(?:\d{1,2}(?:\.\d{1,3})?|100(?:\.0{1,3})?)$')]


class TenderInput(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, str_strip_whitespace=True)


class TenderCriterion(TenderInput):
    key: str = Field(pattern=r'^[a-zA-Z0-9_.-]{1,80}$')
    label: str = Field(min_length=3, max_length=180)
    weight: int = Field(ge=1, le=100)
    guidance: str = Field(min_length=3, max_length=1800)


class TenderPolicy(TenderInput):
    criteria: list[TenderCriterion] = Field(min_length=1, max_length=20)
    minimum_technical_score: Score
    technical_weight: int = Field(ge=1, le=99)
    commercial_weight: int = Field(ge=1, le=99)
    source_note: str = Field(min_length=3, max_length=1000)

    @model_validator(mode='after')
    def balanced(self):
        if len({c.key for c in self.criteria}) != len(self.criteria):
            raise ValueError('Tender criterion keys must be unique')
        if sum(c.weight for c in self.criteria) != 100:
            raise ValueError('Technical criterion weights must total 100')
        if self.technical_weight + self.commercial_weight != 100:
            raise ValueError('Technical and commercial weights must total 100')
        return self


class TenderSource(TenderInput):
    evidence_id: str = Field(min_length=3, max_length=160)
    excerpt: str = Field(min_length=3, max_length=2000)


class CriterionAssessment(TenderInput):
    key: str = Field(min_length=1, max_length=80)
    score: Score | None = None
    rationale: str = Field(min_length=3, max_length=1800)
    sources: list[TenderSource] = Field(default_factory=list, max_length=8)

    @model_validator(mode='after')
    def sourced_score(self):
        if self.score is not None and not self.sources:
            raise ValueError('Each known technical score needs an exact source and buyer rationale')
        if len({(s.evidence_id, s.excerpt) for s in self.sources}) != len(self.sources):
            raise ValueError('Do not repeat an assessment source')
        return self


class TenderAssessment(TenderInput):
    request_key: str = Field(min_length=3, max_length=160)
    supplier_id: str = Field(min_length=3, max_length=160)
    quotation_id: str = Field(min_length=3, max_length=160)
    expected_context_fingerprint: str = Field(min_length=64, max_length=64)
    expected_assessment_id: str | None = Field(default=None, min_length=3, max_length=160)
    criteria: list[CriterionAssessment] = Field(min_length=1, max_length=20)
    reviewed: bool

    @field_validator('reviewed')
    @classmethod
    def explicit_review(cls, value):
        if value is not True:
            raise ValueError('Explicit buyer review is required; missing scores may remain pending')
        return value


def technical_result(policy, assessment):
    """Unknown is never zero; retain exact decimal contributions until display."""
    by_key = {c['key']: c for c in (assessment or {}).get('criteria', [])}
    result, total, complete = [], Decimal(0), True
    for criterion in policy['criteria']:
        entry = by_key.get(criterion['key'], {})
        score = entry.get('score')
        contribution = Decimal(score) * Decimal(criterion['weight']) / 100 if score is not None else None
        complete = complete and contribution is not None
        if contribution is not None:
            total += contribution
        result.append({**criterion, 'score': score,
            'contribution': str(contribution) if contribution is not None else None,
            'rationale': entry.get('rationale'), 'sources': entry.get('sources', [])})
    return {'status': 'pending' if not complete else 'pass' if total >= Decimal(policy['minimum_technical_score']) else 'fail',
            'technical_score': str(total) if complete else None,
            'minimum_technical_score': policy['minimum_technical_score'], 'criteria': result}
