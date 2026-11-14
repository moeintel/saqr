-- Immutable buyer scorecards. Evidence/offer/policy changes require a new review.
CREATE TABLE tender_assessments (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES cases(id),
    supplier_id TEXT NOT NULL REFERENCES suppliers(id),
    quotation_id TEXT NOT NULL REFERENCES quotations(id),
    request_key TEXT NOT NULL,
    payload_digest TEXT NOT NULL,
    source_fingerprint TEXT NOT NULL,
    body_json TEXT NOT NULL,
    reviewed_by TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(case_id, reviewed_by, request_key)
);
CREATE INDEX tender_assessment_supplier ON tender_assessments(case_id, supplier_id);
