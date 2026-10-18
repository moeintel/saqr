-- Preserve work and usage; old archive queues cannot prove range identity.
UPDATE index_jobs SET status='partial',reason='Archive queue predates range identity; inspect history and create a reviewed replacement',lease_token=NULL,lease_until=NULL
 WHERE status IN ('queued','running') AND source_id IN (SELECT id FROM index_sources WHERE json_extract(profile_json,'$.kind')='wider_web_archive');
ALTER TABLE index_urls RENAME TO index_urls_previous;
DROP INDEX index_queue;
CREATE TABLE index_urls (
 id TEXT PRIMARY KEY, job_id TEXT NOT NULL REFERENCES index_jobs(id),
 url TEXT NOT NULL, parent_url TEXT NOT NULL DEFAULT '', depth INTEGER NOT NULL DEFAULT 0,
 status TEXT NOT NULL DEFAULT 'queued', attempts INTEGER NOT NULL DEFAULT 0,
 due_at TEXT, result_json TEXT NOT NULL DEFAULT '{}',
 request_key TEXT NOT NULL, request_json TEXT NOT NULL DEFAULT '{}', UNIQUE(job_id,request_key)
);
INSERT INTO index_urls SELECT id,job_id,url,parent_url,depth,status,attempts,due_at,result_json,url,'{}' FROM index_urls_previous;
DROP TABLE index_urls_previous;
CREATE INDEX index_queue ON index_urls(job_id,status,due_at);
-- Cache provenance was not recorded previously; none is safe to reuse.
DELETE FROM index_origins;
