"""API contracts kept separate from persisted records."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from saqr.contracts.commercial import CommercialOffer
from saqr.contracts.roles import AgentSelector
from saqr.contracts.tender import TenderPolicy


class StrictInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PersonalPreferencesInput(StrictInput):
    visual_style: Literal["precision", "editorial", "command"] | None = None
    appearance: Literal["light", "dark"] | None = None
    reduced_motion: bool | None = None
    assistant: Literal["mira", "rami"] | None = None
    text_scale: Literal["standard", "large", "larger"] | None = None
    start_destination: Literal["command", "last_workspace"] | None = None
    last_workspace: Literal[
        "desk", "cases", "suppliers", "quotations", "engage", "knowledge", "settings"
    ] | None = None
    agent_personas: dict[AgentSelector, str] | None = None

    @field_validator("agent_personas")
    @classmethod
    def valid_personas(cls, value):
        if value is not None and any(item not in {"role", *(f"gen-{i}" for i in range(1, 21))} for item in value.values()):
            raise ValueError("Choose a supplied persona or the default role symbol")
        return value

    legacy_import: bool = False


class MembershipRoleInput(StrictInput):
    role: Literal[
        "buyer", "operator", "data_owner", "release_owner",
        "researcher", "reviewer", "workspace_admin",
    ]
    enabled: bool


class CaseAccessInput(StrictInput):
    case_id: str = Field(min_length=3, max_length=160)
    access_level: Literal["view", "operate", "owner"] | None


class OperatingScopeInput(StrictInput):
    category: str = Field(min_length=2, max_length=120)
    jurisdiction: str = Field(min_length=2, max_length=120)
    primary_language: Literal["en"] = "en"


class RetentionInput(StrictInput):
    case_days: int = Field(default=365, ge=30, le=3650)
    access_audit_days: int = Field(default=365, ge=90, le=3650)
    research_days: int = Field(default=730, ge=90, le=3650)


class IntegrationControlInput(StrictInput):
    provider: Literal["unconfigured", "replay", "sandbox"] = "unconfigured"
    enabled: bool = False


from saqr.contracts.supplier_index import IndexControl
from saqr.contracts.retrieval import RetrievalControl
from saqr.contracts.mailbox import MailboxSettings


class IntegrationSettingsInput(StrictInput):
    supplier_index: IndexControl = Field(default_factory=IndexControl)
    search: IntegrationControlInput = Field(default_factory=IntegrationControlInput)
    mailbox: MailboxSettings = Field(
        default_factory=lambda: MailboxSettings(provider="sandbox")
    )


class ReleaseControlInput(StrictInput):
    external_actions: Literal["disabled"] = "disabled"
    note: str = Field(default="External release gate is not satisfied.", max_length=500)


class OperatingConfigInput(StrictInput):
    operating_scope: OperatingScopeInput
    goal_first_entry: bool = Field(default=False, strict=True)
    retrieval: RetrievalControl = Field(default_factory=RetrievalControl)
    session_minutes: int = Field(default=480, ge=15, le=1440)
    retention: RetentionInput = Field(default_factory=RetentionInput)
    integrations: IntegrationSettingsInput = Field(default_factory=IntegrationSettingsInput)
    release: ReleaseControlInput = Field(default_factory=ReleaseControlInput)


class OperatingConfigDraftInput(StrictInput):
    config: OperatingConfigInput
    reason: str = Field(min_length=3, max_length=500)


class AcademicDatasetInput(StrictInput):
    track: Literal["applied_nlp", "ai_in_production", "acc"]
    name: str = Field(min_length=3, max_length=180)
    source_key: str = Field(min_length=3, max_length=80)
    permission_basis: str = Field(min_length=3, max_length=500)
    intended_use: str = Field(min_length=3, max_length=500)


class AcademicDatasetDecisionInput(StrictInput):
    decision: Literal["permitted", "restricted", "revoked"]
    permission_basis: str = Field(min_length=3, max_length=500)


class AcademicReviewerInput(StrictInput):
    track: Literal["applied_nlp", "ai_in_production", "acc"]
    principal_id: str = Field(min_length=3, max_length=160)
    review_role: Literal["annotator", "adjudicator", "independent_reviewer"]


class AcademicRunInput(StrictInput):
    track: Literal["applied_nlp", "ai_in_production", "acc"]
    job_key: Literal[
        "nlp_development_fixture", "production_local_replay", "acc_protocol_check"
    ]
    dataset_snapshot_id: str | None = Field(default=None, max_length=160)
    reviewer_assignment_ids: list[str] = Field(default_factory=list, max_length=20)
    objective: str = Field(min_length=3, max_length=500)
    limitations: str = Field(min_length=3, max_length=1000)
    random_seed: int = Field(default=42, ge=0, le=2_147_483_647)


class PublicResearchLimits(StrictInput):
    discover_web: bool = Field(default=False, strict=True, exclude_if=lambda value: not value)
    max_requests: int = Field(ge=1, le=200)
    minutes: int = Field(ge=1, le=60)
    max_cost_aed: str

    @field_validator('max_cost_aed')
    @classmethod
    def valid_cost(cls, value):
        from saqr.controls.budget import operating_amount
        return str(operating_amount(value,common=True))


class MandateInput(BaseModel):
    allowed_actions: list[Literal[
        "draft_rfq", "sandbox_send", "clarify_terms", "follow_up",
        "request_revision", "compare_offers"
    ]] = Field(
        default_factory=lambda: [
            "draft_rfq",
            "sandbox_send",
            "clarify_terms",
            "follow_up",
            "request_revision",
            "compare_offers",
        ]
    )
    allowed_recipients: list[str] = Field(default_factory=list)
    max_follow_ups: int = Field(default=2, ge=0, le=5)
    max_negotiation_rounds: int = Field(default=2, ge=0, le=5)
    operating_budget: str = "0"
    public_research: PublicResearchLimits | None = Field(default=None, exclude_if=lambda value: value is None)
    purchase_authority: Literal[False] = False

    @field_validator('operating_budget')
    @classmethod
    def valid_budget(cls, value):
        from saqr.controls.budget import operating_amount
        return str(operating_amount(value,common=True))

    @model_validator(mode='after')
    def public_search_fits_allowance(self):
        from saqr.controls.budget import operating_amount
        if self.public_research and operating_amount(self.public_research.max_cost_aed) > operating_amount(self.operating_budget,common=True):
            raise ValueError('Public search spend cannot exceed the case operating allowance')
        return self


class TCOComponent(StrictInput):
    key: str = Field(min_length=1, max_length=80)
    label: str = Field(min_length=1, max_length=160)
    period: Literal['one_time', 'annual']


class TCOScope(StrictInput):
    years: float = Field(gt=0, le=100, allow_inf_nan=False)
    components: list[TCOComponent] = Field(min_length=1, max_length=20)

    @field_validator('components')
    @classmethod
    def unique_components(cls, values):
        if len({v.key for v in values}) != len(values):
            raise ValueError('TCO component keys must be unique')
        return values


class CompletionInput(BaseModel):
    minimum_qualified_suppliers: int = Field(default=2, ge=1, le=20)
    minimum_comparable_quotes: int = Field(default=2, ge=1, le=20)
    require_all_mandatory_supported: Literal[True] = True
    price_weight: float = Field(default=1, gt=0, le=1000, allow_inf_nan=False)
    tco: TCOScope | None = None
    tender_scoring: TenderPolicy | None = None


class PortfolioWarning(BaseModel):
    code: str
    message: str


class PortfolioResponse(BaseModel):
    as_of: str
    data_class: Literal["recorded", "fixture"]
    filters: dict[str, Any]
    counts: dict[str, int]
    roles: list[dict[str, Any]] = Field(default_factory=list)
    items: list[dict[str, Any]]
    total: int
    next_cursor: str | None = None
    warnings: list[PortfolioWarning] = Field(default_factory=list)


# Shared typed search response; kept import-compatible for API consumers.
from saqr.contracts.search import SearchResponse as PortfolioSearchResponse


class RequirementInput(BaseModel):
    key: str = Field(min_length=1, max_length=80)
    label: str = Field(min_length=1, max_length=160)
    value: Any
    mandatory: bool
    operator: Literal["equals", "lte", "gte", "contains", "true"] = "equals"
    unit: str | None = None
    weight: float | None = Field(default=None, gt=0, le=1000, allow_inf_nan=False)
    value_type: Literal['text','number','boolean','money'] | None = None
    currency: str | None = Field(default=None, exclude_if=lambda value: value is None)
    tolerance: float | str | None = None
    source_evidence_id: str | None = Field(default=None, max_length=160)
    source_note: str | None = Field(default=None, max_length=500)
    valid_until: str | None = None

    @field_validator('valid_until')
    @classmethod
    def valid_requirement_date(cls, value):
        if not value:
            return None
        parsed = datetime.fromisoformat(value)
        return parsed.replace(tzinfo=parsed.tzinfo or UTC).isoformat()

    @model_validator(mode='after')
    def typed_value(self):
        from decimal import Decimal
        from saqr.contracts.money import monetary_requirement
        if self.value_type == 'money':
            monetary_requirement(self.model_dump())
            self.currency = self.currency.upper()
            return self
        if self.currency is not None:
            raise ValueError('Currency requires an explicit Money value')
        if self.tolerance is not None and (isinstance(self.tolerance, bool) or not isinstance(self.tolerance, (int, float)) or not Decimal(str(self.tolerance)).is_finite() or not 0 <= self.tolerance <= 1e9):
            raise ValueError('An ordinary numeric tolerance must be finite and between zero and one billion')
        if self.operator == 'true' and self.value is not True:
            raise ValueError('A Required rule needs Boolean true; use Equals for a false condition')
        if self.value_type == 'boolean' and not isinstance(self.value,bool):
            raise ValueError('A boolean requirement needs true or false')
        if self.value_type == 'text' and not isinstance(self.value,str):
            raise ValueError('A text requirement needs text')
        if self.value_type == 'number' and (isinstance(self.value,bool) or not isinstance(self.value,(int,float)) or not Decimal(str(self.value)).is_finite()):
            raise ValueError('A numeric requirement needs a finite number')
        if self.value_type == 'number' and self.operator not in {'equals','lte','gte'}:
            raise ValueError('Numeric values need equals/at-most/at-least rules')
        if self.value_type == 'boolean' and self.operator not in {'equals','true'}:
            raise ValueError('Boolean values need equals/required rules')
        if self.tolerance is not None and (self.value_type != 'number' or self.operator not in {'equals','lte','gte'}):
            raise ValueError('An absolute tolerance requires an explicit numeric equals/at-most/at-least rule')
        if self.value_type in {'text','boolean'} and self.operator in {'lte','gte'}:
            raise ValueError('At-most/at-least rules need numeric values')
        return self


class IntakeInterpretationInput(BaseModel):
    description: str = Field(min_length=10, max_length=10_000)
    language: str = Field(default="en", min_length=2, max_length=12)


class IntakeQuestion(BaseModel):
    value_type: Literal['text','number','boolean','money'] | None = Field(default=None, exclude_if=lambda value: value is None)
    currency: str | None = Field(default=None, exclude_if=lambda value: value is None)
    key: str = Field(min_length=1, max_length=80)
    label: str = Field(min_length=1, max_length=160)
    question: str = Field(min_length=3, max_length=500)
    mandatory: bool = True
    operator: Literal["equals", "lte", "gte", "contains", "true"] = "equals"
    unit: str | None = None


class IntakeProposal(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    category: str = Field(min_length=2, max_length=120)
    jurisdiction: str = Field(min_length=2, max_length=120)
    requirements: list[RequirementInput] = Field(default_factory=list, max_length=40)
    unresolved_questions: list[IntakeQuestion] = Field(
        default_factory=list, max_length=20
    )


class CategoryInput(StrictInput):
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(default='', max_length=1000)
    artwork_asset_id: str | None = Field(default=None, max_length=80)
    accent: str = Field(default='#276a76', pattern=r'^#[0-9a-fA-F]{6}$')
    sort_order: int = Field(default=0, ge=0, le=10000)
    archived: bool = False
    expected_version: int | None = Field(default=None, ge=1)


class CategoryAssignment(StrictInput):
    category_id: str | None = None
    expected_version: int = Field(ge=1)


class LogoAssignment(StrictInput):
    logo_asset_id: str | None = None
    expected_version: int = Field(ge=1)


class CaseCreate(BaseModel):
    auto_title: bool = False
    entry_agent: AgentSelector | None = None
    entry_capability: Literal['brief', 'research', 'qualification', 'outreach', 'comparison'] | None = None
    title: str = Field(min_length=3, max_length=180)
    description: str = Field(min_length=10, max_length=10_000)
    category: str = "event photography services"
    category_id: str | None = None
    jurisdiction: str = "Abu Dhabi, UAE"
    language: str = "en"
    mandate: MandateInput
    completion: CompletionInput
    requirements: list[RequirementInput] | None = None
    unresolved_questions: list[str] = Field(default_factory=list, max_length=20)

    @model_validator(mode='after')
    def valid_entry(self):
        from saqr.contracts.roles import entry_capability
        if self.entry_agent:
            entry_capability(self.entry_agent, self.entry_capability)
        elif self.entry_capability:
            raise ValueError('Choose the role owning this capability')
        return self


class RequirementRevision(BaseModel):
    requirements: list[RequirementInput]
    # Omitting questions preserves them. Sending an explicit list is a buyer correction.
    unresolved_questions: list[str] | None = None
    correction_note: str = Field(min_length=3, max_length=500)
    expected_version: int | None = None


class AuthorityRevision(BaseModel):
    mandate: MandateInput
    completion: CompletionInput
    reason: str = Field(min_length=3, max_length=500)
    expected_version: int = Field(ge=1)


class BudgetReconciliationInput(StrictInput):
    actual_aed: str
    billing_evidence_id: str = Field(min_length=1, max_length=160)
    note: str = Field(min_length=3, max_length=500)

    @field_validator('actual_aed')
    @classmethod
    def valid_actual(cls, value):
        from saqr.controls.budget import operating_amount
        return str(operating_amount(value,derived=True))


class SupplierInput(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    website: str | None = None
    identity_key: str | None = None
    data_label: Literal["user_supplied", "development_fixture", "permitted_public"] = (
        "user_supplied"
    )


class ReviewedScalar(StrictInput):
    """The buyer confirms the exact saved passage and its subject."""
    value: bool | int | float | str
    unit: str | None = Field(default=None, min_length=1, max_length=64)
    subject_kind: Literal["company", "case", "offer"]
    subject_ref: str = Field(min_length=1, max_length=160)
    applies_to_quantity: int | None = Field(default=None, strict=True, gt=0)


class SourceReview(StrictInput):
    operation: Literal["review_source"]
    supplier_id: str = Field(min_length=1, max_length=160)
    claim_key: str = Field(min_length=1, max_length=100)
    requirement_version: int = Field(strict=True, ge=1)
    expected_context: str = Field(pattern=r"^[0-9a-f]{64}$")
    source_evidence_id: str = Field(min_length=1, max_length=160)
    expected_source_version: int = Field(strict=True, ge=1)
    lead_evidence_id: str | None = Field(default=None, min_length=1, max_length=160)
    existing_fact_id: str | None = Field(default=None, min_length=1, max_length=160)
    fact: ReviewedScalar | None = None

    @model_validator(mode="after")
    def one_fact(self):
        if (self.fact is None) == (self.existing_fact_id is None):
            raise ValueError("Choose one existing fact or confirm one new fact")
        return self


class EvidenceInput(BaseModel):
    @model_validator(mode="before")
    @classmethod
    def reject_operation(cls, data):
        if isinstance(data, dict) and "operation" in data:
            raise ValueError("Use the strict saved-source review contract")
        return data

    @model_validator(mode='after')
    def exact_money(self):
        if isinstance(self.value, dict) and self.value.get('value_type') == 'money':
            from saqr.contracts.money import decimal_string, currency_code, source_amount
            decimal_string(self.value.get('value'))
            self.value['currency'] = currency_code(self.value.get('currency'), required=True)
            if not source_amount(self.value['value'], self.value['currency'], self.value.get('unit'), self.passage):
                raise ValueError('Money evidence must retain the exact amount, currency and basis from its passage')
        return self

    supplier_id: str | None = None
    document_id: str | None = None
    claim_key: str = Field(min_length=1, max_length=100)
    claim_type: str = Field(min_length=1, max_length=80)
    value: Any
    evidence_status: Literal[
        "supplier_stated", "supported", "contradicted", "superseded", "unresolved"
    ]
    source_uri: str | None = None
    source_label: str = Field(min_length=1, max_length=200)
    passage: str = Field(min_length=1, max_length=10_000)
    page: str | None = None
    scope: str = "case"
    observed_at: str | None = None
    valid_until: str | None = None
    version: int = Field(default=1, ge=1)
    supersedes_id: str | None = None
    confidentiality: Literal["case", "supplier", "reusable"] = "case"

    @field_validator("observed_at", "valid_until")
    @classmethod
    def normalize_evidence_date(cls, value: str | None) -> str | None:
        if not value:
            return None
        parsed = datetime.fromisoformat(value)
        return parsed.replace(tzinfo=parsed.tzinfo or UTC).isoformat()


class QuotationInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    supplier_id: str
    currency: str | None = Field(default=None, pattern=r"^[A-Za-z]{3}$")
    unit_price: str | None = None
    quantity: int | None = Field(default=None, ge=1)
    delivery_charge: str | None = None
    lead_time_days: int | None = Field(default=None, ge=0)
    minimum_order_quantity: int | None = Field(default=None, ge=1)
    valid_until: str | None = None
    terms: dict[str, Any] = Field(default_factory=dict)
    source_evidence_id: str | None = None
    commercial: CommercialOffer | None = None

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str | None) -> str | None:
        return value.upper() if value else None

    @field_validator("valid_until")
    @classmethod
    def normalize_quote_date(cls, value: str | None) -> str | None:
        if not value:
            return None
        parsed = datetime.fromisoformat(value)
        return parsed.replace(tzinfo=parsed.tzinfo or UTC).isoformat()


class MessageInput(BaseModel):
    supplier_id: str
    subject: str = Field(min_length=1, max_length=300)
    body: str = Field(min_length=1, max_length=20_000)
    action_type: Literal[
        "sandbox_send", "clarify_terms", "follow_up", "request_revision"
    ] = "sandbox_send"
    context_fingerprint: str | None = None


class ReplyRequirementEvidence(StrictInput):
    requirement_key: str = Field(min_length=1, max_length=100)
    value: str = Field(min_length=1, max_length=2000)
    passage: str = Field(min_length=1, max_length=4000)


class MessageReviewInput(BaseModel):
    note: str = Field(min_length=3, max_length=1000)
    quotation: QuotationInput | None = None
    expected_requirement_version: int | None = Field(default=None, ge=1)
    requirement_evidence: list[ReplyRequirementEvidence] = Field(default_factory=list, max_length=512)

    @model_validator(mode="after")
    def offer_evidence_basis(self):
        if (self.expected_requirement_version is not None or self.requirement_evidence) and (
            not self.quotation or not self.quotation.commercial or self.expected_requirement_version is None
        ):
            raise ValueError("Link requirement evidence to a structured offer and current requirements")
        return self

    @field_validator("note")
    @classmethod
    def meaningful_note(cls, value: str) -> str:
        note = value.strip()
        if len(note) < 3:
            raise ValueError("Explain what was checked in this reply")
        return note


class EventInput(BaseModel):
    event_id: str = Field(min_length=3, max_length=160)
    event_type: str = Field(min_length=2, max_length=100)
    payload: dict[str, Any] = Field(default_factory=dict)


class StopInput(BaseModel):
    reason: str = Field(min_length=3, max_length=500)


class DraftInput(BaseModel):
    retry_of: str | None = Field(default=None, max_length=160)
    surface: Literal["brief", "rfq", "assessment", "clarification", "decision"]
    supplier_id: str | None = None
    request_key: str = Field(min_length=8, max_length=100)
    input_text: str = Field(default="", max_length=20000)


class DraftUpdate(BaseModel):
    action: Literal["save", "apply", "discard"]
    body: str | None = Field(default=None, max_length=20000)


class EngageDraftInput(StrictInput):
    body: str = Field(min_length=1, max_length=20000)
    request_key: str = Field(min_length=8, max_length=80, pattern=r"^[A-Za-z0-9_-]+$")


class EngageDraftEdit(StrictInput):
    body: str = Field(min_length=1, max_length=20000)
    edit_token: str = Field(pattern=r"^[a-f0-9]{64}$")


class QuestionResolution(BaseModel):
    answer: str = Field(min_length=3, max_length=1000)


class AgentConversationInput(StrictInput):
    capability: Literal["brief", "qualification", "outreach", "comparison"] | None = None
    retry_of: str | None = Field(default=None, max_length=160)
    supplier_id: str | None = Field(default=None, max_length=160)
    message: str = Field(min_length=3, max_length=4000)
    request_key: str = Field(min_length=8, max_length=160)
