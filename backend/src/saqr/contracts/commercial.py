"""Explicit commercial facts. Missing values remain missing."""
from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

DecimalString = Annotated[str, Field(
    description="Bare decimal digits as a string, such as 10 or 50.00. No units, currency symbols, commas or percent sign. Keep units in the unit field.",
    json_schema_extra={"pattern": r"^\d+(?:\.\d+)?$"},
)]


def stated_total_basis(text: str) -> str:
    text = text.lower()
    before = bool(re.search(r"before\s+(?:additional\s+)?(?:vat|tax)|excl(?:uding|usive|\.)?\s*(?:of\s+)?(?:vat|tax)|(?:vat|tax)\b[^\n]{0,35}\b(?:added|extra|additional|excluded)\b", text))
    included = bool(re.search(r"(?:including|inclusive|incl\.)\s*(?:of\s+)?(?:vat|tax)|(?:vat|tax)\s+included", text))
    return "unknown" if before == included else "before_tax" if before else "including_tax"


class CommercialRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SourceLocation(CommercialRecord):
    page: int = Field(ge=1)
    excerpt: str = Field(min_length=1, max_length=15000)


class OfferLine(CommercialRecord):
    id: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=1000)
    quantity: DecimalString | None = None
    duration: DecimalString | None = None
    unit: str | None = None
    rate_basis: Literal["fixed", "quantity", "quantity_duration", "component", "unknown"]
    unit_rate: DecimalString | None = None
    quoted_total: DecimalString | None = None
    parent_id: str | None = None
    allowance: bool = False
    source: SourceLocation

    @field_validator("quantity", "duration", "unit_rate", "quoted_total")
    @classmethod
    def valid_amount(cls, value: str | None) -> str | None:
        if value in (None, ""):
            return None
        try:
            number = Decimal(value.replace(",", ""))
        except InvalidOperation as exc:
            raise ValueError("A decimal amount is required") from exc
        if not number.is_finite() or number < 0:
            raise ValueError("Amounts must be finite and non-negative")
        return str(number)


class OfferCharge(CommercialRecord):
    description: str
    kind: Literal["fee", "tax", "discount"]
    amount: DecimalString | None = None
    percent: DecimalString | None = None
    base: Literal["subtotal", "subtotal_plus_fees", "unknown"] = "unknown"
    base_status: Literal["stated", "assumed", "unknown"] = "unknown"
    source: SourceLocation

    _amounts = field_validator("amount", "percent")(OfferLine.valid_amount.__func__)

    @model_validator(mode="after")
    def one_basis(self):
        if self.amount is not None and self.percent is not None:
            raise ValueError("Retain either a quoted fixed amount or percentage; derive ratios in code")
        return self


class OfferCondition(CommercialRecord):
    kind: Literal["advance", "exclusion", "cancellation", "availability", "ownership", "start", "delivery", "validity", "other"]
    text: str = Field(min_length=1, max_length=4000)
    percent: DecimalString | None = None
    trigger: str | None = None
    source: SourceLocation

    _percent = field_validator("percent")(OfferLine.valid_amount.__func__)


class CommercialObservation(CommercialRecord):
    dimension: Literal["need", "quantity", "structure", "terms"]
    question: str = Field(min_length=3, max_length=1000)
    source: SourceLocation


class CommercialReviewQuestion(CommercialRecord):
    dimension: Literal['need', 'quantity', 'structure', 'terms']
    question: str = Field(min_length=3, max_length=500)
    source_id: str = Field(min_length=1, max_length=100)


class CommercialReview(CommercialRecord):
    """Language questions select sources; code retains the original passages."""
    observations: list[CommercialReviewQuestion] = Field(default_factory=list, max_length=4)


class BuyerCommercialAssumptions(CommercialRecord):
    """Buyer planning context, never a supplier statement or commitment."""
    currency: str | None = Field(default=None, pattern=r"^[A-Za-z]{3}$")
    delivery_date: str | None = None
    note: str = Field(min_length=3, max_length=1000)

    @field_validator("currency")
    @classmethod
    def upper_currency(cls, value):
        return value.upper() if value else None

    @field_validator("delivery_date")
    @classmethod
    def iso_date(cls, value):
        if value is not None:
            if date.fromisoformat(value).isoformat() != value:
                raise ValueError("Use a delivery date in YYYY-MM-DD format")
        return value


class CommercialOffer(CommercialRecord):
    supplier_name: str | None = None
    currency: str | None = Field(default=None, pattern=r"^[A-Za-z]{3}$")
    currency_source: SourceLocation | None = None
    buyer_assumptions: BuyerCommercialAssumptions | None = None
    quoted_subtotal: DecimalString | None = None
    quoted_grand_total: DecimalString | None = None
    quoted_total_basis: Literal["before_tax", "including_tax", "unknown"] = Field(default="unknown", description="Use only the explicitly stated tax basis; otherwise unknown.")
    total_source: SourceLocation | None = None
    lines: list[OfferLine] = Field(default_factory=list, max_length=600)
    charges: list[OfferCharge] = Field(default_factory=list, max_length=50)
    conditions: list[OfferCondition] = Field(default_factory=list, max_length=100)
    observations: list[CommercialObservation] = Field(default_factory=list, max_length=50)
    unresolved: list[str] = Field(default_factory=list, max_length=50)

    _totals = field_validator("quoted_subtotal", "quoted_grand_total")(OfferLine.valid_amount.__func__)

    @field_validator("currency")
    @classmethod
    def currency_code(cls, value):
        if value is None:
            return None
        if not value.isalpha():
            raise ValueError("Use the explicitly stated three-letter currency code")
        return value.upper()

    @model_validator(mode="after")
    def valid_hierarchy(self):
        if self.quoted_total_basis == "unknown":
            text = (self.total_source.excerpt if self.total_source else "") + "\n" + "\n".join(c.source.excerpt for c in self.charges if c.kind == "tax")
            self.quoted_total_basis = stated_total_basis(text)
        if self.currency and self.buyer_assumptions and self.buyer_assumptions.currency not in (None, self.currency):
            raise ValueError("Buyer currency must not override the supplier's stated currency")
        ids = [line.id for line in self.lines]
        if len(ids) != len(set(ids)):
            raise ValueError("Each offer line needs a distinct ID")
        parents = {line.id: line for line in self.lines}
        for line in self.lines:
            if line.rate_basis == 'component' and (not line.parent_id or line.unit_rate is not None or line.quoted_total is not None):
                raise ValueError('Included components need a parent and no separate allocated price')
            if line.parent_id:
                parent = parents.get(line.parent_id)
                if not parent or parent.parent_id or parent.rate_basis == 'component' or line.rate_basis != "component":
                    raise ValueError("Components must reference one top-level priced group")
        return self


class AgentAnalysisInput(CommercialRecord):
    capability: Literal["brief", "qualification", "outreach", "comparison"] | None = None
    retry_of: str | None = Field(default=None, max_length=160)
    document_id: str
    supplier_id: str | None = None
    request_key: str = Field(min_length=3, max_length=160)
    instruction: str = Field(default="", max_length=4000)


class RecordCommercialInput(CommercialRecord):
    offer: CommercialOffer
    review_note: str = Field(min_length=3, max_length=1000)


class ResearchSearchInput(CommercialRecord):
    query: str = Field(min_length=3, max_length=2000)
