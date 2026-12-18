"""Persist and reconstruct sourcing cases without hiding business queries."""

from __future__ import annotations

import base64
import binascii
import hashlib
import json
import re
import unicodedata
from contextlib import nullcontext
from urllib.parse import urlsplit
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from saqr.storage.database import json_digest, Database, json_text, read_json, utc_now
from saqr.domain.validity import clock, expired, quotation_validity
from saqr.contracts.roles import CAPABILITY_SQL, ROLE_GUIDANCE_LABELS, OWNERS, capability_of, project as project_role, entry_capability as resolve_entry
from saqr.contracts.search import SearchError, SearchResponse, SearchScope, match_text, normalize_query


PORTFOLIO_STAGES = (
    "brief", "research", "qualification", "outreach", "comparison"
)
PORTFOLIO_ROLES = {cap: name for cap, name in ROLE_GUIDANCE_LABELS.items() if cap != 'coordination'}
PORTFOLIO_REGIONS = {
    "abu dhabi": "abu_dhabi",
    "abu dhabi, uae": "abu_dhabi",
    "abu dhabi, united arab emirates": "abu_dhabi",
    "dubai": "dubai", "dubai, uae": "dubai",
    "sharjah": "sharjah", "sharjah, uae": "sharjah",
    "ajman": "ajman", "ajman, uae": "ajman",
    "umm al quwain": "umm_al_quwain",
    "umm al quwain, uae": "umm_al_quwain",
    "ras al khaimah": "ras_al_khaimah",
    "ras al khaimah, uae": "ras_al_khaimah",
    "fujairah": "fujairah", "fujairah, uae": "fujairah",
}


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:16]}"


def normalize_identity(name: str) -> str:
    normalized = unicodedata.normalize("NFKC", name).casefold()
    return "-".join(re.findall(r"[^\W_]+", normalized)) or hashlib.sha256(normalized.encode()).hexdigest()[:16]


def supplier_website(website: str | None) -> str:
    parsed = urlsplit(website or "")
    return parsed.netloc.casefold().removeprefix("www.")


