"""Bounded inputs for one case's supplier investigation."""
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_serializer, field_validator
from saqr.controls.budget import operating_amount
from saqr.contracts.supplier_index import CollectionJob
from saqr.contracts.goal_first import MAX_WORKING_FACTS

MAX_RESEARCH_CONDITIONS = MAX_WORKING_FACTS + 4
MAX_INITIAL_RESEARCH_MINUTES = 60
MAX_RESEARCH_RATIONALE_CHARS = 600
SUPPLIER_CONFIRMATION_REASON = 'Supplier confirmation is required.'


class ResearchStart(BaseModel):
    model_config = ConfigDict(extra='forbid')
    contract_version: Literal['request-candidate-v1'] = 'request-candidate-v1'
    goal: str = Field(min_length=10, max_length=4000)
    location: str = Field(default='', max_length=160)
    mode: Literal['suppliers', 'overview', 'company'] = 'suppliers'
    category_group: str = Field(default='', max_length=120)
    specific_purchase: str = Field(default='', max_length=240)
    area_override_confirmed: bool = False
    target_supplier_count: int | None = Field(default=None,ge=1,le=100,strict=True)
    source_mode: Literal['all','saved','public','case','private'] = 'all'
    automatic_public: bool = True
    depth: Literal['quick', 'standard', 'deep'] = 'standard'
    request_key: str = Field(min_length=3, max_length=160)
    max_requests: int = Field(default=12, ge=4, le=200)
    minutes: int = Field(default=5, ge=1, le=MAX_INITIAL_RESEARCH_MINUTES)
    max_cost_aed: Decimal | None = Field(default=None, gt=0, le=100)

    @field_validator('max_cost_aed',mode='before')
    @classmethod
    def exact_cost(cls,value):
        return None if value is None else operating_amount(value,internal=True)


class ResearchPrepare(BaseModel):
    model_config = ConfigDict(extra='forbid')
    message: str = Field(min_length=3, max_length=4000)
    request_key: str = Field(min_length=3, max_length=160)
    region_suggestion: str = Field(default='', max_length=160)
    max_requests: int = Field(default=16, ge=4, le=200)
    minutes: int = Field(default=15, ge=1, le=MAX_INITIAL_RESEARCH_MINUTES)


class ResearchDetail(BaseModel):
    model_config = ConfigDict(extra='forbid')
    role: Literal['buyer_fact','buyer_unknown','research_instruction','supplier_requirement','unclassified'] = 'unclassified'
    label: str = Field(min_length=2, max_length=80)
    value: str = Field(min_length=1, max_length=240)
    passage: str = Field(min_length=1, max_length=500)


class ResearchIntake(BaseModel):
    model_config = ConfigDict(extra='forbid')
    goal: str = Field(min_length=10, max_length=4000)
    mode: Literal['suppliers', 'overview', 'company'] = 'suppliers'
    category_group: str = Field(default='', max_length=120)
    specific_purchase: str = Field(default='', max_length=240)
    location: str = Field(default='', max_length=160)
    known_details: list[ResearchDetail] = Field(default_factory=list, max_length=12)
    questions: list[str] = Field(default_factory=list, max_length=2)
    unknowns: list[str] = Field(default_factory=list, max_length=10)


class ResearchControl(BaseModel):
    model_config = ConfigDict(extra='forbid')
    action: Literal['pause', 'resume', 'stop', 'increase']
    reason: str = Field(default='', max_length=500)
    max_requests: int | None = Field(default=None, ge=4, le=200)
    additional_minutes: int = Field(default=0, ge=0, le=15)
    max_cost_aed: Decimal | None = Field(default=None, gt=0, le=500)

    @field_validator('max_cost_aed',mode='before')
    @classmethod
    def exact_cost(cls,value):
        return None if value is None else operating_amount(value,internal=True)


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
    handoff_to: Literal['qualification', 'outreach'] | None = None
    expected_review_fingerprint: str | None = Field(default=None,min_length=64,max_length=64)
    model_config = ConfigDict(extra='forbid')
    name: str = Field(min_length=2, max_length=200)
    website: str = Field(max_length=2000,description="Company's own evidenced website, or an empty string when unknown; never a directory/evidence URL")
    source_id: str = Field(max_length=160)
    passage: str = Field(min_length=10, max_length=1600)
    summary: str = Field(min_length=3, max_length=800)
    fit: Literal['potential', 'partial'] = 'partial'
    claims: list[ResearchClaim] = Field(default_factory=list, max_length=8)
    questions: list[ResearchQuestion] = Field(default_factory=list, max_length=MAX_RESEARCH_CONDITIONS)


