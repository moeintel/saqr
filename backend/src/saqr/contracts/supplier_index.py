"""Finite public collection jobs and evidence-preserving supplier records."""
from __future__ import annotations
import re
from typing import Annotated, Literal
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, field_validator, model_validator, model_serializer, StringConstraints
from saqr.controls.budget import operating_amount, OperatingAccountingError
from saqr.integrations.search.public_web import public_url
from saqr.contracts.market_feed import FeedFormat


class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid')


def scope_phrase(value: str) -> str:
    return ' '.join(re.findall(r'[^\W_]+', value.casefold()))


class AutomaticDiscovery(Strict):
    strategy: Literal['focused_hubs_v2'] | None = None

    @model_serializer(mode='wrap')
    def preserve_legacy(self,handler):
        value=handler(self)
        if self.strategy is None:value.pop('strategy',None)
        return value

    enabled: bool = False
    version: int = Field(default=1, ge=1)
    recent_crawls: int = Field(default=2, ge=1, le=3)
    suffixes: list[str] = Field(default_factory=lambda: ['ae', 'com', 'net', 'org'], min_length=1, max_length=8)
    service_terms: list[str] = Field(default_factory=lambda: ['event photography', 'corporate photographer', 'conference photography'], min_length=1, max_length=30)
    location_terms: list[str] = Field(default_factory=lambda: ['Dubai'], min_length=1, max_length=10)
    public_site_rule: Literal['named_hosts_only', 'public_sites_with_exceptions'] = 'named_hosts_only'
    public_site_basis: str = Field(default='', max_length=1000)
    deny_hosts: list[str] = Field(default_factory=list, max_length=100)
    catalogue_blocks: int = Field(default=64, ge=1, le=128)
    candidates: int = Field(default=250, ge=1, le=500)
    companies: int = Field(default=50, ge=1, le=100)
    pages_per_company: int = Field(default=3, ge=1, le=10)
    queue_items: int = Field(default=1000, ge=10, le=2000)
    exploration_share: Decimal = Field(default=Decimal('0.20'), ge=Decimal('0.10'), le=Decimal('0.50'))
    catalogue_bytes: int = Field(default=33554432, ge=1024, le=134217728)
    archive_bytes: int = Field(default=33554432, ge=1024, le=134217728)
    live_bytes: int = Field(default=67108864, ge=1024, le=268435456)
    cache_bytes: int = Field(default=33554432, ge=0, le=67108864)

    @field_validator('suffixes')
    @classmethod
    def suffix_names(cls, values):
        import re
        if any(not re.fullmatch(r'[a-z]{2,24}', v) for v in values):
            raise ValueError('Use reviewed lowercase domain endings')
        return list(dict.fromkeys(values))

    @field_validator('service_terms', 'location_terms')
    @classmethod
    def phrases(cls, values):
        values=list(dict.fromkeys(v.strip() for v in values))
        if any(not 2 <= len(v) <= 200 for v in values):
            raise ValueError('Discovery phrases must contain 2–200 characters')
        return values

    @field_validator('deny_hosts')
    @classmethod
    def hosts(cls, values):
        from urllib.parse import urlsplit
        return list(dict.fromkeys(urlsplit(public_url('https://' + v + '/')).hostname.encode('idna').decode('ascii') for v in values))

    @model_validator(mode='after')
    def access_basis(self):
        if self.public_site_rule == 'public_sites_with_exceptions' and len(self.public_site_basis.strip()) < 10:
            raise ValueError('New public sites need an explicit reusable access basis')
        return self


ShortlistChoiceKey = Annotated[str, Field(pattern=r'^[a-z][a-z0-9-]{0,39}$')]
ShortlistLabel = Annotated[str, StringConstraints(min_length=3, max_length=140, strip_whitespace=True)]
ShortlistPhrase = Annotated[str, StringConstraints(min_length=3, max_length=200, strip_whitespace=True)]


class ShortlistOption(Strict):
    key: ShortlistChoiceKey
    label: ShortlistLabel
    phrases: list[ShortlistPhrase] = Field(min_length=1, max_length=12)

    @field_validator('phrases')
    @classmethod
    def distinct_phrases(cls, values):
        normalized = [scope_phrase(value) for value in values]
        if any(len(phrase) < 3 for phrase in normalized) or len(set(normalized)) != len(normalized):
            raise ValueError('Use distinct source phrases with at least three letters or digits')
        return values


class ShortlistRefinement(Strict):
    question: ShortlistLabel
    options: list[ShortlistOption] = Field(min_length=2, max_length=6)

    @field_validator('options')
    @classmethod
    def distinct_choices(cls, values):
        keys = {value.key for value in values}
        labels = {scope_phrase(value.label) for value in values}
        if 'all' in keys or len(keys) != len(values) or len(labels) != len(values):
            raise ValueError('Use distinct shortlist choices; the all-leads choice is automatic')
        return values


