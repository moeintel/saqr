-- Four role owners with immutable historical attribution and explicit capabilities.
-- Apply through Database.migrate, after every enabled writer is drained and stopped.
-- No PRAGMA change, explicit BEGIN/COMMIT, old-row identity rewrite or queue mutation.
CREATE TABLE agent_conversations_next (
 id TEXT PRIMARY KEY,
 case_id TEXT NOT NULL REFERENCES cases(id),
 agent TEXT NOT NULL,
 request_key TEXT NOT NULL,
 message TEXT NOT NULL,
 reply TEXT NOT NULL DEFAULT '',
 source_ids_json TEXT NOT NULL DEFAULT '[]',
 model_json TEXT NOT NULL DEFAULT '{}',
 context_fingerprint TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('pending','succeeded','failed')),
 error TEXT,
 created_at TEXT NOT NULL,
 supplier_id TEXT REFERENCES suppliers(id),
 role_contract_version INTEGER NOT NULL DEFAULT 2 CHECK(role_contract_version IN (1,2)),
 capability TEXT,
 CHECK((role_contract_version=1 AND capability IS NULL AND agent IN ('brief','qualification','outreach','comparison'))
       OR (role_contract_version=2 AND (CASE WHEN agent='lead' AND capability IN ('brief') THEN 1 WHEN agent='supplier_intelligence' AND capability IN ('qualification') THEN 1 WHEN agent='commercial_intelligence' AND capability IN ('comparison') THEN 1 WHEN agent='supplier_engagement' AND capability IN ('outreach') THEN 1 ELSE 0 END = 1)))
);
-- rowid is intentional: current conversation readers ORDER BY rowid.
INSERT INTO agent_conversations_next(rowid,id,case_id,agent,request_key,message,reply,source_ids_json,model_json,
 context_fingerprint,status,error,created_at,supplier_id,role_contract_version,capability)
 SELECT rowid,id,case_id,agent,request_key,message,reply,source_ids_json,model_json,
 context_fingerprint,status,error,created_at,supplier_id,1,NULL FROM agent_conversations ORDER BY rowid;
DROP TABLE agent_conversations;
ALTER TABLE agent_conversations_next RENAME TO agent_conversations;
CREATE UNIQUE INDEX conversation_request_identity ON agent_conversations
 (case_id,CASE WHEN role_contract_version=1 THEN agent ELSE capability END,request_key);
CREATE INDEX conversation_pending ON agent_conversations
 (case_id,CASE WHEN role_contract_version=1 THEN agent ELSE capability END,id) WHERE status='pending';

ALTER TABLE model_calls ADD COLUMN role_contract_version INTEGER NOT NULL DEFAULT 1 CHECK(role_contract_version IN (1,2));
ALTER TABLE model_calls ADD COLUMN capability TEXT;

ALTER TABLE documents ADD COLUMN role_contract_version INTEGER NOT NULL DEFAULT 1 CHECK(role_contract_version IN (1,2));
ALTER TABLE documents ADD COLUMN capability TEXT;

ALTER TABLE agent_analyses ADD COLUMN role_contract_version INTEGER NOT NULL DEFAULT 1 CHECK(role_contract_version IN (1,2));
ALTER TABLE agent_analyses ADD COLUMN capability TEXT;

-- All application writers must explicitly use v2 after cutover.
CREATE TRIGGER agent_conversations_role_insert BEFORE INSERT ON agent_conversations
WHEN NEW.role_contract_version<>2 OR NOT (CASE WHEN NEW.agent='lead' AND NEW.capability IN ('brief') THEN 1 WHEN NEW.agent='supplier_intelligence' AND NEW.capability IN ('qualification') THEN 1 WHEN NEW.agent='commercial_intelligence' AND NEW.capability IN ('comparison') THEN 1 WHEN NEW.agent='supplier_engagement' AND NEW.capability IN ('outreach') THEN 1 ELSE 0 END = 1)
BEGIN SELECT RAISE(ABORT,'Current writes require a valid v2 role and capability'); END;
-- Late recovery may update outcome fields, but never rewrite identity.
CREATE TRIGGER agent_conversations_role_identity BEFORE UPDATE OF agent,capability,role_contract_version ON agent_conversations
WHEN NEW.agent IS NOT OLD.agent OR NEW.capability IS NOT OLD.capability
 OR NEW.role_contract_version IS NOT OLD.role_contract_version