class ResearchCoverage(BaseModel):
    model_config = ConfigDict(extra='forbid')
    area: str = Field(min_length=3, max_length=240)
    status: Literal['investigated', 'needs_supplier', 'open']
    source_ids: list[str] = Field(default_factory=list, max_length=8)
    requirement_keys: list[str] = Field(default_factory=list, max_length=MAX_WORKING_FACTS)


class ResearchFinding(BaseModel):
    model_config = ConfigDict(extra='forbid')
    statement: str = Field(min_length=3, max_length=1600)
    source_id: str = Field(min_length=3, max_length=160)
    passage: str = Field(min_length=10, max_length=1600)


class ResearchOpenPoint(BaseModel):
    model_config = ConfigDict(extra='forbid')
    question: str = Field(min_length=3, max_length=600)
    owner: Literal['buyer', 'supplier', 'public_source']
    next_action: str = Field(min_length=3, max_length=400)
    material: bool = True


class ResearchFindingUpdate(BaseModel):
    model_config = ConfigDict(extra='forbid')
    item_id: str = Field(default='', max_length=80)
    statement: str = Field(min_length=3, max_length=800)
    evidence_ref: str = Field(min_length=3, max_length=80)
    passage: str = Field(default='', max_length=1600)


class ResearchRemoval(BaseModel):
    model_config = ConfigDict(extra='forbid')
    collection: Literal['findings', 'open_points', 'gaps']
    item_id: str = Field(min_length=3, max_length=80)
    reason: str = Field(min_length=10, max_length=400)
    evidence_refs: list[str] = Field(min_length=1, max_length=6)


class RetrievalCondition(BaseModel):
    model_config = ConfigDict(extra='forbid')
    request_key: str = Field(min_length=1, max_length=160)
    area: str = Field(min_length=3, max_length=80)
    status: Literal['supported', 'needs_supplier', 'stale', 'missing', 'conflict', 'outside_scope']
    source_refs: list[str] = Field(default_factory=list, max_length=8)
    reason: str = Field(min_length=3, max_length=600)
    gap_owner: Literal['none', 'buyer', 'supplier', 'public_source']


class RetrievalAssessment(BaseModel):
    model_config = ConfigDict(extra='forbid')
    retrieval_action_id: str = Field(min_length=3, max_length=160)
    conditions: list[RetrievalCondition] = Field(min_length=1, max_length=MAX_RESEARCH_CONDITIONS)
    next_step: Literal['search_more', 'inspect_current', 'clarify_buyer', 'supplier_questions',
                       'collection_gap', 'review_findings', 'partial']
    reason: str = Field(min_length=3, max_length=600)


class SearchResultReference(BaseModel):
    model_config = ConfigDict(extra='forbid')
    source_id: str
    content_hash: str | None = None
    bm25_rank: float | None = None
    supplier_ref: str | None = None
    source_date: str | None = None


class RetrievalCandidate(BaseModel):
    model_config = ConfigDict(extra='forbid')
    source_id: str
    bm25_rank: float | None = Field(default=None,allow_inf_nan=False)
    cosine_similarity: float | None = Field(default=None,ge=-1.001,le=1.001,allow_inf_nan=False)
    rrf_score: float | None = Field(default=None,ge=0,le=1,allow_inf_nan=False)
    window_start: int | None = Field(default=None,ge=0)
    window_end: int | None = Field(default=None,ge=1)


class RerankingPassage(BaseModel):
    model_config = ConfigDict(extra='forbid')
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    hash: str = Field(pattern=r'^[a-f0-9]{64}$')
    anchor_start: int = Field(ge=0)
    anchor_end: int = Field(gt=0)
    origin: str
    tokens: int = Field(ge=1,le=512)
    score: float = Field(allow_inf_nan=False)


class RerankingCandidate(BaseModel):
    model_config = ConfigDict(extra='forbid')
    source_id: str
    original_rank: int = Field(ge=1,le=20)
    score: float = Field(allow_inf_nan=False)
    passages: list[RerankingPassage] = Field(max_length=2)
    window_start: int = Field(ge=0)
    window_end: int = Field(gt=0)
    window_hash: str = Field(pattern=r'^[a-f0-9]{64}$')


