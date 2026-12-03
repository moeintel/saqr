"""Versioned personal and operating settings for Saqr."""

from __future__ import annotations

from typing import Any

from saqr.contracts.schemas import OperatingConfigInput, PersonalPreferencesInput
from saqr.storage.database import Database, json_text, read_json, utc_now
from saqr.storage.repository import new_id


DEFAULT_PREFERENCES: dict[str, Any] = {
    "agent_personas": {},
    "visual_style": "precision",
    "appearance": "light",
    "reduced_motion": False,
    "assistant": "mira",
    "text_scale": "standard",
    "start_destination": "command",
    "last_workspace": "desk",
}


class SettingsService:
    """Keep browser-visible settings typed, versioned and secret free."""

    def __init__(self, database: Database, default_scope: dict[str, Any], default_session_minutes: int = 480) -> None:
        self.database = database
        self.default_scope = default_scope
        self.default_session_minutes = default_session_minutes
        self.supplier_index_scope = ('Marketing & Media', 'event photography', 'Dubai', 'en')

    def preferences(self, principal_id: str) -> dict[str, Any]:
        row = self.database.fetch_one(
            "SELECT * FROM personal_preferences WHERE principal_id=?",
            (principal_id,),
        )
        values = dict(DEFAULT_PREFERENCES)
        if row:
            values.update(read_json(row["preferences_json"], {}))
        return {
            "values": values,
            "legacy_imported": bool(row and row["legacy_imported_at"]),
            "updated_at": row["updated_at"] if row else None,
        }

    def update_preferences(
        self, principal_id: str, payload: PersonalPreferencesInput
    ) -> dict[str, Any]:
        with self.database.transaction() as connection:
            current = connection.execute(
                "SELECT * FROM personal_preferences WHERE principal_id=?",
                (principal_id,),
            ).fetchone()
            if payload.legacy_import and current and current["legacy_imported_at"]:
                return {
                    "values": {**DEFAULT_PREFERENCES, **read_json(current["preferences_json"], {})},
                    "legacy_imported": True,
                    "updated_at": current["updated_at"],
                }
            values = dict(DEFAULT_PREFERENCES)
            if current:
                values.update(read_json(current["preferences_json"], {}))
            values.update(payload.model_dump(exclude_none=True, exclude={"legacy_import"}))
            now = utc_now()
            imported_at = (
                now if payload.legacy_import else current["legacy_imported_at"] if current else None
            )
            connection.execute(
                """INSERT INTO personal_preferences(
                    principal_id,preferences_json,legacy_imported_at,created_at,updated_at
                ) VALUES (?,?,?,?,?)
                ON CONFLICT(principal_id) DO UPDATE SET
                    preferences_json=excluded.preferences_json,
                    legacy_imported_at=excluded.legacy_imported_at,
                    updated_at=excluded.updated_at""",
                (principal_id, json_text(values), imported_at, now, now),
            )
        return self.preferences(principal_id)

    def reset_preferences(self, principal_id: str) -> dict[str, Any]:
        now = utc_now()
        self.database.execute(
            """INSERT INTO personal_preferences(
                principal_id,preferences_json,legacy_imported_at,created_at,updated_at
            ) VALUES (?,?,?,?,?)
            ON CONFLICT(principal_id) DO UPDATE SET
                preferences_json=excluded.preferences_json,
                legacy_imported_at=excluded.legacy_imported_at,
                updated_at=excluded.updated_at""",
            (principal_id, json_text(DEFAULT_PREFERENCES), now, now, now),
        )
        return self.preferences(principal_id)

    def _default_config(self) -> dict[str, Any]:
        return {
            "operating_scope": {
                "category": self.default_scope["category"],
                "jurisdiction": self.default_scope["jurisdiction"],
                "primary_language": self.default_scope["primary_language"],
            },
            "session_minutes": self.default_session_minutes,
            "retention": {
                "case_days": 365,
                "access_audit_days": 365,
                "research_days": 730,
            },
            "integrations": {
                "search": {"provider": "replay", "enabled": False},
                "mailbox": {"provider": "sandbox", "enabled": False},
            },
            "release": {
                "external_actions": "disabled",
                "note": "External release gate is not satisfied.",
            },
        }

    def effective_session_minutes(self) -> int:
        row = self.database.fetch_one("SELECT config_json FROM operating_config_versions WHERE status='active' ORDER BY version DESC LIMIT 1")
        if not row:
            return self.default_session_minutes
        return OperatingConfigInput.model_validate(read_json(row["config_json"]),context={"historical_read":True}).session_minutes

    def goal_first_enabled(self) -> bool:
        row = self.database.fetch_one("SELECT config_json FROM operating_config_versions WHERE status='active' ORDER BY version DESC LIMIT 1")
        return bool(row and OperatingConfigInput.model_validate(read_json(row['config_json']),context={'historical_read':True}).goal_first_entry)

    def ensure_initial_config(self, principal_id: str) -> None:
        now = utc_now()
        with self.database.transaction() as connection:
            if connection.execute(
                "SELECT id FROM operating_config_versions LIMIT 1"
            ).fetchone():
                return
            connection.execute(
                """INSERT INTO operating_config_versions(
                    id,version,status,config_json,validation_json,reason,created_by,
                    created_at,validated_by,validated_at,activated_by,activated_at
                ) VALUES (?,1,'active',?,?,?,?,?,?,?,?,?)""",
                (
                    new_id("config"),
                    json_text(self._default_config()),
                    json_text({"valid": True, "errors": [], "warnings": []}),
                    "Initial locked local operating configuration",
                    principal_id,
                    now,
                    principal_id,
                    now,
                    principal_id,
                    now,
                ),
            )

    @staticmethod
    def _public_config(row: dict[str, Any]) -> dict[str, Any]:
        result = dict(row)
        config_json = result.pop("config_json")
        validation_json = result.pop("validation_json")
        return {
            **result,
            "config": read_json(config_json, {}),
            "validation": read_json(validation_json, None),
        }

    def configurations(self, principal_id: str) -> list[dict[str, Any]]:
        self.ensure_initial_config(principal_id)
        return [
            self._public_config(row)
            for row in self.database.fetch_all(
                "SELECT * FROM operating_config_versions ORDER BY version DESC"
            )
        ]

    def create_draft(
        self, principal_id: str, config: OperatingConfigInput, reason: str, *, expected_active_id=None
    ) -> dict[str, Any]:
        config_id = new_id("config")
        with self.database.transaction() as connection:
            if expected_active_id is not None:
                active=connection.execute("SELECT id FROM operating_config_versions WHERE status='active' ORDER BY version DESC LIMIT 1").fetchone()
                if not active or active['id']!=expected_active_id:
                    raise ValueError('The active configuration changed; refresh and review a new draft')
            row = connection.execute(
                "SELECT COALESCE(MAX(version),0)+1 AS version FROM operating_config_versions"
            ).fetchone()
            connection.execute(
                """INSERT INTO operating_config_versions(
                    id,version,status,config_json,reason,created_by,created_at
                ) VALUES (?,?,'draft',?,?,?,?)""",
                (
                    config_id,
                    int(row["version"]),
                    json_text(config.model_dump(mode="json")),
                    reason.strip(),
                    principal_id,
                    utc_now(),
                ),
            )
        return self.configuration(config_id)

    def configuration(self, config_id: str) -> dict[str, Any]:
        row = self.database.fetch_one(
            "SELECT * FROM operating_config_versions WHERE id=?", (config_id,)
        )
        if not row:
            raise KeyError("Operating configuration version was not found")
        return self._public_config(row)

    def validate(self, config_id: str, principal_id: str) -> dict[str, Any]:
        current = self.configuration(config_id)
        if current["status"] != "draft":
            raise ValueError("Only a draft operating configuration can be validated")
        config = OperatingConfigInput.model_validate(current["config"])
        errors: list[str] = []
        warnings: list[str] = []
        if config.integrations.search.enabled:
            errors.append("The legacy discovery setting is retired; configure the owned supplier index instead.")
        if config.integrations.mailbox.enabled:
            try:
                mailbox=config.integrations.mailbox
                if mailbox.provider!='smtp_imap' or mailbox.profile is None or not mailbox.release_id:
                    raise ValueError('The exact reviewed mail profile and release receipt are required')
                from saqr.controls.mailbox import MailboxPermissions
                from saqr.storage.repository import CaseRepository
                MailboxPermissions(CaseRepository(self.database)).require_release(mailbox.profile,mailbox.release_id)
            except (ValueError,KeyError,PermissionError):
                errors.append("Live mailbox activity remains disabled until the P4 mailbox gate is satisfied.")
        index = config.integrations.supplier_index
        if (index.enabled or index.public_read or index.collection or config.retrieval.manifest or config.retrieval.reranking.manifest) and (index.category, index.purchase, index.area, index.language) != self.supplier_index_scope:
            errors.append('The supplier index must match the reviewed scope for this release.')
        if (index.public_read or index.collection) and not index.enabled:
            errors.append('Public reading and collection require the owned supplier index to be enabled.')
        for source in index.sources:
            if (source.category, source.purchase, source.area, source.language) != (index.category,index.purchase,index.area,index.language):
                errors.append('Source profiles must match the approved supplier-index scope.')
        if index.case_online_sources:
            from saqr.integrations.search.certificate_reader import certificate_profile
            from saqr.integrations.search.directory_reader import directory_detail_profile, directory_profile
            profiles = index.sources + index.case_online_sources
            if len({source.id for source in profiles}) != len(profiles):
                errors.append('Collection source IDs must be unique across the index and online case scopes.')
            if not index.collection or any(
                source.fixture or not (source.kind == 'supplier_site' or source.catalogue_paths or directory_profile(source)
                                       or directory_detail_profile(source) or certificate_profile(source))
                or source.permission != 'permitted'
                or len(source.seed_urls) != 1 or not source.required_markers
                for source in index.case_online_sources
            ):
                errors.append('Online case sources need enabled collection and one reviewed public supplier or supported directory page per source.')
        if index.collection and any(s.kind=='wider_web_archive' and not s.fixture and s.permission=='permitted' for s in index.sources):
            errors.append('Live manual archive sources are retired; use an automatic wider-web source recipe.')
        if index.automatic_discovery.enabled:
            if not index.enabled:errors.append('Automatic discovery requires the owned index to be enabled.')
            if not any(s.kind=='automatic_wider_web' and s.permission=='permitted' for s in index.sources):
                errors.append('Automatic discovery needs a permitted source recipe.')
            warnings.append('Automatic discovery samples public sources; independent coverage and complete cost remain release gates.')
        if index.public_read or index.collection:
            warnings.append('Live source access is a separate recorded release decision. Supplier truth, coverage and qualification are not established by activation.')
        if config.retrieval.mode != 'bm25':
            warnings.append('Hybrid is activated for recorded data under the saved user approval; independent quality improvement is unproven. Missing vectors fall back per pool. No new source access is enabled.' if config.retrieval.recorded_data_approval else 'Hybrid is not promoted. Recorded-data output stays BM25; hybrid output is restricted to offline fixture experiments. Missing vectors fall back per pool. Reranking has its own off-by-default control; no new source access is enabled.')
        if config.retrieval.reranking.mode!='off':
            warnings.append('Local reranking is activated for recorded data under the saved user approval; independent quality improvement is unproven. Scores are not supplier authority or probabilities. No new source access is enabled.' if config.retrieval.reranking.recorded_data_approval else 'Local reranking is not promoted. Shadow preserves base results; experiment output is limited to offline fixtures. Scores are not supplier authority or probabilities. No live operation is enabled.')
        if config.retrieval.manifest:
            warnings.append('Encoder files are provisioned and hash-verified locally during explicit work only. Activation does not build a cache, download weights or prove retrieval quality.')
        expected_scope = self._default_config()["operating_scope"]
        if config.operating_scope.model_dump() != expected_scope:
            errors.append("Operating scope is fixed by the released scope file. This screen cannot change the validated category, jurisdiction or language.")
        warnings.append("Session duration applies to new sign-ins after activation; existing sessions keep their original expiry. Retention remains recorded policy, with no automatic deletion.")
        validation = {"valid": not errors, "errors": errors, "warnings": warnings}
        status = "validated" if not errors else "draft"
        self.database.execute(
            """UPDATE operating_config_versions SET status=?,validation_json=?,
               validated_by=?,validated_at=? WHERE id=?""",
            (status, json_text(validation), principal_id, utc_now(), config_id),
        )
        return self.configuration(config_id)

    def activate(self, config_id: str, principal_id: str, *, expected_active_id: str | None = None, local_owner: bool = False, goal_first_only: bool = False) -> dict[str, Any]:
        if goal_first_only and not local_owner:raise PermissionError('Goal-first maintenance requires the local OS-owner boundary')
        current = self.configuration(config_id)
        if current["status"] != "validated" or not current["validation"]["valid"]:
            raise ValueError("Validate this configuration successfully before activation")
        now = utc_now()
        with self.database.transaction() as connection:
            if expected_active_id is not None:
                active=connection.execute("SELECT id FROM operating_config_versions WHERE status='active' ORDER BY rowid DESC LIMIT 1").fetchone()
                if not active or active['id']!=expected_active_id:
                    raise ValueError('Active configuration changed; review a fresh activation')
            if local_owner:
                from saqr.controls.local_accounts import LOCAL_ISSUER,require_current_schema
                require_current_schema(self.database,connection=connection)
                if not connection.execute("SELECT 1 FROM principals p JOIN local_credentials l ON l.principal_id=p.id WHERE p.id=? AND p.issuer=? AND p.status='active'",(principal_id,LOCAL_ISSUER)).fetchone():
                    raise ValueError('Local account changed before activation')
                if goal_first_only:
                    from saqr.controls.local_accounts import require_goal_first_activation
                    active=connection.execute("SELECT config_json FROM operating_config_versions WHERE status='active' ORDER BY rowid DESC LIMIT 1").fetchone()
                    if not active:raise ValueError('An active configuration is required')
                    require_goal_first_activation(self.database,principal_id,OperatingConfigInput.model_validate(read_json(active['config_json']),context={'historical_read':True}),OperatingConfigInput.model_validate(current['config']),connection)
            mailbox=OperatingConfigInput.model_validate(current['config']).integrations.mailbox
            if mailbox.enabled:
                from saqr.controls.mailbox import MailboxPermissions
                from saqr.storage.repository import CaseRepository
                control=MailboxPermissions(CaseRepository(self.database))
                control._actor(principal_id,('release:activate',))
                control.require_release(mailbox.profile,mailbox.release_id)
            from saqr.storage.supplier_index import SupplierIndex
            index_config = OperatingConfigInput.model_validate(current['config']).integrations.supplier_index
            # An activated source list replaces the prior access set atomically.
            profiles = index_config.sources + index_config.case_online_sources
            admitted_ids = {profile.id for profile in profiles}
            for source in connection.execute('SELECT id,profile_json FROM index_sources WHERE active=1').fetchall():
                if source['id'] not in admitted_ids and not read_json(source['profile_json']).get('case_discovered'):
                    connection.execute('UPDATE index_sources SET active=0 WHERE id=?',(source['id'],))
            for profile in profiles:
                SupplierIndex(self.database).save_profile(profile, actor=principal_id, connection=connection)
            connection.execute(
                "UPDATE operating_config_versions SET status='superseded' WHERE status='active'"
            )
            connection.execute(
                """UPDATE operating_config_versions SET status='active',
                   activated_by=?,activated_at=? WHERE id=?""",
                (principal_id, now, config_id),
            )
            if local_owner:
                from saqr.controls.local_accounts import LocalAccounts
                LocalAccounts._audit(connection,principal_id,'local_goal_first_activated' if goal_first_only else 'local_research_activated',f'Local OS owner; previous={expected_active_id}; configuration={config_id}; no role, case or directory grants')
        return self.configuration(config_id)
