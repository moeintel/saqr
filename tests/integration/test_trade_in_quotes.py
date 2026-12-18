"""Fictional source variants for the commercial PDF reader."""
import io

import pytest
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject
from ocr_fixtures import scan_bytes
from saqr.integrations.documents.parser import extract_pages
from saqr.language.extraction.trade_in import read_trade, compare_trade
from test_goal_first_intake import enable

LEFT = """Western Plant Estimate
City of Oak Hill
Oak Hill, TX 77555
Tractor 1
9,200.00 9,200.00
Falcon 52" steel deck
1,000.00 1,000.00
Trade -1
Trade Brook 222G
Subtotal $8,200.00
Sales Tax (7.00%) $0.00
Total $8,200.00"""
RIGHT = """Eastern Plant
City of Oak Hill
Oak Hill, TX 77555
River 52" deck
$10,000.00 x 1 = $10,000.00
Equipment Total $10,000.00
Trade In $ (1,500.00)
Total $8,500.00
Balance Due $8,500.00"""


def read(text, name="Eastern Plant", alternatives=None):
    return read_trade([{"text":text, "page":1,
                       "reading":{"alternate_readings":alternatives or []}}], name)


def test_rank_is_price_only_reversible_and_handles_equal_cost():
    left, right = read(LEFT, "Western Plant"), read(RIGHT)
    assert left["credit"] == "1000.00" and right["balance"] == "8500.00"
    assert all(link["excerpt"] in LEFT for link in left["sources"].values())
    result = compare_trade([left, right])
    assert result["winner"] == 0 and result["scores"] == ["100.00", "96.47"]
    assert result["gap"] == "300.00" and result["equipment_gap"] == "800.00"
    assert compare_trade([right, left])["winner"] == 1
    assert compare_trade([left, left])["winner"] is None
    assert not compare_trade([left, read(RIGHT.replace("52", "57"))])
    assert not compare_trade([left, read(RIGHT.replace("77555", "78888"))])
    assert not read(LEFT.replace("Trade -1","Trade 1"), "Western Plant")
    assert not read(LEFT.replace("1,000.00","1,001.00",1), "Western Plant")


@pytest.mark.parametrize("bad", [
    RIGHT.replace("1,500", "1,400"), RIGHT.replace("8,500","8,400",1),
    RIGHT.replace("x 1", "x 2"), RIGHT.replace("x 1", "x 0"),
    RIGHT.replace("$ (1,500.00)", "$ 1,500.00"), RIGHT+"\nBalance Due $7,000.00",
    RIGHT+"\nDown Payment (800.00)", RIGHT+"\nCAD", RIGHT+"\nTax extra",
    RIGHT+"\nTotal Trade Allowance $1,400.00", RIGHT+"\nTax $1.00",
    RIGHT.replace("Eastern Plant","Eastern Plant Two"), RIGHT+"\nEquipment Total $10,000.00",
])
def test_ambiguous_money_or_identity_does_not_rank(bad):
    assert read(bad) is None


def test_ocr_disagreements_are_visible_and_alternate_prices_block():
    conflict = {"primary_text":["8,500.00"], "alternate_text":"3,500.00"}
    assert read(RIGHT, alternatives=[conflict]) is None
    variants = [{"primary_text":["4"],"alternate_text":"1"}]
    assert read(RIGHT, alternatives=variants)["disagreements"] == [{"primary":"4","alternate":"1"}]


def numbered_scan(n):
    page = PdfReader(io.BytesIO(scan_bytes("Fixture scan"))).pages[0]
    writer = PdfWriter()
    p = writer.add_page(page)
    from pypdf.generic import DictionaryObject
    font = DictionaryObject({NameObject("/Type"):NameObject("/Font"),NameObject("/Subtype"):NameObject("/Type1"),
                             NameObject("/BaseFont"):NameObject("/Helvetica")})
    p[NameObject("/Resources")][NameObject("/Font")] = DictionaryObject({NameObject("/F1"):writer._add_object(font)})
    stream = DecodedStreamObject()
    stream.set_data(p.get_contents().get_data()+f"\nBT /F1 10 Tf 100 50 Td ({n}) Tj ET".encode())
    p[NameObject("/Contents")] = writer._add_object(stream)
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


