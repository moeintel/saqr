"""Versioned commercial reader output, committed with the native analysis.

The original offer, assessment, method, images and citations already live on
that row. Store the additional PDF reading and the metrics used by the pack
here. Only verified, current reads may project prices or a pair ranking.
"""
from __future__ import annotations

import re

from saqr.language.extraction.pdf_prices import compare_prices, read_prices
from saqr.language.extraction.trade_in import compare_trade
from saqr.storage.database import json_digest, read_json


def reading(body, pages, supplier, offer, sha256):
    lines = [line for line in offer.lines if line.rate_basis != "component"
             and (line.unit_rate is not None or line.quoted_total is not None)]
    terms = [*offer.conditions, *offer.charges, *offer.lines]
    counts = {
        "pages": len(pages),
        "readable": sum(bool(p["text"].strip()) for p in pages),
        "ocr": sum(p.get("reading", {}).get("method") == "local_ocr" for p in pages),
        "priced_lines": len(lines),
        "complete_lines": sum(None not in (l.quantity, l.unit_rate, l.quoted_total) for l in lines),
        "terms": len(terms),
        "cited": sum(bool(t.source and t.source.excerpt and t.source.page) for t in terms),
        "questions": len(body["assessment"].get("questions", [])),
    }
    result = {"version": 1, "sha256": sha256, "pages_digest": json_digest(pages), "counts": counts}
    if body.get("pdf_review") and not body.get("trade_review") and not body["pdf_review"]["items"]:
        prices = read_prices(pages, supplier, offer)
        result["price_review"] = prices
        if prices.get("scan"):
            counts.update(priced_lines=1, complete_lines=1)
        counts.update(term_categories=sum(bool(v) for v in prices["terms"].values()),
                      categories=len(prices["terms"]), total_occurrences=len(prices["prices"]["total"]),
                      final_price=int(bool(prices["total"] and prices["prices"]["total"])))
    return result


def compare_readings(left, right):
    if all(b.get("trade_review") for b in (left, right)):
        return compare_trade([left["trade_review"], right["trade_review"]])
    if all(b.get("price_review") and not b["pdf_review"]["items"] for b in (left, right)):
        return compare_prices([left["price_review"], right["price_review"]])
    return None


def bind_pair(repository, case_id, key, body, document, supplier_id, fingerprint, view):
    """Link only the exact first half of this request, never the latest other offer."""
    match = re.fullmatch(r"(pair-[a-f0-9-]{36})-1", key)
    if not match:
        return
    first = repository.database.fetch_one(
        "SELECT id, document_id, supplier_id, body_json FROM agent_analyses "
        "WHERE case_id=? AND request_key=? AND status='proposed' AND context_fingerprint=?",
        (case_id, match[1]+"-0", fingerprint))
    if not first or first["document_id"] == document["id"] or first["supplier_id"] == supplier_id:
        return
    previous = read_json(first["body_json"])
    earlier = previous.get("nlp_snapshot")
    if not earlier or earlier["sha256"] == document["sha256"]:
        return
    snapshot = body["nlp_snapshot"]
    snapshot["first_id"] = first["id"]
    # Use the same selection and case guards as the read-only ranking.
    if not (previous.get("pdf_review") and body.get("pdf_review")):
        return
    from saqr.storage.working_brief import material_binding
    goal = material_binding(repository.database, case_id) or {}
    selected = {d["id"]: d["sha256"] for d in read_json(goal.get("input_manifest_json"), {}).get("documents", [])
                if d.get("included")}
    if (len(view["documents"]) != 2 or view["quotations"] or goal.get("input_state") != "ready"
            or goal.get("control_state") != "active" or goal.get("confirmed_requirement_version")
            or selected != {first["document_id"]: earlier["sha256"], document["id"]: document["sha256"]}):
        return
    snapshot["comparison"] = compare_readings(
        {**previous, "price_review": earlier.get("price_review")},
        {**body, "price_review": snapshot.get("price_review")})


def project_run(row):
    """Keep the full snapshot private on case lists and individual draft reads."""
    saved = row["body"].pop("nlp_snapshot", None)
    if saved:
        row["nlp_run"] = {"version": saved["version"], "saved_at": row["created_at"],
                          "first_id": saved.get("first_id")}
    return saved
