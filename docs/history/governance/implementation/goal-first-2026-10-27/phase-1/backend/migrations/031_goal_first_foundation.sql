-- Additive, inactive foundation. Absence of a workspace row means legacy mode.
-- No historical backfill, authority promotion or work scheduling.
CREATE TABLE working_briefs (
    case_id TEXT PRIMARY KEY REFERENCES cases(id),
    mode TEXT NOT NULL CHECK(mode='goal_first_v1'),
    original_goal TEXT NOT NULL,
    goal_origin_json TEXT NOT NULL,
    draft_version INTEGER NOT NULL CHECK(draft_version>=1),
    confirmed_requirement_version INTEGER,
    created_by TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE working_brief_versions (
    case_id TEXT NOT NULL REFERENCES working_briefs(case_id),
    version INTEGER NOT NULL CHECK(version>=1),
    facts_json TEXT NOT NULL,
    created_by TEXT NOT NULL,
    created_at TEXT NOT NULL,
    PRIMARY KEY(case_id,version)
);
CREATE TABLE working_question_versions (
    question_id TEXT NOT NULL REFERENCES unresolved_questions(id),
    case_id TEXT NOT NULL REFERENCES working_briefs(case_id),
    version INTEGER NOT NULL CHECK(version>=1),
    draft_version INTEGER NOT NULL,
    detail_json TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('open','answered','deferred','superseded')),
    created_by TEXT NOT NULL,
    created_at TEXT NOT NULL,
    PRIMARY KEY(question_id,version)
);
CREATE TABLE working_decisions (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES working_briefs(case_id),
    version INTEGER NOT NULL DEFAULT 1,
    kind TEXT NOT NULL CHECK(kind='confirm_requirements'),
    parameters_json TEXT NOT NULL,
    parameters_digest TEXT NOT NULL,
    basis_json TEXT NOT NULL,
    intended_actor TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('pending','accepted','rejected','stale')),
    created_by TEXT NOT NULL,
    created_at TEXT NOT NULL,
    resolved_at TEXT
);
CREATE TABLE working_brief_commands (
    case_id TEXT NOT NULL REFERENCES working_briefs(case_id),
    actor_id TEXT NOT NULL,
    request_key TEXT NOT NULL,
    kind TEXT NOT NULL,
    payload_digest TEXT NOT NULL,
    result_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    PRIMARY KEY(case_id,actor_id,request_key)
);
