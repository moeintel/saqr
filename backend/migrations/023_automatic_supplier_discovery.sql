-- Add durable automatic work without rewriting saved jobs, sources or dates.
ALTER TABLE index_jobs ADD COLUMN state_json TEXT NOT NULL DEFAULT '{}';
ALTER TABLE index_urls ADD COLUMN work_kind TEXT NOT NULL DEFAULT 'legacy';
ALTER TABLE index_urls ADD COLUMN priority INTEGER NOT NULL DEFAULT 0;
CREATE INDEX index_work_priority ON index_urls(job_id,status,priority,due_at);
CREATE TABLE index_requests (
 id TEXT PRIMARY KEY, job_id TEXT NOT NULL REFERENCES index_jobs(id),
 work_id TEXT NOT NULL REFERENCES index_urls(id), attempt INTEGER NOT NULL,
 kind TEXT NOT NULL, request_json TEXT NOT NULL,
 reserved_json TEXT NOT NULL, charged_json TEXT NOT NULL DEFAULT '{}',
 status TEXT NOT NULL, usage_known INTEGER NOT NULL DEFAULT 0,
 lease_token TEXT NOT NULL, config_id TEXT NOT NULL,
 created_at TEXT NOT NULL, completed_at TEXT,
 UNIQUE(work_id,attempt)
);
CREATE INDEX index_request_job ON index_requests(job_id,status);
