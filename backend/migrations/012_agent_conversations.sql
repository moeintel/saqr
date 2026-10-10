CREATE TABLE agent_conversations (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES cases(id),
    agent TEXT NOT NULL CHECK(agent IN ('brief','qualification','outreach','comparison')),
    request_key TEXT NOT NULL,
    message TEXT NOT NULL,
    reply TEXT NOT NULL DEFAULT '',
    source_ids_json TEXT NOT NULL DEFAULT '[]',
    model_json TEXT NOT NULL DEFAULT '{}',
    context_fingerprint TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('pending','succeeded','failed')),
    error TEXT,
    created_at TEXT NOT NULL,
    UNIQUE(case_id, agent, request_key)
);
