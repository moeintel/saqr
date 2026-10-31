-- Additive review receipts. Existing cases receive no inferred coverage.
CREATE TABLE document_coverage_reviews (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES working_briefs(case_id),
    actor_id TEXT NOT NULL,
    request_key TEXT NOT NULL,
    payload_digest TEXT NOT NULL,
    basis TEXT NOT NULL,
    decisions_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(case_id, actor_id, request_key)
);
CREATE INDEX document_coverage_by_case ON document_coverage_reviews(case_id, created_at);
CREATE TABLE document_coverage_drafts (
    case_id TEXT NOT NULL REFERENCES working_briefs(case_id),
    actor_id TEXT NOT NULL,
    basis TEXT NOT NULL,
    version INTEGER NOT NULL CHECK(version >= 1),
    decisions_json TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY(case_id, actor_id)
);
