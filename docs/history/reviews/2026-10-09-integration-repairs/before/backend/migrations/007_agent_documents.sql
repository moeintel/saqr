-- Preserve historical records; unknown currency uses an explicit storage sentinel.
ALTER TABLE documents ADD COLUMN pages_json TEXT NOT NULL DEFAULT '[]';
ALTER TABLE documents ADD COLUMN agent TEXT;
ALTER TABLE documents ADD COLUMN supplier_id TEXT REFERENCES suppliers(id);
ALTER TABLE quotations ADD COLUMN commercial_json TEXT;

CREATE TABLE agent_analyses (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
    agent TEXT NOT NULL,
    supplier_id TEXT REFERENCES suppliers(id),
    document_id TEXT NOT NULL REFERENCES documents(id),
    request_key TEXT NOT NULL,
    context_fingerprint TEXT NOT NULL,
    body_json TEXT NOT NULL,
    model_json TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    recorded_at TEXT,
    quotation_id TEXT REFERENCES quotations(id),
    UNIQUE(case_id, request_key)
);
