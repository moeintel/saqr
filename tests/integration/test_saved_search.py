"""Search quality regressions use disposable fixtures and the network guard."""
import pytest
from saqr.contracts.schemas import CompletionInput, MandateInput
from saqr.storage.repository import CaseRepository
from saqr.controls.operations import acting_as
from security.test_identity_access import secure_client, sign_in

def create(client,title="Cursor Audit Café فعاليات",jurisdiction="Abu Dhabi"):
    response=client.post("/api/cases",json={"title":title,"description":"Offline search fixture","category":"audit","jurisdiction":jurisdiction,"language":"en","mandate":MandateInput().model_dump(),"completion":CompletionInput().model_dump(),"requirements":[],"unresolved_questions":[]})
    assert response.status_code==201
    return response.json()["id"]
def seed(repository,case_id,label="Cursor Audit"):
    supplier=repository.add_supplier(case_id,name=label+" Supplier",website="https://example.test")
    evidence=repository.add_evidence(case_id,{"supplier_id":supplier,"claim_key":"capability","claim_type":"capability","value":label,"evidence_status":"supplier_stated","source_label":label+" source","passage":label+" passage","scope":"supplier_reply","confidentiality":"reusable","valid_until":"2020-01-01T00:00:00+00:00"})
    actor='fixture:'+case_id if repository.require_case(case_id)['data_label']=='development_fixture' else 'principal_development_owner'
    with acting_as(actor):
        quote,_=repository.add_quotation(case_id,{"supplier_id":supplier,"currency":"AED","unit_price":"25","quantity":2,"source_evidence_id":evidence,"terms":{}})
    return supplier,evidence,quote

def group(response,kind):return next(x for x in response["groups"] if x["kind"]==kind)

def test_every_authorized_match_is_reachable_in_each_group(client):
    repo=client.app.state.repository
    for i in range(61):seed(repo,create(client,f"Cursor Audit {i:02}"))
    first=client.get("/api/search",params={"q":"Cursor Audit"}).json()
    assert len(first["groups"])==4
    for kind in ("cases","suppliers","quotations","knowledge"):
        page=group(first,kind);assert page["total"]==61;assert len(page["items"])==5
        snapshot=page["snapshot_key"];seen=[]
        while True:
            seen.extend(x["key"] for x in page["items"])
            if not page["next_cursor"]:break
            response=client.get("/api/search",params={"q":"Cursor Audit","type":kind,"cursor":page["next_cursor"]})
            assert response.status_code==200,response.text
            page=group(response.json(),kind);assert page["snapshot_key"]==snapshot
        assert len(seen)==len(set(seen))==61

@pytest.mark.parametrize("change",["query","scope","group","limit","malformed"])
def test_cursor_is_bound_to_search_identity(client,change):
    for i in range(2):create(client,f"Cursor Audit {i}")
    page=group(client.get("/api/search",params={"q":"Cursor Audit","type":"cases","limit":1}).json(),"cases")
    params={"q":"Cursor Audit","type":"cases","limit":1,"cursor":page["next_cursor"]}
    if change=="query":params["q"]="Different query"
    elif change=="scope":params["region"]="dubai"
    elif change=="group":params["type"]="suppliers"
    elif change=="limit":params["limit"]=2
    else:params["cursor"]="not-json"
    response=client.get("/api/search",params=params);assert response.status_code==422;assert response.json()["code"]=="search_cursor_invalid"

def test_changed_data_requires_refresh_instead_of_mixing_pages(client):
    for i in range(2):create(client,f"Cursor Audit {i}")
    page=group(client.get("/api/search",params={"q":"Cursor Audit","type":"cases","limit":1}).json(),"cases")
    create(client,"Cursor Audit new")
    response=client.get("/api/search",params={"q":"Cursor Audit","type":"cases","limit":1,"cursor":page["next_cursor"]})
    assert response.status_code==409;assert response.json()["code"]=="search_changed"

