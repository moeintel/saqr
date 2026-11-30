"""Server-enforced Saqr roles and case access.

Roles grant a kind of responsibility. Case grants decide which sourcing records
that responsibility may reach. Workspace administration deliberately grants no
commercial or case authority.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from saqr.storage.database import Database, utc_now
from saqr.storage.repository import new_id


ROLES = (
    "buyer",
    "operator",
    "data_owner",
    "release_owner",
    "researcher",
    "reviewer",
    "workspace_admin",
)

ROLE_PERMISSIONS: dict[str, frozenset[str]] = {
    "buyer": frozenset({
        "cases:list", "cases:create", "case:view", "case:operate",
        "case:control", "system:read",
    }),
    "operator": frozenset({
        "cases:list", "case:view", "case:operate", "system:read",
        "recovery:run", "administration:read", "config:validate", "collection:operate", "index:read", "retrieval:operate",
    }),
    "data_owner": frozenset({
        "cases:list", "case:view", "research:read", "data:approve",
        "administration:read", "index:read",
    }),
    "release_owner": frozenset({
        "cases:list", "case:view", "system:read", "release:activate",
        "administration:read", "index:read",
    }),
    "researcher": frozenset({
        "cases:list", "case:view", "research:read", "research:configure",
        "research:queue", "index:read",
    }),
    "reviewer": frozenset({
        "cases:list", "case:view", "research:read", "research:configure",
        "research:queue", "index:read",
    }),
    "workspace_admin": frozenset({
        "admin:read", "admin:manage", "administration:read",
        "membership:manage", "config:draft", "index:read",
    }),
}

# Existing responsibilities; directory permissions do not grant case access.
for _role in ('buyer','operator','data_owner','researcher','reviewer'):
    ROLE_PERMISSIONS[_role] |= frozenset({'directory:read'})
for _role in ('buyer','operator','data_owner'):
    ROLE_PERMISSIONS[_role] |= frozenset({'directory:write'})
ROLE_PERMISSIONS['data_owner'] |= frozenset({'directory:share'})

CASE_LEVEL_PERMISSIONS: dict[str, frozenset[str]] = {
    "view": frozenset({"case:view"}),
    "operate": frozenset({"case:view", "case:operate"}),
    "owner": frozenset({"case:view", "case:operate", "case:control"}),
}


@dataclass(frozen=True)
class Principal:
    id: str
    issuer: str
    subject: str
    display_name: str
    email: str | None
    roles: tuple[str, ...]
    development: bool = False

    def public(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "display_name": self.display_name,
            "email": self.email,
            "roles": list(self.roles),
            "development": self.development,
        }


class AccessService:
    """Keep authorization decisions deterministic and auditable."""

    def __init__(self, database: Database) -> None:
        self.database = database

    def ensure_development_principal(self) -> Principal:
        """Create the single loopback development identity and own local cases."""
        principal_id = "principal_development_owner"
        now = utc_now()
        with self.database.transaction() as connection:
            connection.execute(
                """INSERT INTO principals(
                    id,issuer,subject,display_name,email,status,created_at,updated_at
                ) VALUES (?,?,?,?,?,'active',?,?)
                ON CONFLICT(id) DO UPDATE SET status='active',updated_at=excluded.updated_at""",
                (
                    principal_id,
                    "urn:saqr:development",
                    "local-owner",
                    "Development owner",
                    None,
                    now,
                    now,
                ),
            )
            for role in ROLES:
                connection.execute(
                    """INSERT OR IGNORE INTO workspace_roles(
                        principal_id,role,assigned_by,assigned_at
                    ) VALUES (?,?,?,?)""",
                    (principal_id, role, "development_bootstrap", now),
                )
            connection.execute(
                """INSERT OR IGNORE INTO case_access(
                    principal_id,case_id,access_level,granted_by,granted_at
                ) SELECT ?,id,'owner','development_bootstrap',? FROM cases""",
                (principal_id, now),
            )
        return self.get_principal(principal_id, development=True)

    def upsert_oidc_principal(
        self,
        *,
        issuer: str,
        subject: str,
        display_name: str,
        email: str | None,
    ) -> Principal:
        now = utc_now()
        existing = self.database.fetch_one(
            "SELECT id FROM principals WHERE issuer=? AND subject=?",
            (issuer, subject),
        )
        principal_id = existing["id"] if existing else new_id("principal")
        with self.database.transaction() as connection:
            connection.execute(
                """INSERT INTO principals(
                    id,issuer,subject,display_name,email,status,created_at,updated_at
                ) VALUES (?,?,?,?,?,'active',?,?)
                ON CONFLICT(issuer,subject) DO UPDATE SET
                    display_name=excluded.display_name,
                    email=excluded.email,
                    updated_at=excluded.updated_at""",
                (principal_id, issuer, subject, display_name, email, now, now),
            )
        return self.get_principal(principal_id)

    def get_principal(
        self, principal_id: str, *, development: bool = False
    ) -> Principal:
        row = self.database.fetch_one(
            "SELECT * FROM principals WHERE id=? AND status='active'",
            (principal_id,),
        )
        if not row:
            raise KeyError("Active principal was not found")
        roles = tuple(
            item["role"]
            for item in self.database.fetch_all(
                "SELECT role FROM workspace_roles WHERE principal_id=? ORDER BY role",
                (principal_id,),
            )
        )
        return Principal(
            id=row["id"],
            issuer=row["issuer"],
            subject=row["subject"],
            display_name=row["display_name"],
            email=row["email"],
            roles=roles,
            development=development,
        )

    def assign_role(self, principal_id: str, role: str, *, assigned_by: str, connection=None) -> None:
        if role not in ROLES:
            raise ValueError("Unknown Saqr role")
        # A trusted CLI can bind the native change to its audit transaction.
        (connection.execute if connection is not None else self.database.execute)(
            """INSERT OR IGNORE INTO workspace_roles(
                principal_id,role,assigned_by,assigned_at
            ) VALUES (?,?,?,?)""",
            (principal_id, role, assigned_by, utc_now()),
        )

    def remove_role(self, principal_id: str, role: str, *, connection=None) -> None:
        if role not in ROLES:
            raise ValueError("Unknown Saqr role")
        (connection.execute if connection is not None else self.database.execute)(
            "DELETE FROM workspace_roles WHERE principal_id=? AND role=?",
            (principal_id, role),
        )

    def grant_case(
        self,
        principal_id: str,
        case_id: str,
        access_level: str,
        *,
        granted_by: str,
        connection=None,
    ) -> None:
        if access_level not in CASE_LEVEL_PERMISSIONS:
            raise ValueError("Unknown case access level")
        (connection.execute if connection is not None else self.database.execute)(
            """INSERT INTO case_access(
                principal_id,case_id,access_level,granted_by,granted_at
            ) VALUES (?,?,?,?,?)
            ON CONFLICT(principal_id,case_id) DO UPDATE SET
                access_level=excluded.access_level,
                granted_by=excluded.granted_by,
                granted_at=excluded.granted_at""",
            (principal_id, case_id, access_level, granted_by, utc_now()),
        )

    def revoke_case(self, principal_id: str, case_id: str) -> None:
        self.database.execute(
            "DELETE FROM case_access WHERE principal_id=? AND case_id=?",
            (principal_id, case_id),
        )

    def allowed_case_ids(
        self, principal: Principal, permission: str = "case:view"
    ) -> set[str]:
        role_permissions = self.permissions(principal)
        if permission not in role_permissions:
            return set()
        rows = self.database.fetch_all(
            "SELECT case_id,access_level FROM case_access WHERE principal_id=?",
            (principal.id,),
        )
        return {
            row["case_id"]
            for row in rows
            if permission in CASE_LEVEL_PERMISSIONS[row["access_level"]]
        }

    def reusable_case_ids(self, principal_id: str, destination: str) -> set[str]:
        """Current actor and every current destination viewer need source access."""
        principal = self.get_principal(principal_id)
        if not self.permits(principal, 'case:view', destination)[0]:
            raise PermissionError('Current destination-case access is required for saved reuse')
        allowed = self.allowed_case_ids(principal, 'case:view')
        viewers = self.database.fetch_all("""SELECT ca.principal_id FROM case_access ca
            JOIN principals p ON p.id=ca.principal_id AND p.status='active' WHERE ca.case_id=?""", (destination,))
        for row in viewers:
            viewer = self.get_principal(row['principal_id'])
            if self.permits(viewer, 'case:view', destination)[0]:
                allowed &= self.allowed_case_ids(viewer, 'case:view')
        return allowed

    @staticmethod
    def permissions(principal: Principal) -> frozenset[str]:
        permissions: set[str] = set()
        for role in principal.roles:
            permissions.update(ROLE_PERMISSIONS.get(role, ()))
        return frozenset(permissions)

    def permits(
        self, principal: Principal, permission: str, case_id: str | None = None
    ) -> tuple[bool, str]:
        if permission not in self.permissions(principal):
            return False, f"Role does not grant {permission}"
        if case_id is None or not permission.startswith("case:"):
            return True, "Role permission granted"
        row = self.database.fetch_one(
            "SELECT access_level FROM case_access WHERE principal_id=? AND case_id=?",
            (principal.id, case_id),
        )
        if not row:
            return False, "No access grant for this case"
        if permission not in CASE_LEVEL_PERMISSIONS[row["access_level"]]:
            return False, f"Case access level does not grant {permission}"
        return True, "Role and case access granted"

    def audit(
        self,
        *,
        principal: Principal | None,
        method: str,
        path: str,
        action: str,
        resource_id: str | None,
        allowed: bool,
        reason: str,
    ) -> None:
        self.database.execute(
            """INSERT INTO access_audit(
                id,principal_id,method,path,action,resource_id,decision,reason,created_at
            ) VALUES (?,?,?,?,?,?,?,?,?)""",
            (
                new_id("access"),
                principal.id if principal else None,
                method,
                path,
                action,
                resource_id,
                "allow" if allowed else "deny",
                reason,
                utc_now(),
            ),
        )
