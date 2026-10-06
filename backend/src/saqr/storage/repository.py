"""Persist and reconstruct sourcing cases without hiding business queries."""

from __future__ import annotations

import re
from typing import Any
from uuid import uuid4

from saqr.storage.database import Database, json_text, read_json, utc_now


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:16]}"


def normalize_identity(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


class CaseRepository:
    """Business-shaped persistence methods used by API, workflow and worker."""

    def __init__(self, database: Database) -> None:
        self.database = database

    def create_case(
        self,
        *,
        title: str,
        description: str,
        category: str,
        jurisdiction: str,
        language: str,
        mandate: dict[str, Any],
        completion: dict[str, Any],
        requirements: list[dict[str, Any]],
        unresolved: list[str],
        data_label: str = "user_supplied",
    ) -> str:
        case_id = new_id("case")
        now = utc_now()
        requirement_id = new_id("req")
        with self.database.transaction() as connection:
            connection.execute(
                """
                INSERT INTO cases(
                    id,title,description,category,jurisdiction,language,status,phase,data_label,
                    mandate_json,completion_json,active_requirement_version,created_at,updated_at
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    case_id,
                    title,
                    description,
                    category,
                    jurisdiction,
                    language,
                    "active",
                    "brief",
                    data_label,
                    json_text(mandate),
                    json_text(completion),
                    1,
                    now,
                    now,
                ),
            )
            connection.execute(
                """
                INSERT INTO requirement_versions(
                    id,case_id,version,requirements_json,unresolved_json,created_by,created_at
                ) VALUES (?,?,?,?,?,?,?)
                """,
                (requirement_id, case_id, 1, json_text(requirements), json_text(unresolved), "buyer", now),
            )
            for question in unresolved:
                connection.execute(
                    """INSERT INTO unresolved_questions(
                        id,case_id,question,materiality,status,created_at
                    ) VALUES (?,?,?,?,?,?)""",
                    (new_id("question"), case_id, question, "material", "open", now),
                )
            self._audit(connection, case_id, "buyer", "case_created", {"data_label": data_label})
        return case_id

    def list_cases(self) -> list[dict[str, Any]]:
        rows = self.database.fetch_all(
            """
            SELECT c.*,
                   (SELECT COUNT(*) FROM suppliers s WHERE s.case_id=c.id) AS supplier_count,
                   (SELECT COUNT(*) FROM unresolved_questions q WHERE q.case_id=c.id AND q.status='open') AS open_question_count
            FROM cases c ORDER BY c.updated_at DESC
            """
        )
        return [self._decode_case(row) for row in rows]

    def get_case(self, case_id: str) -> dict[str, Any] | None:
        row = self.database.fetch_one("SELECT * FROM cases WHERE id=?", (case_id,))
        return self._decode_case(row) if row else None

    def require_case(self, case_id: str) -> dict[str, Any]:
        case = self.get_case(case_id)
        if not case:
            raise KeyError(f"Case {case_id} was not found")
        return case

    def get_case_view(self, case_id: str) -> dict[str, Any]:
        case = self.require_case(case_id)
        case["requirement_versions"] = self.requirement_versions(case_id)
        case["requirements"] = case["requirement_versions"][-1] if case["requirement_versions"] else None
        case["suppliers"] = self.suppliers(case_id)
        case["evidence"] = self.evidence(case_id)
        case["quotations"] = self.quotations(case_id)
        case["conditions"] = self.database.fetch_all(
            "SELECT * FROM commercial_conditions WHERE case_id=? ORDER BY created_at", (case_id,)
        )
        case["messages"] = self.database.fetch_all(
            "SELECT * FROM messages WHERE case_id=? ORDER BY created_at", (case_id,)
        )
        case["questions"] = self.database.fetch_all(
            "SELECT * FROM unresolved_questions WHERE case_id=? ORDER BY created_at", (case_id,)
        )
        case["actions"] = [self._decode_json_fields(row, "input_json", "output_json") for row in self.database.fetch_all(
            "SELECT * FROM actions WHERE case_id=? ORDER BY created_at DESC", (case_id,)
        )]
        case["interventions"] = [self._decode_json_fields(row, "assessment_json", "result_json") for row in self.database.fetch_all(
            "SELECT * FROM interventions WHERE case_id=? ORDER BY created_at DESC", (case_id,)
        )]
        packages = self.database.fetch_all(
            "SELECT * FROM decision_packages WHERE case_id=? ORDER BY created_at DESC", (case_id,)
        )
        case["decision_packages"] = [self._decode_json_fields(row, "recommendation_json", "comparison_json") for row in packages]
        case["latest_decision_package"] = case["decision_packages"][0] if case["decision_packages"] else None
        case["activity"] = [self._decode_json_fields(row, "detail_json") for row in self.database.fetch_all(
            "SELECT * FROM audit_log WHERE case_id=? ORDER BY created_at DESC LIMIT 100", (case_id,)
        )]
        return case

    def requirement_versions(self, case_id: str) -> list[dict[str, Any]]:
        rows = self.database.fetch_all(
            "SELECT * FROM requirement_versions WHERE case_id=? ORDER BY version", (case_id,)
        )
        return [self._decode_json_fields(row, "requirements_json", "unresolved_json") for row in rows]

    def revise_requirements(
        self,
        case_id: str,
        requirements: list[dict[str, Any]],
        unresolved: list[str],
        note: str,
    ) -> int:
        case = self.require_case(case_id)
        next_version = int(case["active_requirement_version"]) + 1
        now = utc_now()
        with self.database.transaction() as connection:
            previous = connection.execute(
                "SELECT requirements_json FROM requirement_versions WHERE case_id=? AND version=?",
                (case_id, case["active_requirement_version"]),
            ).fetchone()
            connection.execute(
                """INSERT INTO requirement_versions(
                    id,case_id,version,requirements_json,unresolved_json,created_by,correction_note,created_at
                ) VALUES (?,?,?,?,?,?,?,?)""",
                (new_id("req"), case_id, next_version, json_text(requirements), json_text(unresolved), "buyer", note, now),
            )
            connection.execute(
                """UPDATE cases
                   SET active_requirement_version=?, status='active', phase='brief', updated_at=?
                   WHERE id=?""",
                (next_version, now, case_id),
            )
            connection.execute(
                """INSERT INTO buyer_corrections(
                    id,case_id,field_path,old_value_json,new_value_json,reason,created_at
                ) VALUES (?,?,?,?,?,?,?)""",
                (
                    new_id("correction"),
                    case_id,
                    "requirements",
                    previous[0] if previous else "[]",
                    json_text(requirements),
                    note,
                    now,
                ),
            )
            self._audit(connection, case_id, "buyer", "requirements_revised", {"version": next_version, "note": note})
        return next_version

    def add_supplier(
        self,
        case_id: str,
        *,
        name: str,
        website: str | None,
        identity_key: str | None = None,
        data_label: str = "user_supplied",
    ) -> str:
        self.require_case(case_id)
        supplier_id = new_id("supplier")
        now = utc_now()
        identity = identity_key or normalize_identity(name)
        with self.database.transaction() as connection:
            existing = connection.execute(
                "SELECT id FROM suppliers WHERE case_id=? AND identity_key=?", (case_id, identity)
            ).fetchone()
            if existing:
                return str(existing[0])
            connection.execute(
                """INSERT INTO suppliers(
                    id,case_id,name,website,identity_key,status,qualification_status,thread_owner,data_label,created_at,updated_at
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    supplier_id,
                    case_id,
                    name,
                    website,
                    identity,
                    "under_review",
                    "unknown",
                    "Outreach & Negotiation Agent",
                    data_label,
                    now,
                    now,
                ),
            )
            self._audit(connection, case_id, "Market Research Agent", "supplier_added", {"supplier_id": supplier_id})
        return supplier_id

    def suppliers(self, case_id: str) -> list[dict[str, Any]]:
        return self.database.fetch_all("SELECT * FROM suppliers WHERE case_id=? ORDER BY name", (case_id,))

    def require_supplier(self, case_id: str, supplier_id: str) -> dict[str, Any]:
        row = self.database.fetch_one(
            "SELECT * FROM suppliers WHERE case_id=? AND id=?", (case_id, supplier_id)
        )
        if not row:
            raise PermissionError("Supplier is not available in this case")
        return row

    def add_evidence(self, case_id: str, record: dict[str, Any]) -> str:
        self.require_case(case_id)
        supplier_id = record.get("supplier_id")
        if supplier_id:
            self.require_supplier(case_id, supplier_id)
        evidence_id = new_id("evidence")
        now = utc_now()
        with self.database.transaction() as connection:
            if record.get("supersedes_id"):
                old = connection.execute(
                    "SELECT id FROM evidence WHERE id=? AND case_id=?", (record["supersedes_id"], case_id)
                ).fetchone()
                if not old:
                    raise PermissionError("Superseded evidence is outside this case")
                connection.execute(
                    "UPDATE evidence SET evidence_status='superseded' WHERE id=?", (record["supersedes_id"],)
                )
            connection.execute(
                """INSERT INTO evidence(
                    id,case_id,supplier_id,document_id,claim_key,claim_type,value_json,evidence_status,
                    source_uri,source_label,passage,page,scope,observed_at,valid_until,version,
                    supersedes_id,confidentiality,created_at
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    evidence_id,
                    case_id,
                    supplier_id,
                    record.get("document_id"),
                    record["claim_key"],
                    record["claim_type"],
                    json_text(record.get("value")),
                    record["evidence_status"],
                    record.get("source_uri"),
                    record["source_label"],
                    record["passage"],
                    record.get("page"),
                    record.get("scope", "case"),
                    record.get("observed_at") or now,
                    record.get("valid_until"),
                    record.get("version", 1),
                    record.get("supersedes_id"),
                    record.get("confidentiality", "case"),
                    now,
                ),
            )
            self._audit(connection, case_id, "evidence", "evidence_recorded", {"evidence_id": evidence_id})
        return evidence_id

    def evidence(self, case_id: str, supplier_id: str | None = None) -> list[dict[str, Any]]:
        if supplier_id:
            self.require_supplier(case_id, supplier_id)
            rows = self.database.fetch_all(
                "SELECT * FROM evidence WHERE case_id=? AND supplier_id=? ORDER BY created_at DESC",
                (case_id, supplier_id),
            )
        else:
            rows = self.database.fetch_all(
                "SELECT * FROM evidence WHERE case_id=? ORDER BY created_at DESC", (case_id,)
            )
        return [self._decode_json_fields(row, "value_json") for row in rows]

    def add_quotation(self, case_id: str, record: dict[str, Any]) -> tuple[str, int]:
        supplier = self.require_supplier(case_id, record["supplier_id"])
        latest = self.database.fetch_one(
            "SELECT * FROM quotations WHERE case_id=? AND supplier_id=? ORDER BY revision DESC LIMIT 1",
            (case_id, supplier["id"]),
        )
        revision = int(latest["revision"]) + 1 if latest else 1
        quotation_id = new_id("quote")
        now = utc_now()
        with self.database.transaction() as connection:
            connection.execute(
                """INSERT INTO quotations(
                    id,case_id,supplier_id,revision,currency,unit_price,quantity,delivery_charge,
                    lead_time_days,minimum_order_quantity,valid_until,terms_json,source_evidence_id,
                    supersedes_id,created_at
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    quotation_id,
                    case_id,
                    supplier["id"],
                    revision,
                    record.get("currency", "AED"),
                    record.get("unit_price"),
                    record.get("quantity"),
                    record.get("delivery_charge"),
                    record.get("lead_time_days"),
                    record.get("minimum_order_quantity"),
                    record.get("valid_until"),
                    json_text(record.get("terms", {})),
                    record.get("source_evidence_id"),
                    latest["id"] if latest else None,
                    now,
                ),
            )
            connection.execute(
                "UPDATE suppliers SET status='quoted', updated_at=? WHERE id=?", (now, supplier["id"])
            )
            connection.execute(
                "UPDATE cases SET status='active', phase='clarification', updated_at=? WHERE id=?",
                (now, case_id),
            )
            self._audit(
                connection,
                case_id,
                "Outreach & Negotiation Agent",
                "quotation_recorded",
                {"quotation_id": quotation_id, "supplier_id": supplier["id"], "revision": revision},
            )
        return quotation_id, revision

    def quotations(self, case_id: str) -> list[dict[str, Any]]:
        rows = self.database.fetch_all(
            """SELECT q.*, s.name AS supplier_name
               FROM quotations q JOIN suppliers s ON s.id=q.supplier_id
               WHERE q.case_id=? ORDER BY s.name, q.revision""",
            (case_id,),
        )
        return [self._decode_json_fields(row, "terms_json") for row in rows]

    def latest_quotations(self, case_id: str) -> list[dict[str, Any]]:
        rows = self.database.fetch_all(
            """
            SELECT q.*, s.name AS supplier_name
            FROM quotations q
            JOIN suppliers s ON s.id=q.supplier_id
            JOIN (
                SELECT supplier_id, MAX(revision) AS revision
                FROM quotations WHERE case_id=? GROUP BY supplier_id
            ) latest ON latest.supplier_id=q.supplier_id AND latest.revision=q.revision
            WHERE q.case_id=? ORDER BY s.name
            """,
            (case_id, case_id),
        )
        return [self._decode_json_fields(row, "terms_json") for row in rows]

    def update_case_state(self, case_id: str, *, status: str | None = None, phase: str | None = None) -> None:
        self.require_case(case_id)
        fields = ["updated_at=?"]
        values: list[Any] = [utc_now()]
        if status:
            fields.append("status=?")
            values.append(status)
        if phase:
            fields.append("phase=?")
            values.append(phase)
        values.append(case_id)
        self.database.execute(f"UPDATE cases SET {', '.join(fields)} WHERE id=?", values)

    def stop_case(self, case_id: str, reason: str) -> None:
        self.require_case(case_id)
        now = utc_now()
        with self.database.transaction() as connection:
            connection.execute(
                "UPDATE cases SET status='stopped', phase='complete', stopped_at=?, updated_at=? WHERE id=?",
                (now, now, case_id),
            )
            self._audit(connection, case_id, "buyer", "case_stopped", {"reason": reason})

    def record_decision_package(
        self,
        case_id: str,
        *,
        status: str,
        recommendation: dict[str, Any],
        comparison: list[dict[str, Any]],
        evidence_version: int,
    ) -> str:
        case = self.require_case(case_id)
        package_id = new_id("decision")
        now = utc_now()
        with self.database.transaction() as connection:
            connection.execute(
                """INSERT INTO decision_packages(
                    id,case_id,status,recommendation_json,comparison_json,requirement_version,evidence_version,created_at
                ) VALUES (?,?,?,?,?,?,?,?)""",
                (
                    package_id,
                    case_id,
                    status,
                    json_text(recommendation),
                    json_text(comparison),
                    case["active_requirement_version"],
                    evidence_version,
                    now,
                ),
            )
            connection.execute(
                "UPDATE cases SET status=?, phase='complete', updated_at=? WHERE id=?",
                (status, now, case_id),
            )
            self._audit(connection, case_id, "Commercial Comparison Agent", "decision_package_created", {"package_id": package_id, "status": status})
        return package_id

    def audit(self, case_id: str, actor: str, event_type: str, detail: dict[str, Any]) -> None:
        with self.database.transaction() as connection:
            self._audit(connection, case_id, actor, event_type, detail)

    @staticmethod
    def _audit(connection: Any, case_id: str, actor: str, event_type: str, detail: dict[str, Any]) -> None:
        connection.execute(
            "INSERT INTO audit_log(id,case_id,actor,event_type,detail_json,created_at) VALUES (?,?,?,?,?,?)",
            (new_id("audit"), case_id, actor, event_type, json_text(detail), utc_now()),
        )

    @staticmethod
    def _decode_case(row: dict[str, Any]) -> dict[str, Any]:
        decoded = dict(row)
        decoded["mandate"] = read_json(decoded.pop("mandate_json"), {})
        decoded["completion"] = read_json(decoded.pop("completion_json"), {})
        return decoded

    @staticmethod
    def _decode_json_fields(row: dict[str, Any], *fields: str) -> dict[str, Any]:
        decoded = dict(row)
        for field in fields:
            decoded[field.removesuffix("_json")] = read_json(decoded.pop(field), {})
        return decoded
