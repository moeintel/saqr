"""Source-first human review of historical PDF conditions, separate from study capture."""
from __future__ import annotations

import hashlib
from pathlib import Path
import unicodedata
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError
from saqr.contracts.commercial import OfferCondition
from saqr.controls.access import AccessService
from saqr.storage.database import json_digest, json_text, read_json, utc_now

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=120)]
Reason = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=1200)]
Digest = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Unit(Strict):
    affected_term: Name
    condition: OfferCondition


class Sheet(Strict):
    guide: Literal["saqr-conditions-v1"]
    reviewer: Name
    sha256: Digest
    independent: bool
    complete: bool
    empty_reviewed: bool
    units: list[Unit] = Field(max_length=100)


class Submission(Strict):
    action: Literal["labels"]
    permission_confirmed: bool
    replace: bool
    sheets: list[Sheet] = Field(min_length=4, max_length=4)


class Decision(Strict):
    unit: Digest
    keep: bool


class Resolution(Strict):
    action: Literal["reference"]
    adjudicator: Name
    reason: Reason
    decisions: list[Decision] = Field(max_length=400)
    complete: bool


class Judgment(Strict):
    prediction: str = Field(pattern=r"^[01]:[0-9]{1,5}$")
    match: Digest | None
    reason: Reason
    false_critical_claim: bool
    citation_correct: bool


class Matches(Strict):
    action: Literal["progress", "score"]
    reviewer: Name
    judgments: list[Judgment] = Field(max_length=2000)
    complete: bool


class Command(Strict):
    first: str = Field(pattern=r"^analysis_[0-9a-f]{16}$")
    second: str = Field(pattern=r"^analysis_[0-9a-f]{16}$")
    version: int = Field(ge=0)
    binding: Digest
    step: Annotated[Submission | Resolution | Matches, Field(discriminator="action")]