class CaseRepository:
    """Business-shaped persistence methods used by API, workflow and worker."""

    def __init__(
        self, database: Database, *, allowed_case_ids: set[str] | None = None
    ) -> None:
        self.database = database
        # None is reserved for internal workflow/worker use. An empty set is a
        # valid authenticated scope with no assigned cases.
        self.allowed_case_ids = allowed_case_ids

    def scoped(self, case_ids: set[str]) -> "CaseRepository":
        return CaseRepository(self.database, allowed_case_ids=set(case_ids))

    def allows_case(self, case_id: str) -> bool:
        return self.allowed_case_ids is None or case_id in self.allowed_case_ids

    def catalogue_case(self, case):
        if 'serial_number' not in case:
            return case  # Historical migration fixtures retain their original schema.
        category = self.database.fetch_one("""SELECT c.*,CASE WHEN a.local_path LIKE '/src/%' THEN a.local_path ELSE '/api/catalogue-assets/' || a.id END AS artwork_url FROM categories c
            LEFT JOIN catalogue_assets a ON a.id=c.artwork_asset_id WHERE c.id=?""", (case.get('category_id'),))
        case['category_metadata'] = category
        case['category_name'] = category['name'] if category else case['category']
        case['display_reference'] = f"PR-{case['serial_number']:03d}"
        return case

    def assign_category(self, case_id, category_id, expected_version):
        self.require_case(case_id)
        with self.database.transaction() as conn:
            case = conn.execute('SELECT * FROM cases WHERE id=?', (case_id,)).fetchone()
            if case['category_version'] != expected_version:
                raise ValueError('This assignment changed. Refresh before saving.')
            if category_id and not conn.execute('SELECT id FROM categories WHERE id=? AND archived_at IS NULL', (category_id,)).fetchone():
                raise ValueError('Choose an active category')
            conn.execute('UPDATE cases SET category_id=?,category_version=category_version+1,updated_at=? WHERE id=?', (category_id,utc_now(),case_id))
            self._audit(conn,case_id,'buyer','category_assigned',{'category_id':category_id})
        return self.get_case_view(case_id)

    def assign_logo(self, case_id, supplier_id, asset_id, expected_version):
        self.require_case(case_id)
        self.require_supplier(case_id,supplier_id)
        with self.database.transaction() as conn:
            supplier = conn.execute('SELECT * FROM suppliers WHERE id=? AND case_id=?', (supplier_id,case_id)).fetchone()
            if supplier['logo_version'] != expected_version:
                raise ValueError('This supplier logo changed. Refresh before saving.')
            if asset_id and not conn.execute('SELECT id FROM catalogue_assets WHERE id=? AND (case_id IS NULL OR case_id=?)', (asset_id,case_id)).fetchone():
                raise ValueError('Choose a recorded logo asset')
            conn.execute('UPDATE suppliers SET logo_asset_id=?,logo_version=logo_version+1,updated_at=? WHERE id=?', (asset_id,utc_now(),supplier_id))
            self._audit(conn,case_id,'buyer','supplier_logo_recorded',{'supplier_id':supplier_id,'asset_id':asset_id})
        return self.require_supplier(case_id,supplier_id)

    def _validate_requirement_sources(self, connection, case_id, requirements):
        for requirement in requirements:
            evidence_id = requirement.get('source_evidence_id')
            if evidence_id and not connection.execute('SELECT id FROM evidence WHERE id=? AND case_id=?', (evidence_id,case_id)).fetchone():
                raise ValueError('Requirement source must be evidence retained in this case')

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
        entry_agent: str | None = None,
        entry_capability: str | None = None,
        auto_title: bool = False,
        category_id: str | None = None,
        _connection=None,
    ) -> str:
        case_id = new_id("case")
        now = utc_now()
        requirement_id = new_id("req")
        with (nullcontext(_connection) if _connection is not None else self.database.transaction()) as connection:
            has_catalogue = connection.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='categories'").fetchone()
            if category_id and not has_catalogue:
                raise ValueError('Category metadata requires the current schema')
            if category_id:
                selected = connection.execute('SELECT * FROM categories WHERE id=? AND archived_at IS NULL', (category_id,)).fetchone()
                if not selected:
                    raise ValueError('Choose an active category')
            elif has_catalogue:
                selected = connection.execute('SELECT * FROM categories WHERE name=? COLLATE NOCASE AND archived_at IS NULL', (category.strip(),)).fetchone()
            else:
                selected = None
            self._validate_requirement_sources(connection, case_id, requirements)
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
            if selected:
                connection.execute('UPDATE cases SET category_id=? WHERE id=?', (selected['id'], case_id))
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
                connection, case_id, "buyer", "case_created", {"data_label": data_label, **({"auto_title": True, "initial_title": title} if auto_title and entry_agent else {})}
            )
            if entry_agent:
                self.record_agent_entry(connection, case_id, resolve_entry(entry_agent, entry_capability), "user_direct_new", requirement_version=1)
        return case_id

    def automatic_title_pending(self, case_id):
        case = self.require_case(case_id)
        created = self.database.fetch_one("SELECT detail_json FROM audit_log WHERE case_id=? AND event_type='case_created' ORDER BY rowid LIMIT 1", (case_id,))
        detail = read_json(created['detail_json'], {}) if created else {}
        return bool(detail.get('auto_title') and detail.get('initial_title') == case['title'] and not self.database.fetch_one(
            "SELECT id FROM audit_log WHERE case_id=? AND event_type='conversation_titled'", (case_id,)))

    def save_automatic_title(self, case_id, title, agent, expected_title):
        """One display-only rename; legacy, explicit and concurrently changed titles stay intact."""
        self.require_case(case_id)
        if not isinstance(title, str):
            return False
        title = title.strip().strip('\"“”').strip()
        if not 3 <= len(title) <= 100 or any(unicodedata.category(c).startswith('C') for c in title) or any(c in title for c in '<>\n\r'):
            return False
        with self.database.transaction() as connection:
            created = connection.execute("SELECT detail_json FROM audit_log WHERE case_id=? AND event_type='case_created' ORDER BY rowid LIMIT 1", (case_id,)).fetchone()
            detail = read_json(created['detail_json'], {}) if created else {}
            if not detail.get('auto_title') or detail.get('initial_title') != expected_title or connection.execute("SELECT id FROM audit_log WHERE case_id=? AND event_type='conversation_titled'", (case_id,)).fetchone():
                return False
            saved = connection.execute('SELECT title,status FROM cases WHERE id=?', (case_id,)).fetchone()
            if saved['title'] != expected_title or saved['status'] == 'stopped':
                return False
            connection.execute('UPDATE cases SET title=? WHERE id=?', (title, case_id))
            self._audit(connection, case_id, agent, 'conversation_titled', {'before': expected_title, 'after': title})
        return True

    def record_agent_entry(self, connection, case_id, agent, kind, *, source_agent=None, reference=None, requirement_version=None):
        """Record an explicit entry, never infer a legacy handover from agent activity."""
        if agent not in PORTFOLIO_STAGES or kind not in {"user_direct_new", "user_direct_existing", "workflow_handoff"}:
            raise ValueError("Unknown agent entry")
        events = connection.execute("SELECT detail_json FROM audit_log WHERE case_id=? AND event_type='agent_entry'", (case_id,)).fetchall()
        previous = [read_json(row[0], {}) for row in events]
        if kind != "workflow_handoff" and any(capability_of(item) == agent for item in previous):
            return
        detail = {"role_contract_version": 2, "agent": OWNERS[agent], "capability": agent,
                  "kind": kind, "source_agent": OWNERS.get(source_agent), "source_capability": source_agent,
                  "reference": reference, "requirement_version": requirement_version}
        if any(all(item.get(key) == value for key, value in detail.items()) for item in previous):
            return
        prior_chat = connection.execute(f"SELECT 1 FROM agent_conversations WHERE case_id=? AND ({CAPABILITY_SQL})=? LIMIT 1", (case_id, agent)).fetchone() is not None
        if agent == "research":
            row = connection.execute("SELECT state_json FROM market_research WHERE case_id=?", (case_id,)).fetchone()
            prior_chat = any(message.get("role") == "buyer" for message in read_json(row[0], {}).get("conversation", [])) if row else False
        detail["prior_conversation"] = prior_chat
        self._audit(connection, case_id, "workflow" if kind == "workflow_handoff" else "buyer", "agent_entry", detail)

    def agent_entries(self, case_id):
        entries = {}
        for row in self.database.fetch_all("SELECT id,detail_json,created_at FROM audit_log WHERE case_id=? AND event_type='agent_entry' ORDER BY rowid", (case_id,)):
            entry = {**read_json(row["detail_json"], {}), "event_id": row["id"], "created_at": row["created_at"]}
            stage = capability_of(entry)
            entry['effective_source_capability'] = entry.get('source_capability') or entry.get('source_agent')
            if stage not in PORTFOLIO_STAGES:
                continue
            record = entries.setdefault(stage, {"first": entry, "handovers": []})
            if entry["kind"] == "workflow_handoff":
                record["handovers"].append(entry)
        for record in entries.values():
            first = record["first"]
            if first["kind"] == "workflow_handoff" and first.get("prior_conversation"):
                record["first"] = {"kind": "unknown"}
        return entries

    def agent_jobs(self, case):
        """Small saved-artifact index. A chat reply is not a completed sourcing job."""
        case_id, fingerprint = case["id"], case["context_fingerprint"]
        jobs = []
        for row in self.database.fetch_all("SELECT * FROM agent_analyses WHERE case_id=?", (case_id,)):
            jobs.append({"id": row["id"], "agent": capability_of(row), "owner_role": project_role(row)["owner_role"], "title": "Offer review" if capability_of(row) == "comparison" else "Document review",
                         "status": "complete", "updated_at": row["created_at"], "is_current": row["context_fingerprint"] == fingerprint})
        surfaces = {"brief": "brief", "rfq": "outreach", "clarification": "outreach", "assessment": "qualification", "decision": "comparison"}
        for row in self.database.fetch_all("SELECT id,surface,supplier_id,status,updated_at,requirement_version,context_fingerprint FROM generation_drafts WHERE case_id=?", (case_id,)):
            jobs.append({"id": row["id"], "agent": surfaces[row["surface"]], "title": {"rfq": "Quotation request draft", "clarification": "Supplier question draft", "brief": "Brief draft", "assessment": "Assessment wording", "decision": "Decision wording"}[row["surface"]],
                         "status": "running" if row["status"] == "generating" else "failed" if row["status"] == "failed" else "complete", "updated_at": row["updated_at"], "requirement_version": row["requirement_version"],
                         "is_current": row["context_fingerprint"] == self.context_fingerprint(case_id, row["supplier_id"])})
        for row in self.database.fetch_all("SELECT id,name,qualification_checked_at,qualification_fingerprint FROM suppliers WHERE case_id=? AND qualification_checked_at IS NOT NULL", (case_id,)):
            jobs.append({"id": "check:" + row["id"], "agent": "qualification", "title": "Supplier check · " + row["name"], "status": "complete", "updated_at": row["qualification_checked_at"], "is_current": row["qualification_fingerprint"] == fingerprint})
        research = self.database.fetch_one("SELECT request_key,status,reason,updated_at,requirement_version,(SELECT COUNT(*) FROM research_actions WHERE case_id=market_research.case_id) AS action_count FROM market_research WHERE case_id=?", (case_id,))
        if research:
            jobs.append({"id": research["request_key"], "agent": "research", "title": "Market investigation" if research["action_count"] else "Research preparation", "status": research["status"], "updated_at": research["updated_at"], "requirement_version": research["requirement_version"], "is_current": research["requirement_version"] == case["active_requirement_version"]})
        for stage, step in (case.get("run") or {}).get("steps", {}).items():
            if stage in PORTFOLIO_STAGES and step.get("status") not in {None, "pending", "standby"}:
                jobs.append({"id": "pipeline:" + stage, "agent": stage, "title": "Pipeline step · " + PORTFOLIO_ROLES[stage], "status": step["status"], "updated_at": case["run"]["updated_at"], "is_current": None})
        return sorted(jobs, key=lambda row: row["updated_at"] or "", reverse=True)

    def list_cases(self) -> list[dict[str, Any]]:
        if self.allowed_case_ids == set():
            return []
        scope_sql = ""
        parameters: tuple[str, ...] = ()
        if self.allowed_case_ids is not None:
            ordered_ids = tuple(sorted(self.allowed_case_ids))
            scope_sql = "WHERE c.id IN (" + ",".join("?" for _ in ordered_ids) + ")"
            parameters = ordered_ids
        rows = self.database.fetch_all(
            f"""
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
            FROM cases c {scope_sql} ORDER BY c.updated_at DESC
            """,
            parameters,
        )
        cases: list[dict[str, Any]] = []
        for row in rows:
            case = self.catalogue_case(self._decode_case(row))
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
            case["context_fingerprint"] = self.context_fingerprint(case["id"])
            if decision:
                from saqr.storage.working_brief import purchase_budget_aed
                decision["is_stale"] = (
                    decision.get("context_fingerprint") != case["context_fingerprint"]
                    or decision['recommendation'].get('purchase_budget_aed') != purchase_budget_aed(self, case['id'])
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
            case["agent_activity"] = self.agent_activity(case)
            case["conversation_activity"] = self.conversation_activity(case["id"])
            case["agent_entries"] = self.agent_entries(case["id"])
            case["agent_jobs"] = self.agent_jobs(case)
            cases.append(case)
        return cases

    def conversation_activity(self, case_id: str) -> dict[str, Any]:
        """Small, read-only chat index. No message contents or model requests."""
        rows = self.database.fetch_all(
            "SELECT * FROM agent_conversations WHERE case_id=? ORDER BY rowid", (case_id,)
        )
        from saqr.workflows.agent_conversation import conversation_fingerprint
        current = conversation_fingerprint(self, case_id) if rows else None
        activity = {}
        for row in rows:
            capability = capability_of(row)
            count = activity.get(capability, {}).get('turn_count', 0) + 1
            activity[capability] = {'status': row['status'], 'updated_at': row['created_at'],
                'turn_count': count, 'is_current': row['context_fingerprint'] == current}
        research = self.database.fetch_one("SELECT state_json,requirement_version FROM market_research WHERE case_id=?", (case_id,))
        state = read_json(research["state_json"], {}) if research else {}
        buyers = [message for message in state.get("conversation", []) if message.get("role") == "buyer"]
        if buyers:
            activity["research"] = {"status": "pending" if (state.get("pending") or {}).get("action") == "intake" else "succeeded",
                                    "updated_at": buyers[-1].get("at"), "turn_count": len(buyers), "is_current": research["requirement_version"] == self.require_case(case_id)["active_requirement_version"]}
        return activity

    def agent_activity(self, case: dict[str, Any]) -> dict[str, Any]:
        """Project independent work without pretending it is a complete case run."""
        case_id, now = case["id"], utc_now()
        activity = {}
        research = self.database.fetch_one("SELECT * FROM market_research WHERE case_id=?", (case_id,))
        if research:
            status = research["status"]
            state = read_json(research["state_json"], {})
            if research["requirement_version"] != case["active_requirement_version"]:
                status = "changed"
            elif status in {"queued", "running"}:
                status = "running" if research["lease_until"] and research["lease_until"] > now else "queued"
                if state.get("deadline") and state["deadline"] <= now:
                    status = "paused"
            activity["research"] = {"status": status, "detail": research["reason"],
                "updated_at": research["updated_at"], "lease_until": research["lease_until"], "origin": "independent"}
        for row in self.database.fetch_all("SELECT * FROM agent_analyses WHERE case_id=? ORDER BY rowid", (case_id,)):
            activity[capability_of(row)] = {"status": "changed" if row["context_fingerprint"] != case["context_fingerprint"] else "complete",
                "detail": "Saved document review", "updated_at": row["created_at"], "origin": "independent"}
        surfaces = {"brief":"brief", "rfq":"outreach", "clarification":"outreach", "assessment":"qualification", "decision":"comparison"}
        for row in self.database.fetch_all("SELECT surface,supplier_id,status,context_fingerprint,created_at FROM generation_drafts WHERE case_id=? ORDER BY rowid", (case_id,)):
            stage = surfaces[row["surface"]]
            if stage in activity and activity[stage]["updated_at"] >= row["created_at"]:
                continue
            activity[stage] = {"status": "changed" if row["context_fingerprint"] != self.context_fingerprint(case_id, row["supplier_id"]) else "failed" if row["status"] == "failed" else "recorded",
                "detail": "Saved wording activity · " + row["status"], "updated_at": row["created_at"], "origin": "independent"}
        checks = self.database.fetch_all("SELECT qualification_checked_at,qualification_fingerprint FROM suppliers WHERE case_id=? AND qualification_checked_at IS NOT NULL", (case_id,))
        if checks:
            activity["qualification"] = {"status": "complete" if all(r["qualification_fingerprint"] == case["context_fingerprint"] for r in checks) else "changed",
                "detail": "Saved supplier fit checks", "updated_at": max(r["qualification_checked_at"] for r in checks), "origin": "independent"}
        comparison = self.database.fetch_one("SELECT status,context_fingerprint,created_at FROM decision_packages WHERE case_id=? ORDER BY rowid DESC LIMIT 1", (case_id,))
        if comparison and ("comparison" not in activity or activity["comparison"]["updated_at"] <= comparison["created_at"]):
            activity["comparison"] = {
                "status": "changed" if comparison["context_fingerprint"] != case["context_fingerprint"] else "complete" if comparison["status"] == "decision_ready" else "incomplete",
                "detail": "Saved commercial comparison · buyer decision required",
                "updated_at": comparison["created_at"], "origin": "independent"}
        if case["status"] == "stopped":
            activity = {stage: {**item, "status": "stopped"} for stage, item in activity.items()}
        return activity

    @staticmethod
    def _portfolio_location(case: dict[str, Any]) -> dict[str, Any]:
        jurisdiction = str(case.get("jurisdiction") or "").strip()
        region = PORTFOLIO_REGIONS.get(jurisdiction.casefold())
        return {
            "region": region,
            "label": jurisdiction or None,
            "granularity": "emirate" if region else "country_or_unresolved",
            "source": {
                "kind": "request_jurisdiction",
                "requirement_version": case["active_requirement_version"],
            },
        }

    @staticmethod
    def _portfolio_state(case: dict[str, Any], as_of: str) -> dict[str, Any]:
        run = case.get("run") or {}
        research = (case.get("agent_activity") or {}).get("research") or {}
        research_active = research.get("status") in {"queued", "running"}
        execution = research if research_active else run
        status = execution.get("status")
        lease = execution.get("lease_until")
        stage = "research" if research_active else run.get("stage")
        processing = bool(status == "running" and lease and lease > as_of)
        lease_expired = bool(status == "running" and lease and lease <= as_of)
        decision = case.get("latest_decision_package") or {}
        current_decision_status = None if decision.get("is_stale") else decision.get("status")
        if case.get("status") == "stopped":
            state = "stopped"
            processing = False
        elif status in {"needs_buyer", "blocked", "waiting", "queued"}:
            state = status
        elif processing:
            state = "running"
        elif current_decision_status == "decision_ready":
            state = "ready"
        elif run or case.get("agent_activity") or current_decision_status:
            state = "recorded"
        else:
            state = "not_started"
        label = state.replace("_", " ").title()
        if processing:
            label = f"Case processing · last recorded stage: {stage}"
        elif lease_expired:
            label = f"Execution unconfirmed · recovery needed · last recorded stage: {stage}"
        elif state == "ready":
            label = "Decision ready"
        elif state == "recorded" and current_decision_status == "incomplete":
            label = "Comparison incomplete"
        return {
            "state": state,
            "case_processing": processing,
            "lease_expired": lease_expired,
            "recorded_stage": stage,
            "confirmed_executing_role": PORTFOLIO_ROLES["research"] if research_active and processing else None,
            "confirmed_executing_capability": "research" if research_active and processing else None,
            "lease_until": lease,
            "updated_at": execution.get("updated_at") or case.get("updated_at"),
            "label": label,
        }

    @staticmethod
    def _portfolio_cursor(
        cursor: str | None, filters: dict[str, Any], as_of: str
    ) -> tuple[str | None, str | None, str]:
        fingerprint = json_digest(filters)[:16]
        if not cursor:
            return None, None, as_of
        try:
            padding = "=" * (-len(cursor) % 4)
            decoded = json.loads(base64.urlsafe_b64decode(cursor + padding).decode())
            upper = str(decoded["upper"])
            after_time = str(decoded["after_time"])
            after_id = str(decoded["after_id"])
            if decoded["filters"] != fingerprint or upper > as_of:
                raise ValueError
            return after_time, after_id, upper
        except (
            binascii.Error, json.JSONDecodeError, KeyError, TypeError,
            UnicodeDecodeError, ValueError,
        ) as exc:
            raise ValueError("The portfolio cursor does not match these filters") from exc

    @staticmethod
    def _portfolio_page(
        rows: list[dict[str, Any]], *, filters: dict[str, Any], limit: int,
        cursor: str | None, as_of: str, time_key: str,
    ) -> tuple[list[dict[str, Any]], str | None, str]:
        after_time, after_id, upper = CaseRepository._portfolio_cursor(
            cursor, filters, as_of
        )
        bounded = [row for row in rows if str(row.get(time_key) or "") <= upper]
        bounded.sort(key=lambda row: (str(row.get(time_key) or ""), str(row["id"])), reverse=True)
        if after_time is not None and after_id is not None:
            bounded = [
                row for row in bounded
                if (str(row.get(time_key) or ""), str(row["id"]))
                < (after_time, after_id)
            ]
        page = bounded[:limit]
        next_cursor = None
        if len(bounded) > limit and page:
            fingerprint = json_digest(filters)[:16]
            last = page[-1]
            payload = json.dumps(
                {
                    "after_time": str(last.get(time_key) or ""),
                    "after_id": str(last["id"]),
                    "upper": upper,
                    "filters": fingerprint,
                },
                separators=(",", ":"),
            ).encode()
            next_cursor = base64.urlsafe_b64encode(payload).decode().rstrip("=")
        return page, next_cursor, upper

    def _portfolio_cases(
        self, data_class: str, *, region: str | None = None,
        stage: str | None = None, state: str | None = None, q: str | None = None,
        category_id: str | None = None,
        case_id: str | None = None,
    ) -> tuple[list[dict[str, Any]], str]:
        as_of = utc_now()
        cases = [
            case for case in self.list_cases()
            if (case["data_label"] == "development_fixture") == (data_class == "fixture")
        ]
        output = []
        query = match_text((q or "").strip())
        for case in cases:
            if category_id and case.get("category_id") != category_id:
                continue
            if case_id and case["id"] != case_id:
                continue
            item = dict(case)
            item["case_id"] = case["id"]
            item["requirement_version"] = case["active_requirement_version"]
            item["authority_version"] = case.get("active_authority_version", 1)
            item["execution"] = self._portfolio_state(case, as_of)
            item["location"] = self._portfolio_location(case)
            needs_buyer = bool(
                item["execution"]["state"] == "needs_buyer"
                or int(case.get("open_question_count") or 0)
                or int(case.get("replies_needing_review") or 0)
            )
            attention_reason = None
            if item["execution"]["state"] == "needs_buyer":
                attention_reason = (case.get("run") or {}).get("reason")
            elif case.get("replies_needing_review"):
                attention_reason = (
                    f"{case['replies_needing_review']} supplier "
                    f"{'reply needs' if case['replies_needing_review'] == 1 else 'replies need'} review."
                )
            elif case.get("open_question_count"):
                attention_reason = (
                    f"{case['open_question_count']} sourcing "
                    f"{'question remains' if case['open_question_count'] == 1 else 'questions remain'} unresolved."
                )
            item["buyer_attention"] = {
                "needs_buyer": needs_buyer,
                "reason": attention_reason,
            }
            item["attention_reason"] = attention_reason
            item["destination"] = {"case_id": case["id"], "view": "desk"}
            run = case.get("run") or {}
            steps = run.get("steps") or {}
            if region and item["location"]["region"] != region:
                continue
            if stage and run.get("stage") != stage and stage not in steps and stage not in (case.get("agent_activity") or {}):
                continue
            if state and not (
                (state == "needs_buyer" and item["buyer_attention"]["needs_buyer"])
                or (state != "needs_buyer" and item["execution"]["state"] == state)
            ):
                continue
            if query and not any(
                query in match_text(value)
                for value in (case["id"], case["display_reference"], case["title"], case["category_name"], case["category"], case["jurisdiction"])
            ):
                continue
            output.append(item)
        return output, as_of

    def portfolio(
        self, *, data_class: str = "recorded", region: str | None = None,
        stage: str | None = None, state: str | None = None, q: str | None = None,
        category_id: str | None = None,
        case_id: str | None = None, limit: int = 50, cursor: str | None = None, _search_rows: bool = False,
    ) -> dict[str, Any]:
        cases, as_of = self._portfolio_cases(
            data_class, region=region, stage=stage, state=state, category_id=category_id, q=q,
            case_id=case_id,
        )
        filters = {
            "data_class": data_class, "region": region, "stage": stage,
            "state": state, "q": (q or "").strip(), "case_id": case_id,"category_id":category_id,
            "limit": limit,
        }
        if _search_rows:
            return {"items": cases, "as_of": as_of}
        page, next_cursor, _ = self._portfolio_page(
            cases, filters=filters, limit=limit, cursor=cursor,
            as_of=as_of, time_key="updated_at",
        )
        roles = []
        for role_stage in PORTFOLIO_STAGES:
            states: dict[str, int] = {}
            assignments = 0
            for case in cases:
                run = case.get("run") or {}
                step = (case.get("agent_activity") or {}).get(role_stage) or (run.get("steps") or {}).get(role_stage)
                if run.get("stage") == role_stage:
                    step = {"status": run.get("status"), **(step or {})}
                if not step:
                    continue
                assignments += 1
                step_state = str(step.get("status") or "recorded")
                states[step_state] = states.get(step_state, 0) + 1
            roles.append({
                "stage": role_stage, "name": PORTFOLIO_ROLES[role_stage],
                "assignments": assignments, "states": states,
                "confirmed_running": sum(case["execution"].get("confirmed_executing_role") == PORTFOLIO_ROLES[role_stage] for case in cases),
            })
        case_ids = [case["id"] for case in cases]
        quote_revision_count = 0
        current_quote_count = 0
        if case_ids:
            marks = ",".join("?" for _ in case_ids)
            quote_revision_count = int(self.database.fetch_one(
                f"SELECT COUNT(*) AS count FROM quotations WHERE case_id IN ({marks})",
                case_ids,
            )["count"])
            current_quote_count = int(self.database.fetch_one(
                f"""SELECT COUNT(*) AS count FROM quotations q
                    WHERE q.case_id IN ({marks}) AND q.revision=(
                      SELECT MAX(q2.revision) FROM quotations q2
                      WHERE q2.case_id=q.case_id AND q2.supplier_id=q.supplier_id
                    )""",
                case_ids,
            )["count"])
        counts = {
            "cases": len(cases),
            "processing_cases": sum(case["execution"]["case_processing"] for case in cases),
            "needs_buyer_cases": sum(
                case["buyer_attention"]["needs_buyer"] for case in cases
            ),
            "supplier_records": sum(int(case.get("supplier_count") or 0) for case in cases),
            "current_quotations": current_quote_count,
            "quotation_revisions": quote_revision_count,
            "unmapped_cases": sum(case["location"]["region"] is None for case in cases),
        }
        warnings = []
        if counts["unmapped_cases"]:
            warnings.append({
                "code": "unmapped_cases",
                "message": f"{counts['unmapped_cases']} case locations are UAE-wide or unresolved.",
            })
        return {
            "as_of": as_of, "data_class": data_class, "filters": filters,
            "counts": counts, "roles": roles, "items": page,
            "total": len(cases), "next_cursor": next_cursor, "warnings": warnings,
        }

    def portfolio_suppliers(
        self, *, data_class: str = "recorded", region: str | None = None,
        stage: str | None = None, state: str | None = None, q: str | None = None,
        category_id: str | None = None,
        case_id: str | None = None, limit: int = 50, cursor: str | None = None, _search_rows: bool = False,
    ) -> dict[str, Any]:
        cases, as_of = self._portfolio_cases(
            data_class, region=region, stage=stage, state=state, category_id=category_id,
            case_id=case_id,
        )
        by_id = {case["id"]: case for case in cases}
        rows = self.database.fetch_all(
            """SELECT s.*, c.title AS case_title FROM suppliers s
               JOIN cases c ON c.id=s.case_id ORDER BY s.updated_at DESC, s.id DESC"""
        )
        latest = {
            row["supplier_id"]: self._decode_json_fields(row, "terms_json", "commercial_json")
            for row in self.database.fetch_all(
                """SELECT q.* FROM quotations q WHERE q.revision=(
                   SELECT MAX(q2.revision) FROM quotations q2
                   WHERE q2.case_id=q.case_id AND q2.supplier_id=q.supplier_id)"""
            )
        }
        pending = {
            row["supplier_id"]: int(row["count"])
            for row in self.database.fetch_all(
                """SELECT supplier_id,COUNT(*) AS count FROM messages
                   WHERE direction='inbound' AND status='needs_review' GROUP BY supplier_id"""
            )
        }
        query = match_text((q or "").strip())
        items = []
        for row in rows:
            case = by_id.get(row["case_id"])
            if not case or (case_id and row["case_id"] != case_id):
                continue
            if row["data_label"] == "development_fixture" and data_class != "fixture":
                continue
            if query and not any(
                query in match_text(value)
                for value in (row["id"], f"SUP-{row['serial_number']:03d}", row["name"], row["website"], row["case_title"])
            ):
                continue
            items.append({
                **self.current_qualification(row, case["context_fingerprint"]), "latest_quotation": latest.get(row["id"]),
                "pending_replies": pending.get(row["id"], 0),
                "case_state": case["execution"]["state"],
                "location": case["location"],
                "identity_status": "case_linked_record",
                "category_metadata": case['category_metadata'], "category_name":case['category_name'],
                "display_reference": f"SUP-{row['serial_number']:03d}",
                "logo_url": f"/api/catalogue-assets/{row['logo_asset_id']}" if row['logo_asset_id'] else None,
                "destination": {"case_id": row["case_id"], "view": "suppliers", "supplier_id": row["id"]},
            })
        filters = {
            "data_class": data_class, "region": region, "stage": stage,
            "state": state, "q": (q or "").strip(), "case_id": case_id,"category_id":category_id,
            "limit": limit,
        }
        if _search_rows:
            return {"items": items, "as_of": as_of}
        page, next_cursor, _ = self._portfolio_page(
            items, filters=filters, limit=limit, cursor=cursor,
            as_of=as_of, time_key="updated_at",
        )
        return {
            "as_of": as_of, "data_class": data_class, "filters": filters,
            "counts": {"supplier_records": len(items)}, "items": page,
            "total": len(items), "next_cursor": next_cursor, "warnings": [],
        }

    def portfolio_quotations(
        self, *, data_class: str = "recorded", region: str | None = None,
        stage: str | None = None, state: str | None = None, q: str | None = None,
        category_id: str | None = None,
        case_id: str | None = None, limit: int = 50, cursor: str | None = None, _search_rows: bool = False,
    ) -> dict[str, Any]:
        cases, as_of = self._portfolio_cases(
            data_class, region=region, stage=stage, state=state, category_id=category_id,
            case_id=case_id,
        )
        by_id = {case["id"]: case for case in cases}
        suppliers = {
            row["id"]: row for row in self.database.fetch_all("SELECT id,name FROM suppliers")
        }
        quote_rows = self.database.fetch_all(
            """SELECT q.* FROM quotations q WHERE q.revision=(
               SELECT MAX(q2.revision) FROM quotations q2
               WHERE q2.case_id=q.case_id AND q2.supplier_id=q.supplier_id)"""
        )
        items = []
        for row in quote_rows:
            case = by_id.get(row["case_id"])
            if not case or (case_id and row["case_id"] != case_id):
                continue
            decoded = self._decode_json_fields(row, "terms_json", "commercial_json")
            supplier = suppliers.get(row["supplier_id"], {})
            items.append({
                **decoded, "item_type": "quotation", "case_title": case["title"],
                "category_metadata":case['category_metadata'], "category_name":case['category_name'],
                "display_reference":f"QT-{row['serial_number']:03d}",
                "supplier_name": supplier.get("name", "Unknown supplier"),
                "data_label": case["data_label"],
                "review_state": "captured",
                "destination": {"case_id": row["case_id"], "view": "decision"},
            })
        for row in self.database.fetch_all(
            """SELECT m.* FROM messages m WHERE m.direction='inbound'
               AND m.status='needs_review' ORDER BY m.created_at DESC"""
        ):
            case = by_id.get(row["case_id"])
            if not case or (case_id and row["case_id"] != case_id):
                continue
            supplier = suppliers.get(row["supplier_id"], {})
            items.append({
                **row, "item_type": "raw_reply", "case_title": case["title"],
                "category_metadata":case['category_metadata'], "category_name":case['category_name'],
                "display_reference":f"MSG-{row['serial_number']:03d}",
                "supplier_name": supplier.get("name", "Unknown supplier"),
                "data_label": case["data_label"],
                "review_state": "needs_review", "received_at": row["created_at"],
                "destination": {"case_id": row["case_id"], "view": "suppliers", "supplier_id": row["supplier_id"]},
            })
        query = match_text((q or "").strip())
        if query:
            items = [
                item for item in items if any(
                    query in match_text(item.get(key))
                    for key in (
                        "id", "display_reference", "case_title", "supplier_name", "subject", "body",
                        "currency", "unit_price", "terms",
                    )
                )
            ]
        filters = {
            "data_class": data_class, "region": region, "stage": stage,
            "state": state, "q": (q or "").strip(), "case_id": case_id,"category_id":category_id,
            "limit": limit,
        }
        for item in items:
            item["sort_time"] = item.get("received_at") or item.get("created_at")
        if _search_rows:
            return {"items": items, "as_of": as_of}
        page, next_cursor, _ = self._portfolio_page(
            items, filters=filters, limit=limit, cursor=cursor,
            as_of=as_of, time_key="sort_time",
        )
        return {
            "as_of": as_of, "data_class": data_class, "filters": filters,
            "counts": {
                "quotations": sum(item["item_type"] == "quotation" for item in items),
                "replies_needing_review": sum(item["item_type"] == "raw_reply" for item in items),
            },
            "items": page, "total": len(items), "next_cursor": next_cursor,
            "warnings": [],
        }

    def portfolio_activity(
        self, *, data_class: str = "recorded", case_id: str | None = None,
        limit: int = 50, cursor: str | None = None,
    ) -> dict[str, Any]:
        cases, as_of = self._portfolio_cases(data_class)
        by_id = {case["id"]: case for case in cases}
        rows = []
        for row in self.database.fetch_all(
            "SELECT * FROM audit_log ORDER BY created_at DESC,id DESC"
        ):
            case = by_id.get(row["case_id"])
            if not case or (case_id and row["case_id"] != case_id):
                continue
            rows.append({
                **self._decode_json_fields(row, "detail_json"),
                "case_title": case["title"],
                "data_label": case["data_label"],
                "destination": {"case_id": row["case_id"], "view": "desk"},
            })
        filters = {"data_class": data_class, "case_id": case_id, "limit": limit}
        page, next_cursor, _ = self._portfolio_page(
            rows, filters=filters, limit=limit, cursor=cursor,
            as_of=as_of, time_key="created_at",
        )
        return {
            "as_of": as_of, "data_class": data_class, "filters": filters,
            "counts": {"events": len(rows)}, "items": page, "total": len(rows),
            "next_cursor": next_cursor, "warnings": [],
        }

    def portfolio_knowledge(
        self, *, data_class: str = "recorded", region: str | None = None,
        stage: str | None = None, state: str | None = None, q: str | None = None,
        category_id: str | None = None,
        case_id: str | None = None,
        limit: int = 50, cursor: str | None = None, _search_rows: bool = False,
    ) -> dict[str, Any]:
        cases, as_of = self._portfolio_cases(
            data_class, region=region, stage=stage, state=state, category_id=category_id,
            case_id=case_id,
        )
        by_id = {case["id"]: case for case in cases}
        suppliers = {
            row["id"]: row["name"] for row in self.database.fetch_all("SELECT id,name FROM suppliers")
        }
        query = match_text((q or "").strip())
        items = []
        for row in self.database.fetch_all(
            """SELECT * FROM evidence WHERE confidentiality='reusable'
               AND evidence_status IN ('supported','supplier_stated')
               ORDER BY created_at DESC,id DESC"""
        ):
            case = by_id.get(row["case_id"])
            if not case or (case_id and row["case_id"] != case_id):
                continue
            decoded = self._decode_json_fields(row, "value_json")
            if query and not any(
                query in match_text(value)
                for value in (f"EV-{row['serial_number']:03d}", *(decoded.get(key) for key in ("claim_key", "source_label", "passage", "value")))
            ):
                continue
            valid_until = row.get("valid_until")
            if not valid_until:
                freshness_warning = "No expiry supplied; recheck required."
            else:
                try:
                    expiry = datetime.fromisoformat(valid_until)
                    expiry = expiry.replace(tzinfo=expiry.tzinfo or UTC).astimezone(UTC)
                    as_instant = datetime.fromisoformat(as_of).astimezone(UTC)
                    freshness_warning = "Recorded validity has expired; recheck required." if expiry <= as_instant else None
                except (ValueError, TypeError):
                    freshness_warning = "Validity could not be read; recheck required."
            items.append({
                **decoded, "case_title": case["title"],
                "category_metadata":case['category_metadata'], "category_name":case['category_name'],
                "display_reference":f"EV-{row['serial_number']:03d}",
                "category": case["category"], "jurisdiction": case["jurisdiction"],
                "data_label": case["data_label"],
                "supplier_name": suppliers.get(row["supplier_id"]),
                "freshness_warning": freshness_warning,
                "destination": {"case_id": row["case_id"], "view": "evidence", "evidence_id": row["id"]},
            })
        filters = {
            "data_class": data_class, "region": region, "stage": stage,
            "state": state, "q": (q or "").strip(), "case_id": case_id,"category_id":category_id,
            "limit": limit,
        }
        if _search_rows:
            return {"items": items, "as_of": as_of}
        page, next_cursor, _ = self._portfolio_page(
            items, filters=filters, limit=limit, cursor=cursor,
            as_of=as_of, time_key="created_at",
        )
        return {
            "as_of": as_of, "data_class": data_class, "filters": filters,
            "counts": {"permitted_observations": len(items)}, "items": page,
            "total": len(items), "next_cursor": next_cursor, "warnings": [],
        }

    def search(self, *, q: str, scope: SearchScope, type: str = "all", limit: int = 5, cursor: str | None = None) -> dict[str, Any]:
        """Return typed pages of authorized matches, with changed-data detection.

        Candidate sets and projections share one SQLite read snapshot. Continuation
        rechecks access and the complete matching-data fingerprint; it never mixes
        changed sets or accepts a cursor from another query/scope/group.
        """
        query = normalize_query(q)
        kinds = ("cases", "suppliers", "quotations", "knowledge")
        if type not in ("all", *kinds) or not 1 <= limit <= 20 or (cursor and type == "all"):
            raise SearchError("Choose one result group when continuing search.", "search_cursor_invalid")
        params = scope.model_dump()
        groups = []
        with self.database.read_snapshot():
            as_of = utc_now()
            for group in kinds if type == "all" else (type,):
                read = {"cases": self.portfolio, "suppliers": self.portfolio_suppliers,
                        "quotations": self.portfolio_quotations, "knowledge": self.portfolio_knowledge}[group]
                rows = read(**params, q=query, _search_rows=True)["items"]
                rows.sort(key=lambda row: (str(row.get("sort_time") or row.get("updated_at") or row.get("created_at") or ""), str(row["id"])), reverse=True)
                items = [self._search_result(group, row) for row in rows]
                snapshot = json_digest(items)
                identity = json_digest({"q": query, "scope": params, "group": group, "limit": limit})
                start = 0
                if cursor:
                    try:
                        data = json.loads(base64.urlsafe_b64decode(cursor + "=" * (-len(cursor) % 4)))
                        if data["identity"] != identity or data["version"] != 1:
                            raise ValueError
                        if data["snapshot"] != snapshot:
                            raise SearchError("Saved records or access changed. Refresh this search before loading more.", "search_changed", 409)
                        start = next(i + 1 for i, item in enumerate(items) if item["key"] == data["after"])
                    except SearchError:
                        raise
                    except (ValueError, TypeError, KeyError, StopIteration, UnicodeDecodeError, binascii.Error) as exc:
                        raise SearchError("This search page no longer matches the query and filters. Refresh the search.", "search_cursor_invalid") from exc
                page = items[start:start + limit]
                next_cursor = None
                if start + len(page) < len(items) and page:
                    payload = {"version": 1, "identity": identity, "snapshot": snapshot, "after": page[-1]["key"]}
                    next_cursor = base64.urlsafe_b64encode(json_text(payload).encode()).decode().rstrip("=")
                groups.append({"kind": group, "items": page, "total": len(items), "next_cursor": next_cursor, "snapshot_key": snapshot})
        return SearchResponse.model_validate({"query": query, "scope": params, "groups": groups, "as_of": as_of}).model_dump()

    @staticmethod
    def _search_result(group: str, row: dict[str, Any]) -> dict[str, Any]:
        kind = {"cases": "case", "suppliers": "supplier", "quotations": "quotation", "knowledge": "evidence"}[group]
        if row.get("item_type") == "raw_reply":
            kind = "reply"
        target = {"kind": kind, "case_id": row.get("case_id") or row["id"]}
        if kind in ("supplier", "quotation", "reply"):
            target["supplier_id"] = row["id"] if kind == "supplier" else row["supplier_id"]
        if kind in ("quotation", "reply", "evidence"):
            target[{"quotation": "quotation_id", "reply": "message_id", "evidence": "evidence_id"}[kind]] = row["id"]
        value = row.get("body") or row.get("subject") or row.get("passage") or row.get("value") or row.get("terms")
        if isinstance(value, dict):
            value = "; ".join(f"{key.replace('_', ' ')}: {val}" for key, val in value.items() if val not in (None, "", [], {}))
        elif isinstance(value, list):
            value = "; ".join(str(v) for v in value if v not in (None, "", [], {}))
        excerpt = " ".join(str(value).split()) if value not in (None, "", [], {}) else None
        if excerpt and len(excerpt) > 240:
            excerpt = excerpt[:237] + "…"
        freshness = None
        if kind == "evidence":
            warning = row.get("freshness_warning")
            freshness = {"state": "expired" if warning and "expired" in warning else "unknown" if warning or not row.get("valid_until") else "valid_until", "valid_until": row.get("valid_until"), "warning": warning}
        title = row.get("title") or row.get("name") or row.get("supplier_name") or row["id"]
        if kind == "evidence":
            title = str(row.get("claim_key") or "Source claim").replace("_", " ")
        elif kind == "reply":
            title = row.get("subject") or "Supplier reply"
        return {"key": f"{kind}:{row['id']}", "kind": kind,
                "title": str(title),
                "context": str(row.get("case_title") or row.get("category_name") or row.get("category") or "Saved sourcing case"),
                "source_label": row.get("source_label"), "support_state": row.get("evidence_status"),
                "freshness": freshness, "revision": row.get("revision"), "excerpt": excerpt, "target": target}

    def get_case(self, case_id: str) -> dict[str, Any] | None:
        if not self.allows_case(case_id):
            return None
        row = self.database.fetch_one("SELECT * FROM cases WHERE id=?", (case_id,))
        return self.catalogue_case(self._decode_case(row)) if row else None

    def require_case(self, case_id: str) -> dict[str, Any]:
        case = self.get_case(case_id)
        if not case:
            raise KeyError(f"Case {case_id} was not found")
        return case

    def get_case_view(self, case_id: str, *, as_of=None) -> dict[str, Any]:
        with self.database.read_snapshot():
            return self._case_view(case_id, as_of=as_of or clock())

    def _case_view(self, case_id: str, *, as_of) -> dict[str, Any]:
        case = self.require_case(case_id)
        from saqr.controls.budget import budget_view
        with self.database.read_snapshot() as connection:
            case["operating_budget"] = budget_view(connection, case_id)
        case["authority_versions"] = self.authority_versions(case_id)
        case["requirement_versions"] = self.requirement_versions(case_id)
        case["requirements"] = (
            case["requirement_versions"][-1] if case["requirement_versions"] else None
        )
        case["suppliers"] = self.suppliers(case_id)
        for supplier in case["suppliers"]:
            supplier["context_fingerprint"] = self.context_fingerprint(
                case_id, supplier["id"], as_of=as_of
            )
        case["evidence"] = self.evidence(case_id, as_of=as_of)
        if case['completion'].get('tender_scoring'):
            from saqr.storage.tender_scoring import projection as tender_projection
            case['tender_scoring'] = tender_projection(self, case_id, as_of=as_of)
        case["quotations"] = self.quotations(case_id)
        case["conditions"] = self.database.fetch_all(
            "SELECT * FROM commercial_conditions WHERE case_id=? ORDER BY created_at",
            (case_id,),
        )
        case["messages"] = self.database.fetch_all(
            "SELECT * FROM messages WHERE case_id=? ORDER BY created_at,rowid", (case_id,)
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
        case["context_fingerprint"] = self.context_fingerprint(case_id, as_of=as_of)
        case["suppliers"] = [self.current_qualification(s, case["context_fingerprint"]) for s in case["suppliers"]]
        case["qualifications"] = [
            {"supplier_id": s["id"], "supplier_name": s["name"], "gates": s["qualification_gates"],
             "qualification_status": s["qualification_status"], "is_stale": s["qualification_is_stale"]}
            for s in case["suppliers"] if s.get("qualification_checked_at")
        ]
        from saqr.storage.working_brief import purchase_budget_aed
        budget = purchase_budget_aed(self, case_id)
        case["purchase_budget_aed"] = budget
        for package in case["decision_packages"]:
            package["is_stale"] = (
                package.get("context_fingerprint") != case["context_fingerprint"]
                or package['recommendation'].get('purchase_budget_aed') != budget
            )
        case["documents"] = self.database.fetch_all(
            "SELECT id,filename,media_type,sha256,extraction_status,created_at,agent,supplier_id,role_contract_version,capability FROM documents WHERE case_id=? ORDER BY rowid DESC",
            (case_id,),
        )
        case['documents'] = [project_role(row) for row in case['documents']]
        case['agent_analyses'] = [self._decode_json_fields(project_role(row),'body_json','model_json') for row in self.database.fetch_all('SELECT * FROM agent_analyses WHERE case_id=? ORDER BY rowid DESC',(case_id,))]
        from saqr.language.extraction.commercial import obsolete_commercial_review
        from saqr.workflows.quote_results import project_run
        for analysis in case['agent_analyses']:
            project_run(analysis)
            analysis['is_stale'] = (analysis['context_fingerprint'] != case['context_fingerprint']
                or capability_of(analysis) == 'comparison' and obsolete_commercial_review(analysis['model'],analysis['body'].get('offer')))
            source_hash = analysis['model'].get('question_review', {}).get('source_pages_sha256')
            if source_hash:
                original = self.database.fetch_one('SELECT pages_json FROM documents WHERE id=? AND case_id=?', (analysis['document_id'],case_id))
                analysis['is_stale'] |= not original or source_hash != json_digest(read_json(original['pages_json'], []))
        from saqr.workflows.agent_conversation import conversations
        case["agent_conversations"] = conversations(self, case_id)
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
        from saqr.workflows.market_research import research_view
        case["research"] = research_view(self, case_id)
        case["activity"] = [
            self._decode_json_fields(row, "detail_json")
            for row in self.database.fetch_all(
                "SELECT * FROM audit_log WHERE case_id=? ORDER BY created_at DESC,rowid DESC LIMIT 100",
                (case_id,),
            )
        ]
        case["agent_activity"] = self.agent_activity(case)
        case["conversation_activity"] = self.conversation_activity(case_id)
        case["agent_entries"] = self.agent_entries(case_id)
        case["agent_jobs"] = self.agent_jobs(case)
        from saqr.workflows.source_summary import source_summary
        # Creation can build an internal view before the route grants its new
        # case. The summary is published only after the native grant exists.
        from saqr.controls.operations import ACTOR
        from saqr.controls.access import AccessService
        actor=ACTOR.get()
        access=AccessService(self.database)
        if not actor or actor.startswith('fixture:') or access.permits(access.get_principal(actor),'case:view',case_id)[0]:
            case['source_summary'] = source_summary(self,case_id)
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
        *, _connection=None,
    ) -> int:
        self.require_case(case_id)
        now = utc_now()
        with (nullcontext(_connection) if _connection is not None else self.database.transaction()) as connection:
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
            from saqr.workflows.goal_runner import source_changed
            source_changed(self, connection, case_id)
        if _connection is None:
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
        general_calls = self.database.fetch_all("""SELECT m.id,m.provider,m.model_id,m.model_version,m.prompt_version,
            m.status,m.latency_ms,m.input_units,m.output_units,m.cost,m.created_at,m.origin,m.usage_state,m.agent,m.task,m.role_contract_version,m.capability,
            a.cost_aed estimated_cost_aed,a.charged_units
            FROM model_calls m LEFT JOIN research_actions a ON a.model_call_id=m.id
            WHERE m.case_id=? ORDER BY m.created_at DESC,m.id DESC LIMIT 100""", (case_id,))
        from saqr.controls.budget import budget_view
        with self.database.read_snapshot() as connection:
            case_budget = budget_view(connection, case_id)
        return {
            "scope": "local",
            "case": {
                "id": case_id, "title": case["title"], "status": case["status"],
                "phase": case["phase"],
                "requirement_version": case["active_requirement_version"],
                "authority_version": case["active_authority_version"],
                "run": run,
            },
            "operating_budget": case_budget,
            "agent_activity": self.agent_activity({**case, "context_fingerprint": self.context_fingerprint(case_id)}),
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
            "model_calls": [project_role(row) for row in general_calls],
            "activity": self.database.fetch_all(
                """SELECT id,actor,event_type,created_at FROM audit_log
                   WHERE case_id=? ORDER BY created_at DESC LIMIT 100""", (case_id,),
            ),
        }

    def revise_requirements(
        self, case_id, requirements, unresolved, note, expected_version=None,
    ) -> int:
        self.require_case(case_id)
        with self.database.transaction() as connection:
            version = self.write_requirement_revision(connection, case_id, requirements, unresolved,
                                                       note, expected_version)
        self.wake_run(case_id)
        return version

    def write_requirement_revision(self, connection, case_id, requirements, unresolved,
                                   note, expected_version=None, *, actor="buyer") -> int:
        """Native mutation shared by legacy revision and atomic goal-first confirmation."""
        now = utc_now()
        self._validate_requirement_sources(connection, case_id, requirements)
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
                actor,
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
            actor,
            "requirements_revised",
            {"version": next_version, "note": note},
        )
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
        with self.database.transaction() as connection:
            supplier_id = self._add_supplier(connection, case_id, name=name, website=website,
                                             identity_key=identity_key, data_label=data_label)
        self.wake_run(case_id)
        return supplier_id

    def _add_supplier(self, connection, case_id, *, name, website, identity_key=None, data_label="user_supplied"):
        """Same validations with a caller-owned transaction; never commits or wakes."""
        supplier_id = new_id("supplier")
        now = utc_now()
        normalized_name = normalize_identity(name)
        website_key = supplier_website(website)
        identity = identity_key or normalized_name + ("-" + hashlib.sha256(website_key.encode()).hexdigest()[:16] if website_key else "")
        if (
            connection.execute(
                "SELECT status FROM cases WHERE id=?", (case_id,)
            ).fetchone()[0]
            == "stopped"
        ):
            raise ValueError("The buyer stopped this case")
        existing = connection.execute(
            "SELECT id,name,website,identity_key FROM suppliers WHERE case_id=?", (case_id,)
        ).fetchall()
        for candidate in existing:
            if normalize_identity(candidate["name"]) == normalized_name and supplier_website(candidate["website"]) == website_key:
                return str(candidate["id"])
            if candidate["identity_key"] == identity:
                raise ValueError("This supplier identity belongs to a different company. Review the name and website.")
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
                ROLE_GUIDANCE_LABELS['outreach'],
                data_label,
                now,
                now,
            ),
        )
        self._audit(
            connection,
            case_id,
            ROLE_GUIDANCE_LABELS['research'],
            "supplier_added",
            {"supplier_id": supplier_id},
        )
        from saqr.workflows.goal_runner import source_changed
        source_changed(self, connection, case_id)
        return supplier_id

    def record_qualification(self, case_id: str, rows: list[dict[str, Any]], fingerprint: str, *, _guard=None) -> None:
        now = utc_now()
        with self.database.transaction() as connection, self.database.bind_reads(connection):
            if _guard: _guard(connection)
            self.require_result_publication(case_id, connection)
            from saqr.storage.document_coverage import status as coverage_status
            if any(row['qualification_status'] == 'qualified' for row in rows) and not coverage_status(connection, case_id)['complete']:
                raise ValueError('Review selected document text before recording a qualified supplier')
            if self.context_fingerprint(case_id) != fingerprint or self.require_case(case_id)["status"] == "stopped":
                raise ValueError("Case changed while checking suppliers. Check again.")
            for row in rows:
                self.require_supplier(case_id, row["supplier_id"])
                connection.execute("""UPDATE suppliers SET qualification_status=?,qualification_fingerprint=?,
                    qualification_gates_json=?,qualification_checked_at=?,updated_at=? WHERE id=? AND case_id=?""",
                    (row["qualification_status"], fingerprint, json_text(row["gates"]), now, now, row["supplier_id"], case_id))
            self._audit(connection, case_id, ROLE_GUIDANCE_LABELS['qualification'], "suppliers_qualified",
                        {"context_fingerprint": fingerprint, "assessments": rows})

    def require_result_publication(self, case_id: str, connection) -> None:
        """Final native authority applies to legacy and goal-first results alike."""
        from saqr.controls.operations import actor_for, AdmissionDenied, RuntimeControl
        from saqr.storage.working_brief import require_goal_open
        if self.require_case(case_id)['status'] == 'stopped':
            raise ValueError('The buyer stopped this case')
        try:
            actor_for(self, case_id)
        except (AdmissionDenied, KeyError) as exc:
            raise PermissionError('Current account or case permission no longer permits this work') from exc
        RuntimeControl(self.database).require_accepting(connection)
        require_goal_open(self, case_id, connection)

    def require_result_read(self, case_id: str, *, timeout: float = 10) -> None:
        """A committed result does not grant permission to return its content."""
        from saqr.controls.operations import ACTOR
        from saqr.controls.access import AccessService
        with self.database.read_snapshot(fresh=True, timeout=timeout):
            actor = ACTOR.get()
            case = self.require_case(case_id)
            if case['data_label'] == 'development_fixture' and actor in (None, 'fixture:' + case_id):
                return
            try:
                access = AccessService(self.database)
                allowed = access.permits(access.get_principal(actor), 'case:view', case_id)[0]
            except KeyError:
                allowed = False
            if not allowed:
                raise PermissionError('Current account or case permission no longer permits this result')

    @staticmethod
    def current_qualification(supplier: dict[str, Any], fingerprint: str) -> dict[str, Any]:
        previous = supplier["qualification_status"]
        checked = bool(supplier.get("qualification_checked_at") or previous not in {"unknown", "not_assessed"})
        stale = checked and supplier.get("qualification_fingerprint") != fingerprint
        return {**supplier, "qualification_previous_status": previous, "qualification_is_stale": stale,
                "qualification_status": "needs_check" if stale else previous,
                "qualification_gates": read_json(supplier.get("qualification_gates_json"), [])}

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
        self.require_case(case_id)
        with self.database.transaction() as connection, self.database.bind_reads(connection):
            raw = record.get('value')
            if isinstance(raw, dict) and raw.get('value_type') == 'money':
                from saqr.contracts.money import MoneyError
                from saqr.language.matching.facts import bound_value
                version = self.require_case(case_id)['active_requirement_version']
                rule = next((r for v in self.requirement_versions(case_id) if v['version'] == version
                             for r in v['requirements'] if r['key'] == record['claim_key']), None)
                if not rule or rule.get('value_type') != 'money' or any(
                        raw.get(key) != rule.get(key) for key in ('currency', 'unit')):
                    raise MoneyError('Money evidence must match the current selected requirement currency and basis')
                quote = next((q for q in self.quotations(case_id) if q['id'] == raw.get('subject_ref')), None) if raw.get('subject_kind') == 'offer' else None
                bound_value(record, case_id=case_id, requirement_version=version, quote=quote,
                            source_context=self.money_source_context(case_id, record))
            evidence_id = self._add_evidence(connection, case_id, record)
        self.wake_run(case_id)
        return evidence_id

    def _add_evidence(self, connection, case_id, record):
        """Record evidence under the caller's existing write transaction."""
        supplier_id = record.get("supplier_id")
        if supplier_id and not connection.execute("SELECT id FROM suppliers WHERE id=? AND case_id=?", (supplier_id, case_id)).fetchone():
            raise PermissionError("Supplier is not available in this case")
        evidence_id, now = new_id("evidence"), utc_now()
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
        if record.get("document_id"):
            document = connection.execute(
                "SELECT supplier_id FROM documents WHERE id=? AND case_id=?", (record["document_id"], case_id),
            ).fetchone()
            if document["supplier_id"] and document["supplier_id"] != supplier_id:
                raise PermissionError("Document belongs to another supplier")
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
                record.get("observed_at") or "",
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
        from saqr.workflows.goal_runner import source_changed
        source_changed(self, connection, case_id)
        return evidence_id

    def evidence(
        self, case_id: str, supplier_id: str | None = None, *, as_of=None
    ) -> list[dict[str, Any]]:
        if supplier_id:
            self.require_supplier(case_id, supplier_id)
            rows = self.database.fetch_all(
                "SELECT * FROM evidence WHERE case_id=? AND supplier_id=? ORDER BY created_at DESC,rowid DESC",
                (case_id, supplier_id),
            )
        else:
            rows = self.database.fetch_all(
                "SELECT * FROM evidence WHERE case_id=? ORDER BY created_at DESC,rowid DESC",
                (case_id,),
            )
        from saqr.storage.supplier_evidence_links import attach
        return attach(self.database, case_id, [self._decode_json_fields(row, "value_json") for row in rows],
                      as_of=as_of or clock())

    @staticmethod
    def reconciled_money_document_text(document, passage, page=None):
        """Reconcile retained document representations without repairing either.

        Callers resolve native rights and identities in their existing snapshot.
        Only whitespace may differ; governing text retains original page content.
        """
        if (not document or document['extraction_status'] != 'extracted'
                or not isinstance(document['extracted_text'], str)
                or not document['extracted_text'].strip()
                or not isinstance(passage, str) or not passage.strip()):
            return None
        try:
            pages = read_json(document['pages_json'], [])
        except (TypeError, ValueError):
            return None
        if (not isinstance(pages, list) or not pages
                or any(not isinstance(p, dict) or not isinstance(p.get('text'), str)
                       or type(p.get('page')) not in (int, str) or not str(p['page']).strip() for p in pages)
                or len({str(p['page']) for p in pages}) != len(pages)):
            return None
        selected = [p for p in pages if page is None or str(p['page']) == str(page)]
        text = '\n\n'.join(p['text'] for p in pages)
        whole_document = page is None and passage.split() == text.split()
        if (page is not None and len(selected) != 1
                or not whole_document and (not any(passage in p['text'] for p in selected)
                    or sum(p['text'].count(passage) for p in pages) != 1)):
            return None
        if text.split() != document['extracted_text'].split():
            return None
        return text

    def retained_financial_source(self, case_id, record, *, quote=None, as_of=None):
        """Resolve an existing document or audited inbound quote, without attestations."""
        self.require_case(case_id)
        supplier_id = record.get('supplier_id')
        if not supplier_id:
            return None
        self.require_supplier(case_id, supplier_id)
        if record.get('case_id', case_id) != case_id:
            return None
        context = dict(case_id=case_id, supplier_id=supplier_id,
                       quotation_id=None, source_evidence_id=None, document_id=None, message_id=None, pages=None)

        def document_text(ident):
            doc = self.database.fetch_one('SELECT * FROM documents WHERE id=? AND case_id=? AND supplier_id=?',
                                          (ident, case_id, supplier_id))
            text = self.reconciled_money_document_text(doc, record.get('passage'), record.get('page'))
            if (text is None and quote and doc and doc['extraction_status']=='extracted'
                    and doc['filename'].lower().endswith('.pdf') and record.get('page') is None
                    and record.get('passage')==doc['extracted_text'][:10000]):
                # New, explicitly reviewed PDF comparisons only. Verify every
                # cell against the whole ordinary reading. The caller also
                # verifies both representations against the original bytes.
                from saqr.language.extraction.pdf_quote import original_agrees
                from saqr.storage.document_coverage import status, inventory
                with self.database.read_snapshot() as con:
                    reviewed = con.execute("""SELECT 1 FROM agent_analyses
                        WHERE case_id=? AND document_id=? AND supplier_id=?
                        AND json_extract(body_json,'$.pdf_pair')=1
                        AND json_array_length(body_json,'$.pdf_review.blockers')=0""",
                        (case_id,ident,supplier_id)).fetchone()
                    if (reviewed and status(con,case_id)['complete']
                            and ident in {s['document_id'] for s in inventory(con,case_id)['segments']}
                            and original_agrees(read_json(doc['pages_json'],[]),doc['extracted_text'])):
                        text = doc['extracted_text']
            if text is None:
                return None
            retained_pages=read_json(doc['pages_json'],[])
            if any(p.get('reading',{}).get('method')=='local_ocr'
                   or p.get('reading',{}).get('original_review_required') is True for p in retained_pages):
                from saqr.storage.document_coverage import inventory, status
                with self.database.read_snapshot() as review_con:
                    reviewed=inventory(review_con,case_id)
                    if (not status(review_con,case_id)['complete']
                            or ident not in {s['document_id'] for s in reviewed['segments']}):
                        return None
            context['document_id'] = ident
            context['pages'] = read_json(doc['pages_json'])
            return text

        if quote:
            if quote['case_id'] != case_id or quote['supplier_id'] != supplier_id:
                return None
            context['quotation_id'] = quote['id']
            source = self.database.fetch_one('SELECT * FROM evidence WHERE id=? AND case_id=? AND supplier_id=?',
                                              (quote['source_evidence_id'], case_id, supplier_id))
            if (not source or source['evidence_status'] not in {'supported', 'supplier_stated'}
                    or expired(source.get('valid_until'), as_of=as_of)):
                return None
            context['source_evidence_id'] = source['id']
            if record.get('document_id') and record['document_id'] != source.get('document_id'):
                return None
            if source.get('document_id'):
                text = document_text(source['document_id'])
            else:
                audits = [read_json(row['detail_json']) for row in self.database.fetch_all(
                    "SELECT detail_json FROM audit_log WHERE case_id=? AND event_type='quotation_recorded'", (case_id,))]
                if any(not isinstance(a, dict) for a in audits):
                    return None
                origins = [a for a in audits if a.get('quotation_id') == quote['id']]
                if (len(origins) != 1 or origins[0].get('supplier_id') != supplier_id
                        or type(origins[0].get('revision')) is not int or origins[0]['revision'] != quote['revision']
                        or not isinstance(origins[0].get('source_message_id'), str) or not origins[0]['source_message_id']):
                    return None
                message = self.database.fetch_one(
                    "SELECT * FROM messages WHERE id=? AND case_id=? AND supplier_id=? AND direction='inbound' AND status='reviewed'",
                    (origins[0]['source_message_id'], case_id, supplier_id))
                if not message or not isinstance(message['body'], str) or source['passage'] != message['body']:
                    return None
                context['message_id'] = message['id']
                text = message['body']
                context['pages'] = [{'page':1, 'text':text}]
        elif record.get('document_id'):
            text = document_text(record['document_id'])
        else:
            return None
        if not text or not record.get('passage') or (text.count(record['passage']) != 1
                and text.split() != record['passage'].split()):
            return None
        return {**context, 'text':text}

    def money_source_context(self, case_id, record, *, as_of=None):
        """Typed Money binding over the same native origin used by commercial evidence."""
        case = self.require_case(case_id)
        raw = record.get('value')
        if (not isinstance(raw, dict) or raw.get('value_type') != 'money'
                or raw.get('case_id') != case_id
                or type(raw.get('requirement_version')) is not int
                or raw['requirement_version'] != case['active_requirement_version']):
            return None
        quote = None
        if raw.get('subject_kind') == 'offer':
            quote = self.database.fetch_one('SELECT * FROM quotations WHERE id=? AND case_id=? AND supplier_id=?',
                (raw.get('subject_ref'), case_id, record.get('supplier_id')))
            if not quote or not isinstance(raw.get('currency'), str) or raw['currency'].upper() != quote['currency']:
                return None
        origin = self.retained_financial_source(case_id, record, quote=quote, as_of=as_of)
        if origin:
            # Keep the established typed Money context/fingerprint representation.
            return {key:value for key,value in {**origin, 'requirement_version':case['active_requirement_version']}.items() if key != 'pages'}
        return None

    def verified_document_pages(self, case_id, document_id, *, read_timeout=10):
        """Verify each native representation against its exact original, for review.

        Ordinary and positioned text need not equal each other. Financial use
        still requires their separate existing reconciliation and source controls.
        """
        from saqr.integrations.documents.parser import extract_pages, extract_text, retained_document_text
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from pypdf.errors import PdfReadError
        from zipfile import BadZipFile
        from xml.etree.ElementTree import ParseError
        self.require_result_read(case_id, timeout=read_timeout)
        self.require_case(case_id)
        doc = self.database.fetch_one('SELECT * FROM documents WHERE id=? AND case_id=?', (document_id, case_id))
        if not doc or doc['extraction_status'] != 'extracted':
            return None
        if doc.get('supplier_id'):
            self.require_supplier(case_id, doc['supplier_id'])
        try:
            source = Path(doc['storage_path'])
            if source.is_symlink() or source.resolve().parent.name != case_id or not source.name.startswith(document_id+'-'):
                return None
            with source.open('rb') as stream:
                raw = stream.read(25*1024*1024+1)
            if len(raw) > 25*1024*1024 or hashlib.sha256(raw).hexdigest() != doc['sha256']:
                return None
            with TemporaryDirectory(prefix='saqr-document-source-') as folder:
                snapshot = Path(folder)/('source'+source.suffix)
                snapshot.write_bytes(raw)
                snapshot.chmod(0o600)
                retained = read_json(doc['pages_json'], [])
                selected = tuple(p['page'] for p in retained if p.get('reading', {}).get('selection') == 'explicit_page')
                receipts = self.database.fetch_all("SELECT detail_json FROM audit_log WHERE case_id=? AND event_type='document_uploaded' AND json_extract(detail_json,'$.document_id')=?",
                                                   (case_id, document_id))
                recorded = [read_json(row['detail_json']) for row in receipts]
                if selected or any('image_pages' in item for item in recorded):
                    if len(recorded) != 1 or recorded[0].get('image_pages') != sorted(selected):
                        return None
                options = {'image_pages': selected} if selected else {}
                reader = extract_pages
                table_scan = any(p.get('reading', {}).get('table_scan') for p in retained)
                if table_scan or any('table_scan' in item for item in recorded):
                    if (selected or len(recorded) != 1 or recorded[0].get('table_scan') != 1
                            or not table_scan or capability_of(doc) != 'comparison'):
                        return None
                    from saqr.integrations.documents.parser import extract_commercial_pages
                    reader = extract_commercial_pages
                elif (any(p.get('reading', {}).get('selection') == 'numbered_scan' for p in retained)
                        or any('numbered_scans' in item for item in recorded)):
                    if (selected or len(recorded) != 1 or recorded[0].get('numbered_scans') is not True
                            or capability_of(doc) != 'comparison'):
                        return None
                    from saqr.integrations.documents.parser import extract_commercial_pages
                    reader = extract_commercial_pages
                if any('image_input' in p.get('reading', {}) for p in retained):
                    options['image_inputs'] = True
                pages = reader(snapshot, doc['media_type'], **options)
                text = retained_document_text(snapshot, doc['media_type'], pages)
            retained = read_json(doc['pages_json'], [])
            comparison_pages = pages
            for index, (fresh, saved) in enumerate(zip(pages, retained)):
                current_reading, old_reading = fresh.get('reading', {}), saved.get('reading', {})
                if 'image_input' in current_reading and 'image_input' not in old_reading:
                    from copy import deepcopy
                    if comparison_pages is pages:
                        comparison_pages = list(pages)
                    fresh = deepcopy(fresh)
                    fresh['reading'].pop('image_input')
                    comparison_pages[index] = fresh
                    current_reading = fresh['reading']
                if (current_reading.get('method') == old_reading.get('method') == 'local_ocr'
                        and type(current_reading.get('version')) is int and current_reading['version'] == 3
                        and type(old_reading.get('version')) is int and old_reading['version'] == 2):
                    # Verify a saved v2 reading in its exact original format.
                    # Only new advisory geometry is omitted from this temporary
                    # comparison; saved source text/alternatives are never repaired.
                    from copy import deepcopy
                    if comparison_pages is pages:
                        comparison_pages = list(pages)
                    projected = deepcopy(fresh)
                    for row in projected.get('rows', []):
                        for cell in row['cells']:
                            cell.pop('width', None)
                            cell.pop('height', None)
                    projected['reading'].pop('layout_geometry', None)
                    projected['reading']['version'] = 2
                    comparison_pages[index] = projected
            visual_only = any('image_input' in p.get('reading', {}) for p in retained)
            if (not pages or (not text.strip() and not visual_only) or text.split() != doc['extracted_text'].split() or len(pages) != len(retained)
                    or any(str(a['page']) != str(b['page']) or a['text'].split() != b['text'].split()
                           or a.get('rows', []) != b.get('rows', [])
                           or a.get('reading') != b.get('reading')
                           for a,b in zip(comparison_pages,retained))):
                return None
        except (OSError, ValueError, TypeError, KeyError, EOFError, IndexError, PdfReadError, BadZipFile, ParseError):
            return None
        self.require_result_read(case_id, timeout=read_timeout)
        return retained

    def financial_source_contexts(self, case_id, *, as_of=None, document_id=None):
        """Current native origins for generic commercial financial use, never DTO attestations.

        Retained generic numbers and missing origins remain readable, without
        gaining financial authority. Documents use the same complete-representation
        reconciliation as typed Money. Message origins require the native quote audit.
        """
        from saqr.contracts.commercial import CommercialOffer
        from saqr.contracts.money import selected_amount
        from saqr.language.extraction.commercial import validate_sources
        from saqr.agents.commercial_analysis import verified_offer_source
        self.require_result_read(case_id)
        case = self.require_case(case_id)
        components = {c['key']:c for c in (case['completion'].get('tco') or {}).get('components', [])}
        as_of = as_of or clock()
        result = {}
        checked_documents = {}

        def original_matches(origin):
            ident = origin.get('document_id')
            if not ident:
                return bool(origin.get('message_id'))
            if ident not in checked_documents:
                checked_documents[ident] = self.verified_document_pages(case_id, ident) is not None
            return checked_documents[ident]

        with self.database.read_snapshot():
            requirements = next((v['requirements'] for v in self.requirement_versions(case_id)
                                 if v['version'] == case['active_requirement_version']), [])
            # Ordinary quotations and document assessments need the same complete
            # originals as benchmarks. An absent optional benchmark never removes
            # the ordinary quotation's source/applicability boundary.
            for doc in self.database.fetch_all('SELECT * FROM documents WHERE case_id=? AND supplier_id IS NOT NULL AND (? IS NULL OR id=?)', (case_id, document_id, document_id)):
                origin = self.retained_financial_source(case_id, dict(case_id=case_id,
                    supplier_id=doc['supplier_id'], document_id=doc['id'], passage=doc['extracted_text']))
                if origin and original_matches(origin):
                    result[doc['id']] = {**origin, 'requirements':requirements,
                        'supplier_name':self.require_supplier(case_id, doc['supplier_id'])['name']}
            # A native documentary review needs one complete original, not an
            # unrelated case-wide quotation/benchmark scan. Same verifier above.
            if document_id is not None:
                return result
            quotes = self.latest_quotations(case_id)
            quotation_history = self.quotations(case_id)
            evidence = self.evidence(case_id)
            for quote in quotation_history:
                source = next((e for e in evidence if e['id'] == quote.get('source_evidence_id')), None)
                origin = self.retained_financial_source(case_id, source, quote=quote, as_of=as_of) if source else None
                if origin and original_matches(origin):
                    result[quote['id']] = {**origin,
                        'validity_timezone':(quote.get('terms') or {}).get('validity_timezone'),
                        'requirements':requirements,
                        'supplier_name':self.require_supplier(case_id, quote['supplier_id'])['name']}
            for row in evidence:
                if row['claim_type'] != 'commercial_benchmark' and row['claim_key'] not in components:
                    continue
                supplier = row.get('supplier_id')
                if (not supplier or row['evidence_status'] not in {'supported', 'supplier_stated'}
                        or expired(row.get('valid_until'), as_of=as_of)):
                    continue
                self.require_supplier(case_id, supplier)
                is_cost = row['claim_type'] != 'commercial_benchmark'
                origins = [q for q in (quotes if is_cost else quotation_history) if q['supplier_id'] == supplier
                    and (row['scope'] == 'offer:'+q['id'] or row.get('document_id') and
                         any(e['id'] == q.get('source_evidence_id') and e.get('document_id') == row['document_id']
                             for e in evidence))]
                if row['scope'].startswith('offer:'):
                    origins = [q for q in origins if row['scope'] == 'offer:'+q['id']]
                quote = origins[0] if len(origins) == 1 else None
                if row['scope'] not in {'case', 'company'} and not (quote and row['scope'] == 'offer:'+quote['id']):
                    continue
                if is_cost and (not quote or row['scope'] != 'offer:'+quote['id']):
                    continue  # Cost inclusion and applicability bind the current offer version.
                if is_cost:
                    base_source = next((e for e in self.evidence(case_id, supplier) if e['id'] == quote.get('source_evidence_id')), None)
                    base_origin = self.retained_financial_source(case_id, base_source, quote=quote, as_of=as_of) if base_source else None
                    if not base_origin or not original_matches(base_origin) or not quote.get('commercial') or quotation_validity(quote, as_of=as_of)['status'] in {'expired','unresolved'}:
                        continue
                    try:
                        base_offer = CommercialOffer.model_validate(quote['commercial'])
                        validate_sources(base_offer, base_origin['pages'])
                        verified_offer_source(base_offer, base_origin, as_of=as_of)
                    except (ValueError, TypeError, ArithmeticError):
                        continue
                # A separately retained cost document is its own native source,
                # while the existing offer scope binds its financial subject.
                separate_cost = is_cost and row.get('document_id') and not any(
                    e['id'] == quote.get('source_evidence_id') and e.get('document_id') == row['document_id']
                    for e in self.evidence(case_id, supplier))
                origin = self.retained_financial_source(case_id, row, quote=None if separate_cost else quote, as_of=as_of)
                if not origin or not original_matches(origin):
                    continue
                text, pages = origin['text'], origin['pages']
                context = dict(**origin, evidence_id=row['id'],
                    version=row['version'],
                    quotation_revision=quote['revision'] if quote else None,
                    subject_quotation_id=quote['id'] if is_cost else None,
                    observed_at=None, observed_clause=None, valid_until=None, costs={}, offer=None)
                try:
                    dates = re.findall(r'^(Observed at|Quotation date|Issued at): ([^\n]+)$', text, re.M)
                    if len(dates) != 1:
                        continue
                    observed = datetime.fromisoformat(dates[0][1])
                    if observed.tzinfo is None and not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', dates[0][1]):
                        continue  # Do not infer a source timezone from upload/record time.
                    context['observed_at'] = observed.replace(tzinfo=observed.tzinfo or UTC).isoformat()
                    context['observed_clause'] = dates[0][0]+': '+dates[0][1]
                    if quote and not separate_cost and quote.get('commercial'):
                        source = next((e for e in self.evidence(case_id, supplier) if e['id'] == quote.get('source_evidence_id')), None)
                        if (not source or source['evidence_status'] not in {'supported', 'supplier_stated'}
                                or expired(source.get('valid_until'), as_of=as_of)):
                            continue
                        offer = CommercialOffer.model_validate(quote['commercial'])
                        validate_sources(offer, pages)
                        validity = quotation_validity(quote, as_of=as_of)
                        if validity['status'] in {'expired','unresolved'}:
                            continue
                        context.update(offer=offer.model_dump(), quotation_id=quote['id'],
                            source_evidence_id=source['id'], valid_until=validity['effective_valid_until'])
                    else:
                        # Closed complete cost declarations. Every retained clause
                        # must be a declared component or explicit date; no tail,
                        # condition, alternative price or unknown prose is discarded.
                        for clause in text.splitlines():
                            if clause == context['observed_clause'] or not clause.strip():
                                continue
                            if clause.startswith('Valid until: '):
                                if context['valid_until'] is not None:
                                    raise ValueError('conflicting expiry')
                                until = datetime.fromisoformat(clause.removeprefix('Valid until: '))
                                if until.tzinfo is None:
                                    raise ValueError('the source expiry timezone is unresolved')
                                context['valid_until'] = until.replace(tzinfo=until.tzinfo or UTC).isoformat()
                                continue
                            found = []
                            for key, component in components.items():
                                match = re.fullmatch(re.escape(component['label'])+r': (.+); (included in quotation|additional to quotation)(?: for ([0-9]+(?:\.[0-9]+)?) years)?\.', clause)
                                if match:
                                    value, currency, basis = selected_amount(match[1], operators=('equals',), buyer=False)
                                    period = 'annual' if (basis or '').casefold() in {'year','years'} else 'one_time' if basis is None else None
                                    if period != component['period'] or key in context['costs']:
                                        raise ValueError('ambiguous cost period or component')
                                    included = match[2]=='included in quotation'
                                    if not included and any(item.description.strip().casefold() == component['label'].strip().casefold()
                                            for item in [*base_offer.lines, *base_offer.charges]):
                                        raise ValueError('the declared additional component is already represented in the quotation')
                                    years = (case['completion'].get('tco') or {}).get('years')
                                    from decimal import Decimal
                                    matches_horizon = match[3] is not None and Decimal(match[3]) == Decimal(str(years))
                                    if (period == 'annual' and included and not matches_horizon
                                            or match[3] and (not included or period != 'annual' or not matches_horizon)):
                                        raise ValueError('included annual cost needs the complete declared horizon')
                                    found.append((key,dict(amount=value,currency=currency,period=period,
                                        included_in_offer=included, coverage_years=years if match[3] else None)))
                            if len(found) != 1:
                                raise ValueError('complete cost source has an unsupported clause')
                            context['costs'][found[0][0]] = found[0][1]
                    result[row['id']] = context
                except (ValueError, TypeError, ArithmeticError):
                    continue  # Documentary history remains; unresolved is never zero.
        self.require_result_read(case_id)
        return result

    def add_quotation(self, case_id: str, record: dict[str, Any], *, analysis_id: str | None = None, review_note: str = "") -> tuple[str, int]:
        if self.require_case(case_id)["status"] == "stopped":
            raise ValueError("Stopped cases cannot add quotations")
        supplier = self.require_supplier(case_id, record["supplier_id"])
        quotation_id = new_id("quote")
        now = utc_now()
        with self.database.transaction() as connection, self.database.bind_reads(connection):
            self.require_result_publication(case_id, connection)
            if (
                connection.execute(
                    "SELECT status FROM cases WHERE id=?", (case_id,)
                ).fetchone()[0]
                == "stopped"
            ):
                raise ValueError("The buyer stopped this case")
            image_review = None

            def require_current_image_source():
                if image_review is None:
                    return
                from saqr.integrations.documents.images import document_images
                current = [image.metadata() for image in document_images(self, case_id, analysis['document_id'])]
                if not current or json_digest(current) != json_digest(image_review.get('images')):
                    raise ValueError('The original image representation changed before quotation recording')
                self.require_result_publication(case_id, connection)
                if connection.execute('SELECT status FROM cases WHERE id=?', (case_id,)).fetchone()[0] == 'stopped':
                    raise ValueError('The buyer stopped this case')

            if analysis_id:
                analysis = connection.execute("SELECT * FROM agent_analyses WHERE id=? AND case_id=?", (analysis_id,case_id)).fetchone()
                if not analysis or capability_of(analysis) != 'comparison' or analysis['supplier_id'] != supplier['id']:
                    raise PermissionError('Commercial analysis belongs to another case, supplier or role')
                analysis_body = read_json(analysis['body_json'])
                if 'visual_review' in analysis_body:
                    image_review = analysis_body['visual_review']
                    if (not isinstance(image_review, dict) or not isinstance(image_review.get('images'), list)
                            or not image_review['images']):
                        raise ValueError('The original image review binding is unavailable')
                    if not analysis_body['offer']['lines']:
                        raise ValueError('This saved image review has no source-linked financial lines. Review the original or upload a readable quotation before recording prices.')
                    from saqr.language.extraction.commercial_images import IMAGE_HOLD
                    if (not isinstance(record.get('commercial'), dict)
                            or IMAGE_HOLD not in record['commercial'].get('unresolved', [])):
                        raise ValueError('Keep the original-image review warning. A visual reading cannot clear source uncertainty; use a reviewed readable successor for financial facts.')
                if analysis['status'] == 'recorded':
                    from saqr.contracts.commercial import CommercialOffer
                    prior_quote = connection.execute('SELECT id,revision,commercial_json FROM quotations WHERE id=?',(analysis['quotation_id'],)).fetchone()
                    if CommercialOffer.model_validate(read_json(prior_quote['commercial_json'])).model_dump() != record.get('commercial'):
                        raise ValueError('This analysis was already recorded. Analyse the revised offer to create a new quotation version.')
                    return prior_quote['id'],prior_quote['revision']
                from saqr.language.extraction.commercial import obsolete_commercial_review
                analysis_model = read_json(analysis['model_json'])
                analysis_offer = analysis_body['offer']
                if obsolete_commercial_review(analysis_model,analysis_offer):
                    raise ValueError('A current commercial review is required before recording; the earlier review and usage remain saved.')
                if (analysis_model.get('provider') != 'deterministic_table_extraction'
                        and record.get('commercial', {}).get('observations', []) != analysis_offer.get('observations', [])):
                    raise ValueError('Edited AI questions require a fresh complete source review; the saved review cannot approve changed questions.')
                if analysis['context_fingerprint'] != self.context_fingerprint(case_id):
                    raise ValueError('Case inputs changed after extraction. Analyse the current offer again.')
                doc = connection.execute('SELECT * FROM documents WHERE id=? AND case_id=?',(analysis['document_id'],case_id)).fetchone()
                source_hash = analysis_model.get('question_review', {}).get('source_pages_sha256')
                if source_hash and (not doc or source_hash != json_digest(read_json(doc['pages_json'], []))):
                    raise ValueError('A current commercial review is required for the changed complete source reading.')
                record = dict(record)
                record['source_evidence_id'] = new_id('evidence')
                connection.execute(
                    '''INSERT INTO evidence(id,case_id,supplier_id,document_id,claim_key,claim_type,value_json,evidence_status,
                    source_label,passage,scope,observed_at,version,confidentiality,created_at)
                    VALUES (?,?,?,?,'quotation','commercial_terms',?,'supplier_stated',?,?,'quotation',?,1,'case',?)''',
                    (record['source_evidence_id'],case_id,supplier['id'],doc['id'],json_text({k:v for k,v in record['commercial'].items() if k != 'buyer_assumptions'}),doc['filename'],doc['extracted_text'][:10000],now,now),
                )
            if record.get('commercial'):
                from saqr.contracts.commercial import CommercialOffer
                from saqr.language.extraction.commercial import validate_sources
                source = connection.execute('SELECT document_id,passage FROM evidence WHERE id=? AND case_id=? AND supplier_id=?',(record.get('source_evidence_id'),case_id,supplier['id'])).fetchone()
                if not source:
                    raise PermissionError('Link commercial facts to retained source evidence')
                document = connection.execute('SELECT pages_json FROM documents WHERE id=? AND case_id=?',(source['document_id'],case_id)).fetchone() if source['document_id'] else None
                pages = read_json(document['pages_json'],[]) if document else [{'page':1,'text':source['passage']}]
                offer = CommercialOffer.model_validate(record['commercial'])
                validate_sources(offer,pages)
                if record.get('quantity') is not None:
                    from decimal import Decimal
                    from saqr.language.matching.facts import structured_quantity
                    try:
                        quantity, _unit, _line_id = structured_quantity(offer)
                    except ValueError:
                        quantity = None  # Ambiguous historical flat terms cannot grant readiness.
                    if quantity is not None and Decimal(str(record['quantity'])) != Decimal(quantity):
                        raise ValueError('Flat and source-backed structured quantities conflict')
                currency = offer.currency or (offer.buyer_assumptions.currency if offer.buyer_assumptions else None)
                if record.get('currency') and record['currency'] != currency:
                    raise ValueError('Quotation currency must match the source-linked commercial offer')
                record = {**record,'currency':currency,'commercial':offer.model_dump()}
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
            terms_json = json_text(record.get('terms', {}))
            commercial_json = json_text(record['commercial']) if record.get('commercial') else None
            require_current_image_source()
            connection.execute(
                """INSERT INTO quotations(
                    id,case_id,supplier_id,revision,currency,unit_price,quantity,delivery_charge,
                    lead_time_days,minimum_order_quantity,valid_until,terms_json,source_evidence_id,
                    supersedes_id,created_at,commercial_json
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    quotation_id,
                    case_id,
                    supplier["id"],
                    revision,
                    record.get("currency") or "UNKNOWN",
                    record.get("unit_price"),
                    record.get("quantity"),
                    record.get("delivery_charge"),
                    record.get("lead_time_days"),
                    record.get("minimum_order_quantity"),
                    record.get("valid_until"),
                    terms_json,
                    record.get("source_evidence_id"),
                    latest["id"] if latest else None,
                    now,
                    commercial_json,
                ),
            )
            if analysis_id:
                from saqr.agents.commercial_analysis import analyse_offer
                reviewed = read_json(analysis['body_json'])
                if reviewed['offer'] != record['commercial']:
                    reviewed['original_offer'] = reviewed['offer']
                reviewed['offer'] = record['commercial']
                financial_sources = self.financial_source_contexts(case_id)
                reviewed['assessment'] = analyse_offer(offer, self.evidence(case_id), financial_source_contexts=financial_sources, source_context=financial_sources.get(quotation_id, {}))
                reviewed_json = json_text(reviewed)
                require_current_image_source()
                connection.execute("UPDATE agent_analyses SET status='recorded',recorded_at=?,quotation_id=?,body_json=? WHERE id=?",(now,quotation_id,reviewed_json,analysis_id))
                self._audit(connection,case_id,ROLE_GUIDANCE_LABELS['comparison'],'commercial_extraction_recorded',{'analysis_id':analysis_id,'quotation_id':quotation_id,'review_note':review_note})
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
                ROLE_GUIDANCE_LABELS['outreach'],
                "quotation_recorded",
                {
                    "quotation_id": quotation_id,
                    "supplier_id": supplier["id"],
                    "revision": revision,
                },
            )
            from saqr.workflows.goal_runner import source_changed
            source_changed(self, connection, case_id)
        self.wake_run(case_id)
        return quotation_id, revision

    def quotations(self, case_id: str) -> list[dict[str, Any]]:
        rows = self.database.fetch_all(
            """SELECT q.*, s.name AS supplier_name
               FROM quotations q JOIN suppliers s ON s.id=q.supplier_id
               WHERE q.case_id=? ORDER BY s.name, q.revision""",
            (case_id,),
        )
        return [self._decode_json_fields(row, "terms_json", "commercial_json") for row in rows]

    def review_inbound_message(
        self, case_id: str, message_id: str, note: str, quotation: dict[str, Any] | None = None,
        *, expected_requirement_version: int | None = None, requirement_evidence=(),
    ) -> None:
        if self.require_case(case_id)["status"] == "stopped":
            raise ValueError("Stopped cases cannot review replies")
        now = utc_now()
        with self.database.transaction() as connection, self.database.bind_reads(connection):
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
                if not quotation.get('commercial') and not any(quotation.get(key) not in (None, "") for key in (
                    "unit_price", "quantity", "delivery_charge", "lead_time_days",
                    "minimum_order_quantity", "valid_until"
                )):
                    raise ValueError("Record at least one quotation term from the reply")
                if quotation.get('commercial'):
                    from saqr.contracts.commercial import CommercialOffer
                    from saqr.language.extraction.commercial import validate_sources
                    offer = CommercialOffer.model_validate(quotation['commercial'])
                    validate_sources(offer,[{'page':1,'text':message['body']}])
                    if quotation.get('currency') and quotation['currency'] != offer.currency:
                        raise ValueError('Quotation currency differs from the supported offer currency')
                    quotation['currency'] = offer.currency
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
                if expected_requirement_version is not None:
                    from saqr.workflows.reply_review import record_requirement_evidence
                    if prior:
                        connection.execute(
                            "UPDATE evidence SET evidence_status='superseded' WHERE case_id=? AND supplier_id=? AND scope=?",
                            (case_id, message['supplier_id'], 'offer:' + prior['id']),
                        )
                    record_requirement_evidence(self, connection, case_id, message, quote_id,
                                                expected_requirement_version, requirement_evidence)
                connection.execute(
                    """INSERT INTO quotations(
                    id,case_id,supplier_id,revision,currency,unit_price,quantity,delivery_charge,
                    lead_time_days,minimum_order_quantity,valid_until,terms_json,source_evidence_id,
                    supersedes_id,created_at,commercial_json) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (quote_id, case_id, message["supplier_id"], revision,
                     quotation["currency"] or 'UNKNOWN', quotation["unit_price"], quotation["quantity"],
                     quotation["delivery_charge"], quotation["lead_time_days"],
                     quotation["minimum_order_quantity"], quotation["valid_until"],
                     json_text(quotation["terms"]), evidence_id,
                     prior["id"] if prior else None, now,json_text(quotation['commercial']) if quotation.get('commercial') else None),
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
            if quotation:
                from saqr.workflows.goal_runner import source_changed
                source_changed(self, connection, case_id)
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
        return [self._decode_json_fields(row, "terms_json", "commercial_json") for row in rows]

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
            connection.execute("UPDATE market_research SET status='stopped',reason='The buyer stopped this case.',updated_at=? WHERE case_id=?", (now, case_id))
            connection.execute("UPDATE runtime_operations SET state='cancelled',actual_units=0,finished_at=? WHERE case_id=? AND state='queued'",(now,case_id))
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
        _guard=None,
        _publish_conditions=None,
    ) -> str:
        package_id = new_id("decision")
        now = utc_now()
        with self.database.transaction() as connection, self.database.bind_reads(connection):
            if _guard: _guard(connection)
            self.require_result_publication(case_id, connection)
            case = self.require_case(case_id)
            fingerprint = self.context_fingerprint(case_id)
            if 'purchase_budget_aed' in recommendation:
                from saqr.storage.working_brief import purchase_budget_aed
                if recommendation['purchase_budget_aed'] != purchase_budget_aed(self, case_id):
                    raise ValueError('Purchase cap changed while comparing offers. Refresh the comparison.')
            from saqr.storage.document_coverage import status as coverage_status
            if status == 'decision_ready' and not coverage_status(connection, case_id)['complete']:
                raise ValueError('Review selected document text before recording a decision-ready package')
            if (
                connection.execute(
                    "SELECT status FROM cases WHERE id=?", (case_id,)
                ).fetchone()[0]
                == "stopped"
            ):
                raise ValueError("The buyer stopped this case")
            if (
                expected_fingerprint
                and fingerprint != expected_fingerprint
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
            if _publish_conditions:
                _publish_conditions(connection)
            self._audit(
                connection,
                case_id,
                ROLE_GUIDANCE_LABELS['comparison'],
                "decision_package_created",
                {"package_id": package_id, "status": status},
            )
        return package_id

    def context_fingerprint(self, case_id: str, supplier_id: str | None = None, *, as_of=None, _include_tender=True, _include_replies=True) -> str:
        with self.database.read_snapshot():
            return self._context_fingerprint(case_id, supplier_id, as_of=as_of or clock(), _include_tender=_include_tender, _include_replies=_include_replies)

    def _context_fingerprint(self, case_id: str, supplier_id: str | None, *, as_of, _include_tender=True, _include_replies=True) -> str:
        """Compare material inputs, not progress timestamps or model prose."""
        case = self.require_case(case_id)
        evidence = [
            record
            for record in self.evidence(case_id, as_of=as_of)
            if not supplier_id or record["supplier_id"] in (None, supplier_id)
        ]
        quotes = [
            row
            for row in self.latest_quotations(case_id)
            if not supplier_id or row["supplier_id"] == supplier_id
        ]
        inputs = {
            "commercial_controls_revision": "2026-11-02-source-bound-current-results-r7",
            "version": case["active_requirement_version"],
            "requirement_expiry": sorted((r['key'], expired(r.get('valid_until'), as_of=as_of))
                for version in self.requirement_versions(case_id)
                if version['version'] == case['active_requirement_version']
                for r in version['requirements']),
            "stopped": case["stopped_at"],
            "mandate": case["mandate"],
            "completion": case["completion"],
            "suppliers": [
                (s["id"], s["name"])
                for s in self.suppliers(case_id)
                if not supplier_id or s["id"] == supplier_id
            ],
            "evidence": sorted(
                (e["id"], e["evidence_status"], expired(e["valid_until"], as_of=as_of))
                for e in evidence
            ),
            "quotes": sorted((q["id"], quotation_validity(q, as_of=as_of)['status']) for q in quotes),
            "questions": self.database.fetch_all(
                "SELECT id,status,answer,answered_requirement_version FROM unresolved_questions WHERE case_id=? ORDER BY id",
                (case_id,),
            ),
            "documents": self.database.fetch_all(
                "SELECT id,sha256 FROM documents WHERE case_id=? ORDER BY id",
                (case_id,),
            ),
            "replies": self.database.fetch_all(
                "SELECT id,status FROM messages WHERE case_id=? AND direction='inbound' AND (? IS NULL OR supplier_id=?) ORDER BY id",
                (case_id, supplier_id, supplier_id),
            ) if _include_replies else [],
        }
        if evidence:
            from saqr.language.matching.supplier_evidence import evidence_state
            requirements = next((v['requirements'] for v in self.requirement_versions(case_id)
                                 if v['version'] == case['active_requirement_version']), [])
            validity = evidence_state(evidence, requirements, as_of=as_of)
            if validity:
                inputs['supplier_evidence'] = validity

        if (any(isinstance(row.get('value'), dict) and row['value'].get('value_type') == 'money' for row in evidence)
                or any(rule.get('value_type') == 'money' for version in self.requirement_versions(case_id)
                       if version['version'] == case['active_requirement_version'] for rule in version['requirements'])):
            inputs['commercial_controls_revision'] = '2026-11-23-exact-money-source-controls-r9'
            inputs['money_sources'] = sorted((row['id'], json_digest(self.money_source_context(case_id, row, as_of=as_of)))
                for row in evidence if isinstance(row.get('value'), dict) and row['value'].get('value_type') == 'money')
        if case['completion'].get('tco') or any(e['claim_type'] == 'commercial_benchmark' for e in evidence):
            inputs['commercial_controls_revision'] = '2026-11-25-native-commercial-evidence-r11'
            inputs['generic_financial_sources'] = json_digest(self.financial_source_contexts(case_id, as_of=as_of))
            cost_keys = {c['key'] for c in (case['completion'].get('tco') or {}).get('components', [])}
            inputs['generic_financial_evidence'] = json_digest([e for e in evidence
                if e['claim_type'] == 'commercial_benchmark' or e['claim_key'] in cost_keys])
        if any(quote.get('commercial') for quote in quotes):
            inputs['commercial_controls_revision'] = '2026-12-06-verified-question-batches-r28'
            inputs['quotation_source_contexts'] = json_digest(self.financial_source_contexts(case_id, as_of=as_of))
            inputs['quotation_payloads'] = json_digest(quotes)
        # Never revive old work when an amendment restores the same authority values.
        if case["active_authority_version"] > 1:
            inputs["authority_version"] = case["active_authority_version"]
        from saqr.storage.working_brief import commercial_binding
        working = commercial_binding(self.database, case_id)
        if working is not None:
            inputs['working_brief'] = working
            mapped = {row['question_id'] for row in self.database.fetch_all('SELECT DISTINCT question_id FROM working_question_versions WHERE case_id=?', (case_id,))}
            inputs['questions'] = [q for q in inputs['questions'] if q['id'] not in mapped]
        if _include_tender and case['completion'].get('tender_scoring'):
            from saqr.storage.tender_scoring import records
            inputs['tender_assessments'] = [row['id'] for row in records(self, case_id, supplier_id)]
        return json_digest(inputs)

    def wake_run(self, case_id: str) -> None:
        from saqr.storage.working_brief import workspace
        if workspace(self.database, case_id):
            return  # Goal mutations commit their intent atomically, before an optional wake.
        self.database.execute(
            """UPDATE case_runs SET status='queued',reason='Case inputs changed. A current-state check is queued.',next_due_at=NULL,updated_at=?
            WHERE case_id=? AND status NOT IN ('running','stopped')
            AND EXISTS(SELECT 1 FROM cases WHERE id=? AND status!='stopped')""",
            (utc_now(), case_id, case_id),
        )

    def buyer_answers(self, case_id: str) -> list[dict[str, Any]]:
        self.require_case(case_id)
        return self.database.fetch_all("""SELECT id,question,answer,answered_requirement_version,resolved_at
            FROM unresolved_questions WHERE case_id=? AND supplier_id IS NULL AND status='resolved' AND answer IS NOT NULL
            ORDER BY resolved_at DESC,rowid DESC""", (case_id,))

    def resolve_question(self, case_id: str, question_id: str, answer: str) -> None:
        answer = answer.strip()
        if not answer:
            raise ValueError("Record an answer before resolving this question")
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
                """UPDATE unresolved_questions SET status='resolved',resolved_at=?,answer=?,
                   answered_requirement_version=(SELECT active_requirement_version FROM cases WHERE id=?)
                   WHERE id=? AND case_id=?""",
                (utc_now(), answer, case_id, question_id, case_id),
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
            decoded[field.removesuffix("_json")] = read_json(decoded.pop(field), None if field == "commercial_json" else {})
        if decoded.get('currency') == 'UNKNOWN':
            decoded['currency'] = None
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
        self, case_id: str, draft_id: str, action: str, body: str | None, *, precondition=None
    ) -> dict[str, Any]:
        # The write lock makes version validation and application one operation.
        with self.database.transaction() as connection:
            draft = self.require_draft(case_id, draft_id)
            if precondition:
                with self.database.bind_reads(connection):
                    precondition(connection, draft)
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
