CREATE TABLE specialist_conversations (
    id TEXT PRIMARY KEY,
    owner_id TEXT NOT NULL REFERENCES principals(id),
    capability TEXT NOT NULL CHECK(capability IN ('brief','research','qualification','comparison','outreach')),
    case_id TEXT REFERENCES cases(id),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(case_id, owner_id, capability)
);
CREATE INDEX specialist_conversation_owner ON specialist_conversations(owner_id, updated_at);
CREATE TABLE specialist_chat_turns (
    id TEXT PRIMARY KEY,
    conversation_id TEXT NOT NULL REFERENCES specialist_conversations(id),
    case_context_id TEXT REFERENCES cases(id),
    request_key TEXT NOT NULL,
    message TEXT NOT NULL,
    reply TEXT,
    intent TEXT CHECK(intent IN ('conversation','sourcing')),
    status TEXT NOT NULL CHECK(status IN ('pending','succeeded','failed','local')),
    model_call_id TEXT REFERENCES model_calls(id),
    shareable INTEGER NOT NULL DEFAULT 1 CHECK(shareable IN (0,1)),
    error TEXT,
    created_at TEXT NOT NULL,
    UNIQUE(conversation_id, request_key)
);
CREATE UNIQUE INDEX specialist_one_pending_reply ON specialist_chat_turns(conversation_id) WHERE status='pending';
