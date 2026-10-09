ALTER TABLE unresolved_questions ADD COLUMN answer TEXT;
ALTER TABLE unresolved_questions ADD COLUMN answered_requirement_version INTEGER;

-- Recover earlier buyer answers without changing approved requirements.
UPDATE unresolved_questions SET answer=(
    SELECT json_extract(a.detail_json, '$.answer') FROM audit_log a
    WHERE a.case_id=unresolved_questions.case_id AND a.event_type='question_resolved'
      AND json_extract(a.detail_json, '$.question_id')=unresolved_questions.id
    ORDER BY a.rowid DESC LIMIT 1
) WHERE status='resolved';

ALTER TABLE suppliers ADD COLUMN qualification_fingerprint TEXT;
ALTER TABLE suppliers ADD COLUMN qualification_gates_json TEXT NOT NULL DEFAULT '[]';
ALTER TABLE suppliers ADD COLUMN qualification_checked_at TEXT;
