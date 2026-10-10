ALTER TABLE agent_conversations ADD COLUMN supplier_id TEXT REFERENCES suppliers(id);
