CREATE TABLE runtime_control (
    id INTEGER PRIMARY KEY CHECK(id=1),
    version INTEGER NOT NULL,
    policy_version INTEGER NOT NULL DEFAULT 1,
    deployment_id TEXT NOT NULL,
    state TEXT NOT NULL CHECK(state IN ('accepting','draining')),
    policy_json TEXT NOT NULL,
    changed_by TEXT,
    reason TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE runtime_control_versions (
    version INTEGER PRIMARY KEY,
    snapshot_json TEXT NOT NULL
);
CREATE TRIGGER runtime_control_insert AFTER INSERT ON runtime_control BEGIN
    INSERT INTO runtime_control_versions VALUES (NEW.version,json_object('version',NEW.version,'policy_version',NEW.policy_version,'deployment_id',NEW.deployment_id,'state',NEW.state,'policy_json',NEW.policy_json,'changed_by',NEW.changed_by,'reason',NEW.reason,'updated_at',NEW.updated_at));
END;
CREATE TRIGGER runtime_control_update AFTER UPDATE ON runtime_control BEGIN
    INSERT INTO runtime_control_versions VALUES (NEW.version,json_object('version',NEW.version,'policy_version',NEW.policy_version,'deployment_id',NEW.deployment_id,'state',NEW.state,'policy_json',NEW.policy_json,'changed_by',NEW.changed_by,'reason',NEW.reason,'updated_at',NEW.updated_at));
END;
CREATE TABLE runtime_operations (
    id TEXT PRIMARY KEY,
    case_id TEXT REFERENCES cases(id),
    job_table TEXT,
    job_id TEXT,
    actor_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    operation_key TEXT NOT NULL,
    state TEXT NOT NULL CHECK(state IN ('queued','running','completed','failed','uncertain','cancelled')),
    owner_id TEXT,
    policy_version INTEGER NOT NULL,
    config_id TEXT,
    attempt_id TEXT,
    reserved_units INTEGER NOT NULL DEFAULT 0 CHECK(reserved_units>=0),
    actual_units TEXT CHECK(actual_units IS NULL OR (length(actual_units)>0 AND actual_units NOT GLOB '*[^0-9]*')),
    created_at TEXT NOT NULL,
    started_at TEXT,
    finished_at TEXT,
    UNIQUE(kind,actor_id,operation_key)
);
CREATE INDEX runtime_admission_idx ON runtime_operations(state,actor_id,kind,created_at);
CREATE TABLE operation_spans (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES cases(id),
    operation_key TEXT NOT NULL,
    stage TEXT NOT NULL CHECK(stage IN ('queue','source','model','workflow','external_wait')),
    started_at TEXT NOT NULL,
    finished_at TEXT,
    outcome TEXT CHECK(outcome IN ('completed','failed','interrupted')),
    UNIQUE(case_id,operation_key,stage)
);
CREATE INDEX operation_spans_case_idx ON operation_spans(case_id,started_at);
CREATE TABLE provider_data_approvals (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES cases(id),
    provider_binding TEXT NOT NULL,
    tasks_json TEXT NOT NULL,
    source_digest TEXT NOT NULL,
    approved_by TEXT NOT NULL REFERENCES principals(id),
    reason TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    created_at TEXT NOT NULL,
    revoked_at TEXT
);
ALTER TABLE case_runs ADD COLUMN requested_by TEXT;
ALTER TABLE case_runs ADD COLUMN queue_operation_id TEXT;
CREATE TABLE controller_study_episodes (
    id TEXT PRIMARY KEY,
    study_id TEXT NOT NULL,
    case_id TEXT NOT NULL REFERENCES cases(id),
    arm TEXT NOT NULL,
    repetition INTEGER NOT NULL,
    requested_by TEXT NOT NULL,
    freeze_json TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('running','completed','failed','interrupted')),
    steps_json TEXT NOT NULL DEFAULT '[]',
    deadline TEXT NOT NULL,
    created_at TEXT NOT NULL,
    finished_at TEXT,
    UNIQUE(study_id,case_id,arm,repetition)
);
