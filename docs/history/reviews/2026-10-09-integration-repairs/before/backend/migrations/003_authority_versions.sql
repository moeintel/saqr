-- Preserve the effective buyer mandate and completion rule for every case.
ALTER TABLE cases ADD COLUMN active_authority_version INTEGER NOT NULL DEFAULT 1;

CREATE TABLE authority_versions (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
    version INTEGER NOT NULL,
    mandate_json TEXT NOT NULL,
    completion_json TEXT NOT NULL,
    created_by TEXT NOT NULL,
    reason TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(case_id, version)
);

INSERT INTO authority_versions (
    id, case_id, version, mandate_json, completion_json, created_by, reason, created_at
)
SELECT 'authority_' || id || '_v1', id, 1, mandate_json, completion_json,
       'legacy_migration',
       'Migrated effective authority; explicit buyer confirmation was not recorded', created_at
FROM cases;
