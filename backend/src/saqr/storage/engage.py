"""An inbox projection over existing case messages, quotations and wording drafts."""

from saqr.contracts.search import match_text
from saqr.domain.validity import clock, quotation_validity
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.repository import new_id, normalize_identity, supplier_website


QUOTE_REPLY = """
    (SELECT m.id FROM audit_log a JOIN messages m
       ON m.id=json_extract(a.detail_json,'$.source_message_id')
      AND m.case_id=q.case_id AND m.supplier_id=q.supplier_id AND m.direction='inbound'
     WHERE a.case_id=q.case_id AND a.event_type='quotation_recorded'
       AND json_extract(a.detail_json,'$.quotation_id')=q.id
     ORDER BY a.rowid DESC LIMIT 1)
"""


def quote_summary(row, *, as_of):
    offer = read_json(row.pop("commercial_json")) or {}
    terms = read_json(row.pop("terms_json")) or {}
    row["quoted_grand_total"] = offer.get("quoted_grand_total")
    row["quoted_total_basis"] = offer.get("quoted_total_basis", "unknown")
    if row["currency"] == "UNKNOWN":
        row["currency"] = None
    validity = quotation_validity({**row, "commercial": offer, "terms": terms}, as_of=as_of)
    row["validity"] = {key: validity[key] for key in ("status", "reason", "effective_valid_until")}
    return row


