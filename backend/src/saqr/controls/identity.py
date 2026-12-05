"""OIDC identity and opaque server-side Saqr sessions."""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any
from urllib.parse import urlencode

import httpx
from authlib.oidc.core import CodeIDToken
from joserfc import jwt
from joserfc.jwk import KeySet
from starlette.requests import Request
from starlette.responses import RedirectResponse, Response

from saqr.controls.access import AccessService, Principal
from saqr.storage.database import Database, utc_now


SESSION_COOKIE = "saqr_session"
CSRF_COOKIE = "saqr_csrf"
OIDC_COOKIE = "saqr_oidc_transaction"
SUPPORTED_ID_TOKEN_ALGORITHMS = frozenset({"RS256", "PS256", "ES256"})


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _now() -> datetime:
    return datetime.now(UTC)


def _iso(value: datetime) -> str:
    return value.isoformat(timespec="seconds")


def _safe_return_to(value: str | None) -> str:
    if value and value.startswith("/") and not value.startswith("//"):
        return value
    return "/?view=desk"


@dataclass(frozen=True)
class AuthSettings:
    environment: str
    mode: str
    issuer: str | None = None
    client_id: str | None = None
    client_secret: str | None = None
    redirect_uri: str | None = None
    bootstrap_admin_subject: str | None = None
    session_minutes: int = 480
    cookie_secure: bool = False
    local_origin: str = 'http://127.0.0.1:4310'

    def __post_init__(self) -> None:
        if self.environment == 'production' and self.mode == 'oidc' and not self.cookie_secure:
            raise ValueError('Production OIDC requires secure cookies; set SAQR_COOKIE_SECURE=true')

    @classmethod
    def from_env(cls) -> "AuthSettings":
        environment = os.getenv("SAQR_ENV", "development").strip().lower()
        mode = os.getenv("SAQR_AUTH_MODE", "").strip().lower()
        if not mode:
            mode = "oidc" if environment == "production" else "development"
        secure_default = environment == "production"
        cookie_secure = os.getenv(
            "SAQR_COOKIE_SECURE", "true" if secure_default else "false"
        ).strip().lower() in {"1", "true", "yes", "on"}
        return cls(
            environment=environment,
            mode=mode,
            issuer=os.getenv("SAQR_OIDC_ISSUER") or None,
            client_id=os.getenv("SAQR_OIDC_CLIENT_ID") or None,
            client_secret=os.getenv("SAQR_OIDC_CLIENT_SECRET") or None,
            redirect_uri=os.getenv("SAQR_OIDC_REDIRECT_URI") or None,
            bootstrap_admin_subject=os.getenv("SAQR_BOOTSTRAP_ADMIN_SUBJECT") or None,
            session_minutes=max(15, min(int(os.getenv("SAQR_SESSION_MINUTES", "480")), 1440)),
            cookie_secure=cookie_secure,
            local_origin=os.getenv('SAQR_LOCAL_ORIGIN','http://127.0.0.1:4310').rstrip('/'),
        )

    @property
    def oidc_ready(self) -> bool:
        return bool(
            self.mode == "oidc"
            and self.issuer
            and self.client_id
            and self.client_secret
            and self.redirect_uri
            and (self.issuer.startswith("https://") or self.environment != "production")
            and (
                self.redirect_uri.startswith("https://")
                or self.environment != "production"
            )
        )

    @property
    def development_ready(self) -> bool:
        return self.mode == "development" and self.environment != "production"

    @property
    def ready(self) -> bool:
        return self.development_ready or self.oidc_ready or self.local_ready

    @property
    def local_ready(self) -> bool:
        from saqr.controls.local_accounts import local_origin_valid
        return self.mode=='local' and self.environment!='production' and not self.cookie_secure and local_origin_valid(self.local_origin)