class RerankingReceipt(BaseModel):
    model_config = ConfigDict(extra='forbid')
    requested_stage: Literal['shadow','experiment']
    actual_stage: Literal['skipped','blocked','shadow','applied','fallback']
    manifest_digest: str | None
    policy: Literal['exact-channel-anchors-v1']
    query_hash: str = Field(pattern=r'^[a-f0-9]{64}$')
    candidate_count: int = Field(ge=0,le=40)
    candidate_limit: Literal[20]
    candidate_cutoff: bool
    pairs: int = Field(ge=0,le=40)
    known_pairs: int = Field(ge=0,le=40)
    uncertain_pairs: int = Field(ge=0,le=8)
    pair_tokens: int = Field(ge=0,le=20480)
    wall_ms: float = Field(ge=0,allow_inf_nan=False)
    reason: str = Field(max_length=800)
    original: list[str] = Field(max_length=20)
    ranked: list[RerankingCandidate] = Field(max_length=20)


class RetrievalChannel(BaseModel):
    model_config = ConfigDict(extra='forbid')
    requested_method: Literal['bm25','hybrid_shadow','hybrid']
    actual_method: Literal['bm25','bm25_shadow','hybrid']
    fallback_reason: str = Field(max_length=800)
    lexical: list[RetrievalCandidate] = Field(max_length=40)
    vector: list[RetrievalCandidate] = Field(max_length=40)
    fused: list[RetrievalCandidate] = Field(max_length=80)
    coverage: dict
    query_ms: float = Field(ge=0,allow_inf_nan=False)
    query_tokens: int = Field(ge=0,le=2048)
    context_policy: Literal['legacy','retrieval_windows']
    cost: str
    reranking: RerankingReceipt | None = None

    @model_serializer(mode='wrap')
    def without_unused_stage(self,handler):
        result=handler(self)
        if self.reranking is None:result.pop('reranking',None)
        return result


class SearchPoolReceipt(BaseModel):
    model_config = ConfigDict(extra='forbid')
    status: Literal['results','zero','disabled','out_of_scope','denied','failed','blocked']
    query: str
    terms: list[str] = Field(default_factory=list,max_length=32)
    operator: Literal['OR'] = 'OR'
    revision: int = Field(ge=0)
    result_refs: list[SearchResultReference] = Field(max_length=100)
    records_returned: int = Field(ge=0,le=100)
    known_suppliers: int = Field(ge=0,le=100)
    unknown_identity_records: int = Field(ge=0,le=100)
    limit: int = Field(ge=1,le=100)
    cutoff: bool
    reason: str
    retrieval: RetrievalChannel | None = None


class RequirementScreenCheck(BaseModel):
    model_config = ConfigDict(extra='forbid')
    requirement_key: str
    label: str
    mandatory: bool
    operator: str
    expected: object = None
    actual: object = None
    unit: str | None = None
    actual_unit: str | None = None
    subject_kind: Literal['unknown','company','case','item','offer'] = 'unknown'
    subject_ref: str = ''
    observed_at: str | None = None
    valid_until: str | None = None
    status: Literal['pass', 'fail', 'unknown']
    reason: str
    source_refs: list[str] = Field(default_factory=list, max_length=8)
    fact_refs: list[str] = Field(default_factory=list, max_length=8)
    exclusion_applied: bool = False


class ScreenedSource(BaseModel):
    model_config = ConfigDict(extra='forbid')
    source_ref: str
    subject_ref: str
    checks: list[RequirementScreenCheck] = Field(default_factory=list, max_length=MAX_WORKING_FACTS)


class RequirementScreenPool(BaseModel):
    model_config = ConfigDict(extra='forbid')
    examined_sources: int = Field(ge=0, le=5000)
    excluded_sources: int = Field(ge=0, le=5000)
    selection_digest: str
    excluded: list[ScreenedSource] = Field(default_factory=list, max_length=40)
    exclusions_cutoff: bool = False
    selected: list[ScreenedSource] = Field(default_factory=list, max_length=8)


class RequirementScreenReceipt(BaseModel):
    model_config = ConfigDict(extra='forbid')
    policy_version: Literal['requirement-screen-v1']
    status: Literal['complete', 'incomplete']
    reason: str = ''
    requirement_version: int
    confirmed_scope_hash: str
    pools: dict[str, RequirementScreenPool]
    valid_until: str | None = None
    wall_ms: float = Field(ge=0, allow_inf_nan=False)