def inbox(repository, writable, *, data_class, folder, q, limit, cursor):
    as_of = utc_now()
    query = q.strip()
    search = match_text(query)
    filters = dict(data_class=data_class, folder=folder, q=query, limit=limit)
    fixture = data_class == "fixture"
    pending = 0
    conversation_attention = 0
    items = []
    ids = sorted(repository.allowed_case_ids or ())
    # Avoid a database variable limit and keep case/access predicates inside the read.
    for start in range(0, len(ids), 400):
        case_ids = ids[start:start + 400]
        marks = ",".join("?" for _ in case_ids)
        scope = f"""
            WITH suppliers_in_scope AS (
                SELECT s.id AS supplier_id,s.case_id,s.name,s.website,s.identity_key,
                       c.title,c.serial_number,c.status
                FROM suppliers s JOIN cases c ON c.id=s.case_id
                WHERE c.id IN ({marks}) AND (c.data_label='development_fixture')=?
                  AND (? OR s.data_label!='development_fixture')
            )
        """
        rows = repository.database.fetch_all(scope + """
            , activity AS (
                SELECT m.case_id,m.supplier_id,m.id,m.created_at AS at,m.subject,
                       m.direction,m.status,'message' AS kind,m.body,2 AS priority
                FROM messages m JOIN suppliers_in_scope s USING(case_id,supplier_id)
                UNION ALL
                SELECT q.case_id,q.supplier_id,q.id,q.created_at,NULL,NULL,NULL,'quotation',NULL,1
                FROM quotations q JOIN suppliers_in_scope s USING(case_id,supplier_id)
                UNION ALL
                SELECT d.case_id,d.supplier_id,d.id,d.updated_at,NULL,NULL,NULL,'draft',NULL,0
                FROM generation_drafts d JOIN suppliers_in_scope s USING(case_id,supplier_id)
                WHERE d.surface IN ('rfq','clarification') AND d.status='proposed' AND d.applied_at IS NULL
                UNION ALL
                SELECT r.case_id,r.supplier_id,r.id,r.updated_at,'Controlled conversation',NULL,
                       CASE WHEN r.status='paused' AND NOT EXISTS(SELECT 1 FROM engagement_turns t WHERE t.run_id=r.id)
                           THEN 'setup_required'
                           WHEN r.status='paused' AND EXISTS(SELECT 1 FROM mailbox_operations m WHERE m.run_id=r.id AND m.kind='reconcile'
                               AND json_extract(m.request_json,'$.run_version') IN (r.version,r.version-1))
                           THEN 'recovery_review' ELSE r.status END,'engagement',r.reason,3
                FROM engagement_runs r JOIN suppliers_in_scope s USING(case_id,supplier_id)
            ), latest AS (
                SELECT *,row_number() OVER (PARTITION BY case_id,supplier_id ORDER BY at DESC,priority DESC,id DESC) AS position,
                    sum(CASE WHEN direction='inbound' AND status='needs_review' THEN 1 ELSE 0 END)
                        OVER (PARTITION BY case_id,supplier_id) AS pending,
                    max(kind='quotation') OVER (PARTITION BY case_id,supplier_id) AS has_quote,
                    max(kind='draft') OVER (PARTITION BY case_id,supplier_id) AS has_draft,
                    max(kind='engagement' AND status IN ('needs_recheck','escalated','setup_required','recovery_review'))
                        OVER (PARTITION BY case_id,supplier_id) AS engagement_attention
                FROM activity
            )
            SELECT s.*,a.at,a.subject,a.kind,a.pending,a.has_quote,a.has_draft,a.engagement_attention,
                   substr(a.body,1,240) AS preview,
                   EXISTS (SELECT 1 FROM activity b WHERE b.case_id=s.case_id
                     AND b.supplier_id=s.supplier_id AND b.id=?) AS matches
            FROM suppliers_in_scope s JOIN latest a USING(case_id,supplier_id)
            WHERE a.position=1
        """, (*case_ids, fixture, fixture, query))
        offers = {}
        if folder == "quotations":
            for quote in repository.database.fetch_all(scope + f"""
                SELECT q.id,q.case_id,q.supplier_id,q.revision,q.created_at,q.currency,q.unit_price,
                       q.lead_time_days,q.valid_until,q.terms_json,q.commercial_json,q.serial_number,
                       prior.revision AS prior_revision,prior.currency AS prior_currency,
                       prior.commercial_json AS prior_commercial_json,
                       {QUOTE_REPLY} AS source_message_id
                FROM quotations q JOIN suppliers_in_scope s USING(case_id,supplier_id)
                LEFT JOIN quotations prior ON prior.id=(
                    SELECT p.id FROM quotations p
                    WHERE p.case_id=q.case_id AND p.supplier_id=q.supplier_id AND p.revision<q.revision
                    ORDER BY p.revision DESC LIMIT 1
                )
                WHERE q.revision=(SELECT max(r.revision) FROM quotations r
                                  WHERE r.case_id=q.case_id AND r.supplier_id=q.supplier_id)
            """, (*case_ids, fixture, fixture)):
                offers[quote["supplier_id"]] = quote
        # A supplier lane requires a matching recorded identity, name and website.
        # Without a website retain the native case-specific supplier record.
        for row in rows:
            pending += row["pending"]
            conversation_attention += row['engagement_attention']
            visible = {
                "inbox": True, "review": row["pending"] > 0,
                "action": row["pending"] > 0 or bool(row["has_draft"]) or bool(row['engagement_attention']),
                "quotations": bool(row["has_quote"]), "drafts": bool(row["has_draft"]),
            }[folder]
            if not visible:
                continue
            offer = offers.get(row["supplier_id"])
            case_reference = f"PR-{row['serial_number']:03d}"
            searchable = [row["name"], row["title"], case_reference]
            if offer:
                searchable.extend((f"QT-{offer['serial_number']:03d}", offer["currency"]))
            else:
                searchable.extend((row["subject"], row["preview"]))
            if search and not row["matches"] and query != row["supplier_id"] and not any(
                search in match_text(value) for value in searchable
            ):
                continue
            website = supplier_website(row["website"])
            supplier_key = [row["identity_key"], normalize_identity(row["name"]), website] if website else [row["supplier_id"]]
            items.append({
                "id": row["supplier_id"], "case_id": row["case_id"], "supplier_id": row["supplier_id"],
                "supplier_group": supplier_key, "supplier_name": row["name"], "case_title": row["title"],
                "case_reference": case_reference, "sort_time": offer["created_at"] if offer else row["at"],
                "subject": row["subject"], "preview": row["preview"], "latest_kind": row["kind"],
                "pending": row["pending"], "has_draft": bool(row["has_draft"]),
                "engagement_attention":bool(row['engagement_attention']),
                "can_write": row["case_id"] in writable and row["status"] != "stopped",
                **({"offer": offer} if offer else {}),
            })
    page, next_cursor, _ = repository._portfolio_page(items, filters=filters, limit=limit,
                                                        cursor=cursor, as_of=as_of, time_key="sort_time")
    now = clock()
    for item in page:
        if "offer" in item:
            offer = quote_summary(item["offer"], as_of=now)
            prior_revision = offer.pop("prior_revision")
            prior_currency = offer.pop("prior_currency")
            prior = read_json(offer.pop("prior_commercial_json")) or {}
            if prior_revision is not None:
                offer["prior_quote"] = {
                    "revision": prior_revision,
                    "currency": None if prior_currency == "UNKNOWN" else prior_currency,
                    "quoted_grand_total": prior.get("quoted_grand_total"),
                    "quoted_total_basis": prior.get("quoted_total_basis", "unknown"),
                }
    return dict(as_of=as_of, data_class=data_class, filters=filters,
                counts={"replies_needing_review": pending,"conversations_needing_attention":conversation_attention}, items=page, total=len(items), next_cursor=next_cursor)


