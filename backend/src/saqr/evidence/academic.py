"""Permission-gated academic datasets, reviewers and local run records."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from saqr.contracts.schemas import AcademicDatasetInput, AcademicRunInput
from saqr.storage.database import Database, json_text, read_json, utc_now
from saqr.storage.repository import new_id


JOB_TRACKS = {
    "nlp_development_fixture": "applied_nlp",
    "production_local_replay": "ai_in_production",
    "acc_protocol_check": "acc",
}

RESULT_RULES = {
    "nlp_development_fixture": {
        "artifact_key": "nlp-result",
        "outcome": "negative",
        "status": "completed",
        "summary": "The planned concept proxy did not beat the lexical retrieval baseline on the development fixture.",
    },
    "production_local_replay": {
        "artifact_key": "production-result",
        "outcome": "technical_check",
        "status": "completed",
        "summary": "The local structured replay completed; it does not establish external deployment performance.",
    },
    "acc_protocol_check": {
        "artifact_key": "acc-protocol",
        "outcome": "inconclusive",
        "status": "inconclusive",
        "summary": "Four policies have isolated engineering tests; the independent ACC comparison has not run.",
    },
}


class AcademicRegistry:
    """Keep academic controls reproducible without enabling capstone training."""

    def __init__(
        self,
        database: Database,
        *,
        dataset_sources: dict[str, Path],
        result_artifacts: dict[str, Path],
    ) -> None:
        self.database = database
        self.dataset_sources = dataset_sources
        self.result_artifacts = result_artifacts

    @staticmethod
    def _sha256(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    @staticmethod
    def _run(row: dict[str, Any]) -> dict[str, Any]:
        result = dict(row)
        result["manifest"] = read_json(result.pop("manifest_json"), {})
        result["validation"] = read_json(result.pop("validation_json"), None)
        result["result"] = read_json(result.pop("result_json"), None)
        return result

    def snapshot(self) -> dict[str, Any]:
        datasets = self.database.fetch_all(
            """SELECT d.*,requester.display_name AS requested_by_name,
                      decider.display_name AS decided_by_name
               FROM academic_dataset_snapshots d
               JOIN principals requester ON requester.id=d.requested_by
               LEFT JOIN principals decider ON decider.id=d.decided_by
               ORDER BY d.requested_at DESC,d.id DESC"""
        )
        reviewers = self.database.fetch_all(
            """SELECT a.*,p.display_name,p.email
               FROM academic_reviewer_assignments a
               JOIN principals p ON p.id=a.principal_id
               ORDER BY a.assigned_at DESC,a.id DESC"""
        )
        runs = [
            self._run(row)
            for row in self.database.fetch_all(
                "SELECT * FROM academic_runs ORDER BY created_at DESC,id DESC"
            )
        ]
        eligible_reviewers = self.database.fetch_all(
            """SELECT p.id,p.display_name,p.email
               FROM principals p JOIN workspace_roles r ON r.principal_id=p.id
               WHERE p.status='active' AND r.role='reviewer'
               ORDER BY p.display_name,p.id"""
        )
        sources = [
            {
                "key": key,
                "filename": path.name,
                "sha256": self._sha256(path),
            }
            for key, path in sorted(self.dataset_sources.items())
            if path.is_file()
        ]
        return {
            "dataset_sources": sources,
            "datasets": datasets,
            "eligible_reviewers": eligible_reviewers,
            "reviewer_assignments": reviewers,
            "runs": runs,
            "allowed_jobs": [
                {"key": key, "track": track} for key, track in JOB_TRACKS.items()
            ],
            "capstone_training": "disabled",
        }

    def request_dataset(self, principal_id: str, payload: AcademicDatasetInput) -> dict[str, Any]:
        source = self.dataset_sources.get(payload.source_key)
        if not source or not source.is_file():
            raise ValueError("Select an allowlisted local dataset source")
        dataset_id = new_id("dataset")
        self.database.execute(
            """INSERT INTO academic_dataset_snapshots(
                id,track,name,source_key,sha256,permission_status,permission_basis,
                intended_use,requested_by,requested_at
            ) VALUES (?,?,?,?,?,'requested',?,?,?,?)""",
            (
                dataset_id,
                payload.track,
                payload.name.strip(),
                payload.source_key,
                self._sha256(source),
                payload.permission_basis.strip(),
                payload.intended_use.strip(),
                principal_id,
                utc_now(),
            ),
        )
        return self.dataset(dataset_id)

    def dataset(self, dataset_id: str) -> dict[str, Any]:
        row = self.database.fetch_one(
            "SELECT * FROM academic_dataset_snapshots WHERE id=?", (dataset_id,)
        )
        if not row:
            raise KeyError("Academic dataset snapshot was not found")
        return row

    def decide_dataset(
        self,
        dataset_id: str,
        principal_id: str,
        decision: str,
        permission_basis: str,
    ) -> dict[str, Any]:
        self.dataset(dataset_id)
        self.database.execute(
            """UPDATE academic_dataset_snapshots
               SET permission_status=?,permission_basis=?,decided_by=?,decided_at=?
               WHERE id=?""",
            (decision, permission_basis.strip(), principal_id, utc_now(), dataset_id),
        )
        return self.dataset(dataset_id)

    def assign_reviewer(
        self,
        principal_id: str,
        *,
        track: str,
        reviewer_id: str,
        review_role: str,
    ) -> dict[str, Any]:
        reviewer = self.database.fetch_one(
            """SELECT p.id FROM principals p JOIN workspace_roles r ON r.principal_id=p.id
               WHERE p.id=? AND p.status='active' AND r.role='reviewer'""",
            (reviewer_id,),
        )
        if not reviewer:
            raise ValueError("The selected principal does not hold the Reviewer role")
        assignment_id = new_id("review")
        self.database.execute(
            """INSERT INTO academic_reviewer_assignments(
                id,track,principal_id,review_role,status,assigned_by,assigned_at
            ) VALUES (?,?,?,?,'assigned',?,?)""",
            (assignment_id, track, reviewer_id, review_role, principal_id, utc_now()),
        )
        return self.database.fetch_one(
            "SELECT * FROM academic_reviewer_assignments WHERE id=?", (assignment_id,)
        )

    def create_run(self, principal_id: str, payload: AcademicRunInput) -> dict[str, Any]:
        if JOB_TRACKS[payload.job_key] != payload.track:
            raise ValueError("The allowlisted job does not match the selected research track")
        with self.database.transaction() as connection:
            version = connection.execute(
                """SELECT COALESCE(MAX(version),0)+1 AS version
                   FROM academic_runs WHERE track=?""",
                (payload.track,),
            ).fetchone()["version"]
            run_id = new_id("academic_run")
            connection.execute(
                """INSERT INTO academic_runs(
                    id,track,version,job_key,status,dataset_snapshot_id,manifest_json,
                    created_by,created_at
                ) VALUES (?,?,?,?,'draft',?,?,?,?)""",
                (
                    run_id,
                    payload.track,
                    int(version),
                    payload.job_key,
                    payload.dataset_snapshot_id,
                    json_text(payload.model_dump()),
                    principal_id,
                    utc_now(),
                ),
            )
        return self.run(run_id)

    def run(self, run_id: str) -> dict[str, Any]:
        row = self.database.fetch_one("SELECT * FROM academic_runs WHERE id=?", (run_id,))
        if not row:
            raise KeyError("Academic run was not found")
        return self._run(row)

    def freeze(self, run_id: str, principal_id: str) -> dict[str, Any]:
        run = self.run(run_id)
        if run["status"] != "draft":
            raise ValueError("Only a draft academic run can be frozen")
        errors: list[str] = []
        manifest = run["manifest"]
        dataset = None
        if run["dataset_snapshot_id"]:
            dataset = self.dataset(run["dataset_snapshot_id"])
            if dataset["track"] != run["track"]:
                errors.append("Dataset and run tracks must match.")
            if dataset["permission_status"] != "permitted":
                errors.append("The selected dataset is not permitted for this run.")
        if run["track"] == "applied_nlp" and dataset is None:
            errors.append("Applied NLP requires a permitted frozen dataset snapshot.")
        reviewer_ids = manifest.get("reviewer_assignment_ids", [])
        valid_reviewers = 0
        for assignment_id in reviewer_ids:
            assignment = self.database.fetch_one(
                "SELECT * FROM academic_reviewer_assignments WHERE id=?",
                (assignment_id,),
            )
            if assignment and assignment["track"] == run["track"] and assignment["status"] == "assigned":
                valid_reviewers += 1
            else:
                errors.append("Every reviewer assignment must be active and match the run track.")
        if run["track"] == "applied_nlp" and valid_reviewers == 0:
            errors.append("Applied NLP requires at least one assigned Reviewer.")
        validation = {
            "valid": not errors,
            "errors": list(dict.fromkeys(errors)),
            "held_constant": {
                "job_key": run["job_key"],
                "dataset_sha256": dataset["sha256"] if dataset else None,
                "random_seed": manifest["random_seed"],
                "reviewer_assignment_ids": reviewer_ids,
                "capstone_training": "disabled",
            },
        }
        status = "frozen" if not errors else "draft"
        self.database.execute(
            """UPDATE academic_runs SET status=?,validation_json=?,frozen_by=?,frozen_at=?
               WHERE id=?""",
            (
                status,
                json_text(validation),
                principal_id if not errors else None,
                utc_now() if not errors else None,
                run_id,
            ),
        )
        return self.run(run_id)

    def queue(self, run_id: str, principal_id: str) -> dict[str, Any]:
        run = self.run(run_id)
        if run["status"] != "frozen" or not run["validation"]["valid"]:
            raise ValueError("Freeze a valid academic run before queueing it")
        if run["job_key"] not in JOB_TRACKS:
            raise ValueError("Only an allowlisted local evaluation job can be queued")
        self.database.execute(
            """UPDATE academic_runs SET status='queued',queued_by=?,queued_at=? WHERE id=?""",
            (principal_id, utc_now(), run_id),
        )
        return self.run(run_id)

    def attach_allowlisted_result(self, run_id: str) -> dict[str, Any]:
        run = self.run(run_id)
        if run["status"] != "queued":
            raise ValueError("Only a queued academic run can register a result")
        rule = RESULT_RULES[run["job_key"]]
        path = self.result_artifacts.get(rule["artifact_key"])
        if not path or not path.is_file():
            raise ValueError("The allowlisted result artifact is unavailable")
        artifact = json.loads(path.read_text())
        claim_limit = artifact.get("claim_limit") or artifact.get("warning")
        result = {
            "outcome": rule["outcome"],
            "summary": rule["summary"],
            "claim_limit": claim_limit,
            "artifact_key": rule["artifact_key"],
            "artifact_sha256": self._sha256(path),
        }
        self.database.execute(
            """UPDATE academic_runs SET status=?,result_json=?,result_artifact_key=?,
               result_sha256=?,result_outcome=?,completed_at=? WHERE id=?""",
            (
                rule["status"],
                json_text(result),
                rule["artifact_key"],
                result["artifact_sha256"],
                rule["outcome"],
                utc_now(),
                run_id,
            ),
        )
        return self.run(run_id)
