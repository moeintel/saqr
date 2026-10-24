CREATE TABLE index_sources (
 id TEXT NOT NULL, version INTEGER NOT NULL, profile_json TEXT NOT NULL,
 active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL,
 PRIMARY KEY(id,version)
);
CREATE TABLE index_suppliers (
 id TEXT PRIMARY KEY, name TEXT NOT NULL, website TEXT NOT NULL,
 identity_key TEXT NOT NULL UNIQUE, identity_status TEXT NOT NULL,
 fixture INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL
);
CREATE TABLE index_documents (
 id TEXT PRIMARY KEY, source_id TEXT NOT NULL, source_version INTEGER NOT NULL,
 supplier_id TEXT REFERENCES index_suppliers(id), url TEXT NOT NULL,
 content_hash TEXT NOT NULL, document_json TEXT NOT NULL,
 archived INTEGER NOT NULL, fixture INTEGER NOT NULL, current INTEGER NOT NULL DEFAULT 1,
 created_at TEXT NOT NULL,
 FOREIGN KEY(source_id,source_version) REFERENCES index_sources(id,version),
 UNIQUE(source_id,source_version,url,content_hash)
);
CREATE TABLE index_facts (
 id TEXT PRIMARY KEY, document_id TEXT NOT NULL REFERENCES index_documents(id),
 supplier_id TEXT REFERENCES index_suppliers(id), fact_json TEXT NOT NULL
);
CREATE VIRTUAL TABLE index_passages USING fts5(document_id UNINDEXED, supplier_id UNINDEXED, locator UNINDEXED, text, tokenize='unicode61');
CREATE TABLE index_jobs (
 id TEXT PRIMARY KEY, request_key TEXT NOT NULL UNIQUE,
 source_id TEXT NOT NULL, source_version INTEGER NOT NULL,
 config_id TEXT NOT NULL, budget_window TEXT NOT NULL,
 actor TEXT NOT NULL, status TEXT NOT NULL,
 input_json TEXT NOT NULL, usage_json TEXT NOT NULL DEFAULT '{}',
 lease_token TEXT, lease_until TEXT, deadline TEXT NOT NULL,
 reason TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
 FOREIGN KEY(source_id,source_version) REFERENCES index_sources(id,version)
);
CREATE TABLE index_urls (
 id TEXT PRIMARY KEY, job_id TEXT NOT NULL REFERENCES index_jobs(id),
 url TEXT NOT NULL, parent_url TEXT NOT NULL DEFAULT '', depth INTEGER NOT NULL DEFAULT 0,
 status TEXT NOT NULL DEFAULT 'queued', attempts INTEGER NOT NULL DEFAULT 0,
 due_at TEXT, result_json TEXT NOT NULL DEFAULT '{}', UNIQUE(job_id,url)
);
CREATE TABLE index_origins (
 origin TEXT PRIMARY KEY, next_at TEXT NOT NULL,
 lease_token TEXT, lease_until TEXT, robots_json TEXT NOT NULL DEFAULT '{}',
 robots_checked_at TEXT
);
CREATE INDEX index_document_url ON index_documents(url,current);
CREATE INDEX index_queue ON index_urls(job_id,status,due_at);
CREATE TABLE index_events (
 id TEXT PRIMARY KEY, job_id TEXT, actor TEXT NOT NULL,
 event_type TEXT NOT NULL, detail_json TEXT NOT NULL, created_at TEXT NOT NULL
);
