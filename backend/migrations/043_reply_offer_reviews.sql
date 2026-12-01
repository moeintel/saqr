CREATE TABLE reply_offer_reviews (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES cases(id),
    message_id TEXT NOT NULL REFERENCES messages(id),
    supplier_id TEXT NOT NULL REFERENCES suppliers(id),
    request_key TEXT NOT NULL,
    input_fingerprint TEXT NOT NULL,
    context_fingerprint TEXT NOT NULL,
    source_sha256 TEXT NOT NULL,
    requirement_version INTEGER NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('pending','proposed','failed')),
    body_json TEXT,
    model_json TEXT,
    error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(case_id,request_key)
);
