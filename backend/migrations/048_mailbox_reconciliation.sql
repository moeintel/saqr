ALTER TABLE mailbox_operations ADD COLUMN resolution_operation_id TEXT REFERENCES mailbox_operations(id);
CREATE UNIQUE INDEX mailbox_explicit_recovery_key ON mailbox_operations(run_id,json_extract(request_json,'$.approved_inputs.request_key')) WHERE kind='reconcile';
CREATE TRIGGER mailbox_resolution_sealed BEFORE UPDATE OF resolution_operation_id ON mailbox_operations
WHEN OLD.resolution_operation_id IS NOT NULL OR NEW.resolution_operation_id IS NULL
BEGIN SELECT RAISE(ABORT,'An original mail resolution is immutable'); END;
CREATE TRIGGER mailbox_resolution_proof BEFORE UPDATE OF resolution_operation_id ON mailbox_operations
WHEN NEW.resolution_operation_id IS NOT NULL AND (OLD.kind!='send' OR NOT EXISTS (
 SELECT 1 FROM mailbox_operations r WHERE r.id=NEW.resolution_operation_id
 AND r.kind='reconcile' AND r.status='completed' AND r.run_id=OLD.run_id AND r.outbox_id=OLD.outbox_id
 AND json_extract(r.request_json,'$.original_operation_id')=OLD.id
 AND json_extract(r.receipt_json,'$.status')='sent'
 AND json_extract(r.receipt_json,'$.matching_copies')=1
 AND json_extract(r.receipt_json,'$.wire_sha256')=json_extract(r.request_json,'$.expected_wire_sha256')
 AND json_extract(r.receipt_json,'$.provider_id')=json_extract(r.request_json,'$.expected_message_id')
))
BEGIN SELECT RAISE(ABORT,'Mail resolution needs its exact completed native source proof'); END;
