-- Reserve a request before model work; interrupted requests are never retried silently.
CREATE TABLE agent_analysis_requests (
    case_id TEXT NOT NULL REFERENCES cases(id) ON DELETE CASCADE,
    request_key TEXT NOT NULL,
    input_fingerprint TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('pending', 'completed', 'failed')),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY(case_id, request_key)
);
