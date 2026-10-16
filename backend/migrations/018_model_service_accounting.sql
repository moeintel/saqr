ALTER TABLE model_calls ADD COLUMN accounting_version INTEGER NOT NULL DEFAULT 1;
ALTER TABLE model_calls ADD COLUMN request_fingerprint TEXT;
ALTER TABLE model_calls ADD COLUMN provider_request_id TEXT;
ALTER TABLE model_calls ADD COLUMN provider_response_id TEXT;
ALTER TABLE model_calls ADD COLUMN http_status INTEGER;
ALTER TABLE model_calls ADD COLUMN provider_outcome TEXT;
ALTER TABLE model_calls ADD COLUMN usage_receipt_sha256 TEXT;
