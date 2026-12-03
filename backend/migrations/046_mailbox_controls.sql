CREATE TABLE mailbox_releases (
    id TEXT PRIMARY KEY,
    request_key TEXT NOT NULL,
    profile_digest TEXT NOT NULL,
    profile_json TEXT NOT NULL,
    approved_by TEXT NOT NULL REFERENCES principals(id),
    approval_json TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    created_at TEXT NOT NULL,
    revoked_at TEXT,
    UNIQUE(approved_by,request_key)
);
CREATE TABLE mailbox_run_permissions (
    id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES engagement_runs(id),
    release_id TEXT NOT NULL REFERENCES mailbox_releases(id),
    profile_digest TEXT NOT NULL,
    plan_digest TEXT NOT NULL,
    approved_by TEXT NOT NULL REFERENCES principals(id),
    request_key TEXT NOT NULL,
    approval_json TEXT NOT NULL,
    max_operations INTEGER NOT NULL,
    max_cost_aed TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    created_at TEXT NOT NULL,
    revoked_at TEXT,
    UNIQUE(approved_by,request_key)
);
CREATE TABLE mailbox_operations (
    id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES engagement_runs(id),
    permission_id TEXT NOT NULL REFERENCES mailbox_run_permissions(id),
    outbox_id TEXT REFERENCES outbox(id),
    kind TEXT NOT NULL CHECK(kind IN ('send','reconcile','poll')),
    status TEXT NOT NULL CHECK(status IN ('running','completed','failed','uncertain','cancelled')),
    owner_id TEXT NOT NULL,
    runtime_id TEXT NOT NULL REFERENCES runtime_operations(id),
    budget_id TEXT NOT NULL REFERENCES budget_reservations(id),
    profile_digest TEXT NOT NULL,
    reserved_aed TEXT NOT NULL,
    charged_aed TEXT,
    deadline TEXT NOT NULL,
    request_json TEXT NOT NULL,
    receipt_json TEXT,
    created_at TEXT NOT NULL,
    completed_at TEXT
);
CREATE UNIQUE INDEX one_native_smtp_submission ON mailbox_operations(outbox_id) WHERE kind='send';
CREATE TRIGGER mailbox_operation_immutable BEFORE UPDATE OF run_id,permission_id,outbox_id,kind,owner_id,runtime_id,budget_id,profile_digest,reserved_aed,deadline,request_json,created_at ON mailbox_operations
BEGIN SELECT RAISE(ABORT,'Mail operation inputs and original limits are immutable'); END;
CREATE TABLE mailbox_messages (
    id TEXT PRIMARY KEY,
    operation_id TEXT NOT NULL REFERENCES mailbox_operations(id),
    run_id TEXT NOT NULL REFERENCES engagement_runs(id),
    native_message_id TEXT REFERENCES messages(id),
    message_id TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    original_rfc822 BLOB NOT NULL,
    parsed_json TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('pending','recorded','review_required','identity_conflict')),
    created_at TEXT NOT NULL,
    UNIQUE(run_id,message_id,sha256)
);
CREATE TRIGGER mailbox_release_immutable BEFORE UPDATE OF profile_digest,profile_json,approved_by,approval_json,expires_at,created_at ON mailbox_releases
BEGIN SELECT RAISE(ABORT,'Mail release approval is immutable'); END;
CREATE TRIGGER mailbox_permission_immutable BEFORE UPDATE OF run_id,release_id,profile_digest,plan_digest,approved_by,approval_json,max_operations,max_cost_aed,expires_at,created_at ON mailbox_run_permissions
BEGIN SELECT RAISE(ABORT,'Mail source/use permission is immutable'); END;
CREATE TRIGGER mailbox_source_immutable BEFORE UPDATE OF run_id,message_id,sha256,original_rfc822,parsed_json,created_at ON mailbox_messages
BEGIN SELECT RAISE(ABORT,'Received email source bytes are immutable'); END;
