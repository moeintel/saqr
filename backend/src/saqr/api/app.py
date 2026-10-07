"""Buyer API and static browser application."""

import hashlib
import json
import os
import re
from pathlib import Path
from typing import Annotated, Any, Literal

from fastapi import BackgroundTasks, Depends, FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from saqr.agents.outreach_negotiation import draft_clarification
from saqr.evidence.reuse import find_reusable_knowledge
from saqr.contracts.schemas import (
    AuthorityRevision,
    CaseCreate,
    CompletionInput,
    DraftInput,
    DraftUpdate,
    IntakeInterpretationInput,
    QuestionResolution,
    EvidenceInput,
    EventInput,
    MessageInput,
    MessageReviewInput,
    MandateInput,
    PortfolioResponse,
    PortfolioSearchResponse,
    QuotationInput,
    RequirementRevision,
    StopInput,
    SupplierInput,
)
from saqr.integrations.documents.parser import UnsupportedDocument, extract_text
from saqr.integrations.mailbox.sandbox import SandboxMailbox
from saqr.storage.database import Database, utc_now
from saqr.model_service.service import UnavailableModelService
from saqr.storage.repository import CaseRepository, new_id
from saqr.workflows.case_flow import CaseFlow
from saqr.workflows.outbox import deliver_pending
from saqr.workflows.recovery import recover


ROOT = Path(__file__).parents[4]
DataClass = Literal["recorded", "fixture"]
Region = Literal[
    "abu_dhabi", "dubai", "sharjah", "ajman", "umm_al_quwain",
    "ras_al_khaimah", "fujairah",
]
Stage = Literal["brief", "research", "qualification", "outreach", "comparison"]
PortfolioState = Literal[
    "queued", "running", "waiting", "needs_buyer", "blocked", "ready",
    "recorded", "not_started", "stopped",
]
SearchType = Literal["all", "cases", "suppliers", "quotations", "knowledge"]
RESEARCH_ARTIFACTS = {
    "nlp-method": ROOT / "docs/assessments/applied_nlp/methods-and-results.md",
    "nlp-result": ROOT / "evaluations/nlp/results/development_results.json",
    "production-method": ROOT / "docs/assessments/ai_in_production/methods-and-results.md",
    "production-result": ROOT / "evaluations/system/results/local_replay_results.json",
    "acc-protocol": ROOT / "evaluations/acc/variants.json",
    "reuse-protocol": ROOT / "evaluations/knowledge_reuse/README.md",
    "assessment-boundaries": ROOT / "docs/assessment-boundaries.md",
}


