"""Reuse verified PDF pack display results only inside this running workspace.

A hit still requires current case access, source bytes and material context. No
financial publication, extraction or action consumes this display cache.
"""
from collections import OrderedDict
from hashlib import sha256
from pathlib import Path
from threading import Lock
from weakref import WeakKeyDictionary

from saqr.controls.operations import ACTOR
from saqr.domain.validity import quotation_validity
from saqr.integrations.documents import ocr
from saqr.storage.database import json_digest, json_text, read_json
from saqr.storage.working_brief import material_binding

READER = "commercial-pack-1"
_MAX_BYTES = 16 * 1024 * 1024
_workspaces = WeakKeyDictionary()
_lock = Lock()


def _memo(db, key, value=None):
    # Do not retain DB handles, source files or mutable response objects.
    with _lock:
        entries = _workspaces.setdefault(db, OrderedDict())
        if value is not None and len(value) <= _MAX_BYTES:
            entries[key] = value
            while len(entries) > 128 or sum(map(len, entries.values())) > _MAX_BYTES:
                entries.popitem(last=False)
        if key in entries:
            entries.move_to_end(key)
            return entries[key]


def _source(repo, case_id, doc_id):
    db = repo.database
    doc = db.fetch_one("SELECT * FROM documents WHERE case_id=? AND id=?", (case_id, doc_id))
    if not doc or doc["extraction_status"] != "extracted":
        raise ValueError("This original is unavailable. Check the selected documents.")
    repo.require_supplier(case_id, doc["supplier_id"])
    path = Path(doc["storage_path"])
    directory = getattr(db, "document_root", path.parent.parent) / case_id
    try:
        if (path.is_symlink() or directory.is_symlink() or path.resolve().parent != directory.resolve()
                or not path.name.startswith(doc_id+"-") or not path.is_file()):
            raise ValueError("The original PDF location changed.")
        with path.open("rb") as stream:
            raw = stream.read(25*1024*1024+1)
        if len(raw) > 25*1024*1024 or sha256(raw).hexdigest() != doc["sha256"]:
            raise ValueError("The original PDF changed. Check the saved source.")
    except OSError:
        raise ValueError("The original PDF is no longer available.") from None
    receipts = db.fetch_all("""SELECT detail_json FROM audit_log WHERE case_id=?
        AND event_type='document_uploaded' AND json_extract(detail_json,'$.document_id')=? ORDER BY rowid""",
        (case_id, doc_id))
    # Include the complete page representation and upload choices, even when
    # a page's visible text or the PDF's length did not change.
    digest = json_digest([READER, ACTOR.get(), case_id, doc, receipts])
    return digest, doc


def _reader(documents):
    if any('engine_sha256' in d['pages_json'] for d in documents):
        # Check the installed binary and language data once per pair. No OCR.
        from importlib.metadata import version
        return [ocr.engine_identity()[1], version("pypdfium2"), ocr.DPI, ocr.OCR_MODES]
    return None


def pages(repo, case_id, doc_id, *, reuse):
    """Prime only after a full native verification. Reuse only in a pack read."""
    repo.require_result_read(case_id)
    repo.require_case(case_id)
    digest, doc = _source(repo, case_id, doc_id)
    key = ("pages", digest, json_digest(_reader([doc])))
    if reuse and doc["media_type"] == "application/pdf" and _memo(repo.database, key):
        repo.require_result_read(case_id)
        return read_json(doc["pages_json"])
    verified = repo.verified_document_pages(case_id, doc_id)
    if verified and verified == read_json(doc["pages_json"]):
        if _source(repo, case_id, doc_id)[0] != digest:
            raise ValueError("The quote changed during verification.")
        _memo(repo.database, key, b"verified")
    return verified


def _identity(repo, case_id, ids):
    """Recompute expiry, access, actor, selection, originals and both saved rows."""
    db = repo.database
    actor = ACTOR.get()
    repo.require_result_read(case_id)
    with db.read_snapshot(fresh=True):
        case = repo.require_case(case_id)
        goal = material_binding(db, case_id) or {}
        if (case["status"] == "stopped" or goal.get("input_state") != "ready"
                or goal.get("control_state") != "active" or goal.get("confirmed_requirement_version")
                or db.fetch_one("SELECT 1 FROM quotations WHERE case_id=?", (case_id,))):
            raise ValueError("Case changed. Reopen the comparison and check the sources.")
        access = db.fetch_one("SELECT access_level FROM case_access WHERE principal_id=? AND case_id=?",
                              (actor, case_id))
        roles = db.fetch_all("SELECT role FROM workspace_roles WHERE principal_id=? ORDER BY role", (actor,))
        rows = [db.fetch_one("SELECT * FROM agent_analyses WHERE case_id=? AND id=?", (case_id, key))
                for key in ids]
        if not all(rows):
            raise KeyError("The selected review is unavailable.")
        context = repo.context_fingerprint(case_id)
        if any(r["context_fingerprint"] != context or r["status"] != "proposed" for r in rows):
            raise ValueError("The case changed. Check the current review.")
        validity = [quotation_validity({"commercial":read_json(r["body_json"]).get("offer")})["status"]
                    for r in rows]
        sources = [_source(repo, case_id, r["document_id"]) for r in rows]
        reader = _reader([doc for _, doc in sources])
        # A newer run can change which actions and history labels are applicable.
        sequence = db.fetch_all("SELECT id,request_key,status FROM agent_analyses WHERE case_id=? ORDER BY rowid",
                                (case_id,))
        key = json_digest([READER, actor, access, roles, case, context, goal, sequence, rows, validity,
                           repo.evidence(case_id), [digest for digest, _ in sources], reader])
    repo.require_result_read(case_id)
    return key


def read(repo, case_id, first, second, *, version=None):
    from saqr.workflows.agent_documents import _verify_pdf_pair

    ids = (first, second)
    key = _identity(repo, case_id, ids)
    cached = _memo(repo.database, ("pair", key))
    if version and version != "open":
        if version != key or cached is None:
            return {"unchanged":False}
    if cached is None:
        result = _verify_pdf_pair(repo, case_id, first, second)
        if key != _identity(repo, case_id, ids):
            raise ValueError("Case or original changed while opening this result.")
        _memo(repo.database, ("pair", key), json_text(result).encode())
    else:
        result = read_json(cached)
    if version is not None:
        result["pack_version"] = key
    repo.require_result_read(case_id)
    return result