class ApprovedCaseCrawl(Strict):
    case_id: str = Field(pattern=r'^case_[a-f0-9]{16}$')
    actor_id: str = Field(min_length=3, max_length=120)
    source_id: str = Field(pattern=r'^[a-zA-Z0-9_-]{3,100}$')
    source_version: int = Field(ge=1)
    budget_window: str = Field(min_length=1, max_length=100)
    max_cost_aed: Decimal = Field(ge=0, le=1000, allow_inf_nan=False)

    @field_validator('max_cost_aed',mode='before')
    @classmethod
    def exact_cost(cls,value,info):
        return value if (info.context or {}).get('historical_read') else operating_amount(value,internal=True)


class DirectCasePages(Strict):
    case_id: str = Field(pattern=r'^case_[a-f0-9]{16}$')
    actor_id: str = Field(min_length=3, max_length=120)
    source_ids: list[str] = Field(min_length=1, max_length=3)


class IndexControl(Strict):
    _operating_raw: dict = PrivateAttr(default_factory=dict)

    @model_validator(mode='wrap')
    @classmethod
    def retain_historical_money(cls,value,handler,info):
        result=handler(value)
        if (info.context or {}).get('historical_read') and isinstance(value,dict):
            result._operating_raw={k:value[k] for k in ('maintenance_budget_aed','request_cost_aed','mib_cost_aed','approved_case_crawl') if k in value}
        return result

    @field_validator('maintenance_budget_aed','request_cost_aed','mib_cost_aed',mode='before')
    @classmethod
    def exact_cost(cls,value,info):
        if value is None or (info.context or {}).get('historical_read'):return value
        return operating_amount(value,internal=True)

    def require_operating_prices(self):
        # Internal read context retains original JSON types. Typed Decimal
        # coercion is never evidence that historical numeric money was exact.
        for name in ('maintenance_budget_aed','request_cost_aed','mib_cost_aed'):
            value=self._operating_raw.get(name,getattr(self,name))
            if value is None:raise OperatingAccountingError('collection_prices_missing')
            operating_amount(value,internal=name not in self._operating_raw)
        raw=self._operating_raw.get('approved_case_crawl')
        if raw is not None:operating_amount(raw['max_cost_aed'])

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
    automatic_discovery: AutomaticDiscovery = Field(default_factory=AutomaticDiscovery)
    sources: list[SourceProfile] = Field(default_factory=list, max_length=100)
    approved_case_crawl: ApprovedCaseCrawl | None = None
    direct_case_pages: DirectCasePages | None = None
    case_web_pages: bool = Field(default=False, strict=True)
    case_zero_cost_pages: bool = Field(default=False, strict=True)
    case_online_collection: bool = Field(default=False, strict=True)
    case_online_sources: list[SourceProfile] = Field(default_factory=list, max_length=100)
    case_purchase_aliases: dict[str, list[str]] = Field(default_factory=dict, max_length=20)
    case_purchase_refinements: dict[str, ShortlistRefinement] = Field(default_factory=dict, max_length=20)
    window_source_ids: list[str] | None = Field(default=None, min_length=1, max_length=20)
    maintenance_budget_aed: Decimal | None = Field(default=None,gt=0,le=1000,allow_inf_nan=False)
    request_cost_aed: Decimal | None = Field(default=None,ge=0,le=10,allow_inf_nan=False)
    mib_cost_aed: Decimal | None = Field(default=None,ge=0,le=10,allow_inf_nan=False)

    @model_serializer(mode='wrap')
    def preserve_control_bytes(self, handler):
        value = handler(self)
        value.update(self._operating_raw)
        if self.direct_case_pages is None:
            value.pop('direct_case_pages', None)
        if not self.case_web_pages:
            value.pop('case_web_pages', None)
        if not self.case_zero_cost_pages:
            value.pop('case_zero_cost_pages', None)
        if not self.case_online_collection:
            value.pop('case_online_collection', None)
        if self.approved_case_crawl is None:
            value.pop('approved_case_crawl', None)
        return value

    def direct_case_scope(self, case_id, actor):
        scope = self.direct_case_pages
        return scope if scope and self.case_web_pages and (case_id, actor) == (scope.case_id, scope.actor_id) else None

    @model_validator(mode='after')
    def review_live(self):
        if (self.public_read or self.collection) and (not self.live_approved or not self.permission_basis.strip() or not self.budget_window):
            raise ValueError('Live reading/collection needs a reviewed permission basis and finite budget window')
        if self.collection and any(value is None for value in (self.maintenance_budget_aed,self.request_cost_aed,self.mib_cost_aed)):
            raise ValueError('Live collection requires known resource prices and a finite maintenance budget')
        if self.budget_window.startswith('case-public:'):
            raise ValueError('Collection-window names cannot use the reserved case prefix')
        if self.case_online_collection and not (self.enabled and self.collection and self.live_approved and self.case_online_sources):
            raise ValueError('Case-funded collection requires reviewed online sources and live collection permission')
        if self.case_web_pages and not (self.case_online_collection
                and self.automatic_discovery.public_site_rule == 'public_sites_with_exceptions'):
            raise ValueError('Case web pages require the reviewed public-site rule and case collection')
        if self.case_zero_cost_pages and not self.case_web_pages:
            raise ValueError('Zero-cost case pages require the reviewed public-site rule')
        if direct := self.direct_case_pages:
            from urllib.parse import urlsplit
            sources = {p.id for p in self.case_online_sources
                       if p.kind == 'supplier_site' and p.family == 'supplier' and not p.fixture
                       and p.permission == 'permitted' and not p.catalogue_paths and len(p.seed_urls) == 1
                       and urlsplit(p.seed_urls[0]).scheme == 'https'}
            chosen = set(direct.source_ids)
            if not self.case_web_pages or chosen - sources or len(chosen) != len(direct.source_ids):
                raise ValueError('Direct case reads require exact reviewed HTTPS supplier pages')
        if self.window_source_ids is not None:
            permitted = {profile.id for profile in [*self.sources, *self.case_online_sources]
                         if not profile.fixture and profile.permission == 'permitted'}
            chosen = set(self.window_source_ids)
            if not self.collection or chosen - permitted or len(chosen) != len(self.window_source_ids):
                raise ValueError('A restricted collection window needs unique reviewed public source IDs')
        if approval := self.approved_case_crawl:
            if (not self.enabled or not self.collection or self.window_source_ids != [approval.source_id]
                    or approval.budget_window != self.budget_window or not any(
                        (source.id, source.version) == (approval.source_id, approval.source_version)
                        and source.permission == 'permitted' and not source.fixture
                        for source in self.case_online_sources)):
                raise ValueError('Automatic case collection needs an exact reviewed source and its restricted budget window')
        reviewed = {source.purchase for source in self.case_online_sources if source.permission == 'permitted' and not source.fixture}
        if self.case_purchase_refinements.keys() - reviewed:
            raise ValueError('Shortlist refinements must name an existing reviewed case scope')
        phrases = {scope_phrase(purchase): purchase for purchase in reviewed}
        for purchase, aliases in self.case_purchase_aliases.items():
            if purchase not in reviewed or not 1 <= len(aliases) <= 8:
                raise ValueError('Purchase aliases must name one existing reviewed case scope')
            for alias in aliases:
                phrase = scope_phrase(alias)
                if not 3 <= len(alias) <= 160 or not 3 <= len(phrase) or phrase in phrases:
                    raise ValueError('Each reviewed purchase alias must be distinct from existing scope phrases')
                phrases[phrase] = purchase
        return self

    def window_permits(self, source_id):
        return self.window_source_ids is None or source_id in self.window_source_ids