def create_app(
    *,
    database_path: str | Path | None = None,
    document_path: str | Path | None = None,
    mailbox_path: str | Path | None = None,
    web_path: str | Path | None = None,
    model_service: Any = None,
    search_adapter: Any = None,
) -> FastAPI:
    database = Database(
        database_path or os.getenv("SAQR_DATABASE_PATH", ROOT / "var" / "saqr.db")
    )
    database.migrate()
    repository = CaseRepository(database)
    documents = Path(
        document_path or os.getenv("SAQR_DOCUMENT_PATH", ROOT / "var" / "documents")
    )
    documents.mkdir(parents=True, exist_ok=True)
    mailbox = SandboxMailbox(
        mailbox_path or os.getenv("SAQR_MAILBOX_PATH", ROOT / "var" / "mailbox")
    )
    flow = CaseFlow(
        repository, model=model_service, search=search_adapter, mailbox=mailbox
    )
    static_path = Path(web_path or os.getenv("SAQR_WEB_PATH", ROOT / "web" / "src"))

    app = FastAPI(
        title="Saqr",
        description="Autonomous Sourcing Intelligence — buyer-controlled sourcing workflow",
        version="0.1.0",
    )
    app.state.database = database
    app.state.repository = repository
    app.state.flow = flow
    app.state.documents = documents
    app.state.mailbox = mailbox

    def repo() -> CaseRepository:
        return app.state.repository

    def case_flow() -> CaseFlow:
        return app.state.flow

    Repo = Annotated[CaseRepository, Depends(repo)]
    Flow = Annotated[CaseFlow, Depends(case_flow)]

    @app.exception_handler(KeyError)
    async def missing_record(_request: Any, exc: KeyError):
        from fastapi.responses import JSONResponse

        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(PermissionError)
    async def forbidden_record(_request: Any, exc: PermissionError):
        from fastapi.responses import JSONResponse

        return JSONResponse(status_code=403, content={"detail": str(exc)})

    @app.exception_handler(ValueError)
    async def invalid_transition(_request: Any, exc: ValueError):
        from fastapi.responses import JSONResponse

        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        declared_scope = json.loads((ROOT / "config/current-scope.json").read_text())
        return {
            "status": "ok",
            "product": "Saqr",
            "database": "sqlite",
            "model": getattr(flow.model, "model_id", "not_configured"),
            "model_configured": not isinstance(flow.model, UnavailableModelService),
            "mailbox": "sandbox",
            "external_actions": "disabled",
            "validated_scope": {
                "category": declared_scope["category"],
                "jurisdiction": declared_scope["jurisdiction"],
                "language": declared_scope["primary_language"],
            },
        }

    @app.get("/api/cases")
    def list_cases(repository: Repo) -> list[dict[str, Any]]:
        return repository.list_cases()

    def checked_portfolio(repository: CaseRepository, call: Any) -> dict[str, Any]:
        try:
            with repository.database.read_snapshot():
                return call()
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.get("/api/portfolio", response_model=PortfolioResponse)
    def portfolio(
        repository: Repo,
        data_class: DataClass = "recorded",
        region: Region | None = None,
        stage: Stage | None = None,
        state: PortfolioState | None = None,
        q: str | None = Query(default=None, max_length=200),
        case_id: str | None = None,
        limit: int = Query(default=50, ge=1, le=100),
        cursor: str | None = None,
    ) -> dict[str, Any]:
        return checked_portfolio(repository, lambda: repository.portfolio(
            data_class=data_class, region=region, stage=stage, state=state,
            q=q, case_id=case_id, limit=limit, cursor=cursor,
        ))

    @app.get("/api/portfolio/suppliers", response_model=PortfolioResponse)
    def portfolio_suppliers(
        repository: Repo,
        data_class: DataClass = "recorded",
        region: Region | None = None,
        stage: Stage | None = None,
        state: PortfolioState | None = None,
        q: str | None = Query(default=None, max_length=200),
        case_id: str | None = None,
        limit: int = Query(default=50, ge=1, le=100),
        cursor: str | None = None,
    ) -> dict[str, Any]:
        return checked_portfolio(repository, lambda: repository.portfolio_suppliers(
            data_class=data_class, region=region, stage=stage, state=state,
            q=q, case_id=case_id, limit=limit, cursor=cursor,
        ))

    @app.get("/api/portfolio/quotations", response_model=PortfolioResponse)
    def portfolio_quotations(
        repository: Repo,
        data_class: DataClass = "recorded",
        region: Region | None = None,
        stage: Stage | None = None,
        state: PortfolioState | None = None,
        q: str | None = Query(default=None, max_length=200),
        case_id: str | None = None,
        limit: int = Query(default=50, ge=1, le=100),
        cursor: str | None = None,
    ) -> dict[str, Any]:
        return checked_portfolio(repository, lambda: repository.portfolio_quotations(
            data_class=data_class, region=region, stage=stage, state=state,
            q=q, case_id=case_id,
            limit=limit, cursor=cursor,
        ))

    @app.get("/api/portfolio/activity", response_model=PortfolioResponse)
    def portfolio_activity(
        repository: Repo,
        data_class: DataClass = "recorded",
        case_id: str | None = None,
        limit: int = Query(default=50, ge=1, le=100),
        cursor: str | None = None,
    ) -> dict[str, Any]:
        return checked_portfolio(repository, lambda: repository.portfolio_activity(
            data_class=data_class, case_id=case_id,
            limit=limit, cursor=cursor,
        ))

    @app.get("/api/portfolio/knowledge", response_model=PortfolioResponse)
    def portfolio_knowledge(
        repository: Repo,
        data_class: DataClass = "recorded",
        region: Region | None = None,
        stage: Stage | None = None,
        state: PortfolioState | None = None,
        q: str | None = Query(default=None, max_length=200),
        case_id: str | None = None,
        limit: int = Query(default=50, ge=1, le=100),
        cursor: str | None = None,
    ) -> dict[str, Any]:
        return checked_portfolio(repository, lambda: repository.portfolio_knowledge(
            data_class=data_class, region=region, stage=stage, state=state,
            q=q, case_id=case_id, limit=limit, cursor=cursor,
        ))

    @app.get("/api/search", response_model=PortfolioSearchResponse)
    def portfolio_search(
        repository: Repo,
        q: str = Query(min_length=2, max_length=200),
        data_class: DataClass = "recorded",
        region: Region | None = None,
        stage: Stage | None = None,
        state: PortfolioState | None = None,
        type: SearchType = "all",
        case_id: str | None = None,
        limit: int = Query(default=8, ge=1, le=20),
    ) -> dict[str, Any]:
        filters = {
            "data_class": data_class, "region": region, "stage": stage,
            "state": state, "q": q, "case_id": case_id, "limit": limit,
        }
        try:
            with repository.database.read_snapshot():
                results = {
                    "cases": repository.portfolio(**filters),
                    "suppliers": repository.portfolio_suppliers(**filters),
                    "quotations": repository.portfolio_quotations(**filters),
                    "knowledge": repository.portfolio_knowledge(**filters),
                }
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        selected = set(results) if type == "all" else {type}
        def snippet(value: Any) -> str | None:
            if value in (None, ""):
                return None
            text = " ".join(str(value).split())
            return text[:237] + "…" if len(text) > 240 else text

        projections = {
            "cases": lambda item: {
                key: item.get(key) for key in (
                    "id", "case_id", "title", "category", "jurisdiction",
                    "data_label", "updated_at", "execution", "location", "destination",
                )
            },
            "suppliers": lambda item: {
                key: item.get(key) for key in (
                    "id", "case_id", "name", "case_title", "website", "data_label",
                    "updated_at", "identity_status", "destination",
                )
            },
            "quotations": lambda item: {
                **{key: item.get(key) for key in (
                    "id", "case_id", "supplier_id", "supplier_name", "case_title",
                    "item_type", "data_label", "created_at", "received_at", "revision",
                    "currency", "unit_price", "destination",
                )},
                "snippet": snippet(
                    item.get("body") or item.get("subject") or item.get("terms")
                ),
            },
            "knowledge": lambda item: {
                **{key: item.get(key) for key in (
                    "id", "case_id", "supplier_id", "supplier_name", "case_title",
                    "claim_key", "source_label", "data_label", "observed_at",
                    "valid_until", "freshness_warning", "destination",
                )},
                "snippet": snippet(item.get("passage") or item.get("value")),
            },
        }
        groups = {
            name: [projections[name](item) for item in result["items"]]
            if name in selected else []
            for name, result in results.items()
        }
        return {
            "as_of": utc_now(), "data_class": data_class, "query": q.strip(),
            "groups": groups,
            "totals": {name: result["total"] if name in selected else 0 for name, result in results.items()},
        }

    @app.get("/api/authority-template")
    def authority_template() -> dict[str, Any]:
        declared_scope = json.loads((ROOT / "config/current-scope.json").read_text())
        return {
            "mandate": MandateInput().model_dump(),
            "completion": CompletionInput().model_dump(),
            "operating_scope": {
                "category": declared_scope["category"],
                "jurisdiction": declared_scope["jurisdiction"],
                "language": declared_scope["primary_language"],
                "mailbox": declared_scope["mailbox"],
                "external_actions": declared_scope["external_actions"],
            },
        }

    @app.get("/api/system-record")
    def system_record(repository: Repo, case_id: str | None = None) -> dict[str, Any]:
        return repository.system_record(case_id)

    @app.get("/api/research-evidence")
    def research_evidence() -> dict[str, Any]:
        artifacts = {
            key: {
                "url": f"/api/research-evidence/artifacts/{key}",
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "filename": path.name,
            }
            for key, path in RESEARCH_ARTIFACTS.items() if path.is_file()
        }
        nlp_path = RESEARCH_ARTIFACTS["nlp-result"]
        system_path = RESEARCH_ARTIFACTS["production-result"]
        acc_path = RESEARCH_ARTIFACTS["acc-protocol"]
        nlp = json.loads(nlp_path.read_text()) if nlp_path.is_file() else None
        system = json.loads(system_path.read_text()) if system_path.is_file() else None
        acc = json.loads(acc_path.read_text()) if acc_path.is_file() else None
        return {
            "sharing": "Local owner view. Use labelled replay or separately permitted redacted material for a professor.",
            "artifacts": artifacts,
            "tracks": [
                {
                    "id": "nlp", "title": "Applied NLP · Fall",
                    "contribution": "Evidence-grounded retrieval, extraction and condition interpretation",
                    "status": "measured_development_fixture" if nlp else "unavailable",
                    "finding": (
                        "Lexical retrieval beat the concept proxy on the small development fixture."
                        if nlp else "Development result unavailable."
                    ),
                    "metrics": {
                        "lexical_recall_at_3": nlp["retrieval"]["lexical"]["recall_at_3"],
                        "concept_recall_at_3": nlp["retrieval"]["concept"]["recall_at_3"],
                    } if nlp else {},
                    "limit": nlp["claim_limit"] if nlp else "No result file available.",
                    "sources": ["nlp-method", "nlp-result"],
                },
                {
                    "id": "production", "title": "AI in Production · Fall",
                    "contribution": "Durable workflow, recovery, monitoring and cost",
                    "status": "measured_local_replay" if system else "unavailable",
                    "finding": "Single-process structured replay of 25 local cases." if system else "Local replay result unavailable.",
                    "metrics": {
                        "cases": system["declared_load"]["cases"],
                        "model_calls": system["cost"]["model_calls"],
                        "queue_final": system["queue"]["depth_after_each_batch"][-1],
                    } if system else {},
                    "limit": system["claim_limit"] if system else "No result file available.",
                    "sources": ["production-method", "production-result", "acc-protocol"],
                    "protocol_status": acc["status"] if acc else "unavailable",
                },
                {
                    "id": "capstone", "title": "Individual capstone · later",
                    "contribution": "Fresh integrated evaluation and conditional K2 SFT/DPO specialization",
                    "status": "future_phase",
                    "finding": "Training and fresh integrated evaluation remain later capstone work.",
                    "metrics": {},
                    "limit": "Authentic grouped cases, frozen protocol, model access, training permission, compute and fresh tests remain gates.",
                    "sources": ["reuse-protocol", "assessment-boundaries"],
                },
            ],
        }

    @app.get("/api/research-evidence/artifacts/{key}")
    def research_artifact(key: str) -> FileResponse:
        path = RESEARCH_ARTIFACTS.get(key)
        if not path or not path.is_file():
            raise HTTPException(status_code=404, detail="Research artifact unavailable")
        return FileResponse(path)

    @app.post("/api/intake/interpret")
    def interpret_intake(
        payload: IntakeInterpretationInput, workflow: Flow
    ) -> dict[str, Any]:
        return workflow.interpret_request(payload.model_dump())

    @app.post("/api/cases", status_code=201)
    def create_case(
        payload: CaseCreate, workflow: Flow, repository: Repo
    ) -> dict[str, Any]:
        case_id = workflow.create_from_request(payload.model_dump())
        return repository.get_case_view(case_id)

    @app.put("/api/cases/{case_id}/authority")
    def revise_authority(
        case_id: str, payload: AuthorityRevision, repository: Repo
    ) -> dict[str, Any]:
        version = repository.revise_authority(
            case_id,
            payload.mandate.model_dump(),
            payload.completion.model_dump(),
            payload.reason,
            payload.expected_version,
        )
        return {"authority_version": version, "case": repository.get_case_view(case_id)}

    @app.post("/api/demo", status_code=201)
    def create_demo(workflow: Flow, repository: Repo) -> dict[str, Any]:
        case_id = workflow.create_development_scenario()
        return repository.get_case_view(case_id)

    @app.get("/api/cases/{case_id}")
    def get_case(case_id: str, repository: Repo) -> dict[str, Any]:
        return repository.get_case_view(case_id)

    @app.put("/api/cases/{case_id}/requirements")
    def revise_requirements(
        case_id: str, payload: RequirementRevision, repository: Repo
    ) -> dict[str, Any]:
        version = repository.revise_requirements(
            case_id,
            [item.model_dump() for item in payload.requirements],
            payload.unresolved_questions,
            payload.correction_note,
            payload.expected_version,
        )
        return {"version": version, "case": repository.get_case_view(case_id)}

    @app.post("/api/cases/{case_id}/documents", status_code=201)
    async def upload_document(
        case_id: str, repository: Repo, file: UploadFile = File(...)
    ) -> dict[str, Any]:
        if repository.require_case(case_id)["status"] == "stopped":
            raise ValueError("Stopped cases cannot upload documents")
        safe_name = (
            re.sub(r"[^A-Za-z0-9._-]+", "-", file.filename or "document").strip("-")
            or "document"
        )
        document_id = new_id("document")
        case_dir = app.state.documents / case_id
        case_dir.mkdir(parents=True, exist_ok=True)
        destination = case_dir / f"{document_id}-{safe_name}"
        digest = hashlib.sha256()
        with destination.open("wb") as output:
            while chunk := await file.read(1024 * 1024):
                digest.update(chunk)
                output.write(chunk)
        try:
            text = extract_text(
                destination, file.content_type or "application/octet-stream"
            )
            status = "extracted"
        except UnsupportedDocument as exc:
            text = ""
            status = f"unsupported: {exc}"
        now = utc_now()
        repository.database.execute(
            """INSERT INTO documents(
                id,case_id,filename,media_type,storage_path,sha256,extracted_text,extraction_status,created_at
            ) VALUES (?,?,?,?,?,?,?,?,?)""",
            (
                document_id,
                case_id,
                file.filename or safe_name,
                file.content_type or "application/octet-stream",
                str(destination),
                digest.hexdigest(),
                text,
                status,
                now,
            ),
        )
        repository.audit(
            case_id,
            "buyer",
            "document_uploaded",
            {"document_id": document_id, "filename": file.filename, "status": status},
        )
        repository.wake_run(case_id)
        return {
            "id": document_id,
            "filename": file.filename,
            "sha256": digest.hexdigest(),
            "extraction_status": status,
            "text_preview": text[:800],
        }

    @app.get("/api/cases/{case_id}/documents/{document_id}")
    def read_document(
        case_id: str, document_id: str, repository: Repo
    ) -> dict[str, Any]:
        repository.require_case(case_id)
        row = repository.database.fetch_one(
            "SELECT id,filename,sha256,extraction_status,extracted_text FROM documents WHERE id=? AND case_id=?",
            (document_id, case_id),
        )
        if not row:
            raise KeyError("Document not found in this case")
        return row

    @app.post("/api/cases/{case_id}/suppliers", status_code=201)
    def add_supplier(
        case_id: str, payload: SupplierInput, repository: Repo
    ) -> dict[str, Any]:
        supplier_id = repository.add_supplier(case_id, **payload.model_dump())
        return repository.require_supplier(case_id, supplier_id)

    @app.post("/api/cases/{case_id}/evidence", status_code=201)
    def add_evidence(
        case_id: str, payload: EvidenceInput, repository: Repo
    ) -> dict[str, Any]:
        evidence_id = repository.add_evidence(case_id, payload.model_dump())
        return next(
            item for item in repository.evidence(case_id) if item["id"] == evidence_id
        )

    @app.post("/api/cases/{case_id}/quotations", status_code=201)
    def add_quotation(
        case_id: str, payload: QuotationInput, repository: Repo
    ) -> dict[str, Any]:
        if not payload.source_evidence_id:
            raise HTTPException(
                status_code=422,
                detail="Link the retained source evidence before recording a quotation.",
            )
        quote_id, revision = repository.add_quotation(case_id, payload.model_dump())
        return {
            "id": quote_id,
            "revision": revision,
            "case": repository.get_case_view(case_id),
        }

    @app.post("/api/cases/{case_id}/messages", status_code=202)
    def send_sandbox_message(
        case_id: str, payload: MessageInput, repository: Repo, workflow: Flow
    ) -> dict[str, Any]:
        intent_key = workflow.queue_message(
            case_id,
            payload.supplier_id,
            action_type=payload.action_type,
            subject=payload.subject,
            body=payload.body,
            expected_context=payload.context_fingerprint,
        )
        deliver_pending(repository, app.state.mailbox)
        result = repository.database.fetch_one(
            "SELECT status,provider_id,last_error FROM outbox WHERE intent_key=?",
            (intent_key,),
        )
        return {"intent_key": intent_key, "delivery": result}

    @app.post("/api/cases/{case_id}/messages/{message_id}/review")
    def review_inbound_message(
        case_id: str,
        message_id: str,
        payload: MessageReviewInput,
        background: BackgroundTasks,
        repository: Repo,
        workflow: Flow,
    ) -> dict[str, Any]:
        repository.review_inbound_message(
            case_id,
            message_id,
            payload.note,
            payload.quotation.model_dump() if payload.quotation else None,
        )
        background.add_task(workflow.advance, case_id)
        return repository.get_case_view(case_id)

    @app.post("/api/cases/{case_id}/continue", status_code=202)
    def continue_case(
        case_id: str, background: BackgroundTasks, workflow: Flow
    ) -> dict[str, Any]:
        run = workflow.enqueue(case_id)
        background.add_task(workflow.advance, case_id)
        return run

    @app.post("/api/cases/{case_id}/drafts", status_code=201)
    def generate_draft(
        case_id: str, payload: DraftInput, workflow: Flow
    ) -> dict[str, Any]:
        return workflow.generate_draft(case_id, payload.model_dump())

    @app.patch("/api/cases/{case_id}/drafts/{draft_id}")
    def update_draft(
        case_id: str, draft_id: str, payload: DraftUpdate, repository: Repo
    ) -> dict[str, Any]:
        return repository.update_draft(case_id, draft_id, payload.action, payload.body)

    @app.post("/api/cases/{case_id}/questions/{question_id}/resolve")
    def resolve_question(
        case_id: str, question_id: str, payload: QuestionResolution, repository: Repo
    ) -> dict[str, Any]:
        repository.resolve_question(case_id, question_id, payload.answer)
        return repository.get_case_view(case_id)

    @app.post("/api/cases/{case_id}/clarification-draft")
    def clarification_draft(
        case_id: str, supplier_id: str, missing: list[str], repository: Repo
    ) -> dict[str, Any]:
        case = repository.require_case(case_id)
        supplier = repository.require_supplier(case_id, supplier_id)
        return draft_clarification(case, supplier, missing)

    @app.post("/api/cases/{case_id}/events")
    def process_event(
        case_id: str, payload: EventInput, background: BackgroundTasks, workflow: Flow
    ) -> dict[str, Any]:
        result = workflow.process_event(case_id, **payload.model_dump())
        background.add_task(workflow.advance, case_id)
        return result

    @app.post("/api/cases/{case_id}/controller")
    def run_controller(
        case_id: str, workflow: Flow, supplier_id: str | None = None
    ) -> dict[str, Any]:
        return workflow.assess_and_control(case_id, supplier_id=supplier_id)

    @app.post("/api/cases/{case_id}/compare")
    def compare_case(case_id: str, workflow: Flow) -> dict[str, Any]:
        try:
            return workflow.compare_case(case_id)
        except ValueError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    @app.get("/api/cases/{case_id}/knowledge")
    def reusable_knowledge(case_id: str, repository: Repo) -> dict[str, Any]:
        return {
            "case_id": case_id,
            "candidates": find_reusable_knowledge(repository, case_id),
            "rule": "Candidates require a current-source, freshness and request-condition check before use.",
        }

    @app.post("/api/cases/{case_id}/stop")
    def stop_case(case_id: str, payload: StopInput, repository: Repo) -> dict[str, Any]:
        repository.stop_case(case_id, payload.reason)
        return repository.get_case_view(case_id)

    @app.post("/api/recovery/run")
    def run_recovery(repository: Repo) -> dict[str, Any]:
        return recover(repository, app.state.mailbox)

    if static_path.exists():
        assets = static_path / "assets"
        if assets.exists():
            app.mount("/assets", StaticFiles(directory=assets), name="assets")
        app.mount("/src", StaticFiles(directory=static_path), name="web-source")

        @app.get("/")
        def index() -> FileResponse:
            return FileResponse(static_path / "index.html")

    return app


app = create_app()


def run() -> None:
    """Start the local Saqr API and buyer workspace."""
    import uvicorn

    uvicorn.run("saqr.api.app:app", host="127.0.0.1", port=4310, reload=False)


def run() -> None:
    import uvicorn

    uvicorn.run("saqr.api.app:app", host="127.0.0.1", port=4310, reload=False)
