"""Persist and reconstruct sourcing cases without hiding business queries."""

from __future__ import annotations

import re
import hashlib
from datetime import UTC, datetime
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
                (
                    requirement_id,
                    case_id,
                    1,
                    json_text(requirements),
                    json_text(unresolved),
                    "buyer",
                    now,
                ),
            )
            connection.execute(
                """INSERT INTO authority_versions(
                    id,case_id,version,mandate_json,completion_json,created_by,reason,created_at
                ) VALUES (?,?,?,?,?,?,?,?)""",
                (
                    new_id("authority"), case_id, 1, json_text(mandate),
                    json_text(completion), "buyer", "Original saved case authority", now,
                ),
            )
            for question in unresolved:
                connection.execute(
                    """INSERT INTO unresolved_questions(
                        id,case_id,question,materiality,status,created_at
                    ) VALUES (?,?,?,?,?,?)""",
                    (new_id("question"), case_id, question, "material", "open", now),
                )
            self._audit(
                connection, case_id, "buyer", "case_created", {"data_label": data_label}
            )
        return case_id

    def list_cases(self) -> list[dict[str, Any]]:
        rows = self.database.fetch_all(
            """
            SELECT c.*,
                   (SELECT COUNT(*) FROM suppliers s WHERE s.case_id=c.id) AS supplier_count,
                   (SELECT COUNT(*) FROM unresolved_questions q
                    WHERE q.case_id=c.id AND q.status='open' AND q.supplier_id IS NULL) AS open_question_count,
                   (SELECT requirements_json FROM requirement_versions r
                    WHERE r.case_id=c.id ORDER BY version DESC LIMIT 1) AS current_requirements_json,
                   (SELECT requirements_json FROM requirement_versions r
                    WHERE r.case_id=c.id ORDER BY version ASC LIMIT 1) AS original_requirements_json,
                   (SELECT status FROM case_runs r WHERE r.case_id=c.id) AS run_status,
                   (SELECT stage FROM case_runs r WHERE r.case_id=c.id) AS run_stage,
                   (SELECT reason FROM case_runs r WHERE r.case_id=c.id) AS run_reason,
                   (SELECT state_json FROM case_runs r WHERE r.case_id=c.id) AS run_state_json,
                   (SELECT steps_json FROM case_runs r WHERE r.case_id=c.id) AS run_steps_json,
                   (SELECT next_due_at FROM case_runs r WHERE r.case_id=c.id) AS run_next_due_at,
                   (SELECT lease_until FROM case_runs r WHERE r.case_id=c.id) AS run_lease_until,
                   (SELECT updated_at FROM case_runs r WHERE r.case_id=c.id) AS run_updated_at,
                   (SELECT id FROM decision_packages p WHERE p.case_id=c.id ORDER BY rowid DESC LIMIT 1) AS decision_id,
                   (SELECT status FROM decision_packages p WHERE p.case_id=c.id ORDER BY rowid DESC LIMIT 1) AS decision_status,
                   (SELECT requirement_version FROM decision_packages p WHERE p.case_id=c.id ORDER BY rowid DESC LIMIT 1) AS decision_requirement_version,
                   (SELECT context_fingerprint FROM decision_packages p WHERE p.case_id=c.id ORDER BY rowid DESC LIMIT 1) AS decision_context_fingerprint,
                   (SELECT recommendation_json FROM decision_packages p WHERE p.case_id=c.id ORDER BY rowid DESC LIMIT 1) AS decision_recommendation_json,
                   (SELECT comparison_json FROM decision_packages p WHERE p.case_id=c.id ORDER BY rowid DESC LIMIT 1) AS decision_comparison_json,
                   (SELECT created_at FROM decision_packages p WHERE p.case_id=c.id ORDER BY rowid DESC LIMIT 1) AS decision_created_at,
                   (SELECT event_type FROM audit_log a WHERE a.case_id=c.id ORDER BY rowid DESC LIMIT 1) AS latest_activity_type,
                   (SELECT detail_json FROM audit_log a WHERE a.case_id=c.id ORDER BY rowid DESC LIMIT 1) AS latest_activity_detail_json,
                   (SELECT created_at FROM audit_log a WHERE a.case_id=c.id ORDER BY rowid DESC LIMIT 1) AS latest_activity_at,
                   (SELECT COUNT(*) FROM messages m
                    WHERE m.case_id=c.id AND m.direction='inbound' AND m.status='needs_review') AS replies_needing_review
            FROM cases c ORDER BY c.updated_at DESC
            """
        )
        cases: list[dict[str, Any]] = []
        for row in rows:
            case = self._decode_case(row)
            case["current_requirements"] = read_json(
                case.pop("current_requirements_json"), []
            )
            case["original_requirements"] = read_json(
                case.pop("original_requirements_json"), []
            )
            run_status = case.pop("run_status")
            case["run"] = (
                {
                    "status": run_status,
                    "stage": case.pop("run_stage"),
                    "reason": case.pop("run_reason"),
                    "state": read_json(case.pop("run_state_json"), {}),
                    "steps": read_json(case.pop("run_steps_json"), {}),
                    "next_due_at": case.pop("run_next_due_at"),
                    "lease_until": case.pop("run_lease_until"),
                    "updated_at": case.pop("run_updated_at"),
                }
                if run_status
                else None
            )
            if not run_status:
                for field in (
                    "run_stage",
                    "run_reason",
                    "run_state_json",
                    "run_steps_json",
                    "run_next_due_at",
                    "run_lease_until",
                    "run_updated_at",
                ):
                    case.pop(field, None)
            decision_id = case.pop("decision_id")
            decision = (
                {
                    "id": decision_id,
                    "status": case.pop("decision_status"),
                    "requirement_version": case.pop("decision_requirement_version"),
                    "context_fingerprint": case.pop("decision_context_fingerprint"),
                    "recommendation": read_json(
                        case.pop("decision_recommendation_json"), {}
                    ),
                    "comparison": read_json(case.pop("decision_comparison_json"), []),
                    "created_at": case.pop("decision_created_at"),
                }
                if decision_id
                else None
            )
            if not decision_id:
                for field in (
                    "decision_status",
                    "decision_requirement_version",
                    "decision_context_fingerprint",
                    "decision_recommendation_json",
                    "decision_comparison_json",
                    "decision_created_at",
                ):
                    case.pop(field, None)
            if decision:
                decision["is_stale"] = (
                    decision.get("context_fingerprint") != self.context_fingerprint(case["id"])
                )
            case["latest_decision_package"] = decision
            activity_type = case.pop("latest_activity_type")
            case["latest_activity"] = (
                {
                    "event_type": activity_type,
                    "detail": read_json(case.pop("latest_activity_detail_json"), {}),
                    "created_at": case.pop("latest_activity_at"),
                }
                if activity_type
                else None
            )
            if not activity_type:
                case.pop("latest_activity_detail_json", None)
                case.pop("latest_activity_at", None)
            cases.append(case)
        return cases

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
        case["authority_versions"] = self.authority_versions(case_id)
        case["requirement_versions"] = self.requirement_versions(case_id)
        case["requirements"] = (
            case["requirement_versions"][-1] if case["requirement_versions"] else None
        )
        case["suppliers"] = self.suppliers(case_id)
        for supplier in case["suppliers"]:
            supplier["context_fingerprint"] = self.context_fingerprint(
                case_id, supplier["id"]
            )
        case["evidence"] = self.evidence(case_id)
        case["quotations"] = self.quotations(case_id)
        case["conditions"] = self.database.fetch_all(
            "SELECT * FROM commercial_conditions WHERE case_id=? ORDER BY created_at",
            (case_id,),
        )
        case["messages"] = self.database.fetch_all(
            "SELECT * FROM messages WHERE case_id=? ORDER BY created_at", (case_id,)
        )
        case["questions"] = self.database.fetch_all(
            "SELECT * FROM unresolved_questions WHERE case_id=? ORDER BY created_at",
            (case_id,),
        )
        case["actions"] = [
            self._decode_json_fields(row, "input_json", "output_json")
            for row in self.database.fetch_all(
                "SELECT * FROM actions WHERE case_id=? ORDER BY created_at DESC",
                (case_id,),
            )
        ]
        case["interventions"] = [
            self._decode_json_fields(row, "assessment_json", "result_json")
            for row in self.database.fetch_all(
                "SELECT * FROM interventions WHERE case_id=? ORDER BY created_at DESC",
                (case_id,),
            )
        ]
        packages = self.database.fetch_all(
            "SELECT * FROM decision_packages WHERE case_id=? ORDER BY rowid DESC",
            (case_id,),
        )
        case["decision_packages"] = [
            self._decode_json_fields(row, "recommendation_json", "comparison_json")
            for row in packages
        ]
        case["latest_decision_package"] = (
            case["decision_packages"][0] if case["decision_packages"] else None
        )
        case["context_fingerprint"] = self.context_fingerprint(case_id)
        for package in case["decision_packages"]:
            package["is_stale"] = (
                package.get("context_fingerprint") != case["context_fingerprint"]
            )
        case["documents"] = self.database.fetch_all(
            "SELECT id,filename,media_type,sha256,extraction_status,created_at FROM documents WHERE case_id=? ORDER BY rowid DESC",
            (case_id,),
        )
        case["drafts"] = [
            self._decode_json_fields(row, "source_ids_json", "model_json")
            for row in self.database.fetch_all(
                "SELECT * FROM generation_drafts WHERE case_id=? ORDER BY rowid DESC",
                (case_id,),
            )
        ]
        run = self.database.fetch_one(
            "SELECT * FROM case_runs WHERE case_id=?", (case_id,)
        )
        case["run"] = (
            self._decode_json_fields(run, "state_json", "steps_json") if run else None
        )
        case["activity"] = [
            self._decode_json_fields(row, "detail_json")
            for row in self.database.fetch_all(
                "SELECT * FROM audit_log WHERE case_id=? ORDER BY created_at DESC LIMIT 100",
                (case_id,),
            )
        ]
        return case

    def requirement_versions(self, case_id: str) -> list[dict[str, Any]]:
        rows = self.database.fetch_all(
            "SELECT * FROM requirement_versions WHERE case_id=? ORDER BY version",
            (case_id,),
        )
        return [
            self._decode_json_fields(row, "requirements_json", "unresolved_json")
            for row in rows
        ]

    def authority_versions(self, case_id: str) -> list[dict[str, Any]]:
        rows = self.database.fetch_all(
            "SELECT * FROM authority_versions WHERE case_id=? ORDER BY version",
            (case_id,),
        )
        return [
            self._decode_json_fields(row, "mandate_json", "completion_json")
            for row in rows
        ]

    def revise_authority(
        self,
        case_id: str,
        mandate: dict[str, Any],
        completion: dict[str, Any],
        reason: str,
        expected_version: int,
    ) -> int:
        self.require_case(case_id)
        now = utc_now()
        with self.database.transaction() as connection:
            row = connection.execute(
                "SELECT status,active_authority_version FROM cases WHERE id=?", (case_id,)
            ).fetchone()
            if row["status"] == "stopped":
                raise ValueError("Stopped cases cannot be changed")
            if int(row["active_authority_version"]) != expected_version:
                raise ValueError("Case authority changed. Reload before saving.")
            version = expected_version + 1
            connection.execute(
                """INSERT INTO authority_versions(
                    id,case_id,version,mandate_json,completion_json,created_by,reason,created_at
                ) VALUES (?,?,?,?,?,?,?,?)""",
                (
                    new_id("authority"), case_id, version, json_text(mandate),
                    json_text(completion), "buyer", reason.strip(), now,
                ),
            )
            connection.execute(
                """UPDATE cases SET mandate_json=?,completion_json=?,
                   active_authority_version=?,status='active',phase='brief',updated_at=?
                   WHERE id=?""",
                (json_text(mandate), json_text(completion), version, now, case_id),
            )
            self._audit(
                connection, case_id, "buyer", "authority_revised",
                {"version": version, "previous_version": expected_version, "reason": reason.strip()},
            )
        self.wake_run(case_id)
        return version

    def system_record(self, case_id: str | None = None) -> dict[str, Any]:
        """Local read-only projection; omit supplier text, evidence and prompts."""
        if case_id is None:
            return {
                "scope": "local",
                "cases": [
                    {
                        "id": case["id"], "title": case["title"],
                        "status": case["status"], "phase": case["phase"],
                        "run_status": case["run"]["status"] if case["run"] else "not_started",
                        "updated_at": case["updated_at"],
                    }
                    for case in self.list_cases()
                ],
            }
        case = self.require_case(case_id)
        run = self.database.fetch_one(
            "SELECT status,stage,reason,created_at,updated_at FROM case_runs WHERE case_id=?",
            (case_id,),
        )
        return {
            "scope": "local",
            "case": {
                "id": case_id, "title": case["title"], "status": case["status"],
                "phase": case["phase"],
                "requirement_version": case["active_requirement_version"],
                "authority_version": case["active_authority_version"],
                "run": run,
            },
            "actions": self.database.fetch_all(
                """SELECT id,actor_role,action_type,status,authority_check,
                   requirement_version,created_at,completed_at FROM actions
                   WHERE case_id=? ORDER BY created_at DESC LIMIT 100""", (case_id,),
            ),
            "interventions": self.database.fetch_all(
                """SELECT id,action_id,response,reason,created_at FROM interventions
                   WHERE case_id=? ORDER BY created_at DESC LIMIT 100""", (case_id,),
            ),
            "outbox": self.database.fetch_all(
                """SELECT id,intent_key,status,attempt_count,last_error,created_at,updated_at
                   FROM outbox WHERE case_id=? ORDER BY created_at DESC LIMIT 100""",
                (case_id,),
            ),
            "model_calls": self.database.fetch_all(
                """SELECT id,provider,model_id,model_version,prompt_version,status,
                   latency_ms,input_units,output_units,cost,created_at FROM model_calls
                   WHERE case_id=? ORDER BY created_at DESC LIMIT 100""", (case_id,),
            ),
            "activity": self.database.fetch_all(
                """SELECT id,actor,event_type,created_at FROM audit_log
                   WHERE case_id=? ORDER BY created_at DESC LIMIT 100""", (case_id,),
            ),
        }

    def revise_requirements(
        self,
        case_id: str,
        requirements: list[dict[str, Any]],
        unresolved: list[str] | None,
        note: str,
        expected_version: int | None = None,
    ) -> int:
        case = self.require_case(case_id)
        now = utc_now()
        with self.database.transaction() as connection:
            case = dict(
                connection.execute(
                    "SELECT * FROM cases WHERE id=?", (case_id,)
                ).fetchone()
            )
            if case["status"] == "stopped":
                raise ValueError("Stopped cases cannot be changed")
            if (
                expected_version is not None
                and expected_version != case["active_requirement_version"]
            ):
                raise ValueError(
                    "The brief changed in another session. Reload before saving."
                )
            next_version = int(case["active_requirement_version"]) + 1
            current_questions = [
                row[0]
                for row in connection.execute(
                    "SELECT question FROM unresolved_questions WHERE case_id=? AND supplier_id IS NULL AND status='open'",
                    (case_id,),
                )
            ]
            if unresolved is None:
                unresolved = current_questions
            else:
                for question in current_questions:
                    if question not in unresolved:
                        connection.execute(
                            "UPDATE unresolved_questions SET status='resolved',resolved_at=? WHERE case_id=? AND supplier_id IS NULL AND question=? AND status='open'",
                            (now, case_id, question),
                        )
                for question in unresolved:
                    if question not in current_questions:
                        connection.execute(
                            "INSERT INTO unresolved_questions(id,case_id,question,materiality,status,created_at) VALUES (?,?,?,'material','open',?)",
                            (new_id("question"), case_id, question, now),
                        )
            previous = connection.execute(
                "SELECT requirements_json FROM requirement_versions WHERE case_id=? AND version=?",
                (case_id, case["active_requirement_version"]),
            ).fetchone()
            connection.execute(
                """INSERT INTO requirement_versions(
                    id,case_id,version,requirements_json,unresolved_json,created_by,correction_note,created_at
                ) VALUES (?,?,?,?,?,?,?,?)""",
                (
                    new_id("req"),
                    case_id,
                    next_version,
                    json_text(requirements),
                    json_text(unresolved),
                    "buyer",
                    note,
                    now,
                ),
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
            self._audit(
                connection,
                case_id,
                "buyer",
                "requirements_revised",
                {"version": next_version, "note": note},
            )
        self.wake_run(case_id)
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
        if self.require_case(case_id)["status"] == "stopped":
            raise ValueError("Stopped cases cannot add suppliers")
        supplier_id = new_id("supplier")
        now = utc_now()
        identity = identity_key or normalize_identity(name)
        with self.database.transaction() as connection:
            if (
                connection.execute(
                    "SELECT status FROM cases WHERE id=?", (case_id,)
                ).fetchone()[0]
                == "stopped"
            ):
                raise ValueError("The buyer stopped this case")
            existing = connection.execute(
                "SELECT id FROM suppliers WHERE case_id=? AND identity_key=?",
                (case_id, identity),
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
            self._audit(
                connection,
                case_id,
                "Market Research Agent",
                "supplier_added",
                {"supplier_id": supplier_id},
            )
        self.wake_run(case_id)
        return supplier_id

    def suppliers(self, case_id: str) -> list[dict[str, Any]]:
        return self.database.fetch_all(
            "SELECT * FROM suppliers WHERE case_id=? ORDER BY name", (case_id,)
        )

    def require_supplier(self, case_id: str, supplier_id: str) -> dict[str, Any]:
        row = self.database.fetch_one(
            "SELECT * FROM suppliers WHERE case_id=? AND id=?", (case_id, supplier_id)
        )
        if not row:
            raise PermissionError("Supplier is not available in this case")
        return row

    def add_evidence(self, case_id: str, record: dict[str, Any]) -> str:
        if self.require_case(case_id)["status"] == "stopped":
            raise ValueError("Stopped cases cannot add evidence")
        supplier_id = record.get("supplier_id")
        if supplier_id:
            self.require_supplier(case_id, supplier_id)
        evidence_id = new_id("evidence")
        now = utc_now()
        with self.database.transaction() as connection:
            if (
                connection.execute(
                    "SELECT status FROM cases WHERE id=?", (case_id,)
                ).fetchone()[0]
                == "stopped"
            ):
                raise ValueError("The buyer stopped this case")
            if (
                record.get("document_id")
                and not connection.execute(
                    "SELECT id FROM documents WHERE id=? AND case_id=?",
                    (record["document_id"], case_id),
                ).fetchone()
            ):
                raise PermissionError("Document is outside this case")
            if record.get("supersedes_id"):
                old = connection.execute(
                    "SELECT id,supplier_id,claim_key FROM evidence WHERE id=? AND case_id=?",
                    (record["supersedes_id"], case_id),
                ).fetchone()
                if not old:
                    raise PermissionError("Superseded evidence is outside this case")
                if (
                    old["supplier_id"] != supplier_id
                    or old["claim_key"] != record["claim_key"]
                ):
                    raise PermissionError(
                        "Superseded evidence must describe the same supplier and claim"
                    )
                connection.execute(
                    "UPDATE evidence SET evidence_status='superseded' WHERE id=?",
                    (record["supersedes_id"],),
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
            self._audit(
                connection,
                case_id,
                "evidence",
                "evidence_recorded",
                {"evidence_id": evidence_id},
            )
        self.wake_run(case_id)
        return evidence_id

    def evidence(
        self, case_id: str, supplier_id: str | None = None
    ) -> list[dict[str, Any]]:
        if supplier_id:
            self.require_supplier(case_id, supplier_id)
            rows = self.database.fetch_all(
                "SELECT * FROM evidence WHERE case_id=? AND supplier_id=? ORDER BY created_at DESC",
                (case_id, supplier_id),
            )
        else:
            rows = self.database.fetch_all(
                "SELECT * FROM evidence WHERE case_id=? ORDER BY created_at DESC",
                (case_id,),
            )
        return [self._decode_json_fields(row, "value_json") for row in rows]

    def add_quotation(self, case_id: str, record: dict[str, Any]) -> tuple[str, int]:
        if self.require_case(case_id)["status"] == "stopped":
            raise ValueError("Stopped cases cannot add quotations")
        supplier = self.require_supplier(case_id, record["supplier_id"])
        quotation_id = new_id("quote")
        now = utc_now()
        with self.database.transaction() as connection:
            if (
                connection.execute(
                    "SELECT status FROM cases WHERE id=?", (case_id,)
                ).fetchone()[0]
                == "stopped"
            ):
                raise ValueError("The buyer stopped this case")
            latest = connection.execute(
                "SELECT * FROM quotations WHERE case_id=? AND supplier_id=? ORDER BY revision DESC LIMIT 1",
                (case_id, supplier["id"]),
            ).fetchone()
            revision = int(latest["revision"]) + 1 if latest else 1
            if (
                record.get("source_evidence_id")
                and not connection.execute(
                    "SELECT id FROM evidence WHERE id=? AND case_id=? AND supplier_id=?",
                    (record["source_evidence_id"], case_id, supplier["id"]),
                ).fetchone()
            ):
                raise PermissionError(
                    "Quotation evidence is outside this supplier/case"
                )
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
                "UPDATE suppliers SET status='quoted', updated_at=? WHERE id=?",
                (now, supplier["id"]),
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
                {
                    "quotation_id": quotation_id,
                    "supplier_id": supplier["id"],
                    "revision": revision,
                },
            )
        self.wake_run(case_id)
        return quotation_id, revision

    def quotations(self, case_id: str) -> list[dict[str, Any]]:
        rows = self.database.fetch_all(
            """SELECT q.*, s.name AS supplier_name
               FROM quotations q JOIN suppliers s ON s.id=q.supplier_id
               WHERE q.case_id=? ORDER BY s.name, q.revision""",
            (case_id,),
        )
        return [self._decode_json_fields(row, "terms_json") for row in rows]

    def review_inbound_message(
        self, case_id: str, message_id: str, note: str, quotation: dict[str, Any] | None = None
    ) -> None:
        if self.require_case(case_id)["status"] == "stopped":
            raise ValueError("Stopped cases cannot review replies")
        now = utc_now()
        with self.database.transaction() as connection:
            if connection.execute(
                "SELECT status FROM cases WHERE id=?", (case_id,)
            ).fetchone()[0] == "stopped":
                raise ValueError("The buyer stopped this case")
            message = connection.execute(
                "SELECT id,supplier_id,subject,body,status FROM messages WHERE id=? AND case_id=? AND direction='inbound'",
                (message_id, case_id),
            ).fetchone()
            if not message:
                raise KeyError("Inbound reply not found in this case")
            if message["status"] != "needs_review":
                raise ValueError("This reply has already been reviewed")
            if quotation:
                if quotation["supplier_id"] != message["supplier_id"] or quotation.get("source_evidence_id"):
                    raise PermissionError("Quotation must use this reply and its supplier as source")
                if not any(quotation.get(key) not in (None, "") for key in (
                    "unit_price", "quantity", "delivery_charge", "lead_time_days",
                    "minimum_order_quantity", "valid_until"
                )):
                    raise ValueError("Record at least one quotation term from the reply")
                evidence_id = new_id("evidence")
                connection.execute(
                    """INSERT INTO evidence(id,case_id,supplier_id,claim_key,claim_type,value_json,evidence_status,
                    source_label,passage,scope,observed_at,version,confidentiality,created_at)
                    VALUES (?,?,?,'quotation','commercial_terms',?,'supplier_stated',?,?,'supplier_reply',?,1,'case',?)""",
                    (evidence_id, case_id, message["supplier_id"], json_text(quotation),
                     message["subject"], message["body"], now, now),
                )
                prior = connection.execute(
                    "SELECT id,revision FROM quotations WHERE case_id=? AND supplier_id=? ORDER BY revision DESC LIMIT 1",
                    (case_id, message["supplier_id"]),
                ).fetchone()
                quote_id = new_id("quote")
                revision = int(prior["revision"]) + 1 if prior else 1
                connection.execute(
                    """INSERT INTO quotations(
                    id,case_id,supplier_id,revision,currency,unit_price,quantity,delivery_charge,
                    lead_time_days,minimum_order_quantity,valid_until,terms_json,source_evidence_id,
                    supersedes_id,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (quote_id, case_id, message["supplier_id"], revision,
                     quotation["currency"], quotation["unit_price"], quotation["quantity"],
                     quotation["delivery_charge"], quotation["lead_time_days"],
                     quotation["minimum_order_quantity"], quotation["valid_until"],
                     json_text(quotation["terms"]), evidence_id,
                     prior["id"] if prior else None, now),
                )
                connection.execute(
                    "UPDATE suppliers SET status='quoted',updated_at=? WHERE id=?",
                    (now, message["supplier_id"]),
                )
                connection.execute(
                    "UPDATE cases SET status='active',phase='clarification',updated_at=? WHERE id=?",
                    (now, case_id),
                )
                self._audit(connection, case_id, "Buyer", "quotation_recorded", {
                    "quotation_id": quote_id, "supplier_id": message["supplier_id"],
                    "revision": revision, "source_message_id": message_id,
                })
            connection.execute(
                "UPDATE messages SET status='reviewed' WHERE id=? AND case_id=?",
                (message_id, case_id),
            )
            self._audit(
                connection,
                case_id,
                "Buyer",
                "inbound_reply_reviewed",
                {"message_id": message_id, "note": note, "quotation_recorded": bool(quotation)},
            )
        self.wake_run(case_id)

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

    def update_case_state(
        self, case_id: str, *, status: str | None = None, phase: str | None = None
    ) -> None:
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
        self.database.execute(
            f"UPDATE cases SET {', '.join(fields)} WHERE id=?", values
        )

    def stop_case(self, case_id: str, reason: str) -> None:
        self.require_case(case_id)
        now = utc_now()
        with self.database.transaction() as connection:
            connection.execute(
                "UPDATE cases SET status='stopped', phase='complete', stopped_at=?, updated_at=? WHERE id=?",
                (now, now, case_id),
            )
            self._audit(
                connection, case_id, "buyer", "case_stopped", {"reason": reason}
            )
            connection.execute(
                "UPDATE case_runs SET status='stopped',reason=?,lease_token=NULL,lease_until=NULL,updated_at=? WHERE case_id=?",
                (reason, now, case_id),
            )
            # Correspondence and its durable intent must show the same stopped outcome.
            connection.execute(
                "UPDATE messages SET status='cancelled' WHERE case_id=? AND dedupe_key IN (SELECT intent_key FROM outbox WHERE case_id=? AND status='pending')",
                (case_id, case_id),
            )
            connection.execute(
                "UPDATE actions SET status='cancelled',completed_at=? WHERE case_id=? AND idempotency_key IN (SELECT intent_key FROM outbox WHERE case_id=? AND status='pending')",
                (now, case_id, case_id),
            )
            connection.execute(
                "UPDATE outbox SET status='cancelled',last_error='Buyer stopped case',updated_at=? WHERE case_id=? AND status='pending'",
                (now, case_id),
            )

    def record_decision_package(
        self,
        case_id: str,
        *,
        status: str,
        recommendation: dict[str, Any],
        comparison: list[dict[str, Any]],
        evidence_version: int,
        expected_fingerprint: str | None = None,
    ) -> str:
        case = self.require_case(case_id)
        package_id = new_id("decision")
        now = utc_now()
        fingerprint = self.context_fingerprint(case_id)
        with self.database.transaction() as connection:
            if (
                connection.execute(
                    "SELECT status FROM cases WHERE id=?", (case_id,)
                ).fetchone()[0]
                == "stopped"
            ):
                raise ValueError("The buyer stopped this case")
            if (
                expected_fingerprint
                and self.context_fingerprint(case_id) != expected_fingerprint
            ):
                raise ValueError(
                    "Case inputs changed during comparison. Refresh it again."
                )
            connection.execute(
                """INSERT INTO decision_packages(
                    id,case_id,status,recommendation_json,comparison_json,requirement_version,evidence_version,created_at,context_fingerprint
                ) VALUES (?,?,?,?,?,?,?,?,?)""",
                (
                    package_id,
                    case_id,
                    status,
                    json_text(recommendation),
                    json_text(comparison),
                    case["active_requirement_version"],
                    evidence_version,
                    now,
                    fingerprint,
                ),
            )
            connection.execute(
                "UPDATE cases SET status=?, phase=?, updated_at=? WHERE id=?",
                (
                    status,
                    "complete" if status == "decision_ready" else "clarification",
                    now,
                    case_id,
                ),
            )
            self._audit(
                connection,
                case_id,
                "Commercial Comparison Agent",
                "decision_package_created",
                {"package_id": package_id, "status": status},
            )
        return package_id

    def context_fingerprint(self, case_id: str, supplier_id: str | None = None) -> str:
        """Compare material inputs, not progress timestamps or model prose."""
        case = self.require_case(case_id)
        evidence = [
            record
            for record in self.evidence(case_id)
            if not supplier_id or record["supplier_id"] in (None, supplier_id)
        ]
        now = datetime.now(UTC)

        def expired(value):
            if not value:
                return False
            try:
                date = datetime.fromisoformat(value)
                return date.replace(tzinfo=date.tzinfo or UTC) < now
            except ValueError:
                return True

        quotes = [
            row
            for row in self.latest_quotations(case_id)
            if not supplier_id or row["supplier_id"] == supplier_id
        ]
        inputs = {
            "version": case["active_requirement_version"],
            "stopped": case["stopped_at"],
            "mandate": case["mandate"],
            "completion": case["completion"],
            "suppliers": [
                (s["id"], s["name"])
                for s in self.suppliers(case_id)
                if not supplier_id or s["id"] == supplier_id
            ],
            "evidence": sorted(
                (e["id"], e["evidence_status"], expired(e["valid_until"]))
                for e in evidence
            ),
            "quotes": sorted((q["id"], expired(q["valid_until"])) for q in quotes),
            "questions": self.database.fetch_all(
                "SELECT id,status FROM unresolved_questions WHERE case_id=? ORDER BY id",
                (case_id,),
            ),
            "documents": self.database.fetch_all(
                "SELECT id,sha256 FROM documents WHERE case_id=? ORDER BY id",
                (case_id,),
            ),
            "replies": self.database.fetch_all(
                "SELECT id FROM messages WHERE case_id=? AND direction='inbound' AND (? IS NULL OR supplier_id=?) ORDER BY id",
                (case_id, supplier_id, supplier_id),
            ),
        }
        # Keep original v1 fingerprints compatible, but never revive old work
        # when a later amendment restores the same mandate/completion values.
        if case["active_authority_version"] > 1:
            inputs["authority_version"] = case["active_authority_version"]
        return hashlib.sha256(json_text(inputs).encode()).hexdigest()

    def wake_run(self, case_id: str) -> None:
        self.database.execute(
            """UPDATE case_runs SET status='queued',reason='Case inputs changed. A current-state check is queued.',next_due_at=NULL,updated_at=?
            WHERE case_id=? AND status NOT IN ('running','stopped')
            AND EXISTS(SELECT 1 FROM cases WHERE id=? AND status!='stopped')""",
            (utc_now(), case_id, case_id),
        )

    def resolve_question(self, case_id: str, question_id: str, answer: str) -> None:
        if self.require_case(case_id)["status"] == "stopped":
            raise ValueError("Stopped cases cannot resolve questions")
        with self.database.transaction() as connection:
            if (
                connection.execute(
                    "SELECT status FROM cases WHERE id=?", (case_id,)
                ).fetchone()[0]
                == "stopped"
            ):
                raise ValueError("The buyer stopped this case")
            if not connection.execute(
                "SELECT id FROM unresolved_questions WHERE id=? AND case_id=?",
                (question_id, case_id),
            ).fetchone():
                raise KeyError("Question not found in this case")
            connection.execute(
                "UPDATE unresolved_questions SET status='resolved',resolved_at=? WHERE id=? AND case_id=?",
                (utc_now(), question_id, case_id),
            )
            self._audit(
                connection,
                case_id,
                "buyer",
                "question_resolved",
                {"question_id": question_id, "answer": answer},
            )
        self.wake_run(case_id)

    def audit(
        self, case_id: str, actor: str, event_type: str, detail: dict[str, Any]
    ) -> None:
        with self.database.transaction() as connection:
            self._audit(connection, case_id, actor, event_type, detail)

    @staticmethod
    def _audit(
        connection: Any,
        case_id: str,
        actor: str,
        event_type: str,
        detail: dict[str, Any],
    ) -> None:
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

    def require_draft(self, case_id: str, draft_id: str) -> dict[str, Any]:
        row = self.database.fetch_one(
            "SELECT * FROM generation_drafts WHERE id=? AND case_id=?",
            (draft_id, case_id),
        )
        if not row:
            raise KeyError("Draft not found in this case")
        return self._decode_json_fields(row, "source_ids_json", "model_json")

    def accepted_draft(
        self, case_id: str, surface: str, supplier_id: str | None
    ) -> dict[str, Any] | None:
        return self.database.fetch_one(
            "SELECT * FROM generation_drafts WHERE case_id=? AND surface=? AND supplier_id IS ? AND status='applied' ORDER BY applied_at DESC,rowid DESC LIMIT 1",
            (case_id, surface, supplier_id),
        )

    def update_draft(
        self, case_id: str, draft_id: str, action: str, body: str | None
    ) -> dict[str, Any]:
        # The write lock makes version validation and application one operation.
        with self.database.transaction() as connection:
            draft = self.require_draft(case_id, draft_id)
            case = self.require_case(case_id)
            if case["status"] == "stopped":
                raise ValueError("This case is stopped")
            if draft["status"] != "proposed":
                raise ValueError(
                    "Only a proposed draft can be edited, applied or discarded"
                )
            text = body if body is not None else draft["body"]
            if action != "discard" and not text.strip():
                raise ValueError("Draft wording cannot be empty")
            if action == "apply":
                if (
                    self.context_fingerprint(case_id, draft["supplier_id"])
                    != draft["context_fingerprint"]
                ):
                    raise ValueError(
                        "Requirements, evidence or supplier terms changed. Regenerate before applying."
                    )
                accepted = self.accepted_draft(
                    case_id, draft["surface"], draft["supplier_id"]
                )
                if (accepted["id"] if accepted else None) != draft["parent_id"]:
                    raise ValueError(
                        "Another wording version was applied. Regenerate from that version."
                    )
            status = {"save": "proposed", "apply": "applied", "discard": "discarded"}[
                action
            ]
            now = utc_now()
            connection.execute(
                "UPDATE generation_drafts SET body=?,status=?,updated_at=?,applied_at=? WHERE id=?",
                (text, status, now, now if action == "apply" else None, draft_id),
            )
            self._audit(
                connection,
                case_id,
                "buyer",
                f"draft_{action}",
                {
                    "draft_id": draft_id,
                    "surface": draft["surface"],
                    "commercial_fields_changed": False,
                },
            )
        return self.require_draft(case_id, draft_id)
