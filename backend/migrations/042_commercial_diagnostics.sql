-- Optional, case-private review evidence. Accounting receipts remain metadata-only.
ALTER TABLE agent_analysis_requests ADD COLUMN diagnostic_json TEXT;
