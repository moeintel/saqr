-- Local credentials bind to the same native accounts and session boundary.
CREATE TABLE local_credentials (
 principal_id TEXT PRIMARY KEY REFERENCES principals(id),
 username_key TEXT NOT NULL UNIQUE,
 username_display TEXT NOT NULL,
 password_hash TEXT NOT NULL,
 credential_version INTEGER NOT NULL DEFAULT 1 CHECK(credential_version>0),
 created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE local_login_limits (
 scope TEXT NOT NULL CHECK(scope IN ('account','global')),
 key_hash TEXT NOT NULL,
 window_start INTEGER NOT NULL,
 attempts INTEGER NOT NULL CHECK(attempts>=0),
 blocked_until INTEGER NOT NULL DEFAULT 0,
 updated_at INTEGER NOT NULL,
 PRIMARY KEY(scope,key_hash)
);
CREATE TABLE local_login_contexts (
 context_hash TEXT PRIMARY KEY,
 csrf_hash TEXT NOT NULL,
 expires_at INTEGER NOT NULL,
 consumed_at INTEGER,
 created_at INTEGER NOT NULL
);
