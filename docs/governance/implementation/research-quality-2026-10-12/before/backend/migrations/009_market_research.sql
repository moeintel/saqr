CREATE TABLE market_research (
    case_id TEXT PRIMARY KEY REFERENCES cases(id),
    request_key TEXT NOT NULL,
    requirement_version INTEGER NOT NULL,
    status TEXT NOT NULL,
    reason TEXT NOT NULL,
    state_json TEXT NOT NULL,
    lease_token TEXT,
    lease_until TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE research_actions (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES cases(id),
    request_key TEXT NOT NULL,
    kind TEXT NOT NULL,
    status TEXT NOT NULL,
    input_json TEXT NOT NULL,
    result_json TEXT NOT NULL DEFAULT '{}',
    reserved_units INTEGER NOT NULL DEFAULT 0,
    charged_units INTEGER NOT NULL DEFAULT 0,
    reserved_credits INTEGER NOT NULL DEFAULT 0,
    charged_credits INTEGER NOT NULL DEFAULT 0,
    cost_aed TEXT,
    usage_state TEXT NOT NULL DEFAULT 'reserved',
    started_at TEXT NOT NULL,
    finished_at TEXT
);
CREATE INDEX research_actions_case ON research_actions(case_id, started_at);
