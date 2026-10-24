PRAGMA foreign_keys = ON;

CREATE TABLE academic_dataset_snapshots (
    id TEXT PRIMARY KEY,
    track TEXT NOT NULL CHECK(track IN ('applied_nlp', 'ai_in_production', 'acc')),
    name TEXT NOT NULL,
    source_key TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    permission_status TEXT NOT NULL CHECK(permission_status IN (
        'requested', 'permitted', 'restricted', 'revoked'
    )),
    permission_basis TEXT NOT NULL,
    intended_use TEXT NOT NULL,
    requested_by TEXT NOT NULL REFERENCES principals(id),
    requested_at TEXT NOT NULL,
    decided_by TEXT REFERENCES principals(id),
    decided_at TEXT
);

CREATE TABLE academic_reviewer_assignments (
    id TEXT PRIMARY KEY,
    track TEXT NOT NULL CHECK(track IN ('applied_nlp', 'ai_in_production', 'acc')),
    principal_id TEXT NOT NULL REFERENCES principals(id),
    review_role TEXT NOT NULL CHECK(review_role IN (
        'annotator', 'adjudicator', 'independent_reviewer'
    )),
    status TEXT NOT NULL CHECK(status IN ('assigned', 'completed', 'withdrawn')),
    assigned_by TEXT NOT NULL REFERENCES principals(id),
    assigned_at TEXT NOT NULL,
    completed_at TEXT
);

CREATE TABLE academic_runs (
    id TEXT PRIMARY KEY,
    track TEXT NOT NULL CHECK(track IN ('applied_nlp', 'ai_in_production', 'acc')),
    version INTEGER NOT NULL,
    job_key TEXT NOT NULL CHECK(job_key IN (
        'nlp_development_fixture', 'production_local_replay', 'acc_protocol_check'
    )),
    status TEXT NOT NULL CHECK(status IN (
        'draft', 'frozen', 'queued', 'completed', 'failed', 'inconclusive'
    )),
    dataset_snapshot_id TEXT REFERENCES academic_dataset_snapshots(id),
    manifest_json TEXT NOT NULL,
    validation_json TEXT,
    result_json TEXT,
    result_artifact_key TEXT,
    result_sha256 TEXT,
    result_outcome TEXT CHECK(result_outcome IN (
        'negative', 'technical_check', 'inconclusive'
    )),
    created_by TEXT NOT NULL REFERENCES principals(id),
    created_at TEXT NOT NULL,
    frozen_by TEXT REFERENCES principals(id),
    frozen_at TEXT,
    queued_by TEXT REFERENCES principals(id),
    queued_at TEXT,
    completed_at TEXT,
    UNIQUE(track, version)
);

CREATE INDEX academic_datasets_track_status_idx
    ON academic_dataset_snapshots(track, permission_status, requested_at DESC);
CREATE INDEX academic_reviewers_track_status_idx
    ON academic_reviewer_assignments(track, status, assigned_at DESC);
CREATE INDEX academic_runs_track_version_idx
    ON academic_runs(track, version DESC);
