-- Early installations applied 007 before this link was added to its table.
-- The migration runner checks the column under its transaction lock.
ALTER TABLE agent_analyses ADD COLUMN quotation_id TEXT REFERENCES quotations(id);
