-- Local search receipts remain in research_actions; collection links are case-private.
CREATE TABLE research_corpus_revisions (
 pool TEXT PRIMARY KEY CHECK(pool IN ('saved_case','internal_directory','public_index','access')),
 revision INTEGER NOT NULL DEFAULT 0 CHECK(revision>=0)
);
INSERT INTO research_corpus_revisions(pool) VALUES ('saved_case'),('internal_directory'),('public_index'),('access');
CREATE TABLE research_collection_links (
 id TEXT PRIMARY KEY, case_id TEXT NOT NULL REFERENCES cases(id), investigation_key TEXT NOT NULL,
 gap_key TEXT NOT NULL, authorization_request_key TEXT NOT NULL,
 scope_hash TEXT NOT NULL, coverage_hash TEXT NOT NULL, config_id TEXT NOT NULL,
 actor_id TEXT NOT NULL REFERENCES principals(id), job_id TEXT NOT NULL REFERENCES index_jobs(id),
 created_at TEXT NOT NULL,
 UNIQUE(case_id,investigation_key,gap_key,authorization_request_key)
);
CREATE INDEX research_collection_case ON research_collection_links(case_id,investigation_key);
CREATE TRIGGER research_revision_evidence_insert AFTER INSERT ON evidence WHEN NOT (NEW.scope='candidate_only' AND NEW.evidence_status='unresolved' AND NEW.claim_type IN ('supplier_identity','research_claim'))
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='saved_case'; END;
CREATE TRIGGER research_revision_evidence_update AFTER UPDATE OF id,case_id,supplier_id,document_id,claim_key,claim_type,value_json,evidence_status,source_uri,source_label,passage,page,scope,observed_at,valid_until,version,supersedes_id,confidentiality ON evidence
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='saved_case'; END;
CREATE TRIGGER research_revision_evidence_delete AFTER DELETE ON evidence
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='saved_case'; END;
CREATE TRIGGER research_revision_quotations_insert AFTER INSERT ON quotations
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='saved_case'; END;
CREATE TRIGGER research_revision_quotations_update AFTER UPDATE OF id,case_id,supplier_id,revision,currency,unit_price,quantity,delivery_charge,lead_time_days,minimum_order_quantity,valid_until,terms_json,source_evidence_id,supersedes_id,commercial_json ON quotations
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='saved_case'; END;
CREATE TRIGGER research_revision_quotations_delete AFTER DELETE ON quotations
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='saved_case'; END;
CREATE TRIGGER research_revision_suppliers_update AFTER UPDATE OF name,website,identity_key,data_label,case_id ON suppliers
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='saved_case'; END;
CREATE TRIGGER research_revision_suppliers_delete AFTER DELETE ON suppliers
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='saved_case'; END;
CREATE TRIGGER research_revision_directory_records_insert AFTER INSERT ON directory_records
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='internal_directory'; END;
CREATE TRIGGER research_revision_directory_records_update AFTER UPDATE ON directory_records
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='internal_directory'; END;
CREATE TRIGGER research_revision_directory_records_delete AFTER DELETE ON directory_records
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='internal_directory'; END;
CREATE TRIGGER research_revision_directory_references_insert AFTER INSERT ON directory_references
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='internal_directory'; END;
CREATE TRIGGER research_revision_directory_references_update AFTER UPDATE ON directory_references
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='internal_directory'; END;
CREATE TRIGGER research_revision_directory_references_delete AFTER DELETE ON directory_references
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='internal_directory'; END;
CREATE TRIGGER research_revision_directory_grants_insert AFTER INSERT ON directory_grants
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='internal_directory'; END;
CREATE TRIGGER research_revision_directory_grants_update AFTER UPDATE ON directory_grants
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='internal_directory'; END;
CREATE TRIGGER research_revision_directory_grants_delete AFTER DELETE ON directory_grants
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='internal_directory'; END;
CREATE TRIGGER research_revision_directory_versions_insert AFTER INSERT ON directory_versions
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='internal_directory'; END;
CREATE TRIGGER research_revision_directory_versions_update AFTER UPDATE ON directory_versions
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='internal_directory'; END;
CREATE TRIGGER research_revision_directory_versions_delete AFTER DELETE ON directory_versions
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='internal_directory'; END;
CREATE TRIGGER research_revision_directory_case_links_insert AFTER INSERT ON directory_case_links
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='internal_directory'; END;
CREATE TRIGGER research_revision_directory_case_links_update AFTER UPDATE ON directory_case_links
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='internal_directory'; END;
CREATE TRIGGER research_revision_directory_case_links_delete AFTER DELETE ON directory_case_links
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='internal_directory'; END;
CREATE TRIGGER research_revision_index_documents_insert AFTER INSERT ON index_documents
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='public_index'; END;
CREATE TRIGGER research_revision_index_documents_update AFTER UPDATE ON index_documents
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='public_index'; END;
CREATE TRIGGER research_revision_index_documents_delete AFTER DELETE ON index_documents
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='public_index'; END;
CREATE TRIGGER research_revision_index_sources_insert AFTER INSERT ON index_sources
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='public_index'; END;
CREATE TRIGGER research_revision_index_sources_update AFTER UPDATE ON index_sources
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='public_index'; END;
CREATE TRIGGER research_revision_index_sources_delete AFTER DELETE ON index_sources
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='public_index'; END;
CREATE TRIGGER research_revision_principals_insert AFTER INSERT ON principals
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='access'; END;
CREATE TRIGGER research_revision_principals_update AFTER UPDATE ON principals WHEN OLD.status IS NOT NEW.status OR OLD.issuer IS NOT NEW.issuer OR OLD.subject IS NOT NEW.subject
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='access'; END;
CREATE TRIGGER research_revision_principals_delete AFTER DELETE ON principals
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='access'; END;
CREATE TRIGGER research_revision_workspace_roles_insert AFTER INSERT ON workspace_roles
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='access'; END;
CREATE TRIGGER research_revision_workspace_roles_update AFTER UPDATE ON workspace_roles
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='access'; END;
CREATE TRIGGER research_revision_workspace_roles_delete AFTER DELETE ON workspace_roles
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='access'; END;
CREATE TRIGGER research_revision_case_access_insert AFTER INSERT ON case_access
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='access'; END;
CREATE TRIGGER research_revision_case_access_update AFTER UPDATE ON case_access
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='access'; END;
CREATE TRIGGER research_revision_case_access_delete AFTER DELETE ON case_access
BEGIN UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='access'; END;
