ALTER TABLE model_calls ADD COLUMN execution_owner_id TEXT;
ALTER TABLE model_calls ADD COLUMN interrupted_at TEXT CHECK(
    interrupted_at IS NULL OR (execution_owner_id IS NOT NULL AND (
        usage_receipt_sha256 IS NOT NULL OR (
            status='interrupted' AND usage_state='unknown'
            AND input_units IS NULL AND output_units IS NULL
            AND reasoning_units IS NULL AND cached_input_units IS NULL AND provider_total_units IS NULL
            AND http_status IS NULL AND provider_request_id IS NULL AND provider_response_id IS NULL
            AND provider_outcome IS NULL AND model_version IS NULL AND cost IS NULL
            AND latency_ms IS NULL AND finish_reason IS NULL
        )
    ))
);

CREATE INDEX model_usage_receipt_pending ON model_calls(id)
WHERE accounting_version=2 AND usage_receipt_sha256 IS NULL AND interrupted_at IS NULL;
CREATE INDEX model_usage_unfinished ON model_calls(execution_owner_id,id)
WHERE status IN ('running','returned');
CREATE INDEX conversation_pending ON agent_conversations(case_id,agent,id)
WHERE status='pending';
CREATE INDEX draft_generating ON generation_drafts(case_id,id)
WHERE status='generating';