class SourceProfile(Strict):
    id: str = Field(pattern=r'^[a-zA-Z0-9_-]{3,100}$')
    version: int = Field(default=1, ge=1)
    label: str = Field(min_length=3, max_length=200)
    kind: Literal['trusted_hub', 'wider_web_archive', 'supplier_site', 'automatic_wider_web']
    family: Literal['supplier', 'directory', 'register', 'association', 'issuer', 'manufacturer'] = 'directory'
    permission: Literal['pending', 'permitted', 'withdrawn'] = 'pending'
    permission_basis: str = Field(default='', max_length=1000)
    category: str = Field(default='Marketing & Media', max_length=120)
    purchase: str = Field(default='event photography', max_length=240)
    area: str = Field(default='Dubai', max_length=160)
    language: str = Field(default='en', max_length=20)
    seed_urls: list[str] = Field(default_factory=list, max_length=20)
    catalogue_paths: list[str] = Field(default_factory=list, max_length=4)
    catalogue_link_alias: str | None = Field(default=None, max_length=200)
    case_discovered: bool = False
    comparison_image: bool = False
    allowed_hosts: list[str] = Field(default_factory=list, max_length=100)
    terms: list[str] = Field(default_factory=lambda:['photography', 'photographer', 'photo coverage'], max_length=30)
    required_markers: list[str] = Field(default_factory=list,max_length=20)
    max_age_days: int = Field(default=30, ge=1, le=365)
    fixture: bool = False
    market_feed: 'FeedFormat | None' = None

    @model_serializer(mode='wrap')
    def preserve_profile_bytes(self, handler):
        value = handler(self)
        if not self.catalogue_paths:
            value.pop('catalogue_paths', None)
        if self.catalogue_link_alias is None:
            value.pop('catalogue_link_alias', None)
        if not self.case_discovered:
            value.pop('case_discovered', None)
        if not self.comparison_image:
            value.pop('comparison_image', None)
        if self.market_feed is None:
            value.pop('market_feed', None)
        return value

    @property
    def named_hosts(self):
        from urllib.parse import urlsplit
        hosts=[*self.allowed_hosts,*(urlsplit(u).hostname for u in self.seed_urls)]
        return {host.encode('idna').decode('ascii').lower() for host in hosts}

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
        if self.market_feed and (self.kind not in {'supplier_site', 'trusted_hub'}
                or len(self.seed_urls) != 1 or not self.seed_urls[0].startswith('https://')
                or self.catalogue_paths or self.case_discovered or self.comparison_image):
            raise ValueError('A price feed needs one reviewed HTTPS endpoint and no crawl/image/discovered-page mode')
        if self.case_discovered and (not self.comparison_image or not self.id.startswith('case-web-')):
            raise ValueError('Discovered pages need their exact case-web profile')
        if self.comparison_image and ((self.kind, self.family) != ('supplier_site', 'supplier')
                or self.fixture or len(self.seed_urls) != 1 or self.catalogue_paths
                or not self.seed_urls[0].startswith('https://')):
            raise ValueError('A comparison image needs one reviewed HTTPS supplier page')
        if self.permission == 'permitted' and not self.permission_basis.strip():
            raise ValueError('Permitted sources need a recorded permission basis')
        if self.kind in {'wider_web_archive', 'automatic_wider_web'} and self.family != 'directory':
            raise ValueError('An archive is a discovery input, not an issuer or supplier authority')
        directory_catalogue = self.kind == 'trusted_hub' and self.family == 'directory'
        if self.catalogue_paths and (
            (not directory_catalogue and (self.kind, self.family) != ('supplier_site', 'supplier'))
            or len(self.seed_urls) != 1
            or not self.seed_urls[0].startswith('https://') or not self.terms or not self.required_markers
            or any(not re.fullmatch(r'/(?:[A-Za-z0-9_-]+/)+', path) for path in self.catalogue_paths)
        ):
            raise ValueError('A public catalogue needs one HTTPS seed, public path prefixes and reviewed topic and content markers')
        if self.catalogue_link_alias is not None and (
            not directory_catalogue or len(self.catalogue_paths) != 1
            or not re.fullmatch(r'/(?:[A-Za-z0-9_-]+/)+', self.catalogue_link_alias)
            or self.catalogue_link_alias == self.catalogue_paths[0]
        ):
            raise ValueError('A directory link alias must map one reviewed path prefix on the same host')
        return self