def test_exact_targets_provenance_unknowns_and_expiry_survive_contract(client):
    cid=create(client);sid,eid,qid=seed(client.app.state.repository,cid)
    result=client.get("/api/search",params={"q":"Cursor Audit"});assert result.status_code==200
    evidence=group(result.json(),"knowledge")["items"][0]
    assert evidence["target"]=={"kind":"evidence","case_id":cid,"evidence_id":eid}
    assert evidence["title"]=="capability"
    assert evidence["source_label"]=="Cursor Audit source";assert evidence["support_state"]=="supplier_stated";assert evidence["freshness"]["state"]=="expired"
    quote=group(result.json(),"quotations")["items"][0]
    assert quote["target"]=={"kind":"quotation","case_id":cid,"supplier_id":sid,"quotation_id":qid};assert quote["revision"]==1;assert quote["excerpt"] is None
    repo=client.app.state.repository
    unknown=repo.add_evidence(cid,{"claim_key":"Unknown validity","claim_type":"capability","value":"Unknown validity","evidence_status":"supported","source_label":"Unknown validity source","passage":"Unknown validity","scope":"supplier_reply","confidentiality":"reusable"})
    item=group(client.get("/api/search",params={"q":"Unknown validity"}).json(),"knowledge")["items"][0]
    assert item["target"]["evidence_id"]==unknown;assert item["freshness"]["state"]=="unknown";assert item["freshness"]["valid_until"] is None

@pytest.mark.parametrize("query",["Café","Cafe\u0301","  CAFÉ  ","فعاليات"])
def test_equivalent_unicode_and_case_find_the_same_case(client,query):
    cid=create(client)
    response=client.get("/api/search",params={"q":query});assert response.status_code==200
    assert group(response.json(),"cases")["items"][0]["target"]["case_id"]==cid

@pytest.mark.parametrize("query",["","  ","a","💡","x"*201])
def test_invalid_trimmed_codepoint_length_returns_clear_error(client,query):
    response=client.get("/api/search",params={"q":query});assert response.status_code==422;assert response.json()["code"]=="invalid_search_query"

def test_emoji_codepoints_and_escaping_looking_query_are_literal(client):
    cid=create(client,"💡💡 <script>literal</script>")
    for q in ("💡💡","<script>literal</script>"):
        response=client.get("/api/search",params={"q":q});assert response.status_code==200;assert group(response.json(),"cases")["items"][0]["target"]["case_id"]==cid
    assert all(x["total"]==0 for x in client.get("/api/search",params={"q":"' OR 1=1 --"}).json()["groups"])

def test_private_or_unsupported_evidence_stays_excluded(client):
    cid=create(client)
    for confidentiality,status in (("case","supported"),("reusable","unknown")):
        client.app.state.repository.add_evidence(cid,{"claim_key":"Excluded sentinel","claim_type":"capability","value":"Excluded sentinel","source_label":"Excluded sentinel","passage":"Excluded sentinel","evidence_status":status,"confidentiality":confidentiality})
    assert group(client.get("/api/search",params={"q":"Excluded sentinel"}).json(),"knowledge")["total"]==0

def test_all_groups_recheck_access_and_continuation_after_revocation(tmp_path):
    client=secure_client(tmp_path);repo=CaseRepository(client.app.state.database)
    def case(title):return repo.create_case(title=title,description="Isolated fixture",category="audit",jurisdiction="UAE",language="en",mandate=MandateInput().model_dump(),completion=CompletionInput().model_dump(),requirements=[],unresolved=[],data_label="development_fixture")
    allowed=[case("Cursor Audit visible 1"),case("Cursor Audit visible 2")];hidden=case("Cursor Audit hidden")
    for cid in (*allowed,hidden):seed(repo,cid)
    assert client.get("/api/search",params={"q":"Cursor Audit"}).status_code==401
    sign_in(client,subject="search-buyer",role="buyer",case_id=allowed[0],access_level="view")
    principal=client.app.state.access.upsert_oidc_principal(issuer="https://identity.example",subject="search-buyer",display_name="Buyer",email=None)
    client.app.state.access.grant_case(principal.id,allowed[1],"view",granted_by="test")
    result=client.get("/api/search",params={"q":"Cursor Audit","data_class":"fixture","limit":1}).json()
    for g in result["groups"]:
        assert g["total"]==2;assert all(x["target"]["case_id"] in allowed for x in g["items"])
    page=group(result,"cases");client.app.state.access.revoke_case(principal.id,allowed[1])
    response=client.get("/api/search",params={"q":"Cursor Audit","data_class":"fixture","type":"cases","limit":1,"cursor":page["next_cursor"]});assert response.status_code==409
    assert client.get(f"/api/cases/{allowed[1]}").status_code==403
    result=client.get("/api/search",params={"q":"Cursor Audit","data_class":"fixture","case_id":hidden}).json();assert all(g["total"]==0 for g in result["groups"])
    sign_in(client,subject="search-admin",role="workspace_admin");assert client.get("/api/search",params={"q":"Cursor Audit"}).status_code==403

