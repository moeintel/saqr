"""Deterministic saved-record search contracts; no model or provider dependency."""
from __future__ import annotations
import unicodedata
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field

GroupKind = Literal["cases", "suppliers", "quotations", "knowledge"]

class SearchModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

class CaseTarget(SearchModel):
    kind: Literal["case"] = "case"
    case_id: str
class SupplierTarget(SearchModel):
    kind: Literal["supplier"] = "supplier"
    case_id: str
    supplier_id: str
class QuotationTarget(SearchModel):
    kind: Literal["quotation"] = "quotation"
    case_id: str
    supplier_id: str
    quotation_id: str
class ReplyTarget(SearchModel):
    kind: Literal["reply"] = "reply"
    case_id: str
    supplier_id: str
    message_id: str
class EvidenceTarget(SearchModel):
    kind: Literal["evidence"] = "evidence"
    case_id: str
    evidence_id: str
SearchTarget = Annotated[CaseTarget | SupplierTarget | QuotationTarget | ReplyTarget | EvidenceTarget, Field(discriminator="kind")]

class SearchScope(SearchModel):
    data_class: Literal["recorded", "fixture"] = "recorded"
    region: Literal["abu_dhabi", "dubai", "sharjah", "ajman", "umm_al_quwain", "ras_al_khaimah", "fujairah"] | None = None
    stage: Literal["brief", "research", "qualification", "outreach", "comparison"] | None = None
    state: Literal["queued", "running", "waiting", "needs_buyer", "blocked", "ready", "recorded", "not_started", "stopped"] | None = None
    case_id: str | None = None

class SearchFreshness(SearchModel):
    state: Literal["expired", "valid_until", "unknown"] = "unknown"
    valid_until: str | None = None
    warning: str | None = None
class SearchResult(SearchModel):
    key: str
    kind: Literal["case", "supplier", "quotation", "reply", "evidence"]
    title: str
    context: str
    source_label: str | None = None
    support_state: str | None = None
    freshness: SearchFreshness | None = None
    revision: int | None = None
    excerpt: str | None = None
    target: SearchTarget
class SearchGroup(SearchModel):
    kind: GroupKind
    items: list[SearchResult]
    total: int
    next_cursor: str | None = None
    snapshot_key: str
class SearchResponse(SearchModel):
    query: str
    scope: SearchScope
    groups: list[SearchGroup]
    as_of: str

class SearchError(ValueError):
    def __init__(self, message: str, code: str = "invalid_search_query", status: int = 422):
        super().__init__(message)
        self.code, self.status = code, status

# Union of Python and ECMAScript edge whitespace; intentionally explicit in both runtimes.
SEARCH_EDGE_WHITESPACE = "\u0009\u000a\u000b\u000c\u000d\u001c\u001d\u001e\u001f\u0020\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"

def normalize_query(value: str) -> str:
    value = unicodedata.normalize("NFC", value).strip(SEARCH_EDGE_WHITESPACE)
    if not 2 <= len(value) <= 200:
        raise SearchError("Use 2–200 characters after trimming spaces.")
    return value

def match_text(value: object) -> str:
    return unicodedata.normalize("NFC", str(value or "")).casefold()
