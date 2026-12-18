"""Buyer API and static browser application."""

import hashlib
import json
import os
import re
import sqlite3
from dataclasses import replace
from zipfile import BadZipFile
from xml.etree.ElementTree import ParseError
from pypdf.errors import PdfReadError
from pathlib import Path
from typing import Annotated, Any, Literal

from fastapi import BackgroundTasks, Depends, FastAPI, File, HTTPException, Query, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool
from pydantic import ValidationError

from saqr.agents.outreach_negotiation import draft_clarification
from saqr.evidence.controlled_reuse import find_reusable_knowledge
from saqr.evidence.academic import AcademicRegistry
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from saqr.contracts.money import HEADER as MONEY_HEADER, VERSION as MONEY_VERSION, MoneyError, require_version, project as project_money, restore_legacy_values
from saqr.contracts.schemas import (
    AcademicDatasetDecisionInput,
    AcademicDatasetInput,
    AcademicReviewerInput,
    AcademicRunInput,
    AuthorityRevision,
    BudgetReconciliationInput,
    CaseAccessInput,
    CaseCreate,
    CategoryInput, CategoryAssignment, LogoAssignment,
    CompletionInput,
    DraftInput,
    DraftUpdate,
    EngageDraftInput,
    EngageDraftEdit,
    IntakeInterpretationInput,
    QuestionResolution,
    EvidenceInput, SourceReview,
    EventInput,
    MessageInput,
    MessageReviewInput,
    MandateInput,
    MembershipRoleInput,
    OperatingConfigDraftInput,
    PersonalPreferencesInput,
    PortfolioResponse,
    PortfolioSearchResponse,
    QuotationInput,
    RequirementRevision,
    StopInput,
    SupplierInput,
)
from saqr.controls.access import AccessService, Principal
from saqr.controls.identity import AuthSettings, IdentityService
from saqr.contracts.schemas import AgentConversationInput
from saqr.contracts.search import SearchScope, SearchError
from saqr.workflows.agent_conversation import converse
from saqr.controls.settings import SettingsService
from saqr.controls.mandate import validate_action
from saqr.integrations.documents.parser import UnsupportedDocument, extract_text, extract_pages, retained_document_text
from saqr.contracts.commercial import AgentAnalysisInput, RecordCommercialInput, ResearchSearchInput
from saqr.contracts.agent_analysis import AgentAnalysisRunInput, ReplyOfferReviewInput
from saqr.contracts.research import ResearchStart, ResearchPrepare, ResearchControl, ResearchCandidate, ResearchAnswer, ResearchCollectionRequest
from saqr.workflows import research_chat, research_online, research_web_search
from saqr.contracts.supplier_index import CollectionJob, CollectionControl
from saqr.contracts.retrieval import EmbeddingBuild, EmbeddingBuildControl
from saqr.contracts.tender import TenderAssessment
from saqr.workflows.embedding_build import EmbeddingBuilds, snapshot as retrieval_snapshot
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows.supplier_collection import SupplierCollection
from fastapi import BackgroundTasks
from saqr.workflows.agent_documents import analyse_document, get_analysis, get_analysis_diagnostic
from saqr.integrations.mailbox.configured import ConfiguredMailbox
from saqr.storage.catalogue import Catalogue
from saqr.storage.database import Database, utc_now, json_text, read_json
from saqr.storage.token_counts import api_token_count_strings
from saqr.model_service.service import UnavailableModelService, ModelUnavailable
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
from saqr.contracts.roles import AgentSelector, Capability, VERSION, resolve as resolve_role, identity as role_identity, capability_of, project as project_role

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
ACADEMIC_DATASET_SOURCES = {
    "nlp-fixture": ROOT / "evaluations/nlp/data/development_fixture.json",
}


class ExactTokenJSONResponse(JSONResponse):
    """All JSON API projections preserve exact token digits, including nested metadata."""
    def render(self, content):
        return super().render(api_token_count_strings(content))


