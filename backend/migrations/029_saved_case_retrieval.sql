-- Derived native evidence index; permission resolution always precedes MATCH and limits.
CREATE VIRTUAL TABLE case_evidence_fts USING fts5(evidence_id UNINDEXED, passage, tokenize='unicode61');
INSERT INTO case_evidence_fts(evidence_id,passage) SELECT id,passage FROM evidence WHERE passage IS NOT NULL;
CREATE TRIGGER case_evidence_fts_insert AFTER INSERT ON evidence BEGIN INSERT INTO case_evidence_fts(evidence_id,passage) VALUES(NEW.id,NEW.passage); END;
CREATE TRIGGER case_evidence_fts_update AFTER UPDATE ON evidence BEGIN DELETE FROM case_evidence_fts WHERE evidence_id=OLD.id; INSERT INTO case_evidence_fts(evidence_id,passage) VALUES(NEW.id,NEW.passage); END;
CREATE TRIGGER case_evidence_fts_delete AFTER DELETE ON evidence BEGIN DELETE FROM case_evidence_fts WHERE evidence_id=OLD.id; END;
CREATE TABLE case_evidence_vectors (
 manifest_id TEXT NOT NULL REFERENCES embedding_manifests(id), evidence_id TEXT NOT NULL REFERENCES evidence(id) ON DELETE CASCADE,
 generation TEXT NOT NULL, source_hash TEXT NOT NULL, window_key TEXT NOT NULL,
 char_start INTEGER NOT NULL, char_end INTEGER NOT NULL, token_count INTEGER NOT NULL,
 chunk_count INTEGER NOT NULL, vector BLOB NOT NULL CHECK(length(vector)=1536),
 build_id TEXT NOT NULL REFERENCES embedding_builds(id), published INTEGER NOT NULL DEFAULT 0 CHECK(published IN (0,1)),
 vector_digest TEXT, publication_digest TEXT,
 PRIMARY KEY(manifest_id,evidence_id,generation,window_key)
);
CREATE INDEX case_vectors_read ON case_evidence_vectors(manifest_id,evidence_id,published);
CREATE TRIGGER case_vectors_insert AFTER INSERT ON case_evidence_vectors BEGIN UPDATE embedding_manifests SET published_revision=published_revision+1 WHERE id=NEW.manifest_id; END;
CREATE TRIGGER case_vectors_update AFTER UPDATE ON case_evidence_vectors BEGIN UPDATE embedding_manifests SET published_revision=published_revision+1 WHERE id=NEW.manifest_id; END;
CREATE TRIGGER case_vectors_delete AFTER DELETE ON case_evidence_vectors BEGIN UPDATE embedding_manifests SET published_revision=published_revision+1 WHERE id=OLD.manifest_id; END;
-- Database.migrate rebuilds the disposable directory projection with the current native projector in this same transaction.
