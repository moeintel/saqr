"""Finite public collection jobs and evidence-preserving supplier records."""
from __future__ import annotations
from typing import Literal
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from saqr.integrations.search.public_web import public_url


class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid')


class IndexControl(Strict):
    enabled: bool = False
    public_read: bool = False
    collection: bool = False
    live_approved: bool = False
    category: str = 'Marketing & Media'
    purchase: str = 'event photography'
    area: str = 'Dubai'
    language: str = 'en'
    budget_window: str = Field(default='', max_length=100)
    window_requests: int = Field(default=1000, ge=1, le=10000)
    window_bytes: int = Field(default=209715200, ge=1024, le=2147483648)
    storage_bytes: int = Field(default=2147483648, ge=1024, le=4294967296)
    permission_basis: str = Field(default='', max_length=1000)
    sources: list[SourceProfile] = Field(default_factory=list, max_length=100)
    maintenance_budget_aed: Decimal | None = Field(default=None,gt=0,le=1000,allow_inf_nan=False)
    request_cost_aed: Decimal | None = Field(default=None,ge=0,le=10,allow_inf_nan=False)
    mib_cost_aed: Decimal | None = Field(default=None,ge=0,le=10,allow_inf_nan=False)

    @model_validator(mode='after')
    def review_live(self):
        if (self.public_read or self.collection) and (not self.live_approved or not self.permission_basis.strip() or not self.budget_window):
            raise ValueError('Live reading/collection needs a reviewed permission basis and finite budget window')
        if self.collection and any(value is None for value in (self.maintenance_budget_aed,self.request_cost_aed,self.mib_cost_aed)):
            raise ValueError('Live collection requires known resource prices and a finite maintenance budget')
        return self


class SourceProfile(Strict):
    id: str = Field(pattern=r'^[a-zA-Z0-9_-]{3,100}$')
    version: int = Field(default=1, ge=1)
    label: str = Field(min_length=3, max_length=200)
    kind: Literal['trusted_hub', 'wider_web_archive', 'supplier_site']
    family: Literal['supplier', 'directory', 'register', 'association', 'issuer', 'manufacturer'] = 'directory'
    permission: Literal['pending', 'permitted', 'withdrawn'] = 'pending'
    permission_basis: str = Field(default='', max_length=1000)
    category: str = Field(default='Marketing & Media', max_length=120)
    purchase: str = Field(default='event photography', max_length=240)
    area: str = Field(default='Dubai', max_length=160)
    language: str = Field(default='en', max_length=20)
    seed_urls: list[str] = Field(default_factory=list, max_length=20)
    allowed_hosts: list[str] = Field(default_factory=list, max_length=100)
    terms: list[str] = Field(default_factory=lambda:['photography', 'photographer', 'photo coverage'], max_length=30)
    required_markers: list[str] = Field(default_factory=list,max_length=20)
    max_age_days: int = Field(default=30, ge=1, le=365)
    fixture: bool = False

    @field_validator('seed_urls')
    @classmethod
    def urls(cls, values): return [public_url(v) for v in values]

    @field_validator('required_markers','terms')
    @classmethod
    def bounded_phrases(cls, values):
        values=list(dict.fromkeys(value.strip() for value in values))
        if any(not 2<=len(value)<=200 for value in values):raise ValueError('Reviewed source phrases must contain 2–200 characters')
        return values

    @model_validator(mode='after')
    def permission_recorded(self):
        if self.permission == 'permitted' and not self.permission_basis.strip():
            raise ValueError('Permitted sources need a recorded permission basis')
        if self.kind == 'wider_web_archive' and self.family != 'directory':
            raise ValueError('An archive is a discovery input, not an issuer or supplier authority')
        return self


class PublicFact(Strict):
    key: str = Field(min_length=2, max_length=100)
    value: str = Field(min_length=1, max_length=600)
    passage: str = Field(min_length=10, max_length=1600)
    valid_until: str | None = None


class PublicDocument(Strict):
    url: str = Field(max_length=2000)
    title: str = Field(min_length=1, max_length=240)
    text: str = Field(min_length=20, max_length=350000)
    original_text: str = Field(default='', max_length=350000)
    captured_at: str
    checked_at: str | None = None
    supplier_name: str = Field(default='', max_length=200)
    supplier_website: str = Field(default='', max_length=2000)
    family: Literal['supplier', 'directory', 'register', 'association', 'issuer', 'manufacturer'] = 'supplier'
    archived: bool = False
    parent_url: str = Field(default='', max_length=2000)
    extractor: str = Field(default='recorded-public-text-v1', max_length=100)
    archive_record_id: str = Field(default='',max_length=200)
    archive_content_hash: str = Field(default='',max_length=64)
    facts: list[PublicFact] = Field(default_factory=list, max_length=20)

    @field_validator('url')
    @classmethod
    def url_allowed(cls, v): return public_url(v)

    @model_validator(mode='after')
    def exact_support(self):
        from datetime import datetime
        datetime.fromisoformat(self.captured_at)
        if self.checked_at: datetime.fromisoformat(self.checked_at)
        if self.archived and self.checked_at:
            raise ValueError('An archive capture is not a current site check')
        for fact in self.facts:
            if fact.passage not in self.text or fact.value not in fact.passage:
                raise ValueError('Public facts require their exact value and source passage')
            if fact.valid_until: datetime.fromisoformat(fact.valid_until)
        if self.supplier_name and (self.supplier_name.casefold() not in self.text.casefold() or not self.supplier_website):
            raise ValueError('Supplier identity requires its name in source text and a website')
        if self.supplier_website: public_url(self.supplier_website)
        return self


class ArchiveEntry(Strict):
    url: str = Field(max_length=2000)
    offset: int | None = Field(default=None,ge=0)
    length: int | None = Field(default=None,gt=0,le=524288000)
    sha256: str | None = Field(default=None,pattern=r'^[a-f0-9]{64}$')

    @model_validator(mode='after')
    def bounded_range(self):
        from saqr.integrations.search.common_crawl import archive_url
        archive_url(self.url)
        if (self.offset is None)!=(self.length is None):raise ValueError('Archive offset and length must be supplied together')
        return self


class CollectionJob(Strict):
    source_id: str
    expected_config_id: str
    request_key: str = Field(min_length=3, max_length=160)
    max_requests: int = Field(default=100, ge=1, le=1000)
    max_bytes: int = Field(default=20971520, ge=1024, le=524288000)
    max_domains: int = Field(default=100, ge=1, le=100)
    max_pages_per_domain: int = Field(default=10, ge=1, le=100)
    max_depth: int = Field(default=2, ge=0, le=3)
    seconds: int = Field(default=1800, ge=20, le=1800)
    fixture: bool = False
    archive_manifest: list[dict] = Field(default_factory=list, max_length=100)

    @field_validator('archive_manifest')
    @classmethod
    def valid_manifest(cls,values):
        return [ArchiveEntry.model_validate(value).model_dump(exclude_none=True) for value in values]


class CollectionControl(Strict):
    action: Literal['pause', 'resume', 'stop', 'increase']
    reason: str = Field(default='', max_length=500)
    max_requests: int | None = Field(default=None,ge=1,le=1000)
    max_bytes: int | None = Field(default=None,ge=1024,le=524288000)

IndexControl.model_rebuild()
