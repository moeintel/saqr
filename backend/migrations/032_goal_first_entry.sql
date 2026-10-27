-- New entry only; old cases are not enrolled or woken.
ALTER TABLE working_briefs ADD COLUMN input_state TEXT NOT NULL DEFAULT 'awaiting_inputs';
ALTER TABLE working_briefs ADD COLUMN input_version INTEGER NOT NULL DEFAULT 1;
ALTER TABLE working_briefs ADD COLUMN initial_attachment_count INTEGER NOT NULL DEFAULT 0;
ALTER TABLE working_briefs ADD COLUMN input_manifest_json TEXT NOT NULL DEFAULT '{}';
ALTER TABLE working_briefs ADD COLUMN control_state TEXT NOT NULL DEFAULT 'active';
ALTER TABLE documents ADD COLUMN upload_request_key TEXT;
CREATE UNIQUE INDEX document_upload_request ON documents(case_id,upload_request_key) WHERE upload_request_key IS NOT NULL;
CREATE TABLE sourcing_create_requests (
    actor_id TEXT NOT NULL,
    request_key TEXT NOT NULL,
    payload_digest TEXT NOT NULL,
    case_id TEXT NOT NULL REFERENCES cases(id),
    created_at TEXT NOT NULL,
    PRIMARY KEY(actor_id,request_key)
);
CREATE TABLE sourcing_preparations (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES working_briefs(case_id),
    actor_id TEXT NOT NULL,
    request_key TEXT NOT NULL,
    payload_digest TEXT NOT NULL,
    basis TEXT NOT NULL,
    input_version INTEGER NOT NULL,
    owner_id TEXT,
    status TEXT NOT NULL CHECK(status IN ('pending','succeeded','fallback','stale')),
    result_json TEXT NOT NULL DEFAULT '{}',
    error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(case_id,actor_id,request_key)
);