def test_reply_result_retains_exact_message_id(client):
    cid=create(client);sid,_,_=seed(client.app.state.repository,cid)
    client.app.state.repository.database.execute("INSERT INTO messages(id,case_id,supplier_id,direction,subject,body,status,dedupe_key,created_at) VALUES (?,?,?,?,?,?,?,?,?)",("message-search",cid,sid,"inbound","Reply sentinel","Exact original reply","needs_review","search-reply","2026-10-16T00:00:00+00:00"))
    item=group(client.get("/api/search",params={"q":"Reply sentinel"}).json(),"quotations")["items"][0]
    assert item["title"]=="Reply sentinel"
    assert item["target"]=={"kind":"reply","case_id":cid,"supplier_id":sid,"message_id":"message-search"}


from pathlib import Path
import json
from saqr.contracts.search import normalize_query

NORMALIZATION = json.loads((Path(__file__).parents[1] / "fixtures/search-normalization.json").read_text())
VALIDITY = json.loads((Path(__file__).parents[1] / "fixtures/search-validity.json").read_text())


def test_shared_whitespace_policy_and_api_canonical_query(client):
    cid = create(client, "Whitespace sentinel Café")
    for codepoint in NORMALIZATION["edge_codepoints"]:
        edge = chr(codepoint)
        assert normalize_query(edge + "Café" + edge) == "Café"
        response = client.get("/api/search", params={"q": edge + "Whitespace sentinel" + edge})
        assert response.status_code == 200
        assert response.json()["query"] == "Whitespace sentinel"
        assert group(response.json(), "cases")["items"][0]["target"]["case_id"] == cid
    for sample in NORMALIZATION["cases"]:
        assert normalize_query(sample["input"]) == sample["expected"]


@pytest.mark.parametrize("sample", VALIDITY["cases"])
def test_search_and_portfolio_compare_validity_instants(client, monkeypatch, sample):
    monkeypatch.setattr("saqr.storage.repository.utc_now", lambda: VALIDITY["at_time"])
    cid = create(client)
    repo = client.app.state.repository
    value = sample["value"]
    eid = repo.add_evidence(cid, {"claim_key": "Timezone sentinel", "claim_type": "capability", "value": "Timezone sentinel", "evidence_status": "supported", "source_label": "Timezone sentinel", "passage": "Timezone sentinel", "scope": "supplier_reply", "confidentiality": "reusable", "valid_until": value})
    before = repo.evidence(cid)
    response = client.get("/api/search", params={"q": "Timezone sentinel"})
    assert response.status_code == 200, response.text
    item = group(response.json(), "knowledge")["items"][0]
    assert item["target"]["evidence_id"] == eid
    assert item["freshness"]["state"] == sample["state"]
    assert item["freshness"]["valid_until"] == value
    portfolio = repo.portfolio_knowledge(q="Timezone sentinel")["items"][0]
    assert portfolio["freshness_warning"] == item["freshness"]["warning"]
    assert repo.evidence(cid) == before, "Freshness reads must not rewrite stored evidence"
    if sample["state"] == "unknown":
        assert "recheck required" in item["freshness"]["warning"]
