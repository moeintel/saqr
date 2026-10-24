"""Local process ownership. Time and PID reuse never prove interruption."""
import fcntl
import os
from pathlib import Path
import re
import stat
from threading import Lock
from uuid import uuid4

from saqr.model_service.receipts import AccountingUnavailable


# Only OS resources live here; providers, cases and their state are not cached.
_owners = {}
_registry_lock = Lock()


def _sync(path):
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def owner_path(database_path, owner_id):
    if not isinstance(owner_id, str) or not re.fullmatch(r'exec_[0-9a-f]{32}', owner_id):
        raise AccountingUnavailable('Invalid execution ownership proof')
    return Path(database_path).resolve().parent / 'model-usage-receipts' / 'owners' / (owner_id + '.lock')


def execution_owner(database_path):
    """Keep one lock per database until this process exits, including validation."""
    key = (os.getpid(), str(Path(database_path).resolve()))
    with _registry_lock:
        if key in _owners:
            owner_id, fd, path = _owners[key]
            try:
                original, current = os.fstat(fd), path.stat()
                if (original.st_dev, original.st_ino) != (current.st_dev, current.st_ino):
                    raise OSError('Execution ownership file changed')
            except OSError as exc:
                raise AccountingUnavailable('Execution ownership proof is unavailable') from exc
            return owner_id
        owner_id = 'exec_' + uuid4().hex
        path = owner_path(database_path, owner_id)
        path.parent.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        path.parent.mkdir(mode=0o700, exist_ok=True)
        _sync(path.parent.parent.parent)  # Persist model-usage-receipts.
        _sync(path.parent.parent)  # Persist owners/.
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_RDWR, 0o600)
        try:
            os.set_inheritable(fd, False)
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            os.fsync(fd)
            _sync(path.parent)
        except BaseException:
            os.close(fd)
            raise
        _owners[key] = (owner_id, fd, path)
        return owner_id


def owner_has_exited(database_path, owner_id):
    """A retained, unlocked owner file proves local exit; missing proof does not."""
    if owner_id is None:
        return False  # Legacy ownership cannot be reconstructed.
    path = owner_path(database_path, owner_id)
    try:
        fd = os.open(path, os.O_RDWR | getattr(os, 'O_NOFOLLOW', 0))
    except OSError as exc:
        raise AccountingUnavailable('Execution ownership proof is unavailable') from exc
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise AccountingUnavailable('Invalid execution ownership proof')
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return False
        return True
    finally:
        os.close(fd)


def ownership_ready(database_path):
    """Read-only readiness check: never create a process identity or lock file."""
    key=(os.getpid(),str(Path(database_path).resolve()))
    with _registry_lock:
        if key not in _owners:return False
        _ident,fd,path=_owners[key]
        try:
            old,current=os.fstat(fd),path.stat()
            return not path.is_symlink() and stat.S_ISREG(current.st_mode) and (old.st_dev,old.st_ino)==(current.st_dev,current.st_ino)
        except OSError:return False


def _close_owners():
    for _, fd, _ in _owners.values():
        os.close(fd)
    _owners.clear()


def _after_fork_child():
    global _registry_lock
    # Close, never unlock: fork inherited the parent's open-file descriptions.
    _close_owners()
    _registry_lock = Lock()


def _before_fork():
    _registry_lock.acquire()


def _after_fork_parent():
    _registry_lock.release()


# Keep ownership until actual OS exit; fork children close inherited FDs above.
os.register_at_fork(before=_before_fork, after_in_parent=_after_fork_parent,
                    after_in_child=_after_fork_child)
