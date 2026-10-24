PRAGMA foreign_keys = ON;

CREATE TABLE principals (
    id TEXT PRIMARY KEY,
    issuer TEXT NOT NULL,
    subject TEXT NOT NULL,
    display_name TEXT NOT NULL,
    email TEXT,
    status TEXT NOT NULL CHECK(status IN ('active', 'disabled')),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(issuer, subject)
);

CREATE TABLE workspace_roles (
    principal_id TEXT NOT NULL REFERENCES principals(id) ON DELETE CASCADE,
    role TEXT NOT NULL CHECK(role IN (
        'buyer', 'operator', 'data_owner', 'release_owner',
        'researcher', 'reviewer', 'workspace_admin'
    )),
    assigned_by TEXT NOT NULL,
    assigned_at TEXT NOT NULL,
    PRIMARY KEY(principal_id, role)
);

CREATE TABLE case_access (
    principal_id TEXT NOT NULL REFERENCES principals(id) ON DELETE CASCADE,
    case_id TEXT NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
    access_level TEXT NOT NULL CHECK(access_level IN ('view', 'operate', 'owner')),
    granted_by TEXT NOT NULL,
    granted_at TEXT NOT NULL,
    PRIMARY KEY(principal_id, case_id)
);

CREATE TABLE auth_sessions (
    session_hash TEXT PRIMARY KEY,
    principal_id TEXT NOT NULL REFERENCES principals(id) ON DELETE CASCADE,
    csrf_hash TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    created_at TEXT NOT NULL,
    last_seen_at TEXT NOT NULL,
    revoked_at TEXT
);

CREATE TABLE oidc_transactions (
    transaction_hash TEXT PRIMARY KEY,
    state_hash TEXT NOT NULL,
    nonce TEXT NOT NULL,
    code_verifier TEXT NOT NULL,
    return_to TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE access_audit (
    id TEXT PRIMARY KEY,
    principal_id TEXT REFERENCES principals(id) ON DELETE SET NULL,
    method TEXT NOT NULL,
    path TEXT NOT NULL,
    action TEXT NOT NULL,
    resource_id TEXT,
    decision TEXT NOT NULL CHECK(decision IN ('allow', 'deny')),
    reason TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE INDEX auth_sessions_principal_idx
    ON auth_sessions(principal_id, expires_at);
CREATE INDEX case_access_case_idx
    ON case_access(case_id, principal_id);
CREATE INDEX access_audit_principal_time_idx
    ON access_audit(principal_id, created_at);
