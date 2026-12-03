ALTER TABLE engagement_turns ADD COLUMN request_json TEXT;
ALTER TABLE engagement_turns ADD COLUMN request_digest TEXT;
ALTER TABLE engagement_turns ADD COLUMN context_json TEXT;
ALTER TABLE engagement_turns ADD COLUMN context_digest TEXT;
ALTER TABLE engagement_turns ADD COLUMN message_json TEXT;
CREATE TRIGGER engagement_request_sealed BEFORE UPDATE OF request_json,request_digest,context_json,context_digest ON engagement_turns
WHEN OLD.request_json IS NOT NULL
BEGIN SELECT RAISE(ABORT,'The original conversation request and complete source context are sealed'); END;
CREATE TRIGGER engagement_message_sealed BEFORE UPDATE OF message_json ON engagement_turns
WHEN OLD.message_json IS NOT NULL
BEGIN SELECT RAISE(ABORT,'An approved staged conversation message is immutable'); END;
CREATE TABLE engagement_processing_permissions (
    id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES engagement_runs(id),
    provider_binding TEXT NOT NULL,
    plan_digest TEXT NOT NULL,
    scope TEXT NOT NULL CHECK(scope IN ('saved_snapshot','approved_mailbox_thread')),
    scope_json TEXT NOT NULL,
    approved_by TEXT NOT NULL REFERENCES principals(id),
    request_key TEXT NOT NULL,
    approval_json TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    created_at TEXT NOT NULL,
    revoked_at TEXT,
    UNIQUE(approved_by,request_key)
);
CREATE TRIGGER engagement_processing_immutable BEFORE UPDATE OF run_id,provider_binding,plan_digest,scope,scope_json,approved_by,request_key,approval_json,expires_at,created_at ON engagement_processing_permissions
BEGIN SELECT RAISE(ABORT,'Conversation data/use approval is immutable'); END;
