PRAGMA foreign_keys = ON;

CREATE TABLE personal_preferences (
    principal_id TEXT PRIMARY KEY REFERENCES principals(id) ON DELETE CASCADE,
    preferences_json TEXT NOT NULL,
    legacy_imported_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE operating_config_versions (
    id TEXT PRIMARY KEY,
    version INTEGER NOT NULL UNIQUE,
    status TEXT NOT NULL CHECK(status IN ('draft', 'validated', 'active', 'superseded')),
    config_json TEXT NOT NULL,
    validation_json TEXT,
    reason TEXT NOT NULL,
    created_by TEXT NOT NULL REFERENCES principals(id),
    created_at TEXT NOT NULL,
    validated_by TEXT REFERENCES principals(id),
    validated_at TEXT,
    activated_by TEXT REFERENCES principals(id),
    activated_at TEXT
);

CREATE INDEX operating_config_status_version_idx
    ON operating_config_versions(status, version DESC);
