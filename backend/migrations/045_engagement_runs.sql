CREATE TABLE engagement_runs (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES cases(id),
    supplier_id TEXT NOT NULL REFERENCES suppliers(id),
    actor_id TEXT NOT NULL,
    request_key TEXT NOT NULL,
    plan_json TEXT NOT NULL,
    plan_digest TEXT NOT NULL,
    material_context TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('queued','planning','waiting','paused','needs_recheck','escalated','taken_over','complete','expired','stopped')),
    version INTEGER NOT NULL DEFAULT 1,
    model_calls INTEGER NOT NULL DEFAULT 0,
    max_cost_held_aed TEXT NOT NULL DEFAULT '0',
    known_cost_aed TEXT NOT NULL DEFAULT '0',
    last_message_row INTEGER NOT NULL DEFAULT 0,
    lease_token TEXT,
    lease_until TEXT,
    reason TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(case_id,actor_id,request_key)
);
CREATE UNIQUE INDEX one_engagement_run_per_supplier ON engagement_runs(case_id,supplier_id)
    WHERE status IN ('queued','planning','waiting','paused','needs_recheck','escalated');
CREATE TABLE engagement_turns (
    id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES engagement_runs(id),
    ordinal INTEGER NOT NULL,
    source_json TEXT NOT NULL,
    selection_json TEXT,
    model_json TEXT,
    status TEXT NOT NULL CHECK(status IN ('planning','staged','waiting','complete','escalated','failed','interrupted')),
    position_id TEXT,
    intent_key TEXT UNIQUE,
    created_at TEXT NOT NULL,
    completed_at TEXT,
    UNIQUE(run_id,ordinal)
);
CREATE TRIGGER engagement_plan_immutable BEFORE UPDATE OF case_id,supplier_id,actor_id,request_key,plan_json,plan_digest,created_at ON engagement_runs
BEGIN SELECT RAISE(ABORT,'An approved engagement mandate is immutable'); END;
CREATE TRIGGER engagement_no_delete BEFORE DELETE ON engagement_runs
BEGIN SELECT RAISE(ABORT,'Engagement history must be retained'); END;
