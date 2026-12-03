CREATE TABLE market_feed_sources (
    document_id TEXT PRIMARY KEY REFERENCES documents(id),
    case_id TEXT NOT NULL REFERENCES cases(id),
    evidence_id TEXT NOT NULL UNIQUE REFERENCES evidence(id),
    index_document_id TEXT NOT NULL REFERENCES index_documents(id),
    source_id TEXT NOT NULL,
    source_version INTEGER NOT NULL,
    index_content_hash TEXT NOT NULL,
    record_id TEXT NOT NULL,
    record_digest TEXT NOT NULL,
    raw_record_sha256 TEXT NOT NULL,
    reviewed_by TEXT NOT NULL REFERENCES principals(id),
    reviewed_until TEXT NOT NULL,
    request_key TEXT NOT NULL,
    input_digest TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(case_id, reviewed_by, request_key)
);
CREATE TRIGGER market_feed_source_no_update BEFORE UPDATE ON market_feed_sources
BEGIN SELECT RAISE(ABORT, 'Feed source history is append-only'); END;
CREATE TRIGGER market_feed_source_no_delete BEFORE DELETE ON market_feed_sources
BEGIN SELECT RAISE(ABORT, 'Feed source history is append-only'); END;
