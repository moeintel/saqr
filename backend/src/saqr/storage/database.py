"""Small explicit SQLite boundary for durable Saqr state."""

from __future__ import annotations

import json
import hashlib
import sqlite3
from contextlib import contextmanager, closing
from contextvars import ContextVar
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Iterator, Sequence

from saqr.storage.token_counts import ExactTokenSum


def utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def json_text(value: Any) -> str:
    return json.dumps(value, separators=(",", ":"), sort_keys=True)


def json_digest(value: Any) -> str:
    return hashlib.sha256(json_text(value).encode()).hexdigest()


def read_json(value: str | None, default: Any = None) -> Any:
    if value is None:
        return default
    return json.loads(value)


class Database:
    """Own database connections, transactions and schema migration."""

    def __init__(self, path: str | Path, migrations_path: str | Path | None = None) -> None:
        if sqlite3.sqlite_version_info < (3, 51, 3):
            raise RuntimeError("Saqr requires the validated SQLite runtime (3.51.3 or newer)")
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.migrations_path = Path(migrations_path) if migrations_path else Path(__file__).parents[3] / "migrations"
        self._read_connection: ContextVar[sqlite3.Connection | None] = ContextVar(
            f"saqr_read_connection_{id(self)}", default=None
        )

    def connect(self, *, timeout: float = 10) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=timeout, check_same_thread=False)
        connection.row_factory = sqlite3.Row
        connection.create_aggregate("exact_token_sum", -1, ExactTokenSum)
        connection.execute("PRAGMA synchronous = FULL")
        connection.execute(f"PRAGMA busy_timeout = {max(0, int(timeout * 1000))}")
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            connection.execute("PRAGMA journal_mode = WAL")
        except sqlite3.OperationalError as exc:
            # Another startup can be setting this persistent database mode.
            # Transaction acquisition still waits and serializes the writes.
            if exc.sqlite_errorcode != sqlite3.SQLITE_BUSY:
                connection.close()
                raise
        return connection

    @contextmanager
    def transaction(self, *, timeout: float = 10) -> Iterator[sqlite3.Connection]:
        connection = self.connect(timeout=timeout)
        try:
            connection.execute("BEGIN IMMEDIATE")
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @contextmanager
    def bind_reads(self, connection: sqlite3.Connection) -> Iterator[sqlite3.Connection]:
        """Borrow a caller-owned transaction for native reads, without owning it."""
        token = self._read_connection.set(connection)
        try:
            yield connection
        finally:
            self._read_connection.reset(token)

    @contextmanager
    def read_snapshot(self, *, fresh: bool = False, timeout: float = 10) -> Iterator[sqlite3.Connection]:
        """Keep one consistent SQLite snapshot across a portfolio response."""
        existing = self._read_connection.get()
        if existing is not None and not fresh:
            yield existing
            return
        connection = self.connect(timeout=timeout)
        token = self._read_connection.set(connection)
        try:
            connection.execute("BEGIN")
            yield connection
        finally:
            connection.rollback()
            self._read_connection.reset(token)
            connection.close()

    def migrate(self) -> None:
        with closing(self.connect()) as connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS schema_migrations (version TEXT PRIMARY KEY, applied_at TEXT NOT NULL)"
            )
            connection.commit()
        with self.transaction() as connection:
            applied = {row[0] for row in connection.execute("SELECT version FROM schema_migrations")}
            for migration in sorted(self.migrations_path.glob("*.sql")):
                version = migration.stem
                if version in applied:
                    continue
                # Keep the write lock through schema changes and their markers.
                # executescript would release it before starting its script.
                has_quote_link = version == "008_analysis_quotation_link" and any(
                    row[1] == "quotation_id" for row in connection.execute("PRAGMA table_info(agent_analyses)")
                )
                if not has_quote_link:
                    statement = ""
                    for part in migration.read_text(encoding="utf-8").split(";"):
                        statement += part + ";"
                        if sqlite3.complete_statement(statement):
                            connection.execute(statement)
                            statement = ""
                    if statement.strip():
                        connection.execute(statement)
                if version=='029_saved_case_retrieval':
                    from saqr.storage.directory import InternalDirectory
                    InternalDirectory(self,None).rebuild_search_projection(connection=connection)
                connection.execute("INSERT INTO schema_migrations(version,applied_at) VALUES (?,?)", (version, utc_now()))

    def execute(self, sql: str, parameters: Sequence[Any] = ()) -> None:
        with self.transaction() as connection:
            connection.execute(sql, parameters)

    def fetch_one(self, sql: str, parameters: Sequence[Any] = ()) -> dict[str, Any] | None:
        active = self._read_connection.get()
        if active is not None:
            row = active.execute(sql, parameters).fetchone()
            return dict(row) if row else None
        with closing(self.connect()) as connection:
            row = connection.execute(sql, parameters).fetchone()
        return dict(row) if row else None

    def fetch_all(self, sql: str, parameters: Sequence[Any] = ()) -> list[dict[str, Any]]:
        active = self._read_connection.get()
        if active is not None:
            rows = active.execute(sql, parameters).fetchall()
            return [dict(row) for row in rows]
        with closing(self.connect()) as connection:
            rows = connection.execute(sql, parameters).fetchall()
        return [dict(row) for row in rows]
