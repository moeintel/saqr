"""Reviewed flat JSON/CSV price-feed contract. Provider field names are explicit."""
from datetime import UTC, date, datetime
from typing import Literal

from pydantic import Field, field_validator, model_validator

from saqr.contracts.pricing import Record, Text, known_currency
from saqr.contracts.money import decimal_string

MAX_FEED_REQUESTS = 3
MAX_FEED_JOB_BYTES = 1048576
MAX_FEED_JOB_SECONDS = 60


def zoned_timestamp(value):
    if not isinstance(value, str):
        raise ValueError('Use an explicit ISO timestamp with a timezone')
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError:
        raise ValueError('Use an explicit ISO timestamp, not an inferred numeric epoch') from None
    if parsed.utcoffset() is None:
        raise ValueError('The timestamp needs an explicit timezone')
    return value


class MarketRecord(Record):
    record_id: Text
    record_type: Literal['catalogue_price', 'market_benchmark']
    supplier_name: Text
    supplier_website: str | None = Field(default=None, max_length=2000)
    product_identity: Text
    product_name: Text
    specifications: dict[Text, Text] = Field(min_length=1, max_length=30)
    unit: Text | None
    quantity: str | None = Field(strict=True, max_length=100)
    currency: str | None = Field(pattern=r'^[A-Z]{3}$')
    unit_price: str | None = Field(strict=True, max_length=100)
    source_date: date | None
    valid_until: datetime | None
    price_excerpt: str | None = Field(default=None, max_length=10000)
    tax_basis: Text | None
    delivery: Text | None
    payment: Text | None
    scope: Text | None
    timing: Text | None
    additional_terms: dict[Text, Text | None] | None = Field(default_factory=dict, max_length=20)
    source_note: str | None = Field(default=None, max_length=1000)

    _currency = field_validator('currency')(known_currency)

    @field_validator('quantity', 'unit_price')
    @classmethod
    def exact_amount(cls, value):
        if value is not None:
            decimal_string(value, nonnegative=True)
        return value

    @field_validator('source_date', mode='before')
    @classmethod
    def stated_date(cls, value):
        if value is not None and (not isinstance(value, str) or date.fromisoformat(value).isoformat() != value):
            raise ValueError('Feed source dates must be explicit YYYY-MM-DD or null')
        return value

    @field_validator('valid_until', mode='before')
    @classmethod
    def stated_expiry(cls, value):
        return zoned_timestamp(value) if value is not None else None

    @model_validator(mode='after')
    def chronology(self):
        if set(self.additional_terms or {}) & {'tax_basis','delivery','payment','scope','timing','source_note','additional_terms'}:
            raise ValueError('Additional feed terms cannot overwrite a named condition or source note')
        if self.source_date and self.source_date > datetime.now(UTC).date():
            raise ValueError('A source date cannot be in the future')
        if self.valid_until and self.valid_until.utcoffset() is None:
            raise ValueError('Feed validity needs an explicit timezone')
        if self.quantity is not None and decimal_string(self.quantity) == 0:
            raise ValueError('A stated feed quantity must be positive')
        if self.supplier_website:
            from saqr.integrations.search.public_web import public_url
            if public_url(self.supplier_website) != self.supplier_website:
                raise ValueError('Use an exact reviewed public supplier website')
        return self


class FeedFormat(Record):
    format: Literal['json', 'csv']
    fields: dict[str, str] = Field(default_factory=dict, max_length=30)
    specification_fields: dict[str, str] = Field(default_factory=dict, max_length=30)
    condition_fields: dict[str, str] = Field(default_factory=dict, max_length=20)

    @model_validator(mode='after')
    def explicit_mapping(self):
        if set(self.fields) - MarketRecord.model_fields.keys():
            raise ValueError('Unknown canonical market-feed field')
        if set(self.condition_fields) & {'tax_basis','delivery','payment','scope','timing','source_note','additional_terms'}:
            raise ValueError('Additional condition columns cannot overwrite a named condition')
        effective = [self.fields.get(key, key) for key in MarketRecord.model_fields]
        effective += [*self.specification_fields.values(), *self.condition_fields.values()]
        if len(set(effective)) != len(effective) or any(not 1 <= len(key) <= 100 or any(ord(c)<32 for c in key) for key in effective):
            raise ValueError('Feed fields need distinct, bounded explicit provider names')
        return self


class AttachFeedRecord(Record):
    request_key: Text
    index_document_id: Text
    expected_content_hash: str = Field(pattern=r'^[a-f0-9]{64}$')
    record_id: Text
    supplier_id: Text
    reviewed_until: datetime
    complete_source_reviewed: Literal[True]

    @field_validator('complete_source_reviewed', mode='before')
    @classmethod
    def explicit_review(cls, value):
        if value is not True:
            raise ValueError('Explicit complete-source review is required')
        return value

    @field_validator('reviewed_until', mode='before')
    @classmethod
    def explicit_time(cls, value):
        return zoned_timestamp(value)

    @field_validator('reviewed_until')
    @classmethod
    def aware(cls, value):
        if value.utcoffset() is None:
            raise ValueError('Review expiry needs an explicit timezone')
        return value.astimezone(UTC)
