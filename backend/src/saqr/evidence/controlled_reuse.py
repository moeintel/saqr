"""Find internal knowledge that is permitted and safe to reconsider.

Reuse returns candidates, never current truth. Every candidate carries its
freshness and condition checks so the workflow can re-ground it for the new
request before using it.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from saqr.storage.repository import CaseRepository
from saqr.controls.access import AccessService
from saqr.controls.operations import ACTOR
from saqr.storage.database import json_digest, json_text


def permitted_cases(repository, target, principal_id=None):
    case = repository.require_case(target)
    actor = principal_id or ACTOR.get()
    if actor is None and case['data_label'] != 'development_fixture':
        # An unbound raw reader has no private-history visibility. HTTP and
        # native Research supply the actual actor; labels grant no source access.
        return set()
    if case['data_label'] == 'development_fixture' and actor in (None, 'fixture:' + target):
        # Existing isolated fixture reads grant no native/live account authority.
        allowed = {r['id'] for r in repository.database.fetch_all("SELECT id FROM cases WHERE data_label='development_fixture'")}
    else:
        try:
            allowed = AccessService(repository.database).reusable_case_ids(actor, target)
        except KeyError as exc:
            raise PermissionError('Current native case access is required for saved reuse') from exc
    return allowed if repository.allowed_case_ids is None else allowed & repository.allowed_case_ids


def find_reusable_knowledge(repository: CaseRepository, case_id: str, *, category=None, jurisdiction=None, principal_id=None) -> list[dict[str, Any]]:
    case = repository.require_case(case_id)
    allowed = permitted_cases(repository, case_id, principal_id)
    rows = repository.database.fetch_all(
        """
        SELECT e.*,
               s.name AS supplier_name,s.identity_key,c.id AS source_case_id,c.category,c.jurisdiction
        FROM evidence e
        LEFT JOIN suppliers s ON s.id=e.supplier_id
        JOIN cases c ON c.id=e.case_id
        WHERE e.case_id<>?
          AND e.case_id IN (SELECT value FROM json_each(?))
          AND e.confidentiality='reusable'
          AND e.evidence_status IN ('supported','supplier_stated')
          AND c.category=?
          AND c.jurisdiction=?
          AND (c.data_label='development_fixture')=?
          AND (s.id IS NULL OR s.data_label<>'development_fixture' OR ?=1)
        ORDER BY e.observed_at DESC
        LIMIT 5001
        """,
        (case_id, json_text(sorted(allowed)), category or case["category"], jurisdiction or case["jurisdiction"],int(case["data_label"]=="development_fixture"),int(case["data_label"]=="development_fixture")),
    )
    if len(rows) > 5000 or sum(len(json_text(row).encode()) for row in rows) > 67108864:
        raise ValueError('Permitted knowledge exceeds the finite 5,000-record / 64 MiB allowance')
    columns = [row['name'] for row in repository.database.fetch_all('PRAGMA table_info(evidence)')]
    source_seals = {row['id']: json_digest({key:row[key] for key in columns}) for row in rows}
    candidates: list[dict[str, Any]] = []
    for row in rows:
        if not repository.allows_case(row["source_case_id"]):
            continue
        valid_until = row.get("valid_until")
        try:
            expiry = datetime.fromisoformat(valid_until) if valid_until else None
            fresh = expiry is None or expiry.replace(tzinfo=expiry.tzinfo or UTC) >= datetime.now(UTC)
        except (TypeError, ValueError):
            fresh = False
        candidates.append(
            {
                **repository._decode_json_fields(row, "value_json"),
                "fresh": fresh,
                "relevant": True,
                "request_conditions_match": False,
                "usage": "candidate_only_recheck_required",
                "current_claim": False,
                "disclosure": "internal_buyer_only",
            }
        )
    # A scoped repository is a request snapshot, not continuing native authority.
    with repository.database.read_snapshot(fresh=True):
        current = permitted_cases(repository, case_id, principal_id)
        destination = repository.require_case(case_id)
        for row in candidates:
            if row['source_case_id'] not in current:
                raise PermissionError('Source access changed before saved-knowledge publication')
            native = repository.database.fetch_one('SELECT * FROM evidence WHERE id=?',(row['id'],))
            if json_digest(native) != source_seals[row['id']]:
                raise ValueError('Saved knowledge changed during lookup; inspect current evidence')
            source_case = repository.require_case(row['source_case_id'])
            if (source_case['category'] != (category or destination['category'])
                    or source_case['jurisdiction'] != (jurisdiction or destination['jurisdiction'])
                    or (source_case['data_label']=='development_fixture') != (destination['data_label']=='development_fixture')):
                raise ValueError('Saved source scope changed before publication')
            if row.get('supplier_id'):
                supplier = repository.require_supplier(row['source_case_id'],row['supplier_id'])
                if supplier['name'] != row['supplier_name'] or supplier['identity_key'] != row['identity_key']:
                    raise ValueError('Saved supplier identity changed before publication')
    # Unknown validity stays unknown; evidence creation time is never freshness.
    as_of = datetime.now(UTC)
    for row in candidates:
        try:
            expiry = datetime.fromisoformat(row['valid_until']) if row.get('valid_until') else None
            row['fresh'] = expiry is not None and expiry.replace(tzinfo=expiry.tzinfo or UTC) >= as_of
        except (TypeError, ValueError):
            row['fresh'] = False
    return candidates
