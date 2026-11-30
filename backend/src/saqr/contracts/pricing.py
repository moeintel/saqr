"""Buyer-reviewed documentary history, separate from executable commercial facts."""
from datetime import UTC, date, datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from saqr.contracts.money import decimal_string

Text = Annotated[str, Field(strict=True, min_length=1, max_length=1000, pattern=r'\S')]
Stage = Literal['benchmark', 'quoted', 'negotiated', 'contracted', 'paid']


class Record(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=False)


def known_currency(value):
    from saqr.language.extraction.commercial import currency_codes
    if value is not None and value not in currency_codes():
        raise ValueError('Use a supported source currency; placeholder codes remain unknown')
    return value


class SourceReview(Record):
    evidence_id: Text
    source_digest: str = Field(pattern=r'^[a-f0-9]{64}$')
    excerpt: str = Field(min_length=1, max_length=15000)
    reviewed_until: datetime
    complete_source_reviewed: Literal[True]

    @field_validator('reviewed_until', mode='before')
    @classmethod
    def explicit_timestamp(cls, value):
        if not isinstance(value, str):
            raise ValueError('Use an ISO timestamp with an explicit timezone')
        return value

    @field_validator('complete_source_reviewed', mode='before')
    @classmethod
    def explicit_review(cls, value):
        if value is not True:
            raise ValueError('Explicit complete-source review is required')
        return value

    @field_validator('reviewed_until')
    @classmethod
    def aware(cls, value):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError('Review expiry needs an explicit timezone')
        return value.astimezone(UTC)


class ProductInput(Record):
    request_key: Text
    expected_version: int = Field(ge=0, strict=True)
    kind: Literal['product', 'service', 'commodity']
    identity: Text
    name: Text
    unit: Text
    specifications: dict[Text, Text] = Field(min_length=1, max_length=30)
    source: SourceReview


class PriceInput(Record):
    request_key: Text
    product_id: Text
    product_version: int = Field(ge=1, strict=True)
    stage: Stage
    replaces_id: Text | None = None
    supplier_id: Text
    source_date: date | None
    quantity: str | None = Field(default=None, strict=True, max_length=100)
    unit: Text | None
    currency: str | None = Field(pattern=r'^[A-Z]{3}$')
    unit_price: str | None = Field(default=None, strict=True, max_length=100)
    # Explicit conditions, not a market-wide assertion. Null remains unknown.
    terms: dict[Text, Text | None] = Field(min_length=5, max_length=30)
    stage_excerpt: str = Field(min_length=1, max_length=4000, pattern=r'\S')
    price_excerpt: str | None = Field(default=None, max_length=10000)
    source: SourceReview

    _currency = field_validator('currency')(known_currency)

    @field_validator('source_date', mode='before')
    @classmethod
    def explicit_date(cls, value):
        if value is not None and (not isinstance(value, str) or date.fromisoformat(value).isoformat() != value):
            raise ValueError('Use an exact source date in YYYY-MM-DD or null')
        return value

    @field_validator('quantity', 'unit_price')
    @classmethod
    def exact(cls, value):
        if value is not None:
            amount = decimal_string(value, usable=True, nonnegative=True)
        return value

    @model_validator(mode='after')
    def conditions(self):
        if not {'tax_basis', 'delivery', 'payment', 'scope', 'timing'} <= self.terms.keys():
            raise ValueError('Retain tax_basis, delivery, payment, scope and timing; use null for unknowns')
        if self.source_date and self.source_date > datetime.now(UTC).date():
            raise ValueError('A source date cannot be in the future')
        if self.quantity is not None and decimal_string(self.quantity) == 0:
            raise ValueError('Quantity must be positive or unknown')
        if self.unit_price is not None and not all((self.currency, self.unit, self.price_excerpt)):
            raise ValueError('A recorded price requires its currency, unit and complete price expression')
        return self


class ReuseInput(Record):
    product_id: Text
    product_version: int = Field(ge=1, strict=True)
    stage: Stage
    quantity: str = Field(strict=True, max_length=100)
    unit: Text
    currency: str = Field(pattern=r'^[A-Z]{3}$')
    terms: dict[Text, Text] = Field(min_length=5, max_length=30)
    max_age_days: int = Field(ge=1, le=3650, strict=True)
    limit: int = Field(default=20, ge=1, le=100, strict=True)

    _currency = field_validator('currency')(known_currency)

    @field_validator('quantity')
    @classmethod
    def exact(cls, value):
        if decimal_string(value, usable=True, nonnegative=True) <= 0:
            raise ValueError('Comparison quantity must be positive')
        return value

    @model_validator(mode='after')
    def terms_complete(self):
        if not {'tax_basis', 'delivery', 'payment', 'scope', 'timing'} <= self.terms.keys():
            raise ValueError('State all five comparison terms')
        if any(value.strip().casefold() in {'unknown', 'tbd', 'n/a', 'not known', 'not stated', '?'} for value in self.terms.values()):
            raise ValueError('Unknown comparison terms cannot establish a match')
        return self