def saved_pair(client, monkeypatch, tmp_path, texts):
    from saqr.integrations.documents import ocr

    def recognize(path, index, budget):
        text = {b"91": texts[0], b"92": texts[1]}[PdfReader(path).pages[index].extract_text().strip().encode()]
        rows = [{"text":s, "y":i, "cells":[{"text":s,"x":0,"y":i}]} for i,s in enumerate(text.splitlines())]
        return {"page":1,"text":text,"rows":rows,"reading":{"method":"local_ocr",
            "original_review_required":True, "version":3}}

    monkeypatch.setattr(ocr, "read_page", recognize)
    enable(client)
    key = "pair-11111111-2222-3333-4444-555555555555"
    case = client.post("/api/sourcing-tasks",json={"goal":"Compare two machines",
        "entry_capability":"comparison", "entry_intent":"specialist_task",
        "request_key":key+"-pdf-case"}).json()["id"]
    base = "/api/cases/"+case
    suppliers = [client.post(base+"/suppliers",json={"name":name}).json()["id"]
                 for name in ("Western Plant","Eastern Plant")]
    docs, analyses = [], []
    for i, supplier in enumerate(suppliers):
        content = numbered_scan(91+i)
        path = tmp_path / "test.pdf"
        path.write_bytes(content)
        assert extract_pages(path,"application/pdf")[0]["text"] == str(91+i)
        doc = client.post(base+"/documents",params={"agent":"commercial_intelligence",
            "capability":"comparison","supplier_id":supplier},
            files={"file":(f"quote-{i}.pdf",content,"application/pdf")}).json()
        assert doc["extraction_status"] == "extracted"
        docs.append(doc["id"])
    brief = client.get(base+"/working-brief").json()
    assert client.post(base+"/working-brief/inputs/finalize",json={"request_key":key+"-inputs",
        "expected_input_version":brief["input_version"],"expected_draft_version":brief["draft_version"],
        "document_ids":docs}).status_code == 200
    for i,doc in enumerate(docs):
        result = client.post(base+"/agents/commercial_intelligence/analyses",json={
            "capability":"comparison","supplier_id":suppliers[i],"document_id":doc,
            "method":"deterministic","request_key":f"{key}-{i}"})
        assert result.status_code == 201, result.text
        assert result.json()["body"]["source_reading_notice"]
        analyses.append(result.json()["id"])
    return key, case, base, suppliers, docs, analyses


@pytest.mark.parametrize("texts,basis,winner,field", [
    ((LEFT, RIGHT), "quoted_balance", 0, "$.trade_review.balance"),
    (("Western Plant\nScope: Industrial coating removal\nContract sum: USD 820",
      "Eastern Plant\nProject: Industrial coating removal\nTotal: USD 500\nSubtotal: USD 500\nTotal: USD 500"),
     "quoted_total", 1, "$.pdf_review.items"),
])
def test_numbered_scan_pair_checked_against_originals(client, monkeypatch, tmp_path, texts, basis, winner, field):
    key, case, base, suppliers, docs, analyses = saved_pair(client, monkeypatch, tmp_path, texts)
    url = base+"/agent-analyses/"+analyses[0]+"?paired_with="+analyses[1]
    result = client.get(url).json()
    assert result["comparison"]["basis"] == basis
    assert result["comparison"]["winner"] == winner
    assert result["saved"] is True
    assert result["pair"][1]["nlp_run"]["first_id"] == analyses[0]
    assert all(a["nlp_run"]["counts"]["readable"] == 1 for a in result["pair"])
    assert all("nlp_snapshot" not in a["body"] for a in client.get(base).json()["agent_analyses"])
    assert client.get(url).json() == result
    assert client.get(base+"/agent-analyses/"+analyses[1]+"?paired_with="+analyses[0]).status_code >= 400
    assert not client.get(base).json()["quotations"]
    db = client.app.state.database
    assert not db.fetch_all("SELECT * FROM outbox")
    from saqr.storage.database import read_json
    def stored():
        return db.fetch_all("SELECT body_json FROM agent_analyses WHERE case_id=? ORDER BY rowid",(case,))
    before = stored()
    assert len(before)==2
    assert read_json(before[1]["body_json"])["nlp_snapshot"]["comparison"] == result["comparison"]
    # A repeated request returns the existing result, even after closing the UI.
    assert client.post(base+"/agents/commercial_intelligence/analyses",json={
        "capability":"comparison","supplier_id":suppliers[1],"document_id":docs[1],
        "method":"deterministic","request_key":key+"-1"}).json()["id"] == analyses[1]
    assert stored() == before

    # Compare saved documents through a second request, without another upload
    # or granting a new brief. The two earlier records remain byte-for-byte intact.
    replay_ids = []
    for i, doc in enumerate(docs):
        response = client.post(base+"/agents/commercial_intelligence/analyses", json={
            "capability":"comparison", "supplier_id":suppliers[i], "document_id":doc,
            "method":"deterministic", "request_key":f"pair-22222222-2222-3333-4444-555555555555-{i}"})
        assert response.status_code == 201, response.text
        assert response.json()["body"]["pdf_pair"] is False
        replay_ids.append(response.json()["id"])
    repeated = client.get(base+"/agent-analyses/"+replay_ids[0]+"?paired_with="+replay_ids[1]).json()
    assert repeated["saved"] and repeated["comparison"] == result["comparison"]
    assert repeated["pair"][1]["nlp_run"]["first_id"] == replay_ids[0]
    assert len(stored()) == 4 and stored()[:2] == before
    assert client.get(url).json() == result
    assert client.get(base+"/agent-analyses/"+analyses[0]+"?paired_with="+replay_ids[1]).status_code >= 400
    assert not client.get(base).json()["quotations"] and not db.fetch_all("SELECT * FROM outbox")
    db.execute("UPDATE agent_analyses SET body_json=json_set(body_json, '$.nlp_snapshot.comparison.winner',9) WHERE id=?", (analyses[1],))
    assert client.get(url).status_code >= 400
    # Simulate an older pair. Opening it never fabricates a saved snapshot.
    db.execute("UPDATE agent_analyses SET body_json=json_remove(body_json, '$.nlp_snapshot') WHERE case_id=?", (case,))
    legacy = stored()
    replay = client.get(url).json()
    assert replay["comparison"] == result["comparison"] and not replay["saved"] and stored()==legacy
    db.execute("UPDATE agent_analyses SET body_json=json_set(body_json, ?,'1.00') WHERE id=?", (field,analyses[0]))
    assert client.get(url).status_code >= 400
