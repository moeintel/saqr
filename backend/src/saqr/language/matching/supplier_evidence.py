"""One source decision for an explicitly bound fact. No retrieval or mutations."""
from datetime import UTC, datetime, timedelta

from saqr.language.matching.facts import measurement_error
from saqr.workflows.research_policy import freshness_days, regulated_purpose, source_check

POLICY = "supplier-evidence-v1"


def purpose(rule):
    return " ".join([rule["key"].removeprefix("req:"), rule.get("label") or rule.get("text") or ""])


def claim_purpose(item, question):
    """Evidence wording may add a source restriction, never relax one."""
    value = item.get("value")
    if isinstance(value, dict):
        value = value.get("value")
    for text in (item.get("claim_key"), item.get("passage"), value):
        if isinstance(text, str) and regulated_purpose(text):
            question += " " + text
    return question


def assessment(item, question, *, as_of, source_type="saved_record", entity=""):
    """Reviewed provenance comes from the repository, never from an evidence value."""
    origin = item.get("review_origin") or {}
    ref = [item['id']] if item.get('id') else []
    base = dict(references=ref + list(item.get('review_source_ids', [])), valid_through=None)
    if origin.get("blocked"):
        return dict(base, status="unresolved", reason=origin["blocked"])
    question = claim_purpose(item, question)
    family = origin.get("family", "supplier")
    if regulated_purpose(question) and (not entity or not origin.get("verified")):
        return {**base, "status": "wrong_source", "reason": "This condition needs a current issuer, manufacturer, register or association record naming the supplier."}
    source = dict(type=source_type, text=item.get("passage", ""), source_family=family,
                  retrieved_at=item.get("observed_at"), valid_until=item.get("valid_until"),
                  evidence_status=item.get("evidence_status"))
    result = source_check(source, question, entity=entity, as_of=as_of)
    if result['status'] == 'usable':
        ends = [observation_end(item['observed_at'], question)]
        for limit in (item.get('valid_until'), origin.get('valid_through')):
            if limit:
                end = datetime.fromisoformat(limit)
                ends.append(end.replace(tzinfo=end.tzinfo or UTC))
        base['valid_through'] = min(ends).isoformat()
    return {**base, **result}


def restriction(item, requirement, *, as_of, quote=None):
    """Keep current offer validity and exact money controls separate from discovery age."""
    question = purpose(requirement)
    origin = item.get("review_origin") or {}
    if origin.get("blocked"):
        return origin["blocked"]
    raw = item.get("value")
    offer = isinstance(raw, dict) and raw.get("subject_kind") == "offer"
    if origin.get("quantity") is not None:
        if not offer or not quote or quote.get("quantity") != origin["quantity"]:
            return "The reviewed condition applies to a different or unconfirmed quantity."
    value = raw.get('value') if isinstance(raw, dict) else raw
    problem = measurement_error(requirement, value, item.get('passage'))
    if problem:
        return problem
    if not regulated_purpose(claim_purpose(item, question)):
        if offer or requirement.get("value_type") == "money":
            return None  # bound_value and the quotation gates enforce their own source context.
    outcome = assessment(item, question, as_of=as_of, entity=origin.get("supplier_name", ""))
    return None if outcome["status"] == "usable" else outcome["reason"]


def evidence_state(items, requirements, *, as_of):
    """Only eligibility transitions affect the fingerprint. Time itself is not an input."""
    rules = {r["key"]: r for r in requirements}
    states = []
    for item in items:
        rule = rules.get(item["claim_key"])
        origin = item.get("review_origin") or {}
        if not rule and not origin:
            continue
        state = assessment(item, purpose(rule), as_of=as_of,
                           entity=origin.get("supplier_name", ""))["status"] if rule else None
        states.append((item["id"], state, origin.get("revision"), origin.get("blocked")))
    return (POLICY, sorted(states)) if states else None


def observation_end(stamp, question):
    value = datetime.fromisoformat(stamp)
    return value.replace(tzinfo=value.tzinfo or UTC) + timedelta(days=freshness_days(question))
