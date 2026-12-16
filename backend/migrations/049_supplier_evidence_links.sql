-- A source attachment precedes any human review. Reviews never change its record.
CREATE TABLE supplier_evidence_links (
    id TEXT PRIMARY KEY,
    case_id TEXT NOT NULL REFERENCES cases(id),
    supplier_id TEXT NOT NULL REFERENCES suppliers(id),
    requirement_version INTEGER NOT NULL CHECK (requirement_version >= 1),
    claim_key TEXT NOT NULL,
    source_evidence_id TEXT NOT NULL REFERENCES evidence(id),
    source_version INTEGER NOT NULL,
    source_digest TEXT NOT NULL,
    origin_json TEXT NOT NULL,
    fact_evidence_id TEXT REFERENCES evidence(id),
    lead_evidence_id TEXT REFERENCES evidence(id),
    subject_json TEXT NOT NULL,
    previous_link_id TEXT REFERENCES supplier_evidence_links(id),
    operation_digest TEXT NOT NULL UNIQUE,
    reviewed_by TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    CHECK(fact_evidence_id IS NULL OR fact_evidence_id != source_evidence_id)
);
CREATE INDEX supplier_evidence_case ON supplier_evidence_links(case_id,supplier_id);
CREATE UNIQUE INDEX supplier_attachment ON supplier_evidence_links(case_id,source_evidence_id)
    WHERE fact_evidence_id IS NULL;
CREATE INDEX supplier_origin_identity ON supplier_evidence_links(case_id,supplier_id,claim_key,source_digest);
CREATE TRIGGER preserve_supplier_link BEFORE UPDATE ON supplier_evidence_links
BEGIN SELECT RAISE(ABORT,'Supplier evidence links are append-only'); END;
CREATE TRIGGER retain_supplier_link BEFORE DELETE ON supplier_evidence_links
BEGIN SELECT RAISE(ABORT,'Supplier evidence links are append-only'); END;
