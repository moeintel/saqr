-- Durable writing drafts and progress for the existing case workflow.
CREATE TABLE generation_drafts (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES cases(id),
    supplier_id TEXT REFERENCES suppliers(id),
    surface TEXT NOT NULL,
    request_key TEXT NOT NULL,
    context_fingerprint TEXT NOT NULL,
    parent_id TEXT,
    requirement_version INTEGER NOT NULL,
    input_text TEXT NOT NULL,
    body TEXT NOT NULL DEFAULT '',
    source_ids_json TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL,
    model_json TEXT NOT NULL DEFAULT '{}',
    error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    applied_at TEXT,
    UNIQUE(case_id, request_key)
);
CREATE INDEX draft_case_surface_idx ON generation_drafts(case_id,surface,supplier_id);

CREATE TABLE case_runs (
    case_id TEXT PRIMARY KEY REFERENCES cases(id),
    status TEXT NOT NULL,
    stage TEXT NOT NULL,
    reason TEXT NOT NULL,
    state_json TEXT NOT NULL DEFAULT '{}',
    steps_json TEXT NOT NULL DEFAULT '{}',
    next_due_at TEXT,
    lease_until TEXT,
    lease_token TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
ALTER TABLE decision_packages ADD COLUMN context_fingerprint TEXT;