def create_app(
    *,
    database_path: str | Path | None = None,
    document_path: str | Path | None = None,
    mailbox_path: str | Path | None = None,
    web_path: str | Path | None = None,
    model_service: Any = None,
    search_adapter: Any = None,
    auth_settings: AuthSettings | None = None,
    local_fixture_intake: bool = False,
    mailbox_adapter_factory=None,
) -> FastAPI:
    resolved_auth_settings = auth_settings or AuthSettings.from_env()
    database = Database(
        database_path or os.getenv("SAQR_DATABASE_PATH", ROOT / "var" / "saqr.db")
    )
    database.migrate()
    repository = CaseRepository(database)
    catalogue = Catalogue(database)
    if local_fixture_intake and not resolved_auth_settings.development_ready:
        raise ValueError("Fixture intake requires development identity")
    access = AccessService(database)
    declared_scope = json.loads((ROOT / "config/current-scope.json").read_text())
    settings = SettingsService(database, declared_scope, resolved_auth_settings.session_minutes)
    resolved_auth_settings = replace(resolved_auth_settings, session_minutes=settings.effective_session_minutes())
    identity = IdentityService(database, access, resolved_auth_settings)
    academic = AcademicRegistry(
        database,
        dataset_sources=ACADEMIC_DATASET_SOURCES,
        result_artifacts=RESEARCH_ARTIFACTS,
    )
    documents = Path(
        document_path or os.getenv("SAQR_DOCUMENT_PATH", ROOT / "var" / "documents")
    )
    documents.mkdir(parents=True, exist_ok=True)
    mailbox = ConfiguredMailbox(repository,mailbox_path or os.getenv("SAQR_MAILBOX_PATH", ROOT / "var" / "mailbox"),
                                **({'adapter_factory':mailbox_adapter_factory} if mailbox_adapter_factory is not None else {}))
    flow = CaseFlow(
        repository, model=model_service, search=search_adapter, mailbox=mailbox
    )
    from saqr.controls.operations import RuntimeControl
    RuntimeControl(database).control()
    static_path = Path(web_path or os.getenv("SAQR_WEB_PATH", ROOT / "web" / "src"))

    app = FastAPI(
        default_response_class=ExactTokenJSONResponse,
        title="Saqr",
        description="Autonomous Sourcing Intelligence — buyer-controlled sourcing workflow",
        version="0.1.0",
        docs_url=None,
        redoc_url=None,
        openapi_url=None if resolved_auth_settings.environment == "production" else "/openapi.json",
    )
    app.state.database = database
    app.state.repository = repository
    app.state.flow = flow
    app.state.documents = documents
    database.document_root = documents.resolve()
    app.state.mailbox = mailbox
    app.state.access = access
    app.state.identity = identity
    app.state.auth_settings = resolved_auth_settings
    app.state.settings = settings
    app.state.academic = academic
    app.state.local_fixture_intake = local_fixture_intake

    def repo(request: Request) -> CaseRepository:
        principal: Principal = request.state.principal
        return app.state.repository.scoped(
            app.state.access.allowed_case_ids(principal, "case:view")
        )

    def case_flow() -> CaseFlow:
        return app.state.flow

    Repo = Annotated[CaseRepository, Depends(repo)]
    Flow = Annotated[CaseFlow, Depends(case_flow)]

    def permission_for(method: str, path: str) -> tuple[str, str | None]:
        if path == '/api/readiness':
            return 'system:read',None
        if path=='/api/runtime-operations' or path.startswith('/api/runtime-operations/'):
            return 'recovery:run',None
        if path.startswith('/api/settings/runtime-control'):
            return ('administration:read' if method=='GET' else 'release:activate'),None
        if path.startswith('/api/directory'):
            return ('directory:read' if method=='GET' else 'directory:write'),None
        if path.startswith('/api/categories'):
            return ('authenticated' if method == 'GET' else 'config:draft', None)
        if path == '/api/catalogue-assets' and method == 'POST':
            return ('config:draft',None)
        if path == "/api/cases":
            return ("cases:create" if method == "POST" else "cases:list", None)
        if path == '/api/sourcing-tasks':
            return 'cases:create', None
        if path.startswith("/api/portfolio") or path == "/api/search":
            return "cases:list", None
        if path in {"/api/authority-template", "/api/intake/interpret", "/api/specialists/chat"}:
            return "cases:create", None
        if path in {"/api/system-record", "/api/model-usage"}:
            return "system:read", None
        if path.startswith("/api/research-evidence"):
            return "research:read", None
        if path == "/api/recovery/run":
            return "recovery:run", None
        if path == "/api/demo":
            return "fixtures:create", None
        if path == "/api/settings/preferences":
            return "authenticated", None
        if path == "/api/settings/administration":
            return "administration:read", None
        if path.startswith("/api/settings/memberships/"):
            return "membership:manage", None
        if path == "/api/settings/academic":
            return "research:read", None
        if path == "/api/settings/academic/datasets" and method == "POST":
            return "research:configure", None
        if re.match(r"^/api/settings/academic/datasets/[^/]+/decision$", path):
            return "data:approve", None
        if path == "/api/settings/academic/reviewers" and method == "POST":
            return "research:configure", None
        if path == "/api/settings/academic/runs" and method == "POST":
            return "research:configure", None
        academic_run_match = re.match(
            r"^/api/settings/academic/runs/([^/]+)/(freeze|queue|attach-result)$",
            path,
        )
        if academic_run_match:
            action = academic_run_match.group(2)
            return (
                "research:configure" if action == "freeze" else "research:queue",
                academic_run_match.group(1),
            )
        if path.startswith('/api/settings/retrieval/'):
            return 'retrieval:operate', None
        if path == '/api/settings/research-index' or path.startswith('/api/settings/research-index/'):
            return ('index:read' if method == 'GET' else 'collection:operate'), None
        if path.startswith('/api/settings/mailbox/releases'):
            return 'release:activate',None
        if path=='/api/settings/mailbox/preview':return 'administration:read',None
        if path=='/api/settings/mailbox/configurations':return 'config:draft',None
        if path == "/api/settings/configurations":
            return (
                "config:draft" if method == "POST" else "administration:read",
                None,
            )
        config_match = re.match(
            r"^/api/settings/configurations/([^/]+)/(validate|activate)$", path
        )
        if config_match:
            action = config_match.group(2)
            return (
                "config:validate" if action == "validate" else "release:activate",
                config_match.group(1),
            )
        match = re.match(r"^/api/cases/([^/]+)(?:/(.*))?$", path)
        if match:
            case_id, suffix = match.group(1), match.group(2) or ""
            if suffix == 'quote-condition-reviews':
                return 'case:control', case_id
            if re.fullmatch(r'engage/[^/]+/runs/[^/]+/(?:mailbox|processing)-permission(?:s/[^/]+/revoke)?',suffix) and method!='GET':
                return 'data:approve',case_id
            if re.fullmatch(r'engage/[^/]+/runs(?:/[^/]+/control)?', suffix) and method != 'GET':
                return 'case:control', case_id
            if suffix.startswith('pricing') and method != 'GET':
                return ('case:view' if suffix in {'pricing/reuse', 'pricing/analysis'} else 'case:control'), case_id
            if suffix.startswith('agents/research/chat/') and method!='GET':
                return 'case:control', case_id
            if suffix.startswith('provider-data') and method!='GET':
                return 'data:approve',case_id
            if suffix == 'tender-assessments' and method != 'GET':
                return 'case:control', case_id
            if suffix in {'working-brief/decisions', 'working-brief/confirm', 'working-brief/control', 'working-brief/research-scope', 'working-brief/recover-preparation', 'working-brief/document-coverage'} and method != 'GET':
                return 'case:control',case_id
            if method == "GET":
                return "case:view", case_id
            if suffix.startswith('operating-budget/') or suffix in {"authority", "requirements", "category", "stop", "agents/research/start", "agents/research/prepare", "agents/research/control"}:
                return "case:control", case_id
            return "case:operate", case_id
        return "authenticated", None

    @app.middleware("http")
    async def revalidate_application_assets(request: Request, call_next: Any):
        response = await call_next(request)
        if request.url.path == "/" or (request.url.path.startswith("/src/") and request.url.path.endswith((".js", ".mjs", ".css", ".html", ".json"))):
            response.headers["Cache-Control"] = "no-cache, must-revalidate"
        return response

    @app.middleware("http")
    async def identity_and_access(request: Request, call_next: Any):
        nonlocal resolved_auth_settings
        minutes = settings.effective_session_minutes()
        if minutes != resolved_auth_settings.session_minutes:
            resolved_auth_settings = replace(resolved_auth_settings, session_minutes=minutes)
            identity.settings = resolved_auth_settings
            app.state.auth_settings = resolved_auth_settings
        path = request.url.path
        if resolved_auth_settings.mode=='local':
            from saqr.controls.local_accounts import local_request_allowed
            if not resolved_auth_settings.local_ready:
                return JSONResponse(status_code=503,content={'detail':'Local sign-in configuration is required.','code':'authentication_required'})
            if not local_request_allowed(request,resolved_auth_settings.local_origin,unsafe=request.method not in {'GET','HEAD','OPTIONS'}):
                return JSONResponse(status_code=403,content={'detail':'Use the configured local Saqr origin.','code':'local_origin_denied'})
        public = (
            path == "/api/health"
            or path in {
                "/api/auth/status", "/api/auth/login", "/api/auth/callback",
                "/api/auth/local/context", "/api/auth/local/login"
            }
            or not path.startswith("/api/")
            or request.method == "OPTIONS"
        )
        if public:
            return await call_next(request)

        principal, identity_reason = identity.authenticate(request)
        permission, case_id = permission_for(request.method, path)
        if path == '/api/catalogue-assets' and request.method == 'POST' and request.query_params.get('case_id'):
            permission, case_id = 'case:operate', request.query_params['case_id']
        if principal is None:
            status = 503 if not identity.ready else 401
            access.audit(
                principal=None,
                method=request.method,
                path=path,
                action=permission,
                resource_id=case_id,
                allowed=False,
                reason=identity_reason,
            )
            return JSONResponse(
                status_code=status,
                content={"detail": identity_reason, "code": "authentication_required"},
            )

        if permission == "fixtures:create":
            allowed = principal.development
            reason = (
                "Development fixture is restricted to the loopback identity"
                if not allowed else "Loopback development identity"
            )
        elif permission == "authenticated":
            allowed, reason = True, "Authenticated session"
        else:
            allowed, reason = access.permits(principal, permission, case_id)
        if not allowed:
            access.audit(
                principal=principal,
                method=request.method,
                path=path,
                action=permission,
                resource_id=case_id,
                allowed=False,
                reason=reason,
            )
            return JSONResponse(
                status_code=403,
                content={"detail": "This account is not permitted to perform that action.", "code": "access_denied"},
            )
        if request.method not in {"GET", "HEAD", "OPTIONS"} and not identity.csrf_valid(request):
            access.audit(
                principal=principal,
                method=request.method,
                path=path,
                action=permission,
                resource_id=case_id,
                allowed=False,
                reason="CSRF validation failed",
            )
            return JSONResponse(
                status_code=403,
                content={"detail": "The session safety token is missing or stale.", "code": "csrf_failed"},
            )

        request.state.principal = principal
        request.state.permission = permission
        local_policy = getattr(app.state, 'local_workspace_policy', None)
        if local_policy is not None:
            local_block = local_policy(request)
            if local_block is not None:
                access.audit(principal=principal, method=request.method, path=path,
                             action=permission, resource_id=case_id, allowed=False,
                             reason='Confirmed local workspace boundary')
                return local_block
        # Validate clients before any new financial write or model admission. Native
        # working-brief commands enforce this after matching saved command receipts.
        unsafe = request.method not in {'GET','HEAD','OPTIONS'}
        financial = path.startswith('/api/cases') or path in {'/api/intake/interpret','/api/sourcing-tasks','/api/demo'}
        receipt_routes = path.endswith(('/working-brief','/working-brief/decisions','/working-brief/confirm','/working-brief/prepare')) or '/working-brief/questions/' in path
        safety = path.endswith(('/stop','/working-brief/control','/working-brief/recover-preparation','/agents/research/control')) or '/operating-budget/' in path
        if unsafe and financial and not receipt_routes and not safety and request.headers.get(MONEY_HEADER) != MONEY_VERSION:
            return JSONResponse(status_code=409, content={'code':'money_contract_required', 'detail':'Upgrade this client to the exact monetary contract before continuing.'})
        from saqr.api.goal_first import guarded_goal_action
        goal_block = guarded_goal_action(database, request.method, path)
        if goal_block:
            return JSONResponse(status_code=409, content={'code': 'goal_action_blocked', 'detail': goal_block})
        if request.method not in {"GET", "HEAD", "OPTIONS"} or permission in {
            "recovery:run", "admin:manage", "release:activate"
        }:
            access.audit(
                principal=principal,
                method=request.method,
                path=path,
                action=permission,
                resource_id=case_id,
                allowed=True,
                reason=reason,
            )
        from saqr.controls.operations import acting_as
        with acting_as(principal.id):
            return await call_next(request)

    @app.middleware("http")
    async def security_headers(request: Request, call_next: Any):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        if request.url.path.startswith('/api/'):
            response.headers['Cache-Control']='no-store'
            response.headers[MONEY_HEADER] = MONEY_VERSION
        if request.url.path == '/src/agents/condition-worksheet.html' and response.status_code == 200:
            # The self-contained blank worksheet runs offline, outside the case origin.
            response.headers['Content-Disposition'] = 'attachment; filename="Saqr-condition-worksheet.html"'
        download_sandbox=response.headers.get('Content-Security-Policy')=='sandbox'
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; base-uri 'self'; frame-ancestors 'none'; "
            "form-action 'self'; object-src 'none'; script-src 'self'; "
            "style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
            "font-src 'self'; connect-src 'self'"
        ) + ('; sandbox' if download_sandbox else '')
        return response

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

        return JSONResponse(status_code=exc.status if isinstance(exc, MoneyError) else 409, content={"detail": str(exc),
            **({'code':exc.code} if isinstance(exc, MoneyError) else {}),
            **({'conversation':exc.conversation} if hasattr(exc,'conversation') else {})})

    from saqr.language.extraction.commercial import CommercialQuestionsWithheld

    @app.exception_handler(CommercialQuestionsWithheld)
    async def commercial_questions_withheld(_request: Any, exc: CommercialQuestionsWithheld):
        return JSONResponse(status_code=409, content={'code':exc.code, 'review_status':exc.review_status,
            'reason':exc.reason, 'detail':str(exc)})

    from saqr.model_service.readiness import AssistanceBlocked, assistance_status

    @app.exception_handler(AssistanceBlocked)
    async def assistance_blocked(_request: Any, exc: AssistanceBlocked):
        return JSONResponse(status_code=409, content={'detail': str(exc), 'code': 'ai_setup_required', 'ai_assistance': exc.status})

    @app.exception_handler(ModelUnavailable)
    async def model_unavailable(_request: Any, exc: ModelUnavailable):
        return JSONResponse(status_code=503, content={"detail": str(exc),
            **({'conversation':exc.conversation} if hasattr(exc,'conversation') else {})})

    from saqr.controls.operations import AdmissionDenied, RuntimeControl

    @app.exception_handler(AdmissionDenied)
    async def admission_denied(_request: Any, exc: AdmissionDenied):
        return JSONResponse(status_code=503,content={'detail':str(exc),'code':'admission_closed'})

    @app.get('/api/readiness')
    def readiness():
        try:
            with database.read_snapshot(fresh=True,timeout=.05) as con:
                store=con.execute('PRAGMA quick_check').fetchone()[0]=='ok'
                row=con.execute('SELECT state,policy_json FROM runtime_control WHERE id=1').fetchone()
                active=con.execute("SELECT COUNT(*) FROM runtime_operations WHERE state IN ('running','uncertain') AND kind!='case_queue'").fetchone()[0]
                dispatch=row is not None and row['state']=='accepting' and active<read_json(row['policy_json'])['shared_active']
                state=row['state'] if row else 'not_initialized'
        except sqlite3.Error:
            store=False;dispatch=False;state='store_unavailable'
        accounting=not flow.model.accounting_blocked
        from saqr.model_service.lifecycle import ownership_ready
        ownership=ownership_ready(database.path)
        return {'ready':store and accounting and identity.ready and dispatch and ownership,
                'store':store,'accounting':accounting,'identity':identity.ready,
                'dispatch':dispatch,'state':state,'ownership':ownership,
                'provider':'not_probed','remote_readiness':'unknown'}

    @app.get('/api/settings/runtime-control')
    def runtime_control():
        from saqr.model_service.readiness import execution_blocker
        return {**RuntimeControl(database).snapshot(), 'execution_blocker': execution_blocker(flow.model)}

    @app.post('/api/settings/runtime-control/{action}')
    def change_runtime(action: str, payload: dict[str,Any], request: Request):
        runtime=RuntimeControl(database)
        common=dict(actor=request.state.principal.id,expected_version=payload.get('expected_version'),reason=payload.get('reason',''))
        if action=='policy':result=runtime.configure(payload.get('policy',{}),**common)
        elif action=='drain':result=runtime.set_draining(**common)
        elif action=='resume':result=runtime.resume(**common)
        elif action=='resume-independent':result=runtime.resume_independent(
            uncertain_operation_ids=payload.get('uncertain_operation_ids'),**common)
        else:raise ValueError('Choose policy, drain, resume or resume-independent')
        from saqr.model_service.readiness import execution_blocker
        return {**result, 'execution_blocker': execution_blocker(flow.model)}

    @app.post('/api/runtime-operations/{operation_id}/reconcile')
    def reconcile_runtime(operation_id: str,payload: dict[str,Any],request: Request):
        RuntimeControl(database).reconcile(operation_id,actor=request.state.principal.id,reason=payload.get('reason',''),
                                            completion_evidence_id=payload.get('completion_evidence_id'))
        return {'status':'reconciled','budget_released':False}

    @app.get('/api/runtime-operations')
    def operation_reservations(request: Request,case_id: str | None=Query(default=None,max_length=160)):
        return RuntimeControl(database).operations(request.state.principal.id,case_id)

    @app.post('/api/cases/{case_id}/provider-data')
    def approve_provider_data(case_id: str, payload: dict[str,Any], request: Request, repository: Repo):
        from saqr.controls.provider_data import ProviderDataPermissions
        return project_money(ProviderDataPermissions(repository).approve(case_id=case_id,provider_binding=flow.model.binding_id,
            tasks=payload.get('tasks'),approved_by=request.state.principal.id,reason=payload.get('reason'),
            hours=payload.get('hours',24),terms_confirmed=payload.get('terms_confirmed',False),
            expected_source_digest=payload.get('expected_source_digest'), expected_provider_binding=payload.get('expected_provider_binding')), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/provider-data/{approval_id}/revoke')
    def revoke_provider_data(case_id: str, approval_id: str, request: Request, repository: Repo):
        from saqr.controls.provider_data import ProviderDataPermissions
        repository.require_case(case_id)
        row=database.fetch_one('SELECT case_id FROM provider_data_approvals WHERE id=?',(approval_id,))
        if not row or row['case_id']!=case_id:raise KeyError('Permission record not found in this case')
        ProviderDataPermissions(repository).revoke(approval_id,request.state.principal.id)
        return project_money({'status':'revoked'}, request.headers.get(MONEY_HEADER))

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "product": "Saqr",
            "authentication": {
                "mode": resolved_auth_settings.mode,
                "ready": identity.ready,
            },
        }

    from saqr.contracts.directory import DirectoryInput
    from saqr.storage.directory import InternalDirectory

    @app.get('/api/directory/template')
    def directory_template():
        return json.loads((ROOT/'config/internal-directory-template.json').read_text())

    @app.get('/api/directory/records')
    def directory_records(request: Request,kind: str|None=None,data_class: DataClass='recorded',
                          q: str=Query(default='',max_length=200),limit: int=Query(default=50,ge=1,le=100),
                          offset: int=Query(default=0,ge=0),case_id: str|None=None,review: Literal['all','needs_review']='all',
                          sort: Literal['updated','number','name','categories','city','country','website','review']='updated',
                          direction: Literal['asc','desc']='desc'):
        return InternalDirectory(database,request.state.principal.id).list(kind=kind,data_class=data_class,query=q,limit=limit,offset=offset,case_id=case_id,review=review,sort=sort,direction=direction)

    @app.get('/api/directory/records/{record_id}')
    def directory_record(record_id: str,request: Request):
        return InternalDirectory(database,request.state.principal.id).get(record_id,browse=True)

    @app.get('/api/directory/records/{record_id}/versions')
    def directory_versions(record_id: str,request: Request):
        return InternalDirectory(database,request.state.principal.id).versions(record_id)

    @app.post('/api/directory/records',status_code=201)
    def create_directory_record(payload: DirectoryInput,request: Request):
        return InternalDirectory(database,request.state.principal.id).save(payload.model_dump(mode='json',by_alias=True))

    @app.put('/api/directory/records/{record_id}')
    def update_directory_record(record_id: str,payload: DirectoryInput,request: Request):
        return InternalDirectory(database,request.state.principal.id).save(payload.model_dump(mode='json',by_alias=True,exclude_unset=True),record_id)

    @app.post('/api/directory/records/{record_id}/archive')
    def archive_directory_record(record_id: str,request: Request,expected_version: int=Query(ge=1)):
        return InternalDirectory(database,request.state.principal.id).archive(record_id,expected_version)

    @app.get('/api/directory/search')
    def search_directory(request: Request,q: str=Query(min_length=2,max_length=200),data_class: DataClass='recorded',
                         case_id: str|None=None,category: str|None=None,area: str|None=None,limit: int=Query(default=8,ge=1,le=100)):
        return {'items':InternalDirectory(database,request.state.principal.id).search(q,case_id=case_id,data_class=data_class,category=category,area=area,limit=limit)}

    @app.post('/api/cases/{case_id}/directory/{record_id}/link')
    def link_directory_supplier(case_id: str,record_id: str,request: Request,
                                expected_version: int=Query(ge=1),identity_reviewed: bool=False):
        return project_money(InternalDirectory(database,request.state.principal.id).link_supplier(record_id,case_id,
            expected_version=expected_version,identity_reviewed=identity_reviewed), request.headers.get(MONEY_HEADER))

    @app.get("/api/auth/status")
    def auth_status(request: Request) -> dict[str, Any]:
        principal, reason = identity.authenticate(request)
        return {
            "authenticated": principal is not None,
            "mode": resolved_auth_settings.mode,
            "ready": identity.ready,
            "principal": principal.public() if principal else None,
            "csrf_required": bool(
                principal and resolved_auth_settings.mode != "development"
            ),
            "login_url": "/api/auth/login" if resolved_auth_settings.oidc_ready else None,
            "login_kind": resolved_auth_settings.mode,
            "setup_required": resolved_auth_settings.mode=='local' and not identity.ready,
            "reason": None if principal else reason,
        }

    @app.get('/api/auth/local/context')
    def local_context(request: Request):
        from saqr.controls.local_accounts import LOGIN_COOKIE,LoginRejected
        if resolved_auth_settings.mode!='local':raise HTTPException(status_code=404,detail='Local sign-in is not enabled.')
        if request.headers.get('sec-fetch-site') not in {None,'none','same-origin'} or request.headers.get('origin',resolved_auth_settings.local_origin)!=resolved_auth_settings.local_origin:
            raise HTTPException(status_code=403,detail='Open the sign-in form from the local Saqr page.')
        if not identity.ready:raise HTTPException(status_code=503,detail='Create the local account from your private terminal.')
        try:raw,csrf=identity.local_accounts.context()
        except LoginRejected as exc:
            return JSONResponse(status_code=exc.status,content={'detail':str(exc),'code':'login_paused'},headers={'Retry-After':str(exc.retry_after or 1)})
        except sqlite3.OperationalError:
            return JSONResponse(status_code=503,content={'detail':'Sign-in is temporarily busy. Try again shortly.'})
        response=JSONResponse({'csrf_token':csrf,'expires_in':300})
        response.set_cookie(LOGIN_COOKIE,raw,max_age=300,httponly=True,secure=False,samesite='strict',path='/api/auth/local')
        return response

    @app.post('/api/auth/local/login')
    async def local_login(request: Request):
        from saqr.contracts.auth import LocalLoginInput
        from saqr.controls.local_accounts import LOGIN_COOKIE,LoginRejected
        if resolved_auth_settings.mode!='local':raise HTTPException(status_code=404,detail='Local sign-in is not enabled.')
        try:
            body=bytearray()
            async for chunk in request.stream():
                if len(body)+len(chunk)>4096:raise LoginRejected('Sign-in request is too large.',413)
                body.extend(chunk)
            # Do not use FastAPI's default validation response: it can echo the
            # submitted password in a validation error's input field.
            try:payload=LocalLoginInput.model_validate_json(bytes(body))
            except (ValidationError,ValueError):raise LoginRejected('Enter a valid username and password.',400) from None
            raw_session,raw_csrf,_=await run_in_threadpool(identity.finish_local,request,payload.username,payload.password.get_secret_value())
            response=JSONResponse({'authenticated':True})
            identity.set_session_cookies(response,raw_session,raw_csrf)
            allowed=True;reason='Local sign-in succeeded'
        except LoginRejected as exc:
            response=JSONResponse(status_code=exc.status,content={'detail':str(exc),'code':'login_failed'},headers={'Retry-After':str(exc.retry_after)} if exc.retry_after else {})
            allowed=False;reason='Local sign-in rejected'
        except sqlite3.OperationalError:
            response=JSONResponse(status_code=503,content={'detail':'Sign-in is temporarily busy. Try again shortly.','code':'login_busy'})
            allowed=False;reason='Local sign-in busy'
        response.delete_cookie(LOGIN_COOKIE,path='/api/auth/local',httponly=True,samesite='strict')
        # Credential values and request bodies never enter this audit record.
        if not allowed:
            try:
                with database.transaction(timeout=.1) as c:
                    from saqr.storage.repository import new_id
                    c.execute("INSERT INTO access_audit VALUES (?,NULL,'POST','/api/auth/local/login','local_login',NULL,'deny',?,?)",(new_id('audit'),reason,utc_now()))
            except sqlite3.OperationalError:
                return JSONResponse(status_code=503,content={'detail':'Sign-in is temporarily busy. Try again shortly.','code':'login_busy'})
        return response

    @app.get("/api/auth/login")
    async def auth_login(return_to: str | None = None) -> RedirectResponse:
        if not resolved_auth_settings.oidc_ready:
            raise HTTPException(status_code=503, detail="OIDC is not configured")
        return await identity.start_oidc(return_to)

    @app.get("/api/auth/callback")
    async def auth_callback(request: Request, code: str, state: str) -> RedirectResponse:
        _principal, raw_session, raw_csrf, return_to = await identity.finish_oidc(
            request, code=code, state=state
        )
        response = RedirectResponse(return_to, status_code=303)
        identity.set_session_cookies(response, raw_session, raw_csrf)
        response.delete_cookie(
            "saqr_oidc_transaction",
            path="/api/auth/callback",
            secure=resolved_auth_settings.cookie_secure,
            httponly=True,
            samesite="lax",
        )
        return response

    @app.post("/api/auth/logout", status_code=204)
    def auth_logout(request: Request) -> Response:
        identity.revoke(request)
        response = Response(status_code=204)
        identity.clear_session_cookies(response)
        return response


    @app.get("/api/runtime-status")
    def runtime_status() -> dict[str, Any]:
        from saqr.integrations.search.owned_index import SupplierIndexAdapter
        from saqr.integrations.search.replay import DisabledSearchAdapter
        from saqr.model_service.readiness import execution_blocker

        search = {
            "provider": getattr(flow.search, "provider", type(flow.search).__name__),
            "configured": not isinstance(flow.search, DisabledSearchAdapter),
        }
        if isinstance(flow.search, SupplierIndexAdapter):
            from saqr.integrations.search.tavily import api_key
            _, config = flow.search.index.configuration()
            search.update(
                configured=config.enabled or flow.search.fixture,
                mode="fixture_index" if flow.search.fixture else "local_index",
                scope={"purchase": config.purchase, "area": config.area},
                public_pages_enabled=config.case_online_collection,
                web_discovery_configured=config.case_web_pages and api_key() is not None,
            )
        return {
            "status": "ok",
            "product": "Saqr",
            "database": "sqlite",
            "model": getattr(flow.model, "model_id", "not_configured"),
            "model_configured": flow.model.configured,
            **({"demonstration": app.state.demonstration} if getattr(app.state, "demonstration", None) else {}),
            "execution_blocker": execution_blocker(flow.model),
            "mailbox": "sandbox",
            "search": search,
            "local_fixture_intake": local_fixture_intake,
            "external_actions": "disabled",
            "document_coverage_available": True,
            "document_coverage_version": 2,
            "goal_first_entry": settings.goal_first_enabled(),
            **({'prototype': {**{k: v for k, v in app.state.prototype.snapshot().items() if k != 'attempts'},
                               'simulation_available': bool(getattr(app.state, 'prototype_simulation_available', False))}}
               if getattr(app.state, 'prototype', None) else {}),
            "research_categories": catalogue.names(),
            "validated_scope": {
                "category": declared_scope["category"],
                "jurisdiction": declared_scope["jurisdiction"],
                "language": declared_scope["primary_language"],
            },
        }

    @app.get("/api/settings/preferences")
    def personal_preferences(request: Request) -> dict[str, Any]:
        return settings.preferences(request.state.principal.id)

    @app.put("/api/settings/preferences")
    def update_personal_preferences(
        request: Request, payload: PersonalPreferencesInput
    ) -> dict[str, Any]:
        return settings.update_preferences(request.state.principal.id, payload)

    @app.delete("/api/settings/preferences")
    def reset_personal_preferences(request: Request) -> dict[str, Any]:
        return settings.reset_preferences(request.state.principal.id)

    def administration_snapshot(principal: Principal) -> dict[str, Any]:
        from saqr.controls.mailbox import MailboxPermissions,active_mailbox
        configurations = settings.configurations(principal.id)
        visible_case_ids = access.allowed_case_ids(principal, "case:view")
        people = []
        for row in database.fetch_all(
            """SELECT id,issuer,subject,display_name,email,status,created_at,updated_at
               FROM principals ORDER BY display_name,id"""
        ):
            row["roles"] = [
                item["role"]
                for item in database.fetch_all(
                    "SELECT role FROM workspace_roles WHERE principal_id=? ORDER BY role",
                    (row["id"],),
                )
            ]
            row["case_access"] = [
                grant for grant in database.fetch_all(
                """SELECT ca.case_id,c.title AS case_title,ca.access_level,ca.granted_at
                   FROM case_access ca JOIN cases c ON c.id=ca.case_id
                   WHERE ca.principal_id=? ORDER BY c.title,c.id""",
                (row["id"],),
                ) if grant["case_id"] in visible_case_ids
            ]
            people.append(row)
        active_sessions = database.fetch_one(
            """SELECT COUNT(*) AS count FROM auth_sessions
               WHERE revoked_at IS NULL AND expires_at>?""",
            (utc_now(),),
        )["count"]
        return {
            "permissions": sorted(access.permissions(principal)),
            "identity": {
                "mode": resolved_auth_settings.mode,
                "ready": identity.ready,
                "issuer_configured": bool(resolved_auth_settings.issuer),
                "client_configured": bool(resolved_auth_settings.client_id),
                "client_secret_configured": bool(resolved_auth_settings.client_secret),
                "redirect_configured": bool(resolved_auth_settings.redirect_uri),
                "session_minutes": resolved_auth_settings.session_minutes,
                "secure_cookie": resolved_auth_settings.cookie_secure,
            },
            "people": people,
            "cases": [
                {"id": item["id"], "title": item["title"]}
                for item in repository.scoped(visible_case_ids).list_cases()
            ],
            "configurations": configurations,
            "runtime_control": {**RuntimeControl(database).snapshot(),
                'reservations':RuntimeControl(database).operations(principal.id) if access.permits(principal,'recovery:run')[0] else None},
            "runtime": {"operating_scope": declared_scope, "session_minutes": resolved_auth_settings.session_minutes,
                        "retention_applied": False, "scope_source": "config/current-scope.json"},
            "supplier_index": SupplierIndex(database).snapshot(),
            "retrieval": retrieval_snapshot(database, principal.id),
            "integrations": {
                "model": {
                    "configured": flow.model.configured,
                    "credential_configured": bool(os.getenv("SAQR_MODEL_API_KEY")),
                    "active": flow.model.configured,
                },
                "search": {
                    "provider": getattr(flow.search, "provider", type(flow.search).__name__),
                    "credential_configured": False,
                    "active": type(flow.search).__name__ != "DisabledSearchAdapter",
                },
                "mailbox": MailboxPermissions(repository).snapshot(),
            },
            "operations": {
                "active_sessions": int(active_sessions),
                "mailbox": active_mailbox(database).provider,
                "external_actions": "disabled",
                "research_categories": catalogue.names(),
                "recovery_permission": "operator_only",
            },
            "release_gates": [
                {"phase": "P4", "status": "blocked_external_input", "label": "Reviewed source access, maintenance budget, mailbox and recipients"},
                {"phase": "P5", "status": "blocked_external_input", "label": "Host, domain, IdP, owners and retention"},
                {"phase": "P6", "status": "blocked_external_input", "label": "Genuine cases and pilot release"},
            ],
            "access_audit": database.fetch_all(
                """SELECT principal_id,method,path,action,resource_id,decision,reason,created_at
                   FROM access_audit ORDER BY created_at DESC,id DESC LIMIT 50"""
            ),
        }

    @app.post('/api/settings/retrieval/builds')
    def start_retrieval_build(request: Request, payload: EmbeddingBuild):
        return EmbeddingBuilds(database).start(payload.model_dump(), actor=request.state.principal.id)

    @app.get('/api/settings/retrieval/builds/{build_id}')
    def retrieval_build(request: Request, build_id: str, offset: int=Query(0,ge=0,le=100000), limit: int=Query(50,ge=1,le=100)):
        return EmbeddingBuilds(database).get(build_id, actor=request.state.principal.id, offset=offset, limit=limit)

    @app.post('/api/settings/retrieval/builds/{build_id}/control')
    def control_retrieval_build(request: Request, build_id: str, payload: EmbeddingBuildControl):
        return EmbeddingBuilds(database).control(build_id, payload.action, actor=request.state.principal.id)

    @app.get("/api/settings/administration")
    def administration_settings(request: Request) -> dict[str, Any]:
        return administration_snapshot(request.state.principal)

    @app.put("/api/settings/memberships/{principal_id}/role")
    def set_membership_role(
        request: Request, principal_id: str, payload: MembershipRoleInput
    ) -> dict[str, Any]:
        target = database.fetch_one("SELECT id FROM principals WHERE id=?", (principal_id,))
        if not target:
            raise KeyError("Principal was not found")
        if not payload.enabled and payload.role == "workspace_admin":
            count = database.fetch_one(
                "SELECT COUNT(*) AS count FROM workspace_roles WHERE role='workspace_admin'"
            )["count"]
            if int(count) <= 1:
                raise ValueError("Keep at least one Workspace Administrator")
        if payload.enabled:
            access.assign_role(
                principal_id, payload.role, assigned_by=request.state.principal.id
            )
        else:
            access.remove_role(principal_id, payload.role)
        return administration_snapshot(request.state.principal)

    @app.put("/api/settings/memberships/{principal_id}/case")
    def set_case_membership(
        request: Request, principal_id: str, payload: CaseAccessInput
    ) -> dict[str, Any]:
        if not database.fetch_one("SELECT id FROM principals WHERE id=?", (principal_id,)):
            raise KeyError("Principal was not found")
        if payload.case_id not in access.allowed_case_ids(
            request.state.principal, "case:view"
        ):
            raise PermissionError("Case access can be managed only for a visible case")
        if not repository.get_case(payload.case_id):
            raise KeyError("Case was not found")
        if payload.access_level is None:
            access.revoke_case(principal_id, payload.case_id)
        else:
            access.grant_case(
                principal_id,
                payload.case_id,
                payload.access_level,
                granted_by=request.state.principal.id,
            )
        return administration_snapshot(request.state.principal)

    @app.get("/api/settings/configurations")
    def operating_configurations(request: Request) -> dict[str, Any]:
        return {"items": settings.configurations(request.state.principal.id)}

    @app.get('/api/settings/research-index')
    def research_index_settings():
        return SupplierIndex(database).snapshot()

    @app.post('/api/settings/research-index/jobs',status_code=201)
    def start_collection_job(request: Request,payload: CollectionJob):
        return SupplierCollection(database).start(payload.model_dump(),actor=request.state.principal.id)

    @app.get('/api/settings/research-index/jobs/{job_id}')
    def collection_job(job_id: str):
        return SupplierCollection(database).job(job_id)

    @app.get('/api/settings/research-index/jobs/{job_id}/items')
    def collection_items(job_id: str,offset: int=Query(0,ge=0,le=100000),limit: int=Query(50,ge=1,le=100)):
        return SupplierCollection(database).items(job_id,offset=offset,limit=limit)

    @app.post('/api/settings/research-index/jobs/{job_id}/control')
    def control_collection_job(request: Request,job_id: str,payload: CollectionControl):
        return SupplierCollection(database).control(job_id,payload.action,actor=request.state.principal.id,reason=payload.reason,max_requests=payload.max_requests,max_bytes=payload.max_bytes)

    @app.post("/api/settings/configurations", status_code=201)
    def create_operating_configuration(
        request: Request, payload: OperatingConfigDraftInput
    ) -> dict[str, Any]:
        return settings.create_draft(
            request.state.principal.id, payload.config, payload.reason
        )

    @app.post("/api/settings/configurations/{config_id}/validate")
    def validate_operating_configuration(
        request: Request, config_id: str
    ) -> dict[str, Any]:
        return settings.validate(config_id, request.state.principal.id)

    @app.post("/api/settings/configurations/{config_id}/activate")
    def activate_operating_configuration(
        request: Request, config_id: str
    ) -> dict[str, Any]:
        result = settings.activate(config_id, request.state.principal.id)
        from saqr.integrations.search.owned_index import configured_discovery
        flow.search = configured_discovery(database)
        identity.settings = replace(identity.settings, session_minutes=settings.effective_session_minutes())
        app.state.auth_settings = identity.settings
        return result

    @app.get("/api/settings/academic")
    def academic_settings() -> dict[str, Any]:
        return academic.snapshot()

    @app.post("/api/settings/academic/datasets", status_code=201)
    def request_academic_dataset(
        request: Request, payload: AcademicDatasetInput
    ) -> dict[str, Any]:
        return academic.request_dataset(request.state.principal.id, payload)

    @app.post("/api/settings/academic/datasets/{dataset_id}/decision")
    def decide_academic_dataset(
        request: Request,
        dataset_id: str,
        payload: AcademicDatasetDecisionInput,
    ) -> dict[str, Any]:
        return academic.decide_dataset(
            dataset_id,
            request.state.principal.id,
            payload.decision,
            payload.permission_basis,
        )

    @app.post("/api/settings/academic/reviewers", status_code=201)
    def assign_academic_reviewer(
        request: Request, payload: AcademicReviewerInput
    ) -> dict[str, Any]:
        return academic.assign_reviewer(
            request.state.principal.id,
            track=payload.track,
            reviewer_id=payload.principal_id,
            review_role=payload.review_role,
        )

    @app.post("/api/settings/academic/runs", status_code=201)
    def create_academic_run(
        request: Request, payload: AcademicRunInput
    ) -> dict[str, Any]:
        return academic.create_run(request.state.principal.id, payload)

    @app.post("/api/settings/academic/runs/{run_id}/freeze")
    def freeze_academic_run(request: Request, run_id: str) -> dict[str, Any]:
        return academic.freeze(run_id, request.state.principal.id)

    @app.post("/api/settings/academic/runs/{run_id}/queue")
    def queue_academic_run(request: Request, run_id: str) -> dict[str, Any]:
        return academic.queue(run_id, request.state.principal.id)

    @app.post("/api/settings/academic/runs/{run_id}/attach-result")
    def attach_academic_result(run_id: str) -> dict[str, Any]:
        return academic.attach_allowlisted_result(run_id)

    @app.get('/api/categories')
    def categories(request: Request):
        rows=catalogue.categories()
        if 'administration:read' not in access.permissions(request.state.principal):
            for row in rows:
                row.pop('usage_count',None)
        return rows

    @app.post('/api/categories', status_code=201)
    def create_category(payload: CategoryInput):
        return catalogue.save(payload.model_dump())

    @app.patch('/api/categories/{category_id}')
    def edit_category(category_id: str, payload: CategoryInput):
        return catalogue.save(payload.model_dump(), category_id)

    @app.delete('/api/categories/{category_id}', status_code=204)
    def remove_category(category_id: str, expected_version: int = Query(ge=1)):
        catalogue.remove(category_id, expected_version)
        return Response(status_code=204)

    @app.post('/api/catalogue-assets', status_code=201)
    async def upload_catalogue_asset(request: Request, file: UploadFile, case_id: str | None = None):
        if case_id:
            repository.require_case(case_id)
        raw = await file.read(1_500_001)
        return catalogue.upload(raw, file.filename or 'Recorded image', database.path.parent / 'catalogue-assets', request.state.principal.id, case_id)

    @app.get('/api/catalogue-assets/{asset_id}')
    def read_catalogue_asset(asset_id: str, request: Request):
        asset = database.fetch_one('SELECT * FROM catalogue_assets WHERE id=?',(asset_id,))
        if not asset:
            raise KeyError('Artwork not found')
        if asset['case_id']:
            if not access.permits(request.state.principal, 'case:view', asset['case_id'])[0]:
                raise PermissionError('Artwork is not available in your case scope')
        path = ROOT / 'web' / asset['local_path'].removeprefix('/') if asset['local_path'].startswith('/src/') else Path(asset['local_path'])
        return FileResponse(path,media_type=asset['media_type'],headers={'Cache-Control':'private, max-age=3600','X-Content-Type-Options':'nosniff'})

    @app.put('/api/cases/{case_id}/category')
    def assign_case_category(request: Request, case_id: str, payload: CategoryAssignment, repository: Repo):
        return project_money(repository.assign_category(case_id,payload.category_id,payload.expected_version), request.headers.get(MONEY_HEADER))

    @app.put('/api/cases/{case_id}/suppliers/{supplier_id}/logo')
    def assign_supplier_logo(request: Request, case_id: str, supplier_id: str, payload: LogoAssignment, repository: Repo):
        return project_money(repository.assign_logo(case_id,supplier_id,payload.logo_asset_id,payload.expected_version), request.headers.get(MONEY_HEADER))

    @app.get("/api/cases")
    def list_cases(request: Request, repository: Repo) -> list[dict[str, Any]]:
        with repository.database.read_snapshot():
            return project_money(repository.list_cases(), request.headers.get(MONEY_HEADER))

    def checked_portfolio(repository: CaseRepository, call: Any) -> dict[str, Any]:
        try:
            with repository.database.read_snapshot():
                return call()
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.get("/api/portfolio", response_model=PortfolioResponse)
    def portfolio(request: Request,
        repository: Repo,
        data_class: DataClass = "recorded",
        region: Region | None = None,
        stage: Stage | None = None,
        state: PortfolioState | None = None,
        category_id: str | None = None,
        q: str | None = Query(default=None, max_length=200),
        case_id: str | None = None,
        limit: int = Query(default=50, ge=1, le=100),
        cursor: str | None = None,
    ) -> dict[str, Any]:
        return project_money(checked_portfolio(repository, lambda: repository.portfolio(
            data_class=data_class, region=region, stage=stage, state=state,
            q=q, case_id=case_id, category_id=category_id, limit=limit, cursor=cursor,
        )), request.headers.get(MONEY_HEADER))

    @app.get("/api/portfolio/suppliers", response_model=PortfolioResponse)
    def portfolio_suppliers(request: Request,
        repository: Repo,
        data_class: DataClass = "recorded",
        region: Region | None = None,
        stage: Stage | None = None,
        state: PortfolioState | None = None,
        category_id: str | None = None,
        q: str | None = Query(default=None, max_length=200),
        case_id: str | None = None,
        limit: int = Query(default=50, ge=1, le=100),
        cursor: str | None = None,
    ) -> dict[str, Any]:
        return project_money(checked_portfolio(repository, lambda: repository.portfolio_suppliers(
            data_class=data_class, region=region, stage=stage, state=state,
            q=q, case_id=case_id, category_id=category_id, limit=limit, cursor=cursor,
        )), request.headers.get(MONEY_HEADER))

    @app.get("/api/portfolio/quotations", response_model=PortfolioResponse)
    def portfolio_quotations(request: Request,
        repository: Repo,
        data_class: DataClass = "recorded",
        region: Region | None = None,
        stage: Stage | None = None,
        state: PortfolioState | None = None,
        category_id: str | None = None,
        q: str | None = Query(default=None, max_length=200),
        case_id: str | None = None,
        limit: int = Query(default=50, ge=1, le=100),
        cursor: str | None = None,
    ) -> dict[str, Any]:
        return project_money(checked_portfolio(repository, lambda: repository.portfolio_quotations(
            data_class=data_class, region=region, stage=stage, state=state,
            q=q, case_id=case_id, category_id=category_id,
            limit=limit, cursor=cursor,
        )), request.headers.get(MONEY_HEADER))

    @app.get("/api/portfolio/engage", response_model=PortfolioResponse)
    def engage_inbox(
        request: Request, repository: Repo, data_class: DataClass = "recorded",
        folder: Literal["action", "inbox", "review", "quotations", "drafts"] = "review",
        q: str = Query(default="", max_length=200),
        limit: int = Query(default=50, ge=1, le=100), cursor: str | None = None,
    ) -> dict[str, Any]:
        from saqr.storage.engage import inbox

        def read():
            principal = request.state.principal
            visible = access.allowed_case_ids(principal, "case:view")
            writable = access.allowed_case_ids(principal, "case:operate")
            return project_money(inbox(repository.scoped(visible), writable, data_class=data_class,
                         folder=folder, q=q, limit=limit, cursor=cursor), request.headers.get(MONEY_HEADER))

        return project_money(checked_portfolio(repository, read), request.headers.get(MONEY_HEADER))

    @app.get("/api/portfolio/activity", response_model=PortfolioResponse)
    def portfolio_activity(request: Request,
        repository: Repo,
        data_class: DataClass = "recorded",
        case_id: str | None = None,
        limit: int = Query(default=50, ge=1, le=100),
        cursor: str | None = None,
    ) -> dict[str, Any]:
        return project_money(checked_portfolio(repository, lambda: repository.portfolio_activity(
            data_class=data_class, case_id=case_id,
            limit=limit, cursor=cursor,
        )), request.headers.get(MONEY_HEADER))

    @app.get("/api/portfolio/knowledge", response_model=PortfolioResponse)
    def portfolio_knowledge(request: Request,
        repository: Repo,
        data_class: DataClass = "recorded",
        region: Region | None = None,
        stage: Stage | None = None,
        state: PortfolioState | None = None,
        category_id: str | None = None,
        q: str | None = Query(default=None, max_length=200),
        case_id: str | None = None,
        limit: int = Query(default=50, ge=1, le=100),
        cursor: str | None = None,
    ) -> dict[str, Any]:
        return project_money(checked_portfolio(repository, lambda: repository.portfolio_knowledge(
            data_class=data_class, region=region, stage=stage, state=state,
            q=q, case_id=case_id, category_id=category_id, limit=limit, cursor=cursor,
        )), request.headers.get(MONEY_HEADER))

    @app.get("/api/search", response_model=PortfolioSearchResponse)
    def portfolio_search(
        repository: Repo,
        q: str = Query(max_length=4000),
        data_class: DataClass = "recorded", region: Region | None = None,
        stage: Stage | None = None, state: PortfolioState | None = None,
        type: SearchType = "all", case_id: str | None = None,
        limit: int = Query(default=5, ge=1, le=20),
        cursor: str | None = Query(default=None, max_length=2000),
    ):
        scope = SearchScope(data_class=data_class, region=region, stage=stage, state=state, case_id=case_id)
        try:
            return repository.search(q=q, scope=scope, type=type, limit=limit, cursor=cursor)
        except SearchError as exc:
            return JSONResponse(status_code=exc.status, content={"code": exc.code, "detail": str(exc)})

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
    def system_record(request: Request, repository: Repo, case_id: str | None = None) -> dict[str, Any]:
        return project_money(repository.system_record(case_id), request.headers.get(MONEY_HEADER))

    @app.get('/api/model-usage')
    def model_usage(request: Request, repository: Repo,
                    case_id: str | None = Query(default=None, max_length=160),
                    agent: str | None = Query(default=None, pattern='^(lead|supplier_intelligence|commercial_intelligence|supplier_engagement|brief|research|qualification|outreach|comparison|not_recorded)$'),
                    capability: Capability | None = Query(default=None),
                    category: str | None = Query(default=None, max_length=240),
                    task: str | None = Query(default=None, max_length=160),
                    model: str | None = Query(default=None, max_length=240),
                    status: str | None = Query(default=None, max_length=40),
                    usage_state: str | None = Query(default=None, pattern='^(reported|partial|unknown)$'),
                    days: int = Query(default=30, ge=0, le=3665),
                    offset: int = Query(default=0, ge=0), limit: int = Query(default=50, ge=1, le=100),
                    call_id: str | None = Query(default=None, max_length=160)):
        from saqr.storage.model_usage import usage_view
        principal = request.state.principal
        result = usage_view(repository, principal_id=principal.id, development=principal.development,
                            case_id=case_id, agent=agent, capability=capability, category=category, task=task, model=model, status=status,
                            usage_state=usage_state, days=days, offset=offset, limit=limit, call_id=call_id)
        result['coverage']['accounting_blocked'] = flow.model.accounting_blocked
        if case_id and case_id!='not_recorded':
            from saqr.storage.case_measurements import case_measurements
            result['case_measurements']=case_measurements(repository,case_id)
        return result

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
        payload: IntakeInterpretationInput, workflow: Flow, request: Request
    ) -> dict[str, Any]:
        return project_money(workflow.interpret_request(payload.model_dump(), requested_by=request.state.principal.id), request.headers.get(MONEY_HEADER))

    @app.post("/api/cases", status_code=201)
    def create_case(
        request: Request, payload: CaseCreate, workflow: Flow, repository: Repo
    ) -> dict[str, Any]:
        case_id = workflow.create_from_request(payload.model_dump())
        access.grant_case(
            request.state.principal.id,
            case_id,
            "owner",
            granted_by=request.state.principal.id,
        )
        return project_money(app.state.repository.get_case_view(case_id), request.headers.get(MONEY_HEADER))

    @app.put("/api/cases/{case_id}/authority")
    def revise_authority(
        case_id: str, payload: AuthorityRevision, repository: Repo, request: Request,
        background_tasks: BackgroundTasks,
    ) -> dict[str, Any]:
        version = repository.revise_authority(
            case_id,
            payload.mandate.model_dump(),
            payload.completion.model_dump(),
            payload.reason,
            payload.expected_version,
        )
        if payload.mandate.public_research and research_chat_available(case_id, request.state.principal.id):
            actor = request.state.principal.id
            collection = SupplierCollection(database, reader=getattr(app.state, 'online_collection_reader', None))
            background_tasks.add_task(research_online.continue_saved_search, repository, case_id, actor, collection)
            if payload.mandate.public_research.discover_web:
                background_tasks.add_task(research_web_search.run, repository, case_id, actor, collection=collection)
        return project_money({"authority_version": version, "case": repository.get_case_view(case_id)}, request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/operating-budget/{reservation_id}/reconcile')
    def reconcile_budget(request: Request, case_id: str, reservation_id: str, payload: BudgetReconciliationInput, repository: Repo):
        from saqr.controls.budget import reconcile, reconcile_legacy
        if reservation_id == 'legacy':
            reconcile_legacy(repository,case_id,payload.actual_aed,payload.billing_evidence_id,payload.note)
        else:
            reconcile(repository,case_id,reservation_id,payload.actual_aed,payload.billing_evidence_id,payload.note)
        return project_money(repository.get_case_view(case_id)['operating_budget'], request.headers.get(MONEY_HEADER))

    @app.post("/api/demo", status_code=201)
    def create_demo(
        request: Request, workflow: Flow, repository: Repo
    ) -> dict[str, Any]:
        case_id = workflow.create_development_scenario(documents_path=app.state.documents)
        return project_money(app.state.repository.get_case_view(case_id), request.headers.get(MONEY_HEADER))

    def research_chat_available(case_id: str, actor: str) -> bool:
        fixture_gate = getattr(app.state, 'local_research_available', None)
        if fixture_gate is not None:
            return bool(fixture_gate(case_id))
        if resolved_auth_settings.mode != 'local' or not settings.goal_first_enabled():
            return False
        return bool(database.fetch_one("""SELECT 1
            FROM sourcing_create_requests AS intake
            JOIN cases ON cases.id=intake.case_id
            JOIN working_briefs ON working_briefs.case_id=intake.case_id
            WHERE intake.case_id=? AND intake.actor_id=? AND cases.data_label='user_supplied'""",
            (case_id, actor)))

    @app.get("/api/cases/{case_id}")
    def get_case(case_id: str, repository: Repo, request: Request) -> dict[str, Any]:
        with repository.database.read_snapshot():
            view = repository.get_case_view(case_id)
            view['ai_assistance'] = assistance_status(repository, flow.model, case_id, actor=request.state.principal.id)
            actor = request.state.principal.id
            from saqr.storage.specialist_conversations import SpecialistConversations
            view['specialist_chats'] = SpecialistConversations(repository).for_case(actor, case_id)
            view['research_assistance'] = assistance_status(repository, flow.model, case_id, actor=actor, task='research_intake')
            available = research_chat_available(case_id, actor)
            if available or hasattr(app.state, 'local_research_available'):
                view['local_research_available'] = available
            if available:
                research = view['research_assistance']
                tasks = ['research_intake', 'research_plan', 'research_review']
                if research['permission_review']:
                    research['permission_review']['tasks'] = tasks
                for task in tasks[1:]:
                    status = assistance_status(repository, flow.model, case_id, actor=actor, task=task)
                    research['can_send'] = research['can_send'] and status['can_send']
                    for blocker in status['blockers']:
                        if blocker not in research['blockers']:
                            research['blockers'].append(blocker)
                if research['blockers']:
                    research['label'] = research['blockers'][0]['title']
                view['research_chat'] = research_chat.project(repository, case_id, flow.model, actor)
                view['research_online'] = research_online.project(repository, view, actor)
                view['research_saved_pages'] = research_online.saved_pages(repository, view, actor, view['research_online'])
                view['research_web_search'] = research_web_search.project(repository, view, actor)
                view['research_browser_search'] = research_online.browser_search_available(repository, view, actor)
            from saqr.workflows.goal_runner import GoalRunner
            view['goal_first'] = GoalRunner(flow).project(case_id, request.state.principal.id, view)
            if view['goal_first'] is not None:
                view['lead_assistance'] = assistance_status(repository, flow.model, case_id, actor=request.state.principal.id, task='lead_decision')
                review = assistance_status(repository, flow.model, case_id, actor=request.state.principal.id, task='lead_review')
                if not review['can_send']:
                    view['lead_assistance']['can_send'] = False
                    view['lead_assistance']['label'] = 'Lead support review needs setup'
                    view['lead_assistance']['blockers'] += review['blockers']
                if view['lead_assistance'].get('permission_review'):
                    view['lead_assistance']['permission_review']['tasks'] = ['lead_decision', 'lead_review']
                view['brief_assistance'] = assistance_status(repository, flow.model, case_id, actor=request.state.principal.id, task='intake')
            return project_money(view, request.headers.get(MONEY_HEADER))

    @app.get("/api/cases/{case_id}/engage/{supplier_id}")
    def engage_thread(case_id: str, supplier_id: str, repository: Repo, request: Request):
        from saqr.storage.engage import thread

        with database.read_snapshot():
            repository.require_result_read(case_id)
            can_write = access.permits(request.state.principal, "case:operate", case_id)[0]
            result = thread(repository, case_id, supplier_id, can_write=can_write)
            repository.require_result_read(case_id)
            return project_money(result, request.headers.get(MONEY_HEADER))

    @app.post("/api/cases/{case_id}/engage/{supplier_id}/draft", status_code=201)
    def engage_reply_draft(request: Request, case_id: str, supplier_id: str, payload: EngageDraftInput, repository: Repo):
        from saqr.storage.engage import save_reply_draft

        return project_money(save_reply_draft(repository, case_id, supplier_id, **payload.model_dump()), request.headers.get(MONEY_HEADER))

    @app.patch("/api/cases/{case_id}/engage/{supplier_id}/draft/{draft_id}")
    def engage_edit_draft(request: Request, case_id: str, supplier_id: str, draft_id: str,
                          payload: EngageDraftEdit, repository: Repo):
        from saqr.storage.engage import edit_reply_draft

        return project_money(edit_reply_draft(repository, case_id, supplier_id, draft_id, **payload.model_dump()), request.headers.get(MONEY_HEADER))

    @app.put("/api/cases/{case_id}/requirements")
    def revise_requirements(request: Request,
        case_id: str, payload: dict[str, Any], repository: Repo
    ) -> dict[str, Any]:
        current = repository.requirement_versions(case_id)
        if current and payload.get('expected_version') == repository.require_case(case_id)['active_requirement_version']:
            payload = {**payload, 'requirements':restore_legacy_values(payload.get('requirements', []), current[-1]['requirements'])}
        try:
            payload = RequirementRevision.model_validate(payload)
        except ValidationError as exc:
            raise RequestValidationError([{**error, 'loc':('body',*error['loc'])} for error in exc.errors()]) from exc
        version = repository.revise_requirements(
            case_id,
            [item.model_dump() for item in payload.requirements],
            payload.unresolved_questions,
            payload.correction_note,
            payload.expected_version,
        )
        return project_money({"version": version, "case": repository.get_case_view(case_id)}, request.headers.get(MONEY_HEADER))

    @app.post("/api/cases/{case_id}/documents", status_code=201)
    async def upload_document(
        case_id: str, repository: Repo, request: Request, file: UploadFile = File(...),
        agent: AgentSelector | None = Query(default=None), capability: Capability | None = Query(default=None), supplier_id: str | None = Query(default=None),
        request_key: str | None = Query(default=None, min_length=3, max_length=160),
        image_pages: str = Query(default='', max_length=200),
    ) -> dict[str, Any]:
        agent, capability = resolve_role(agent, capability, allow_unassigned=True)
        if repository.require_case(case_id)["status"] == "stopped":
            raise ValueError("Stopped cases cannot upload documents")
        from saqr.integrations.documents.parser import parse_image_pages
        image_pages = tuple(sorted(parse_image_pages(image_pages)))
        if supplier_id:
            repository.require_supplier(case_id, supplier_id)
        safe_name = (
            re.sub(r"[^A-Za-z0-9._-]+", "-", file.filename or "document").strip("-")
            or "document"
        )
        document_id = new_id("document")
        runtime=RuntimeControl(repository.database)
        operation=runtime.acquire(repository,kind='source',case_id=case_id,key='document-upload:'+document_id,units=0)
        destination=None
        published=False
        complete=False
        terminal='uncertain'
        try:
            case_dir = app.state.documents / case_id
            case_dir.mkdir(parents=True, exist_ok=True)
            destination = case_dir / f"{document_id}-{safe_name}"
            digest = hashlib.sha256()
            size = 0
            with destination.open("wb") as output:
                while chunk := await file.read(1024 * 1024):
                    size += len(chunk)
                    if size > 25 * 1024 * 1024:
                        destination.unlink(missing_ok=True)
                        raise HTTPException(status_code=413, detail="Document exceeds the 25 MB upload limit.")
                    digest.update(chunk)
                    output.write(chunk)
            try:
                def read_complete_document():
                    options = {'image_pages': image_pages, 'image_inputs':True} if image_pages else {}
                    reader = extract_pages
                    if not image_pages and capability == 'comparison' and safe_name.lower().endswith('.pdf'):
                        from saqr.integrations.documents.parser import extract_commercial_pages
                        reader = extract_commercial_pages
                    extracted=reader(destination,file.content_type or 'application/octet-stream', **options)
                    return extracted,retained_document_text(destination,file.content_type or 'application/octet-stream',extracted)
                # Keep the source lease until the local reader actually exits; no
                # cancellation may release capacity while its thread is still reading.
                from anyio import CancelScope
                with CancelScope(shield=True):
                    pages,text=await run_in_threadpool(read_complete_document)
                status = "extracted"
            except UnsupportedDocument as exc:
                text = ""
                pages = []
                status = f"unsupported: {exc}"
            except (PdfReadError, BadZipFile, ParseError, ValueError, OSError, EOFError, KeyError, IndexError) as exc:
                text, pages = '', []
                status = f'unreadable: {type(exc).__name__}. Upload a valid text-bearing document.'
            now = utc_now()
            runtime.guard(repository,operation,publication=True)
            with repository.database.transaction() as con:
                current_actor = access.get_principal(request.state.principal.id)
                if not access.permits(current_actor, 'case:operate', case_id)[0]:
                    destination.unlink(missing_ok=True)
                    raise PermissionError('Case access changed during upload')
                if con.execute('SELECT status FROM cases WHERE id=?', (case_id,)).fetchone()[0] == 'stopped':
                    destination.unlink(missing_ok=True)
                    raise ValueError('The buyer stopped this case during upload')
                if request_key:
                    prior = con.execute('SELECT * FROM documents WHERE case_id=? AND upload_request_key=?', (case_id, request_key)).fetchone()
                    if prior:
                        destination.unlink(missing_ok=True)
                        receipts = con.execute("SELECT detail_json FROM audit_log WHERE case_id=? AND event_type='document_uploaded' AND json_extract(detail_json,'$.document_id')=?",
                                               (case_id, prior['id'])).fetchall()
                        if len(receipts) != 1:
                            from saqr.storage.working_brief import BriefConflict
                            raise BriefConflict('The original upload reading receipt needs review; use a fresh upload key.')
                        prior_selection = read_json(receipts[0]['detail_json']).get('image_pages', [])
                        if (prior['sha256'] != digest.hexdigest() or prior['filename'] != (file.filename or safe_name)
                                or prior['media_type'] != (file.content_type or 'application/octet-stream')
                                or role_identity(prior) != (agent, capability) or prior['supplier_id'] != supplier_id
                                or list(image_pages) != prior_selection):
                            from saqr.storage.working_brief import BriefConflict
                            raise BriefConflict('This upload key belongs to a different file or destination')
                        complete=True
                        return project_money({'id': prior['id'], 'filename': prior['filename'], 'sha256': prior['sha256'],
                                'extraction_status': prior['extraction_status'], 'text_preview': prior['extracted_text'][:800],
                                'agent': prior['agent'], 'capability': prior['capability'], 'role_contract_version': prior['role_contract_version'],
                                'owner_role': role_identity(prior)[0], 'effective_capability': capability_of(prior),
                                'supplier_id': prior['supplier_id'], 'page_count': len(read_json(prior['pages_json'], []))}, request.headers.get(MONEY_HEADER))
                con.execute(
                """INSERT INTO documents(
                    id,case_id,filename,media_type,storage_path,sha256,extracted_text,extraction_status,created_at,pages_json,agent,supplier_id,upload_request_key,role_contract_version,capability
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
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
                    json_text(pages), agent, supplier_id, request_key, VERSION, capability,
                ),
            )
                repository._audit(con, case_id, request.state.principal.id, 'document_uploaded',
                                  {'document_id': document_id, 'filename': file.filename, 'status': status,
                                   **({'table_scan': 1} if any(
                                       p.get('reading', {}).get('table_scan') for p in pages) else {}),
                                   **({'numbered_scans': True} if any(
                                       p.get('reading', {}).get('selection') == 'numbered_scan' for p in pages) else {}),
                                   'image_pages': list(image_pages)})
                from saqr.storage.working_brief import workspace
                goal_state = workspace(repository.database, case_id, con)
                if goal_state:
                    con.execute("UPDATE working_briefs SET input_state='awaiting_inputs',input_version=input_version+1,updated_at=? WHERE case_id=?", (utc_now(), case_id))
            published=True
            if not goal_state:
                repository.wake_run(case_id)
            complete=True
            return project_money({
                "id": document_id,
                "filename": file.filename,
                "sha256": digest.hexdigest(),
                "extraction_status": status,
                "text_preview": text[:800],
                "agent": agent, "capability": capability, "role_contract_version": VERSION,
                "owner_role": agent, "effective_capability": capability, "supplier_id": supplier_id, "page_count": len(pages),
            }, request.headers.get(MONEY_HEADER))
        except Exception:
            terminal='failed'
            raise
        finally:
            if not published and destination is not None:
                destination.unlink(missing_ok=True)
            runtime.finish(operation,state='completed' if complete else terminal,units=0 if complete or terminal=='failed' else None)

    @app.get("/api/cases/{case_id}/documents/{document_id}")
    def read_document(
        case_id: str, document_id: str, repository: Repo
    ) -> dict[str, Any]:
        repository.require_case(case_id)
        row = repository.database.fetch_one(
            "SELECT id,filename,sha256,extraction_status,extracted_text,pages_json,agent,supplier_id,role_contract_version,capability FROM documents WHERE id=? AND case_id=?",
            (document_id, case_id),
        )
        if not row:
            raise KeyError("Document not found in this case")
        row['pages'] = read_json(row.pop('pages_json'), [])
        from urllib.parse import quote
        row['original_url'] = f'/api/cases/{quote(case_id, safe="")}/documents/{quote(document_id, safe="")}/original'
        return project_role(row)

    @app.get('/api/cases/{case_id}/documents/{document_id}/original')
    def original_document(case_id: str, document_id: str, repository: Repo):
        """Download verified retained bytes inside current native case access."""
        def current():
            repository.require_result_read(case_id)
            repository.require_case(case_id)
            row = repository.database.fetch_one('SELECT * FROM documents WHERE id=? AND case_id=?', (document_id, case_id))
            if not row:
                raise KeyError('Document not found in this case')
            if row.get('supplier_id'):
                repository.require_supplier(case_id, row['supplier_id'])
            return row
        row = current()
        try:
            source = Path(row['storage_path'])
            expected = app.state.documents.resolve() / case_id
            if (source.is_symlink() or expected.is_symlink() or source.resolve().parent != expected
                    or not source.name.startswith(document_id+'-')):
                raise HTTPException(status_code=409, detail='The retained original is unavailable; review the source again.')
            with source.open('rb') as stream:
                raw = stream.read(25*1024*1024+1)
        except (OSError, RuntimeError):
            raise HTTPException(status_code=409, detail='The retained original is unavailable; review the source again.') from None
        latest = current()
        if (len(raw)>25*1024*1024 or hashlib.sha256(raw).hexdigest()!=row['sha256']
                or any(latest[key]!=row[key] for key in ('storage_path','sha256','supplier_id','filename'))):
            raise HTTPException(status_code=409, detail='The retained original changed; review the source again.')
        filename = re.sub(r'[^A-Za-z0-9._-]+','-', row['filename']).strip('-') or 'original'
        return Response(raw, media_type='application/octet-stream', headers={
            'Cache-Control':'no-store', 'X-Content-Type-Options':'nosniff',
            'Content-Disposition':f'attachment; filename="{filename}"'})

    @app.post("/api/cases/{case_id}/agents/{agent}/conversation")
    def agent_conversation(request: Request, case_id: str, agent: AgentSelector, payload: AgentConversationInput, repository: Repo, workflow: Flow):
        return project_money(converse(repository, workflow.model, case_id, agent, payload.model_dump()), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/agents/{agent}/analyses', status_code=201)
    def run_document_agent(request: Request, case_id: str, agent: AgentSelector, payload: AgentAnalysisRunInput, repository: Repo, workflow: Flow):
        return project_money(analyse_document(repository,workflow.model,case_id,agent,payload.model_dump()), request.headers.get(MONEY_HEADER))

    @app.get('/api/cases/{case_id}/agent-analysis-requests/{request_key}')
    def review_diagnostic(case_id: str, request_key: str, repository: Repo):
        return JSONResponse(get_analysis_diagnostic(repository, case_id, request_key),
            headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})

    def require_research_chat(case_id: str, actor: str):
        if not research_chat_available(case_id, actor):
            raise HTTPException(status_code=404, detail='Explore chat is unavailable for this case.')

    @app.post('/api/cases/{case_id}/agents/research/chat/reply')
    def answer_research_chat(case_id: str, payload: research_chat.ResearchChatReply, repository: Repo, request: Request):
        require_research_chat(case_id, request.state.principal.id)
        actor = request.state.principal.id
        return project_money(research_chat.reply(repository, case_id, flow.model, actor, payload.message), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/agents/research/chat/start')
    def start_research_chat(case_id: str, payload: research_chat.ResearchChatApproval, background_tasks: BackgroundTasks, request: Request):
        require_research_chat(case_id, request.state.principal.id)
        result = research_chat.approve(flow, case_id, request.state.principal.id, payload)
        if result['status'] in {'queued', 'running'} and not result.get('idempotent'):
            actor = request.state.principal.id
            background_tasks.add_task(flow.research.drive, case_id)
            if flow.repository.require_case(case_id)['mandate'].get('public_research'):
                collection = SupplierCollection(database, reader=getattr(app.state, 'online_collection_reader', None))
                background_tasks.add_task(
                    research_online.continue_saved_search, flow.repository, case_id, actor, collection,
                )
                background_tasks.add_task(research_web_search.run, flow.repository, case_id, actor, collection=collection)
        return project_money(result, request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/agents/research/chat/online')
    def start_online_research(case_id: str, payload: research_online.CollectionApproval, background_tasks: BackgroundTasks,
                              repository: Repo, request: Request):
        require_research_chat(case_id, request.state.principal.id)
        actor = request.state.principal.id
        collection = SupplierCollection(database, reader=getattr(app.state, 'online_collection_reader', None))
        result = research_online.start(repository, case_id, actor, payload, collection)
        if not result.get('idempotent'):
            background_tasks.add_task(research_online.drive, repository, case_id, actor, result, collection)
        return project_money({'status': 'accepted'}, request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/agents/research/chat/refine')
    def refine_online_research(case_id: str, payload: research_online.Refinement, repository: Repo, request: Request):
        require_research_chat(case_id, request.state.principal.id)
        return project_money(research_online.refine(repository, case_id, request.state.principal.id, payload), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/agents/research/chat/lead', status_code=201)
    def save_online_research_lead(case_id: str, payload: research_online.LeadSelection, repository: Repo, request: Request):
        require_research_chat(case_id, request.state.principal.id)
        return project_money(research_online.save_lead(repository, case_id, request.state.principal.id, payload), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/agents/research/prepare')
    def prepare_research(case_id: str, payload: ResearchPrepare, workflow: Flow, request: Request):
        return project_money(workflow.research.prepare(case_id, payload.model_dump(), principal_id=request.state.principal.id), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/agents/research/start')
    def start_research(case_id: str, payload: ResearchStart, background_tasks: BackgroundTasks, workflow: Flow, request: Request):
        body = payload.model_dump()
        from saqr.storage.working_brief import workspace
        if workspace(database, case_id):
            body['automatic_public'] = False
        local_research = getattr(app.state, 'local_research_available', None)
        if local_research and local_research(case_id):
            from saqr.model_service.readiness import require_assistance
            for task in ('research_plan', 'research_review'):
                require_assistance(app.state.repository, workflow.model, case_id, actor=request.state.principal.id, task=task)
        result = workflow.research.start(case_id, body, principal_id=request.state.principal.id)
        if result['status'] in {'queued', 'running'}:
            background_tasks.add_task(workflow.research.drive, case_id)
        return project_money(result, request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/agents/research/control')
    def control_research(request: Request, case_id: str, payload: ResearchControl, background_tasks: BackgroundTasks, workflow: Flow):
        result = workflow.research.control(case_id, payload.model_dump())
        if payload.action == 'resume' and result['status'] in {'queued', 'running'}:
            background_tasks.add_task(workflow.research.drive, case_id)
        return project_money(result, request.headers.get(MONEY_HEADER), safety=True)

    @app.post('/api/cases/{case_id}/agents/research/candidates', status_code=201)
    def save_research_candidate(request: Request, case_id: str, payload: ResearchCandidate, workflow: Flow):
        return project_money(workflow.research.save_candidate(case_id, source_id=payload.source_id, name=payload.name, website=payload.website, passage=payload.passage, handoff_to=payload.handoff_to, expected_review_fingerprint=payload.expected_review_fingerprint), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/agents/research/search')
    def search_suppliers(case_id: str, payload: ResearchSearchInput, workflow: Flow, request: Request):
        return project_money(workflow.research.manual_search(case_id, payload.query, principal_id=request.state.principal.id), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/agents/research/collection-jobs',status_code=201)
    def authorize_research_collection(case_id: str,payload: ResearchCollectionRequest,workflow: Flow,request: Request):
        from saqr.workflows.research_order import authorize_collection
        return project_money(authorize_collection(workflow.research,case_id,payload,request.state.principal.id), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/agents/research/questions/{question_id}/answer')
    def record_research_answer(request: Request, case_id: str, question_id: str, payload: ResearchAnswer, repository: Repo):
        from saqr.workflows.research_methods import record_answer
        return project_money(record_answer(repository, case_id, question_id, payload.evidence_id), request.headers.get(MONEY_HEADER))

    @app.get('/api/cases/{case_id}/quote-condition-reviews')
    def read_condition_review(request: Request, case_id: str, first: str, second: str, repository: Repo):
        from saqr.workflows.condition_review import review
        return project_money(review(repository, case_id, request.state.principal.id, first, second),
                             request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/quote-condition-reviews', status_code=201)
    def save_condition_review(request: Request, case_id: str, payload: dict, repository: Repo):
        from saqr.workflows.condition_review import save
        return project_money(save(repository, case_id, request.state.principal.id, payload),
                             request.headers.get(MONEY_HEADER))

    @app.get('/api/cases/{case_id}/agent-analyses/{analysis_id}')
    def read_agent_analysis(request: Request, case_id: str, analysis_id: str, repository: Repo,
                            paired_with: str | None = None, pack_version: str | None = None):
        if paired_with is not None:
            from saqr.workflows.agent_documents import get_pdf_pair
            from saqr.workflows.condition_review import summary
            result = get_pdf_pair(repository, case_id, analysis_id, paired_with, version=pack_version)
            if result.get("unchanged") is False:
                return result
            evaluation = summary(repository, case_id, result["pair"])
            if pack_version and pack_version != "open":
                result = {"unchanged":True, "pack_version":result["pack_version"]}
            if evaluation:
                result["condition_review"] = evaluation
            repository.require_result_read(case_id)
            return project_money(result, request.headers.get(MONEY_HEADER))
        return project_money(get_analysis(repository,case_id,analysis_id,display=True), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/agent-analyses/{analysis_id}/record',status_code=201)
    def record_agent_offer(request: Request, case_id: str, analysis_id: str, payload: RecordCommercialInput, repository: Repo, workflow: Flow):
        analysis = get_analysis(repository,case_id,analysis_id)
        if capability_of(analysis) != 'comparison':
            raise ValueError('Only a Commercial Intelligence offer analysis can record a quotation')
        quote_id,revision = repository.add_quotation(case_id,{'supplier_id':analysis['supplier_id'],'currency':payload.offer.currency,'commercial':payload.offer.model_dump()},analysis_id=analysis_id,review_note=payload.review_note)
        view = repository.get_case_view(case_id)
        comparison = {'status': 'not_requested'}
        if view['requirements'] and view['requirements']['requirements'] and validate_action(action_type='compare_offers', mandate=view['mandate']).allowed:
            try:
                workflow.compare_case(case_id)
                comparison = {'status': 'refreshed'}
            except ValueError as exc:
                # Recording is already committed and idempotent by analysis ID.
                comparison = {'status': 'needs_refresh', 'reason': str(exc)}
        view = repository.get_case_view(case_id)
        repository.require_result_read(case_id)
        return project_money({'id':quote_id,'revision':revision,'case':view, 'comparison_refresh':comparison}, request.headers.get(MONEY_HEADER))

    @app.post("/api/cases/{case_id}/suppliers", status_code=201)
    def add_supplier(request: Request,
        case_id: str, payload: SupplierInput, repository: Repo
    ) -> dict[str, Any]:
        supplier_id = repository.add_supplier(case_id, **payload.model_dump())
        return project_money(repository.require_supplier(case_id, supplier_id), request.headers.get(MONEY_HEADER))

    @app.post("/api/cases/{case_id}/evidence", status_code=201)
    def add_evidence(request: Request,
        case_id: str, payload: SourceReview | EvidenceInput, repository: Repo
    ) -> dict[str, Any]:
        if isinstance(payload, SourceReview):
            from saqr.storage.supplier_evidence_links import review_source
            result = review_source(repository, case_id, payload)
            repository.require_result_read(case_id)
            return project_money(result, request.headers.get(MONEY_HEADER))
        evidence_id = repository.add_evidence(case_id, payload.model_dump())
        return project_money(next(
            item for item in repository.evidence(case_id) if item["id"] == evidence_id
        ), request.headers.get(MONEY_HEADER))

    @app.post("/api/cases/{case_id}/quotations", status_code=201)
    def add_quotation(request: Request,
        case_id: str, payload: QuotationInput, repository: Repo
    ) -> dict[str, Any]:
        if not payload.source_evidence_id:
            raise HTTPException(
                status_code=422,
                detail="Link the retained source evidence before recording a quotation.",
            )
        quote_id, revision = repository.add_quotation(case_id, payload.model_dump())
        view = repository.get_case_view(case_id)
        repository.require_result_read(case_id)
        return project_money({
            "id": quote_id,
            "revision": revision,
            "case": view,
        }, request.headers.get(MONEY_HEADER))

    @app.post("/api/cases/{case_id}/messages", status_code=202)
    def send_sandbox_message(request: Request,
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
        return project_money({"intent_key": intent_key, "delivery": result}, request.headers.get(MONEY_HEADER))

    @app.post("/api/cases/{case_id}/messages/{message_id}/review")
    def review_inbound_message(request: Request,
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
            expected_requirement_version=payload.expected_requirement_version,
            requirement_evidence=[row.model_dump() for row in payload.requirement_evidence],
        )
        background.add_task(workflow.advance, case_id)
        return project_money(repository.get_case_view(case_id), request.headers.get(MONEY_HEADER))

    @app.post('/api/cases/{case_id}/messages/{message_id}/offer-review',status_code=201)
    def prepare_reply_offer(request: Request,case_id: str,message_id: str,payload: ReplyOfferReviewInput,repository: Repo,workflow: Flow):
        from saqr.workflows.reply_offer import prepare
        return project_money(prepare(repository,workflow.model,case_id,message_id,payload.model_dump()),request.headers.get(MONEY_HEADER))

    @app.get('/api/cases/{case_id}/messages/{message_id}/offer-review/{request_key}')
    def get_reply_offer(request: Request,case_id: str,message_id: str,request_key: str,repository: Repo):
        from saqr.workflows.reply_offer import read
        return JSONResponse(read(repository,case_id,message_id,request_key),headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})

    @app.post("/api/cases/{case_id}/continue", status_code=202)
    def continue_case(request: Request,
        case_id: str, background: BackgroundTasks, workflow: Flow
    ) -> dict[str, Any]:
        run = workflow.enqueue(case_id)
        background.add_task(workflow.advance, case_id)
        return project_money(run, request.headers.get(MONEY_HEADER))

    @app.post("/api/cases/{case_id}/drafts", status_code=201)
    def generate_draft(request: Request,
        case_id: str, payload: DraftInput, workflow: Flow
    ) -> dict[str, Any]:
        return project_money(workflow.generate_draft(case_id, payload.model_dump()), request.headers.get(MONEY_HEADER))

    @app.patch("/api/cases/{case_id}/drafts/{draft_id}")
    def update_draft(request: Request,
        case_id: str, draft_id: str, payload: DraftUpdate, repository: Repo
    ) -> dict[str, Any]:
        return project_money(repository.update_draft(case_id, draft_id, payload.action, payload.body), request.headers.get(MONEY_HEADER))

    @app.post("/api/cases/{case_id}/questions/{question_id}/resolve")
    def resolve_question(request: Request,
        case_id: str, question_id: str, payload: QuestionResolution, repository: Repo
    ) -> dict[str, Any]:
        repository.resolve_question(case_id, question_id, payload.answer)
        return project_money(repository.get_case_view(case_id), request.headers.get(MONEY_HEADER))

    @app.post("/api/cases/{case_id}/clarification-draft")
    def clarification_draft(request: Request,
        case_id: str, supplier_id: str, missing: list[str], repository: Repo
    ) -> dict[str, Any]:
        case = repository.require_case(case_id)
        supplier = repository.require_supplier(case_id, supplier_id)
        return project_money(draft_clarification(case, supplier, missing), request.headers.get(MONEY_HEADER))

    @app.post("/api/cases/{case_id}/events")
    def process_event(request: Request,
        case_id: str, payload: EventInput, background: BackgroundTasks, workflow: Flow
    ) -> dict[str, Any]:
        result = workflow.process_event(case_id, **payload.model_dump())
        background.add_task(workflow.advance, case_id)
        return project_money(result, request.headers.get(MONEY_HEADER))

    @app.post("/api/cases/{case_id}/controller")
    def run_controller(request: Request,
        case_id: str, workflow: Flow, supplier_id: str | None = None
    ) -> dict[str, Any]:
        return project_money(workflow.assess_and_control(case_id, supplier_id=supplier_id), request.headers.get(MONEY_HEADER))

    @app.post("/api/cases/{case_id}/qualify")
    def qualify_case(request: Request, case_id: str, workflow: Flow) -> dict[str, Any]:
        return project_money(workflow.qualify_case(case_id), request.headers.get(MONEY_HEADER))

    @app.post("/api/cases/{case_id}/compare")
    def compare_case(request: Request, case_id: str, workflow: Flow) -> dict[str, Any]:
        try:
            return project_money(workflow.compare_case(case_id), request.headers.get(MONEY_HEADER))
        except ValueError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    @app.post('/api/cases/{case_id}/tender-assessments', status_code=201)
    def record_tender_assessment(case_id: str, payload: TenderAssessment, request: Request, repository: Repo):
        from saqr.storage.tender_scoring import record
        return project_money(record(repository, case_id, payload, request.state.principal.id), request.headers.get(MONEY_HEADER))

    @app.get("/api/cases/{case_id}/knowledge")
    def reusable_knowledge(case_id: str, repository: Repo, request: Request) -> dict[str, Any]:
        return project_money({
            "case_id": case_id,
            "candidates": find_reusable_knowledge(repository, case_id),
            "internal_records": InternalDirectory(database,request.state.principal.id).research_sources(case_id,repository.require_case(case_id)["title"]),
            "rule": "Candidates require a current-source, freshness and request-condition check before use.",
        }, request.headers.get(MONEY_HEADER))

    @app.post("/api/cases/{case_id}/stop")
    def stop_case(request: Request, case_id: str, payload: StopInput, repository: Repo) -> dict[str, Any]:
        repository.stop_case(case_id, payload.reason)
        return project_money(repository.get_case_view(case_id), request.headers.get(MONEY_HEADER), safety=True)

    @app.post("/api/recovery/run")
    def run_recovery(repository: Repo) -> dict[str, Any]:
        return recover(repository, app.state.mailbox)

    from saqr.api.goal_first import install_goal_first_routes
    install_goal_first_routes(app)
    from saqr.api.pricing import install_pricing_routes
    install_pricing_routes(app)
    from saqr.api.engagement import install_engagement_routes
    install_engagement_routes(app)
    from saqr.api.refactor_journey import install_refactor_journey_routes
    install_refactor_journey_routes(app)
    from saqr.api.documentation import install_documentation_routes
    web_files = StaticFiles(directory=static_path) if static_path.exists() else None
    install_documentation_routes(
        app, ROOT, static_path,
        api_reference=resolved_auth_settings.environment != "production",
        static_files=web_files,
    )

    if web_files is not None:
        assets = static_path / "assets"
        if assets.exists():
            app.mount("/assets", StaticFiles(directory=assets), name="assets")
        app.mount("/src", web_files, name="web-source")

        @app.get("/")
        def index() -> FileResponse:
            return FileResponse(static_path / "index.html")

    return app



def run(argv=None) -> None:
    """Start the native API with shared drain and bounded process shutdown."""
    import argparse
    import uvicorn
    import signal
    from contextlib import nullcontext

    from saqr.controls.shutdown import shutdown_handler
    from saqr.api.local_workspace import SELECTION, create_local_workspace
    from saqr.controls.local_workspace import local_api_session
    parser = argparse.ArgumentParser(description=run.__doc__)
    parser.add_argument('--container', action='store_true',
                        help='Bind inside a container; local personal-login and buyer-workspace modes are forbidden')
    args = parser.parse_args(argv)
    selected = os.getenv(SELECTION)
    container_auth = None
    if args.container:
        if selected:
            parser.error('Container mode cannot open a local buyer workspace')
        container_auth = AuthSettings.from_env()
        if container_auth.mode == 'local':
            parser.error('Local personal login is restricted to the loopback API')
        if container_auth.environment == 'production' and not container_auth.oidc_ready:
            parser.error('Container mode requires configured production OIDC with HTTPS and secure cookies')
    with local_api_session(selected) if selected else nullcontext():
        if selected:
            app = create_local_workspace(selected)
        else:
            app = create_app(auth_settings=container_auth) if args.container else create_app()
        _stopping,stop=shutdown_handler(app.state.repository.database)
        class DrainingServer(uvicorn.Server):
            def handle_exit(self,sig,frame):
                stop(sig,frame)
                super().handle_exit(sig,frame)
        server = DrainingServer(uvicorn.Config(app,host='0.0.0.0' if args.container else '127.0.0.1',port=4310,reload=False,proxy_headers=False,
                                             timeout_graceful_shutdown=30))
        def hangup(sig, frame):
            stop(sig, frame)
            server.should_exit = True
        previous_hup = signal.signal(signal.SIGHUP, hangup)
        try:
            server.run()
        finally:
            signal.signal(signal.SIGHUP, previous_hup)
