-- Derived sensitive runtime cache, separate from canonical evidence revisions.
CREATE TABLE embedding_manifests (
 id TEXT PRIMARY KEY, digest TEXT NOT NULL UNIQUE, metadata_json TEXT NOT NULL,
 published_revision INTEGER NOT NULL DEFAULT 0 CHECK(published_revision>=0), created_at TEXT NOT NULL
);
CREATE TABLE embedding_builds (
 id TEXT PRIMARY KEY, actor_id TEXT NOT NULL REFERENCES principals(id), request_key TEXT NOT NULL,
 config_id TEXT NOT NULL, manifest_id TEXT NOT NULL REFERENCES embedding_manifests(id),
 status TEXT NOT NULL, input_json TEXT NOT NULL, state_json TEXT NOT NULL, usage_json TEXT NOT NULL,
 deadline TEXT NOT NULL, lease_token TEXT, lease_until TEXT, reason TEXT NOT NULL DEFAULT '',
 created_at TEXT NOT NULL, updated_at TEXT NOT NULL, UNIQUE(actor_id,request_key)
);
CREATE TABLE embedding_batches (
 id TEXT PRIMARY KEY, build_id TEXT NOT NULL REFERENCES embedding_builds(id),
 lease_token TEXT NOT NULL UNIQUE, requested_windows INTEGER NOT NULL CHECK(requested_windows>0),
 encoded_windows INTEGER, tokens INTEGER NOT NULL, cpu_seconds REAL, wall_seconds REAL,
 status TEXT NOT NULL CHECK(status IN ('reserved','known')), created_at TEXT NOT NULL
);
CREATE TABLE public_passage_vectors (
 manifest_id TEXT NOT NULL REFERENCES embedding_manifests(id), document_id TEXT NOT NULL REFERENCES index_documents(id) ON DELETE CASCADE,
 generation TEXT NOT NULL, source_hash TEXT NOT NULL, window_key TEXT NOT NULL,
 char_start INTEGER NOT NULL, char_end INTEGER NOT NULL, token_count INTEGER NOT NULL,
 chunk_count INTEGER NOT NULL, vector BLOB NOT NULL CHECK(length(vector)=1536),
 build_id TEXT NOT NULL REFERENCES embedding_builds(id), published INTEGER NOT NULL DEFAULT 0 CHECK(published IN (0,1)),
 PRIMARY KEY(manifest_id,document_id,generation,window_key)
);
CREATE TABLE directory_passage_vectors (
 manifest_id TEXT NOT NULL REFERENCES embedding_manifests(id), record_id TEXT NOT NULL REFERENCES directory_records(id) ON DELETE CASCADE,
 generation TEXT NOT NULL, source_hash TEXT NOT NULL, window_key TEXT NOT NULL,
 char_start INTEGER NOT NULL, char_end INTEGER NOT NULL, token_count INTEGER NOT NULL,
 chunk_count INTEGER NOT NULL, vector BLOB NOT NULL CHECK(length(vector)=1536),
 build_id TEXT NOT NULL REFERENCES embedding_builds(id), published INTEGER NOT NULL DEFAULT 0 CHECK(published IN (0,1)),
 PRIMARY KEY(manifest_id,record_id,generation,window_key)
);
CREATE INDEX public_vectors_read ON public_passage_vectors(manifest_id,document_id,published);
CREATE INDEX directory_vectors_read ON directory_passage_vectors(manifest_id,record_id,published);
-- Changes to derived rows invalidate retrieval receipts, never source observation dates.
CREATE TRIGGER public_vectors_changed_insert AFTER INSERT ON public_passage_vectors
BEGIN UPDATE embedding_manifests SET published_revision=published_revision+1 WHERE id=NEW.manifest_id; END;
CREATE TRIGGER public_vectors_changed_update AFTER UPDATE ON public_passage_vectors
BEGIN UPDATE embedding_manifests SET published_revision=published_revision+1 WHERE id=NEW.manifest_id; END;
CREATE TRIGGER public_vectors_changed_delete AFTER DELETE ON public_passage_vectors
BEGIN UPDATE embedding_manifests SET published_revision=published_revision+1 WHERE id=OLD.manifest_id; END;
CREATE TRIGGER directory_vectors_changed_insert AFTER INSERT ON directory_passage_vectors
BEGIN UPDATE embedding_manifests SET published_revision=published_revision+1 WHERE id=NEW.manifest_id; END;
CREATE TRIGGER directory_vectors_changed_update AFTER UPDATE ON directory_passage_vectors
BEGIN UPDATE embedding_manifests SET published_revision=published_revision+1 WHERE id=NEW.manifest_id; END;
CREATE TRIGGER directory_vectors_changed_delete AFTER DELETE ON directory_passage_vectors
BEGIN UPDATE embedding_manifests SET published_revision=published_revision+1 WHERE id=OLD.manifest_id; END;