class IdentityService:
    """Authenticate requests without putting identity tokens in the browser."""

    def __init__(
        self, database: Database, access: AccessService, settings: AuthSettings
    ) -> None:
        self.database = database
        self.access = access
        self.settings = settings
        self._metadata: dict[str, Any] | None = None
        self._development_principal: Principal | None = None
        self.local_accounts = None
        if settings.local_ready:
            from saqr.controls.local_accounts import LocalAccounts
            self.local_accounts=LocalAccounts(database)

    @property
    def ready(self):
        return self.settings.ready and (self.settings.mode!='local' or bool(self.local_accounts and self.local_accounts.available()))

    def authenticate(self, request: Request) -> tuple[Principal | None, str]:
        if self.settings.development_ready:
            hostname = (request.url.hostname or "").casefold()
            if hostname not in {"127.0.0.1", "localhost", "testserver"}:
                return None, "Development identity is restricted to loopback"
            if self._development_principal is None:
                self._development_principal = self.access.ensure_development_principal()
            return self._development_principal, "development_identity"
        if self.settings.mode == "development":
            return None, "Development identity is disabled in production"
        if self.settings.mode=='local':
            from saqr.controls.local_accounts import local_request_allowed
            if not self.settings.local_ready or not self.local_accounts or not self.local_accounts.available():
                return None,'Create the local account from your private terminal.'
            if not local_request_allowed(request,self.settings.local_origin):return None,'Local identity is restricted to its configured loopback origin.'
        elif not self.settings.oidc_ready:
            return None, "OIDC is not configured"
        raw_session = request.cookies.get(SESSION_COOKIE)
        if not raw_session:
            return None, "No Saqr session"
        row = self.database.fetch_one(
            """SELECT principal_id,expires_at,revoked_at FROM auth_sessions
               WHERE session_hash=?""",
            (_digest(raw_session),),
        )
        if not row or row["revoked_at"] or row["expires_at"] <= utc_now():
            return None, "Saqr session is missing, expired or revoked"
        try:
            principal=self.access.get_principal(row["principal_id"])
            if self.settings.mode=='local':
                from saqr.controls.local_accounts import LOCAL_ISSUER
                if principal.issuer!=LOCAL_ISSUER or not self.database.fetch_one('SELECT 1 FROM local_credentials WHERE principal_id=?',(principal.id,)):
                    return None,'Session does not belong to the local account.'
            elif principal.issuer!=self.settings.issuer:
                return None,'Session does not belong to the configured issuer.'
            return principal, "server_session"
        except KeyError:
            return None, "Session principal is disabled"

    def issue_session(self, principal: Principal, *, connection=None) -> tuple[str, str, str]:
        raw_session = secrets.token_urlsafe(48)
        raw_csrf = secrets.token_urlsafe(32)
        expires_at = _now() + timedelta(minutes=self.settings.session_minutes)
        now = utc_now()
        execute=connection.execute if connection is not None else self.database.execute
        execute(
            """INSERT INTO auth_sessions(
                session_hash,principal_id,csrf_hash,expires_at,created_at,last_seen_at
            ) VALUES (?,?,?,?,?,?)""",
            (
                _digest(raw_session),
                principal.id,
                _digest(raw_csrf),
                _iso(expires_at),
                now,
                now,
            ),
        )
        return raw_session, raw_csrf, _iso(expires_at)

    def finish_local(self,request,username,password):
        from saqr.controls.local_accounts import LOGIN_COOKIE,LoginRejected
        if not self.local_accounts or not self.ready:raise LoginRejected('Local account setup is required.',503)
        self.local_accounts.consume_context(request.cookies.get(LOGIN_COOKIE),request.headers.get('x-csrf-token'))
        credential=self.local_accounts.verify(username,password)
        with self.database.transaction(timeout=.1) as c:
            self.local_accounts.confirm(c,credential)
            principal=self.access.get_principal(credential['principal_id'])
            previous=request.cookies.get(SESSION_COOKIE)
            if previous:c.execute('UPDATE auth_sessions SET revoked_at=? WHERE session_hash=? AND principal_id=?',(utc_now(),_digest(previous),principal.id))
            session=self.issue_session(principal,connection=c)
            from saqr.storage.repository import new_id
            c.execute("INSERT INTO access_audit VALUES (?,?,'POST','/api/auth/local/login','local_login',NULL,'allow','Local sign-in succeeded',?)",(new_id('audit'),principal.id,utc_now()))
        return session

    def set_session_cookies(
        self, response: Response, raw_session: str, raw_csrf: str
    ) -> None:
        max_age = self.settings.session_minutes * 60
        response.set_cookie(
            SESSION_COOKIE,
            raw_session,
            max_age=max_age,
            httponly=True,
            secure=self.settings.cookie_secure,
            samesite="strict" if self.settings.mode=='local' else "lax",
            path="/",
        )
        response.set_cookie(
            CSRF_COOKIE,
            raw_csrf,
            max_age=max_age,
            httponly=False,
            secure=self.settings.cookie_secure,
            samesite="strict",
            path="/",
        )

    def clear_session_cookies(self, response: Response) -> None:
        for name in (SESSION_COOKIE, CSRF_COOKIE, OIDC_COOKIE):
            response.delete_cookie(
                name,
                path="/",
                secure=self.settings.cookie_secure,
                httponly=name != CSRF_COOKIE,
                samesite="strict" if self.settings.mode=='local' or name==CSRF_COOKIE else "lax",
            )

    def csrf_valid(self, request: Request) -> bool:
        if self.settings.mode == "development":
            return True
        raw_session = request.cookies.get(SESSION_COOKIE)
        cookie_token = request.cookies.get(CSRF_COOKIE)
        header_token = request.headers.get("X-CSRF-Token")
        if not raw_session or not cookie_token or not header_token:
            return False
        if not hmac.compare_digest(cookie_token, header_token):
            return False
        row = self.database.fetch_one(
            "SELECT csrf_hash FROM auth_sessions WHERE session_hash=? AND revoked_at IS NULL",
            (_digest(raw_session),),
        )
        return bool(row and hmac.compare_digest(row["csrf_hash"], _digest(cookie_token)))

    def revoke(self, request: Request) -> None:
        raw_session = request.cookies.get(SESSION_COOKIE)
        if raw_session:
            self.database.execute(
                "UPDATE auth_sessions SET revoked_at=? WHERE session_hash=?",
                (utc_now(), _digest(raw_session)),
            )

    async def metadata(self) -> dict[str, Any]:
        if self._metadata is not None:
            return self._metadata
        if not self.settings.oidc_ready or not self.settings.issuer:
            raise RuntimeError("OIDC is not configured")
        endpoint = self.settings.issuer.rstrip("/") + "/.well-known/openid-configuration"
        async with httpx.AsyncClient(timeout=10, follow_redirects=False) as client:
            response = await client.get(endpoint)
            response.raise_for_status()
        metadata = response.json()
        if metadata.get("issuer") != self.settings.issuer.rstrip("/"):
            raise RuntimeError("OIDC discovery issuer does not match configuration")
        for required in ("authorization_endpoint", "token_endpoint", "jwks_uri"):
            if not str(metadata.get(required, "")).startswith("https://"):
                if self.settings.environment == "production":
                    raise RuntimeError(f"OIDC {required} must use HTTPS")
        self._metadata = metadata
        return metadata

    async def start_oidc(self, return_to: str | None) -> RedirectResponse:
        metadata = await self.metadata()
        transaction = secrets.token_urlsafe(40)
        state = secrets.token_urlsafe(32)
        nonce = secrets.token_urlsafe(32)
        verifier = secrets.token_urlsafe(64)
        challenge = base64.urlsafe_b64encode(
            hashlib.sha256(verifier.encode("ascii")).digest()
        ).decode("ascii").rstrip("=")
        now = _now()
        self.database.execute(
            """INSERT INTO oidc_transactions(
                transaction_hash,state_hash,nonce,code_verifier,return_to,expires_at,created_at
            ) VALUES (?,?,?,?,?,?,?)""",
            (
                _digest(transaction),
                _digest(state),
                nonce,
                verifier,
                _safe_return_to(return_to),
                _iso(now + timedelta(minutes=10)),
                _iso(now),
            ),
        )
        query = urlencode({
            "response_type": "code",
            "client_id": self.settings.client_id,
            "redirect_uri": self.settings.redirect_uri,
            "scope": "openid profile email",
            "state": state,
            "nonce": nonce,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        })
        response = RedirectResponse(
            f"{metadata['authorization_endpoint']}?{query}", status_code=302
        )
        response.set_cookie(
            OIDC_COOKIE,
            transaction,
            max_age=600,
            httponly=True,
            secure=self.settings.cookie_secure,
            samesite="lax",
            path="/api/auth/callback",
        )
        return response

    async def finish_oidc(
        self, request: Request, *, code: str, state: str
    ) -> tuple[Principal, str, str, str]:
        transaction = request.cookies.get(OIDC_COOKIE)
        if not transaction:
            raise PermissionError("OIDC transaction cookie is missing")
        row = self.database.fetch_one(
            "SELECT * FROM oidc_transactions WHERE transaction_hash=?",
            (_digest(transaction),),
        )
        self.database.execute(
            "DELETE FROM oidc_transactions WHERE transaction_hash=?",
            (_digest(transaction),),
        )
        if not row or row["expires_at"] <= utc_now():
            raise PermissionError("OIDC transaction is missing or expired")
        if not hmac.compare_digest(row["state_hash"], _digest(state)):
            raise PermissionError("OIDC state validation failed")

        metadata = await self.metadata()
        payload = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": self.settings.redirect_uri,
            "code_verifier": row["code_verifier"],
        }
        async with httpx.AsyncClient(timeout=10, follow_redirects=False) as client:
            response = await client.post(
                metadata["token_endpoint"],
                data=payload,
                auth=(self.settings.client_id or "", self.settings.client_secret or ""),
                headers={"Accept": "application/json"},
            )
            response.raise_for_status()
            token = response.json()
            jwks_response = await client.get(metadata["jwks_uri"])
            jwks_response.raise_for_status()
        if not token.get("id_token") or not token.get("access_token"):
            raise PermissionError("OIDC token response is incomplete")
        declared = set(metadata.get("id_token_signing_alg_values_supported") or ())
        algorithms = sorted(declared & SUPPORTED_ID_TOKEN_ALGORITHMS)
        if not algorithms:
            raise PermissionError("OIDC provider offers no approved ID-token algorithm")
        decoded = jwt.decode(
            token["id_token"],
            KeySet.import_key_set(jwks_response.json()),
            algorithms=algorithms,
        )
        claims = CodeIDToken(
            decoded.claims,
            decoded.header,
            {
                "iss": {"essential": True, "values": [metadata["issuer"]]},
                "sub": {"essential": True},
                "aud": {"essential": True, "values": [self.settings.client_id]},
                "exp": {"essential": True},
                "iat": {"essential": True},
            },
            {
                "nonce": row["nonce"],
                "client_id": self.settings.client_id,
                "access_token": token["access_token"],
            },
        )
        claims.validate(leeway=60)
        principal = self.access.upsert_oidc_principal(
            issuer=metadata["issuer"],
            subject=str(claims["sub"]),
            display_name=str(claims.get("name") or claims.get("email") or claims["sub"]),
            email=str(claims["email"]) if claims.get("email") else None,
        )
        if (
            self.settings.bootstrap_admin_subject
            and claims["sub"] == self.settings.bootstrap_admin_subject
        ):
            self.access.assign_role(
                principal.id, "workspace_admin", assigned_by="oidc_bootstrap"
            )
            principal = self.access.get_principal(principal.id)
        raw_session, raw_csrf, expires_at = self.issue_session(principal)
        return principal, raw_session, raw_csrf, row["return_to"]