def thread(repository, case_id, supplier_id, *, can_write):
    case = repository.require_case(case_id)
    supplier = repository.require_supplier(case_id, supplier_id)
    if case["data_label"] != "development_fixture" and supplier["data_label"] == "development_fixture":
        raise KeyError("This conversation is outside the recorded mailbox")
    get = repository.database.fetch_all
    keys = (case_id, supplier_id)
    messages = get("""SELECT id,direction,subject,body,status,created_at,sent_at
                      FROM messages WHERE case_id=? AND supplier_id=? ORDER BY created_at,rowid""", keys)
    drafts = get("""SELECT id,surface,body,updated_at FROM generation_drafts WHERE case_id=? AND supplier_id=?
                     AND surface IN ('rfq','clarification') AND status='proposed' AND applied_at IS NULL
                     ORDER BY updated_at DESC,rowid DESC""", keys)
    for draft in drafts:
        draft["edit_token"] = draft_edit_token(draft)
    quotes = get(f"""SELECT q.id,q.revision,q.currency,q.unit_price,q.quantity,q.created_at,q.valid_until,
                           q.lead_time_days,q.commercial_json,q.terms_json,{QUOTE_REPLY} AS source_message_id
                   FROM quotations q WHERE q.case_id=? AND q.supplier_id=? ORDER BY q.revision DESC""", keys)
    now = clock()
    for quote in quotes:
        quote_summary(quote, as_of=now)
    requirements = repository.requirement_versions(case_id)
    control = repository.database.fetch_one("SELECT state FROM runtime_control WHERE id=1")
    paused = bool(control and control["state"] != "accepting")
    return dict(case_id=case_id, supplier_id=supplier_id, case_title=case["title"],
                supplier_name=supplier["name"], case_reference=case["display_reference"],
                requirement_version=case["active_requirement_version"],
                requirements=[{key: rule.get(key) for key in ("key", "label", "unit")}
                              for rule in (requirements[-1]["requirements"] if requirements else [])],
                can_write=can_write and case["status"] != "stopped" and not paused,
                workspace_paused=paused,
                messages=messages, quotations=quotes, drafts=drafts)


def save_reply_draft(repository, case_id, supplier_id, *, body, request_key):
    body = body.strip()
    if not body:
        raise ValueError("Enter wording for this draft")
    with repository.database.transaction() as connection, repository.database.bind_reads(connection):
        repository.require_result_publication(case_id, connection)
        case = repository.require_case(case_id)
        supplier = repository.require_supplier(case_id, supplier_id)
        if case["data_label"] != "development_fixture" and supplier["data_label"] == "development_fixture":
            raise PermissionError("This conversation is outside the recorded mailbox")
        # Bind retries to the exact case, supplier and buyer wording.
        key = "engage-reply:" + request_key
        prior = connection.execute(
            "SELECT id,supplier_id,input_text FROM generation_drafts WHERE case_id=? AND request_key=?",
            (case_id, key),
        ).fetchone()
        if prior:
            if prior["supplier_id"] != supplier_id or prior["input_text"] != body:
                raise ValueError("This draft request already belongs to different wording or a different supplier")
            draft_id = prior["id"]
        else:
            draft_id, now = new_id("draft"), utc_now()
            parent = repository.accepted_draft(case_id, "clarification", supplier_id)
            connection.execute(
                """INSERT INTO generation_drafts(id,case_id,supplier_id,surface,request_key,context_fingerprint,
                    parent_id,requirement_version,input_text,body,status,model_json,created_at,updated_at)
                   VALUES (?,?,?,'clarification',?,?,?,?,?,?,'proposed',?,?,?)""",
                (draft_id, case_id, supplier_id, key, repository.context_fingerprint(case_id, supplier_id),
                 parent["id"] if parent else None, case["active_requirement_version"], body, body,
                 json_text({"label": "Buyer wording"}), now, now),
            )
            repository._audit(connection, case_id, "Buyer", "draft_save",
                              {"draft_id": draft_id, "surface": "clarification", "commercial_fields_changed": False})
    repository.require_result_read(case_id)
    return {"id": draft_id, "status": repository.require_draft(case_id, draft_id)["status"]}


def draft_edit_token(draft):
    return json_digest([draft["updated_at"], draft["body"]])


def edit_reply_draft(repository, case_id, supplier_id, draft_id, *, body, edit_token):
    def check(connection, draft):
        repository.require_result_publication(case_id, connection)
        case = repository.require_case(case_id)
        supplier = repository.require_supplier(case_id, supplier_id)
        if case["data_label"] != "development_fixture" and supplier["data_label"] == "development_fixture":
            raise PermissionError("This conversation is outside the recorded mailbox")
        if draft["supplier_id"] != supplier_id or draft["surface"] not in ("rfq", "clarification"):
            raise KeyError("Draft not found in this conversation")
        if draft["status"] != "proposed" or draft["applied_at"] or draft_edit_token(draft) != edit_token:
            raise ValueError("The draft changed. Copy your edits before refreshing the conversation.")

    draft = repository.update_draft(case_id, draft_id, "save", body, precondition=check)
    repository.require_result_read(case_id)
    return {"id": draft["id"], "status": draft["status"]}
