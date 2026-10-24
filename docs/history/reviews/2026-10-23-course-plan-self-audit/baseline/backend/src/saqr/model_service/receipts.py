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
