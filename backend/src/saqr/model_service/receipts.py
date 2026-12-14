"""Private metadata-only receipts; replay repairs accounting, never model work."""
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

from saqr.storage.database import json_text, utc_now
from saqr.storage.model_usage import usage_fields


class AccountingUnavailable(RuntimeError):
    """Do not send more model work while durable accounting is unavailable."""


class UsageReceipts:
    def __init__(self, repository):
        self.repository = repository
        self.path = repository.database.path.parent / 'model-usage-receipts'

    @contextmanager
    def locked(self):
        self.path.mkdir(mode=0o700, parents=True, exist_ok=True)
        # Persist the directory's entry before any provider send can rely on it.
        # Sync even if another process just created it but has not synced yet.
        parent_fd = os.open(self.path.parent, os.O_RDONLY)
        try:
            os.fsync(parent_fd)
        finally:
            os.close(parent_fd)
        fd = os.open(self.path / '.lock', os.O_CREAT | os.O_RDWR, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)

    def _sync_directory(self):
        fd = os.open(self.path, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

    def _atomic_write(self, target, data):
        fd, name = tempfile.mkstemp(prefix='.receipt-', dir=self.path)
        try:
            with os.fdopen(fd, 'wb') as output:
                output.write(data)
                output.flush()
                os.fsync(output.fileno())
            os.replace(name, target)
            self._sync_directory()
        finally:
            if os.path.exists(name):
                os.unlink(name)

    def block(self):
        with self.locked():
            self._atomic_write(self.path / '.blocked', b'Accounting requires review.\n')

    @staticmethod
    def normalized(data):
        fields = usage_fields(data)
        # Deliberately exclude prompt, answer, URL, reasoning text and error prose.
        for key in ('provider', 'model_id', 'model_version', 'provider_request_id',
                    'provider_response_id', 'finish_reason', 'provider_outcome', 'cost'):
            value = data.get(key)
            fields[key] = value[:256] if isinstance(value, str) else None
        for key in ('latency_ms', 'http_status'):
            value = data.get(key)
            fields[key] = value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else None
        return fields

    def save(self, attempt_id, fingerprint, data, *, failed=False):
        if not re.fullmatch(r'model_[a-zA-Z0-9_]+', attempt_id):
            raise AccountingUnavailable('Invalid receipt attempt identity')
        receipt = dict(version=1, attempt_id=attempt_id, request_fingerprint=fingerprint,
                       observed_at=utc_now(), status='failed' if failed else 'returned',
                       fields=self.normalized(data))
        raw = json_text(receipt).encode()
        digest = hashlib.sha256(raw).hexdigest()
        with self.locked():
            target = self.path / (attempt_id + '.json')
            if target.exists() and target.read_bytes() != raw:
                raise AccountingUnavailable('Conflicting usage receipt')
            if not target.exists():
                self._atomic_write(target, raw)
        return receipt, digest

    def chat_auth_rejection(self, con, operation, *, expected_digest=None):
        """Verify a pre-case OpenAI rejection without settling usage or replaying a receipt."""
        from saqr.model_service.providers.openai import MODEL_IDS
        from saqr.workflows.specialist_chat import EVENT, PROMPT_VERSION

        attempt = operation['attempt_id']
        if (operation['case_id'] is not None or operation['kind'] != 'model'
                or operation['job_table'] or operation['job_id'] or not operation['owner_id']
                or operation['actual_units'] is not None or not re.fullmatch(r'model_[0-9a-f]{16}', attempt or '')):
            return False
        # The generic adapter also records openai_compatible. Only the direct
        # OpenAI adapter prepares a native client request ID before sending.
        call = con.execute("""SELECT m.* FROM model_calls m
            JOIN audit_log a ON a.case_id IS NULL AND a.actor=m.requested_by
                AND a.event_type='model_request_identity_prepared'
                AND json_extract(a.detail_json,'$.attempt_id')=m.id
                AND json_extract(a.detail_json,'$.client_request_id')=m.id
                AND json_extract(a.detail_json,'$.request_fingerprint')=m.request_fingerprint
            JOIN audit_log approval ON approval.case_id IS NULL AND approval.actor=m.requested_by
                AND approval.event_type=? AND json_extract(approval.detail_json,'$.operation')=m.operation_key
            JOIN specialist_conversations c ON c.id=json_extract(approval.detail_json,'$.conversation_id')
                AND c.owner_id=m.requested_by AND c.capability=m.capability AND c.case_id IS NULL
            JOIN specialist_chat_turns t ON t.conversation_id=c.id AND t.case_context_id IS NULL
                AND 'specialist-message-'||t.request_key=m.operation_key AND t.status IN ('failed','pending')
            WHERE m.id=? AND m.case_id IS NULL AND m.origin='case_assistance' AND m.accounting_version=2
                AND m.scope_key='owner:'||m.requested_by AND m.requested_by=? AND m.execution_owner_id=?
                AND 'intake:'||m.operation_key=? AND m.task='agent_conversation' AND m.prompt_version=?
                AND m.provider='openai_compatible' AND m.dispatch_state='attempted' AND m.status='failed'
                AND m.provider_outcome='http_error' AND m.http_status=401 AND length(m.provider_request_id)>0
                AND m.error='model_request_failed' AND m.interrupted_at IS NULL AND m.finished_at IS NOT NULL
                AND m.finish_reason IS NULL AND m.provider_response_id IS NULL AND m.budget_reservation_id IS NULL
                AND m.usage_state='unknown' AND m.cost IS NULL AND m.input_units IS NULL AND m.output_units IS NULL
            LIMIT 2""", (EVENT, attempt, operation['actor_id'], operation['owner_id'],
                          operation['operation_key'], PROMPT_VERSION)).fetchall()
        if len(call) != 1 or call[0]['model_id'] not in MODEL_IDS:
            return False
        row = call[0]
        if expected_digest is not None and row['usage_receipt_sha256'] != expected_digest:
            return False
        path = self.path / (attempt + '.json')
        try:
            if path.is_symlink() or not path.is_file() or path.stat().st_size > 65536:
                return False
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != row['usage_receipt_sha256']:
                return False
            receipt = json.loads(raw)
        except (OSError, ValueError):
            return False
        return (isinstance(receipt, dict) and receipt.get('version') == 1
                and receipt.get('attempt_id') == attempt and receipt.get('status') == 'failed'
                and receipt.get('request_fingerprint') == row['request_fingerprint']
                and receipt.get('fields') == {k: row[k] for k in self.normalized({})})

    def apply(self, receipt, digest):
        if (receipt.get('version') != 1 or receipt.get('status') not in {'returned', 'failed'}
                or not isinstance(receipt.get('fields'), dict)):
            raise AccountingUnavailable('Invalid usage receipt')
        fields = receipt['fields']
        allowed = set(self.normalized({}))
        checked = self.normalized(fields)
        if set(fields) != allowed or any(checked[k] != fields[k] for k in allowed - {'usage_flags_json'}):
            raise AccountingUnavailable('Invalid receipt usage metadata')
        flags = json.loads(fields['usage_flags_json'])
        if not isinstance(flags, list) or any(not isinstance(flag, str) for flag in flags):
            raise AccountingUnavailable('Invalid receipt usage flags')
        with self.repository.database.transaction() as connection:
            row = connection.execute('SELECT * FROM model_calls WHERE id=?', (receipt['attempt_id'],)).fetchone()
            if not row or row['accounting_version'] != 2 or row['request_fingerprint'] != receipt['request_fingerprint']:
                raise AccountingUnavailable('Receipt does not match its admitted attempt')
            if row['usage_receipt_sha256']:
                if row['usage_receipt_sha256'] != digest:
                    raise AccountingUnavailable('Conflicting persisted receipt')
                for key, value in fields.items():
                    stored = json.loads(row[key]) if key=='usage_flags_json' else row[key]
                    observed = json.loads(value) if key=='usage_flags_json' else value
                    if stored != observed:
                        raise AccountingUnavailable('Receipt and persisted usage observation differ')
                return False
            assignments = ','.join(f'{key}=?' for key in fields)
            connection.execute(f'''UPDATE model_calls SET {assignments},usage_receipt_sha256=?,
                status=CASE WHEN status='running' THEN ? ELSE status END,
                finished_at=COALESCE(finished_at,?) WHERE id=?''',
                (*fields.values(), digest, receipt['status'], receipt['observed_at'], receipt['attempt_id']))
        return True

    def recover(self, *, pending_only=False):
        try:
            with self.locked():
                if (self.path / '.blocked').exists():
                    raise AccountingUnavailable('Accounting requires review before further model work')
                recovered = 0
                if pending_only:
                    pending = self.repository.database.fetch_all('''SELECT id FROM model_calls
                        WHERE accounting_version=2 AND usage_receipt_sha256 IS NULL AND interrupted_at IS NULL''')
                    paths = [self.path / (row['id'] + '.json') for row in pending]
                    paths = [path for path in paths if path.exists()]
                else:
                    paths = sorted(self.path.glob('model_*.json'))
                verified_ids = set()
                for path in paths:
                    raw = path.read_bytes()
                    receipt = json.loads(raw)
                    if receipt.get('attempt_id') != path.stem:
                        raise AccountingUnavailable('Receipt filename and attempt differ')
                    recovered += self.apply(receipt, hashlib.sha256(raw).hexdigest())
                    verified_ids.add(receipt['attempt_id'])
                if not pending_only:
                    expected = self.repository.database.fetch_all("SELECT id FROM model_calls WHERE accounting_version=2 AND usage_receipt_sha256 IS NOT NULL")
                    if any(row['id'] not in verified_ids for row in expected):
                        raise AccountingUnavailable('A saved usage receipt is missing from the archive')
                self._recover_applied_briefs()
                from saqr.storage.model_usage import recover_interrupted, recover_pending_work
                recover_interrupted(self.repository)
                missing = self.repository.database.fetch_one('''SELECT COUNT(*) n FROM model_calls
                    WHERE accounting_version=2 AND finished_at IS NOT NULL AND usage_receipt_sha256 IS NULL AND interrupted_at IS NULL
                    AND dispatch_state NOT IN ('local','not_sent')''')['n']
                if missing:
                    raise AccountingUnavailable('A completed attempt lacks its durable usage receipt')
                recover_pending_work(self.repository)
                return recovered
        except Exception as exc:
            # Persist the same blocking state for an explicit audit and other processes.
            try:
                self.block()
            except Exception as marker_error:
                raise AccountingUnavailable('Accounting audit and blocking-marker storage failed') from marker_error
            if isinstance(exc, AccountingUnavailable):
                raise
            raise AccountingUnavailable('Usage accounting recovery failed; review required') from exc

    def _recover_applied_briefs(self):
        """Correct old missing acknowledgements, with original receipts and exit proof.

        The receipt lock is held. Ordinary recovery reads no extra receipt unless
        a completed Brief has exact native application evidence and an exited owner.
        """
        from saqr.model_service.lifecycle import owner_has_exited
        from saqr.storage.model_usage import brief_completion_proof
        db = self.repository.database
        if not db.fetch_one("SELECT name FROM sqlite_master WHERE type='table' AND name='sourcing_preparations'"):
            return  # Existing predecessor-schema accounting remains compatible.
        candidates = db.fetch_all("""SELECT * FROM model_calls WHERE status IN ('returned','interrupted')
            AND origin='case_assistance' AND task='intake'
            AND (error IS NULL OR (status='interrupted' AND error='interrupted'))""")
        for row in candidates:
            if not self.repository.allows_case(row['case_id']):
                continue
            with db.read_snapshot() as con:
                proof = brief_completion_proof(con, row)
            if not proof or not owner_has_exited(db.path, row['execution_owner_id']):
                continue
            if not re.fullmatch(r'model_[a-zA-Z0-9_]+', row['id']):
                raise AccountingUnavailable('Invalid preparation attempt identity')
            path = self.path / (row['id'] + '.json')
            raw = path.read_bytes()
            receipt, digest = json.loads(raw), hashlib.sha256(raw).hexdigest()
            if (receipt.get('attempt_id') != row['id'] or receipt.get('status') != 'returned'
                    or digest != row['usage_receipt_sha256']):
                raise AccountingUnavailable('Completed preparation lacks its original returned receipt')
            self.apply(receipt, digest)  # Full original metadata/fingerprint verification; no usage rewrite.
            with db.transaction() as con:
                current = dict(con.execute('SELECT * FROM model_calls WHERE id=?', (row['id'],)).fetchone())
                if (current['status'] not in {'returned', 'interrupted'} or current['error'] not in (None, 'interrupted')
                        or not brief_completion_proof(con, current)):
                    continue
                if (current['usage_receipt_sha256'] != digest or current['request_fingerprint'] != receipt['request_fingerprint']
                        or not owner_has_exited(db.path, current['execution_owner_id'])):
                    raise AccountingUnavailable('Preparation recovery basis changed')
                con.execute("UPDATE model_calls SET status='succeeded',error=NULL WHERE id=?", (row['id'],))
                self.repository._audit(con, row['case_id'], 'Model Service', 'brief_model_outcome_recovered',
                    dict(attempt_id=row['id'], **proof, previous_status=current['status'], previous_error=current['error'],
                         previous_interrupted_at=current['interrupted_at'], status='succeeded',
                         basis='saved_preparation_and_verified_receipt', execution_owner_id=current['execution_owner_id']))