class PublicFact(Strict):
    key: str = Field(min_length=2, max_length=100)
    value: str = Field(min_length=1, max_length=600)
    passage: str = Field(min_length=10, max_length=1600)
    valid_until: str | None = None


PUBLIC_DOCUMENT_BYTES = 350_000
DIRECT_SUPPLIER_PAGE_BYTES = 512_000
LARGE_SUPPLIER_PAGE_BYTES = 4 * 1024 * 1024
ROBOTS_PAGE_BYTES = 512_000


class PublicDocument(Strict):
    url: str = Field(max_length=2000)
    title: str = Field(min_length=1, max_length=240)
    text: str = Field(min_length=20, max_length=350000)
    original_text: str = Field(default='', max_length=LARGE_SUPPLIER_PAGE_BYTES)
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
    discovery: dict = Field(default_factory=dict)
    scope_hint: str = Field(default='', max_length=160)
    service_area_evidence: str = Field(default='', max_length=1600)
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
        if self.service_area_evidence and self.service_area_evidence not in self.text:
            raise ValueError('Service area evidence must be an exact retained passage')
        if len(str(self.discovery)) > 12000:
            raise ValueError('Discovery provenance exceeds its bound')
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
    length: int | None = Field(default=None,gt=0,le=8388608)
    sha256: str | None = Field(default=None,pattern=r'^[a-f0-9]{64}$')

    @model_validator(mode='after')
    def bounded_range(self):
        from saqr.integrations.search.common_crawl import archive_url
        archive_url(self.url)
        if (self.offset is None)!=(self.length is None):raise ValueError('Archive offset and length must be supplied together')
        return self


class CollectionJob(Strict):
    mode: Literal['source', 'automatic_wider_web'] = 'source'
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
    catalogue_term: str | None = Field(default=None, min_length=2, max_length=200)

    @model_serializer(mode='wrap')
    def preserve_job_bytes(self, handler):
        value = handler(self)
        if self.catalogue_term is None:
            value.pop('catalogue_term', None)
        return value

    @model_validator(mode='after')
    def automatic_inputs(self):
        if self.mode == 'automatic_wider_web' and self.archive_manifest:
            raise ValueError('Automatic discovery selects archive records internally')
        return self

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