def normalized(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def collect(sheets, documents, pages):
    """Keep both independent originals. Merge only identical units on the same PDF for adjudication."""
    assignments = set()
    sources = {doc["sha256"]: i for i, doc in enumerate(documents)}
    proposals = {}
    for sheet in sheets:
        person = normalized(sheet.reviewer)
        assignment = person, sheet.sha256
        if not sheet.complete or not sheet.independent or len(person) < 2:
            raise ValueError("Both reviewers must confirm independent, complete source review.")
        if sheet.sha256 not in sources or assignment in assignments:
            raise ValueError("Use one worksheet from each reviewer for each of the two exact PDFs.")
        if sheet.empty_reviewed != (not sheet.units):
            raise ValueError("Confirm a genuinely empty review explicitly. Missing labels are not an empty reference.")
        assignments.add(assignment)
        side = sources[sheet.sha256]
        for n, unit in enumerate(sheet.units, 1):
            fact = unit.condition
            ref = fact.source
            if not (fact.text.strip() and ref.excerpt.strip() and
                    ref.excerpt in pages[side].get(ref.page, "")):
                raise ValueError(f"Quote {side+1}, {sheet.reviewer}, condition {n} needs exact wording from page {ref.page}.")
            doc_unit = unit.model_dump(mode="json", exclude_none=True)
            key = json_digest([sheet.sha256, doc_unit])
            entry = proposals.setdefault(key, {"unit":key, "side":side, **doc_unit, "reviewers":[]})
            if sheet.reviewer in entry["reviewers"]:
                raise ValueError("Remove a repeated condition in the same worksheet.")
            entry["reviewers"].append(sheet.reviewer)
    if len({name for name, _ in assignments}) != 2 or len(assignments) != 4:
        raise ValueError("Two distinct reviewers must each cover both originals.")
    return list(proposals.values())


def resolve(proposals, step):
    decisions = {d.unit:d.keep for d in step.decisions}
    if (not step.complete or len(decisions) != len(step.decisions) or
            set(decisions) != {u["unit"] for u in proposals}):
        raise ValueError("Resolve each proposed label once and confirm both complete references.")
    accepted = [u for u in proposals if decisions[u["unit"]]]
    for side in range(2):
        units = [u for u in accepted if u["side"] == side]
        if len(units) > 100:
            raise ValueError("The review guide allows at most 100 reference conditions per quote.")
        facts = {(normalized(u["affected_term"]), u["condition"]["kind"], normalized(u["condition"]["text"]),
                  u["condition"].get("percent"), u["condition"].get("trigger")) for u in units}
        if len(facts) != len(units):
            raise ValueError("An identical condition applies to the same term. Keep only one restatement.")
    return accepted


def predictions(pair):
    return [{"prediction":f"{i}:{n}", "side":i, "condition":condition}
            for i, row in enumerate(pair)
            for n, condition in enumerate(row["body"]["offer"]["conditions"])]


def measures(tp, fp, fn):
    # Fractions are undefined without a denominator. Empty references earn no F1 credit.
    return {"tp":tp, "fp":fp, "fn":fn, "precision":tp/(tp+fp) if tp+fp else None,
            "recall":tp/(tp+fn) if tp+fn else None,
            "f1":2*tp/(2*tp+fp+fn) if tp+fn else None}


def evaluate(reference, candidates, step, pages):
    gold = {u["unit"]:u for u in reference}
    offered = {p["prediction"]:p for p in candidates}
    seen, matched, errors = set(), set(), []
    for judgment in step.judgments:
        key, match = judgment.prediction, judgment.match
        if key not in offered or key in seen:
            raise ValueError("Review each prediction once using the current quote pair.")
        item = offered[key]
        side = item["side"]
        seen.add(key)
        if match is not None:
            if match not in gold or match in matched or gold[match]["side"] != side:
                raise ValueError("A reference condition can only match once and on its own quote.")
            if judgment.false_critical_claim:
                raise ValueError("A false critical claim cannot also be a match.")
            matched.add(match)
        source = item["condition"].get("source") or {}
        if judgment.citation_correct and not (source.get("excerpt") and
                source["excerpt"] in pages[side].get(source.get("page"), "")):
            raise ValueError("A correct citation needs the exact excerpt on its referenced page.")
        if match is None or not judgment.citation_correct:
            errors.append({"side":side, "kind":"Extra" if match is None else "Citation",
                           "condition":item["condition"], "reason":judgment.reason})
    if step.action == "progress":
        return None
    if not step.complete or seen != set(offered):
        raise ValueError("Review every predicted condition and confirm completion before scoring.")
    for uid, unit in gold.items():
        if uid not in matched:
            errors.append({"side":unit["side"], "kind":"Missed", "condition":unit["condition"],
                           "reason":unit["affected_term"]})
    scores = []
    for i in range(2):
        tp = sum(gold[k]["side"] == i for k in matched)
        fp = sum(c["side"] == i for c in candidates) - tp
        fn = sum(c["side"] == i for c in reference) - tp
        scores.append(measures(tp, fp, fn))
    return {"suppliers":scores, "combined":measures(*(sum(row[k] for row in scores) for k in ("tp","fp","fn"))),
            "errors":errors, "critical_false":sum(j.false_critical_claim for j in step.judgments),
            "citation_errors":sum(not j.citation_correct for j in step.judgments),
            "empty_reference_claims":sum(s["fp"] for s in scores if not (s["tp"]+s["fn"]))}


def control(repo, case, actor):
    repo.require_result_read(case)
    access = AccessService(repo.database)
    if not access.permits(access.get_principal(actor), "case:control", case)[0]:
        raise PermissionError("Only a current case controller can manage reference labels.")


def inputs(repo, case, pair):
    """Recheck each stored output, retained page set and original before release."""
    documents, pages, identity = [], [], []
    repo.require_result_read(case)
    for row in pair:
        doc = repo.database.fetch_one("""
            SELECT d.id, d.filename, d.sha256, d.storage_path, d.pages_json, a.body_json,
                   a.request_key, a.context_fingerprint, a.status
            FROM documents d JOIN agent_analyses a ON d.case_id=a.case_id AND d.id=a.document_id
            WHERE d.case_id=? AND d.id=? AND d.supplier_id=? AND a.supplier_id=d.supplier_id AND a.id=?
        """, (case, row["document_id"], row["supplier_id"], row["id"]))
        if (not doc or doc["status"] != "proposed" or doc["request_key"] != row["request_key"]
                or doc["context_fingerprint"] != row["context_fingerprint"]
                or read_json(doc["body_json"])["offer"] != row["body"]["offer"]):
            raise ValueError("This saved reading changed. Reopen the latest pack.")
        path = Path(doc["storage_path"])
        if (path.is_symlink() or path.resolve().parent.name != case or not path.name.startswith(doc["id"]+"-")
                or not path.is_file() or path.stat().st_size > 25*1024*1024
                or hashlib.sha256(path.read_bytes()).hexdigest() != doc["sha256"]):
            raise ValueError("Original PDF verification failed.")
        documents.append({k:doc[k] for k in ("id", "filename", "sha256")})
        pages.append({p["page"]:p["text"] for p in read_json(doc["pages_json"])})
        identity.append([row["id"], row["supplier_id"], doc["request_key"], doc["context_fingerprint"],
                         json_digest(doc["pages_json"]), json_digest(doc["body_json"])])
    if repo.context_fingerprint(case) != pair[0]["context_fingerprint"]:
        raise ValueError("The case changed. Reopen the pack.")
    binding = json_digest(["saqr-conditions-v1", case, documents, identity])
    return binding, documents, pages


def latest(repo, keys):
    return repo.database.fetch_one("""
        SELECT version, binding, stage, body_json, created_at FROM quote_condition_reviews
        WHERE case_id=? AND first_id=? AND second_id=? ORDER BY version DESC LIMIT 1
    """, keys)


def check_binding(record, binding):
    if record and record["binding"] != binding:
        raise ValueError("This review belongs to a different source or reading. Check the original run.")


def summary(repo, case, pair):
    """Names, source worksheets and adjudication notes are restricted to controllers."""
    repo.require_result_read(case)
    record = latest(repo, (case, pair[0]["id"], pair[1]["id"]))
    if not record:
        return None
    binding, _, _ = inputs(repo, case, pair)
    check_binding(record, binding)
    scores = read_json(record["body_json"]).get("scores")
    if scores:
        # Free text may identify reviewers. Show evidence, never their commentary.
        for error in scores["errors"]:
            error.pop("reason", None)
    repo.require_result_read(case)
    return {"version":record["version"], "stage":record["stage"], "scores":scores}


def advance(body, stage, step, documents, pages, pair):
    if isinstance(step, Submission):
        if not step.permission_confirmed or step.replace != (stage != "new"):
            raise ValueError("Confirm source permission and any new review version before importing.")
        proposals = collect(step.sheets, documents, pages)
        return "labels", {"submission":step.model_dump(mode="json"), "proposals":proposals}
    if isinstance(step, Resolution) and stage == "labels":
        body.update(reference=resolve(body["proposals"], step), resolution=step.model_dump(mode="json"))
        return "reference", body
    if isinstance(step, Matches) and stage in ("reference", "matching"):
        scores = evaluate(body["reference"], predictions(pair), step, pages)
        body.update(matching=step.model_dump(mode="json"), scores=scores)
        return ("scored" if scores else "matching"), body
    raise ValueError("Complete the independent labels and lock the reference before judging predictions.")


def review(repo, case, actor, first, second, command=None):
    from saqr.workflows.agent_documents import get_pdf_pair
    control(repo, case, actor)
    pair = get_pdf_pair(repo, case, first, second)["pair"]
    keys = (case, first, second)
    db = repo.database
    # Expensive PDF verification happens before the short write transaction.
    scope = db.transaction() if command else db.read_snapshot(fresh=True)
    with scope as conn, db.bind_reads(conn):
        control(repo, case, actor)
        binding, documents, pages = inputs(repo, case, pair)
        record = latest(repo, keys)
        check_binding(record, binding)
        stage = record["stage"] if record else "new"
        version = record["version"] if record else 0
        body = read_json(record["body_json"]) if record else {}
        if command:
            if (command.binding != binding or version != command.version
                    or (command.first, command.second) != keys[1:]):
                raise ValueError("The review changed. Reopen it before saving.")
            stage, body = advance(body, stage, command.step, documents, pages, pair)
            version += 1
            repo.require_result_publication(case, conn)
            control(repo, case, actor)
            conn.execute("""
                INSERT INTO quote_condition_reviews
                  (case_id,first_id,second_id,version,binding,stage,body_json,actor_id,created_at)
                VALUES (?,?,?,?,?,?,?,?,?)
            """, (*keys, version, binding, stage, json_text(body), actor, utc_now()))
            repo._audit(conn, case, actor, "quote_condition_reviewed",
                        {"first":first, "second":second, "version":version, "stage":stage, "binding":binding})
        history = db.fetch_all("""
            SELECT version, created_at, json_extract(body_json,'$.scores.combined') AS counts
            FROM quote_condition_reviews WHERE case_id=? AND first_id=? AND second_id=?
            AND binding=? AND stage='scored' AND version<? ORDER BY version DESC
        """, (*keys, binding, version))
        result = {"first":first, "second":second, "binding":binding, "version":version, "stage":stage,
                  "documents":documents, "history":[{**r, "counts":read_json(r["counts"])} for r in history],
                  "reviewers":sorted({s["reviewer"] for s in body.get("submission", {}).get("sheets", [])}),
                  **{k:v for k,v in body.items() if k != "submission"}}
        if "reference" in body:
            result["predictions"] = predictions(pair)
    control(repo, case, actor)
    return result


def save(repo, case, actor, payload):
    try:
        command = Command.model_validate(payload)
    except ValidationError as exc:
        field = ".".join(str(k) for k in exc.errors(include_input=False)[0]["loc"][:8])
        raise ValueError(f"Invalid review field ({field}). Use the current worksheet and complete all decisions.") from None
    return review(repo, case, actor, command.first, command.second, command)
