-- Private internal knowledge remains separate from public collection records.
CREATE TABLE directory_records (
 id TEXT PRIMARY KEY,
 kind TEXT NOT NULL CHECK(kind IN ('Suppliers','Evidence','Capabilities','Contacts','Checks','Offers','Delivery','Knowledge')),
 reference TEXT NOT NULL,
 supplier_id TEXT REFERENCES directory_records(id),
 owner_id TEXT NOT NULL REFERENCES principals(id),
 data_label TEXT NOT NULL CHECK(data_label IN ('user_supplied','development_fixture')),
 access_scope TEXT NOT NULL DEFAULT 'Unspecified' CHECK(access_scope IN ('Unspecified','Workspace','Named group','Case only','Restricted')),
 case_id TEXT REFERENCES cases(id),
 source_evidence_id TEXT REFERENCES evidence(id),
 source_quotation_id TEXT REFERENCES quotations(id),
 permission_resolved INTEGER NOT NULL DEFAULT 0 CHECK(permission_resolved IN (0,1)),
 unresolved_json TEXT NOT NULL DEFAULT '[]' CHECK(json_valid(unresolved_json)),
 payload_json TEXT NOT NULL CHECK(json_valid(payload_json)),
 version INTEGER NOT NULL DEFAULT 1 CHECK(version>0),
 archived INTEGER NOT NULL DEFAULT 0 CHECK(archived IN (0,1)),
 created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
 UNIQUE(owner_id,kind,reference,data_label)
);
CREATE INDEX directory_supplier ON directory_records(supplier_id,kind,archived);
CREATE INDEX directory_owner ON directory_records(owner_id,data_label,archived);
CREATE TABLE directory_grants (
 record_id TEXT NOT NULL REFERENCES directory_records(id),
 principal_id TEXT NOT NULL REFERENCES principals(id),
 PRIMARY KEY(record_id,principal_id)
);
CREATE TABLE directory_references (
 record_id TEXT NOT NULL REFERENCES directory_records(id),
 relation TEXT NOT NULL,
 target_id TEXT NOT NULL REFERENCES directory_records(id),
 PRIMARY KEY(record_id,relation)
);
CREATE TABLE directory_versions (
 record_id TEXT NOT NULL REFERENCES directory_records(id), version INTEGER NOT NULL,
 snapshot_json TEXT NOT NULL CHECK(json_valid(snapshot_json)),
 actor_id TEXT NOT NULL REFERENCES principals(id), created_at TEXT NOT NULL,
 PRIMARY KEY(record_id,version)
);
CREATE TABLE directory_case_links (
 directory_supplier_id TEXT NOT NULL REFERENCES directory_records(id),
 case_id TEXT NOT NULL REFERENCES cases(id),
 supplier_id TEXT NOT NULL REFERENCES suppliers(id),
 actor_id TEXT NOT NULL REFERENCES principals(id),
 directory_version INTEGER NOT NULL, created_at TEXT NOT NULL,
 PRIMARY KEY(directory_supplier_id,case_id), UNIQUE(case_id,supplier_id)
);
CREATE VIRTUAL TABLE directory_passages USING fts5(record_id UNINDEXED,locator UNINDEXED,passage,tokenize='unicode61');
CREATE TRIGGER directory_supplier_guard_insert BEFORE INSERT ON directory_records
 WHEN NEW.supplier_id IS NOT NULL
 BEGIN
 SELECT CASE WHEN NOT EXISTS(SELECT 1 FROM directory_records p WHERE p.id=NEW.supplier_id AND p.kind='Suppliers' AND p.data_label=NEW.data_label)
 THEN RAISE(ABORT,'Directory supplier or data class does not match') END;
 END;
CREATE TRIGGER directory_supplier_guard_update BEFORE UPDATE OF supplier_id,data_label,kind ON directory_records
 WHEN NEW.supplier_id IS NOT NULL
 BEGIN
 SELECT CASE WHEN NOT EXISTS(SELECT 1 FROM directory_records p WHERE p.id=NEW.supplier_id AND p.kind='Suppliers' AND p.data_label=NEW.data_label)
 THEN RAISE(ABORT,'Directory supplier or data class does not match') END;
 END;