class RetrievalReceipt(BaseModel):
    model_config = ConfigDict(extra='forbid')
    context_binding: dict
    started_at: str
    completed_at: str
    duration_ms: float = Field(ge=0)
    pools: dict[str,SearchPoolReceipt]
    exploratory: bool
    context_selection: list[str] = Field(max_length=6)
    context_limit: Literal[6] = 6
    known_suppliers: int = Field(ge=0,le=100)
    limitation: str
    collection_return: str = ''
    requirement_screening: RequirementScreenReceipt | None = None

    @model_serializer(mode='wrap')
    def without_unused_screen(self, handler):
        value = handler(self)
        if self.requirement_screening is None:
            value.pop('requirement_screening', None)
        return value


class ResearchCollectionRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    gap_key: str = Field(min_length=3, max_length=160)
    expected_coverage_hash: str = Field(pattern=r'^[a-f0-9]{64}$')
    job: 'CollectionJob'


class ResearchDecision(BaseModel):
    model_config = ConfigDict(extra='forbid')
    action: Literal['search', 'read', 'map', 'finish', 'clarify']
    rationale: str = Field(min_length=3, max_length=MAX_RESEARCH_RATIONALE_CHARS)
    query: str = Field(default='', max_length=2000)
    url: str = Field(default='', max_length=2000)
    plan: list[str] = Field(default_factory=list, max_length=5)
    revision_reason: str = Field(default='', max_length=600)
    findings: list[ResearchFinding] = Field(default_factory=list, max_length=10)
    open_points: list[ResearchOpenPoint] = Field(default_factory=list, max_length=12)
    coverage: list[ResearchCoverage] = Field(default_factory=list, max_length=5)
    candidates: list[ResearchCandidate] = Field(default_factory=list, max_length=8)
    gaps: list[str] = Field(default_factory=list, max_length=12)
    outcome: Literal['ready_for_qualification', 'answer_ready', 'diminishing_returns', 'no_candidates'] = 'diminishing_returns'
    focus_area: str = Field(default='', max_length=240)
    focus_question: str = Field(default='', max_length=500)
    finding_updates: list[ResearchFindingUpdate] = Field(default_factory=list, max_length=10)
    coverage_updates: list[ResearchCoverage] = Field(default_factory=list, max_length=5)
    open_point_updates: list[ResearchOpenPoint] = Field(default_factory=list, max_length=12)
    removals: list[ResearchRemoval] = Field(default_factory=list, max_length=12)
    retrieval_assessment: RetrievalAssessment | None = None


class ResearchReviewItem(BaseModel):
    model_config = ConfigDict(extra='forbid')
    item_id: str = Field(min_length=3, max_length=80)
    text_support: Literal['supported', 'unsupported', 'contradicted', 'unclear']
    evidence_refs: list[str] = Field(default_factory=list, max_length=12)
    reason: str = Field(min_length=3, max_length=400)


class ResearchReview(BaseModel):
    model_config = ConfigDict(extra='forbid')
    items: list[ResearchReviewItem] = Field(min_length=1, max_length=6)


class ResearchReviewScanItem(BaseModel):
    model_config = ConfigDict(extra='forbid')
    item_id: str = Field(min_length=3, max_length=80)
    support: list[str] = Field(max_length=4)
    challenge: list[str] = Field(max_length=4)
    overflow: bool = Field(strict=True)
    unresolved_context: bool = Field(strict=True)


class ResearchReviewScan(BaseModel):
    model_config = ConfigDict(extra='forbid')
    items: list[ResearchReviewScanItem] = Field(min_length=1, max_length=6)


class ResearchScanSelection(BaseModel):
    model_config = ConfigDict(extra='forbid')
    block_id: str = Field(min_length=3, max_length=80)
    relation: Literal['support', 'challenge', 'both']


class ResearchScanWireItem(BaseModel):
    model_config = ConfigDict(extra='forbid')
    item_id: str = Field(min_length=3, max_length=80)
    selections: list[ResearchScanSelection] = Field(max_length=4)
    overflow: bool = Field(strict=True)
    unresolved_context: bool = Field(strict=True)


class ResearchScanWire(BaseModel):
    model_config = ConfigDict(extra='forbid')
    items: list[ResearchScanWireItem] = Field(min_length=1, max_length=6)