BEGIN SELECT RAISE(ABORT,'Recorded role identity is immutable'); END;

-- All application writers must explicitly use v2 after cutover.
CREATE TRIGGER model_calls_role_insert BEFORE INSERT ON model_calls
WHEN NEW.role_contract_version<>2 OR NOT (CASE WHEN NEW.agent IS NULL AND NEW.capability IS NULL THEN 1 WHEN NEW.agent='lead' AND NEW.capability IN ('brief','coordination') THEN 1 WHEN NEW.agent='supplier_intelligence' AND NEW.capability IN ('research','qualification') THEN 1 WHEN NEW.agent='commercial_intelligence' AND NEW.capability IN ('comparison') THEN 1 WHEN NEW.agent='supplier_engagement' AND NEW.capability IN ('outreach') THEN 1 ELSE 0 END = 1)
BEGIN SELECT RAISE(ABORT,'Current writes require a valid v2 role and capability'); END;
-- Late recovery may update outcome fields, but never rewrite identity.
CREATE TRIGGER model_calls_role_identity BEFORE UPDATE OF agent,capability,role_contract_version ON model_calls
WHEN NEW.agent IS NOT OLD.agent OR NEW.capability IS NOT OLD.capability
 OR NEW.role_contract_version IS NOT OLD.role_contract_version
BEGIN SELECT RAISE(ABORT,'Recorded role identity is immutable'); END;

-- All application writers must explicitly use v2 after cutover.
CREATE TRIGGER documents_role_insert BEFORE INSERT ON documents
WHEN NEW.role_contract_version<>2 OR NOT (CASE WHEN NEW.agent IS NULL AND NEW.capability IS NULL THEN 1 WHEN NEW.agent='lead' AND NEW.capability IN ('brief','coordination') THEN 1 WHEN NEW.agent='supplier_intelligence' AND NEW.capability IN ('research','qualification') THEN 1 WHEN NEW.agent='commercial_intelligence' AND NEW.capability IN ('comparison') THEN 1 WHEN NEW.agent='supplier_engagement' AND NEW.capability IN ('outreach') THEN 1 ELSE 0 END = 1)
BEGIN SELECT RAISE(ABORT,'Current writes require a valid v2 role and capability'); END;
-- Late recovery may update outcome fields, but never rewrite identity.
CREATE TRIGGER documents_role_identity BEFORE UPDATE OF agent,capability,role_contract_version ON documents
WHEN NEW.agent IS NOT OLD.agent OR NEW.capability IS NOT OLD.capability
 OR NEW.role_contract_version IS NOT OLD.role_contract_version
BEGIN SELECT RAISE(ABORT,'Recorded role identity is immutable'); END;

-- All application writers must explicitly use v2 after cutover.
CREATE TRIGGER agent_analyses_role_insert BEFORE INSERT ON agent_analyses
WHEN NEW.role_contract_version<>2 OR NOT (CASE WHEN NEW.agent='lead' AND NEW.capability IN ('brief','coordination') THEN 1 WHEN NEW.agent='supplier_intelligence' AND NEW.capability IN ('research','qualification') THEN 1 WHEN NEW.agent='commercial_intelligence' AND NEW.capability IN ('comparison') THEN 1 WHEN NEW.agent='supplier_engagement' AND NEW.capability IN ('outreach') THEN 1 ELSE 0 END = 1)
BEGIN SELECT RAISE(ABORT,'Current writes require a valid v2 role and capability'); END;
-- Late recovery may update outcome fields, but never rewrite identity.
CREATE TRIGGER agent_analyses_role_identity BEFORE UPDATE OF agent,capability,role_contract_version ON agent_analyses
WHEN NEW.agent IS NOT OLD.agent OR NEW.capability IS NOT OLD.capability
 OR NEW.role_contract_version IS NOT OLD.role_contract_version
BEGIN SELECT RAISE(ABORT,'Recorded role identity is immutable'); END;
