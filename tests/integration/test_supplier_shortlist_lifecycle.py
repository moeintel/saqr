"""End-to-end, fictional inputs only. No service, source, model or live workspace."""
from contextlib import closing
from datetime import UTC, datetime, timedelta
from pathlib import Path
import shutil
import sqlite3

import pytest

from saqr.domain import validity
from saqr.language.matching.supplier_evidence import assessment
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.storage.supplier_evidence_links import review_source
from saqr.workflows.case_flow import CaseFlow
from test_supplier_evidence_links import example, passage, review, qualify
from test_supplier_evidence_consistency import WARRANTY


@pytest.mark.parametrize("purpose,age,usable", [
    ("portfolio", 180, True), ("portfolio", 181, False), ("warranty", 30, True),
    ("warranty", 31, False), ("warranty", -1, False), ("warranty", None, False),
    ("warranty", "malformed", False), ("licensed portfolio", 45, False),
])
def test_observation_boundary(purpose, age, usable):
    now = datetime(2026, 12, 16, tzinfo=UTC)
    stamp = (now - timedelta(days=age)).isoformat() if isinstance(age, int) else age
    item = dict(observed_at=stamp, evidence_status="supported", passage="Vendor")
    assert (assessment(item, purpose, as_of=now)["status"] == "usable") is usable


def test_expiry_requires_recheck_without_a_write(repository, monkeypatch):
    cid, sid = example(repository)
    eid = passage(repository, cid, sid, stamp=(datetime.now(UTC)-timedelta(days=29)).isoformat())
    review_source(repository, cid, review(repository, cid, sid, eid))
    assert qualify(repository, cid)["qualification_status"] == "qualified"
    before = repository.require_supplier(cid, sid)
    class Later(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.now(tz) + timedelta(days=2)
    monkeypatch.setattr(validity, "datetime", Later)
    assert repository.get_case_view(cid)["qualifications"][0]["is_stale"]
    assert repository.require_supplier(cid, sid) == before
    assert qualify(repository, cid)["qualification_status"] == "unknown"


def test_confirmed_passage_route_is_strict_and_idempotent(client):
    repo = client.app.state.repository
    cid, sid = example(repo)
    eid = passage(repo, cid, sid)
    body = review(repo, cid, sid, eid).model_dump(mode="json")
    url = f"/api/cases/{cid}/evidence"
    for field in ("reviewer", "qualification_status", "source_family", "observed_at"):
        assert client.post(url, json={**body,field:"invented"}).status_code == 422
    first = client.post(url,json=body)
    assert first.status_code == 201, first.text
    result = first.json()
    assert not result["replayed"]
    assert client.post(url,json=body).json() == dict(result,replayed=True)
    assert not repo.get_case_view(cid)["qualifications"]
    assert len(repo.evidence(cid)) == 2
    assert not repo.database.fetch_all("SELECT * FROM model_calls")


def test_another_source_cannot_resolve_a_conflicting_lead(repository):
    cid, sid = example(repository)
    a = passage(repository, cid, sid)
    b = passage(repository, cid, sid, "Fictional Chairs offers 2 years.", name="terms2")
    with pytest.raises(ValueError, match="selected open lead"):
        review_source(repository,cid,review(repository,cid,sid,a,lead_evidence_id=b))
    assert len(repository.evidence(cid)) == 2


def test_no_duplicate_entry_for_existing_exact_fact(repository):
    cid, sid = example(repository)
    source = passage(repository, cid, sid)
    item = repository.evidence(cid)[0]
    fact = repository.add_evidence(cid, {
        **{k:item[k] for k in ("supplier_id","claim_key","observed_at","source_uri","source_label","passage")},
        "scope":"company","evidence_status":"supported","claim_type":"capability",
        "value":{"subject_kind":"company","subject_ref":sid,"value":3}})
    request = review(repository,cid,sid,source,existing_fact_id=fact,fact=None)
    assert review_source(repository,cid,request)["id"] == fact
    assert review_source(repository,cid,request)["replayed"]
    assert qualify(repository,cid)["qualification_status"] == "qualified"
    assert len(repository.evidence(cid)) == 2


def test_rejected_access_at_commit_rolls_back_fact_and_link(repository,monkeypatch):
    cid,sid = example(repository)
    eid = passage(repository,cid,sid)
    request = review(repository,cid,sid,eid)
    original = repository.require_result_publication
    def guard(case_id, con):
        original(case_id,con)
        if con.execute("SELECT 1 FROM supplier_evidence_links WHERE fact_evidence_id IS NOT NULL").fetchone():
            raise PermissionError("withdrawn")
    monkeypatch.setattr(repository,"require_result_publication",guard)
    with pytest.raises(PermissionError,match="withdrawn"):
        review_source(repository,cid,request)
    assert len(repository.evidence(cid)) == 1
    assert not repository.database.fetch_all("SELECT * FROM supplier_evidence_links WHERE fact_evidence_id IS NOT NULL")


def test_wrong_case_is_inaccessible_even_on_retry(repository):
    cid, sid = example(repository)
    eid = passage(repository,cid,sid)
    request = review(repository,cid,sid,eid)
    review_source(repository,cid,request)
    with pytest.raises((KeyError,PermissionError)):
        review_source(repository.scoped(set()),cid,request)


@pytest.mark.parametrize("text,quantity,ok",[
    ("200 units in 8 days.",200,True),
    ("500 units in 8 days.",200,False),
    ("200 units in 12 days or 500 units in 8 days.",200,False),
    ("200 units in 8 weeks.",200,False),
    ("200 units in 8 days.",500,False),
])
def test_lead_time_for_exact_quantity(repository,text,quantity,ok):
    rule = dict(key="lead_time_days", label="Delivery", mandatory=True,
                value_type="number",operator="lte",value=10,unit="days")
    cid, sid = example(repository,rule)
    repository.revise_requirements(cid,[rule,dict(key="quantity",label="Order size",mandatory=True,
        value_type="number",operator="equals",value=200,unit="units")],[],"Confirm order quantity",1)
    quote_source = repository.add_evidence(cid,dict(supplier_id=sid,claim_key="quotation",claim_type="terms",
        source_label="Fictional offer",evidence_status="supplier_stated",value={},passage="200 units."))
    qid,_ = repository.add_quotation(cid,dict(supplier_id=sid,currency="AED",quantity=200,source_evidence_id=quote_source))
    source = repository.add_evidence(cid,dict(supplier_id=sid,claim_key="delivery_reply",claim_type="terms",
        source_label="Fictional reply",evidence_status="supplier_stated",value=text,passage=text,
        observed_at=datetime.now(UTC).isoformat(),scope="offer:"+qid))
    request = review(repository,cid,sid,source,claim_key="lead_time_days",lead_evidence_id=None,requirement_version=2,
        fact=dict(value=8,unit="day",subject_kind="offer",subject_ref=qid,applies_to_quantity=quantity))
    if ok:
        review_source(repository,cid,request)
        assert qualify(repository,cid)["qualification_status"]=="qualified"
        result = CaseFlow(repository).compare_case(cid)
        assert result["completion"]["qualified_supplier_count"]==1
        assert result["completion"]["comparable_offer_count"]==0
    else:
        with pytest.raises(ValueError):
            review_source(repository,cid,request)
        assert qualify(repository,cid)["qualification_status"]=="unknown"


def test_synthetic_048_upgrade_and_recovery(tmp_path):
    migrations = Path(__file__).parents[2]/"backend"/"migrations"
    old = tmp_path/"previous"
    old.mkdir()
    for file in migrations.glob("*.sql"):
        if file.name < "049":
            shutil.copyfile(file,old/file.name)
    db = Database(tmp_path/"previous.sqlite",old)
    db.migrate()
    repo = CaseRepository(db)
    cid,sid = example(repo)
    snapshot = tmp_path/"snapshot.sqlite"
    with closing(db.connect()) as source, closing(sqlite3.connect(snapshot)) as backup:
        source.backup(backup)
    fresh = Database(db.path)
    fresh.migrate()
    fresh.migrate()
    entered = CaseRepository(fresh)
    before = entered.require_case(cid)
    assert not entered.database.fetch_all("SELECT * FROM supplier_evidence_links")
    eid = passage(entered,cid,sid)
    review_source(entered,cid,review(entered,cid,sid,eid))
    assert qualify(entered,cid)["qualification_status"]=="qualified"
    restored = Database(tmp_path/"restored.sqlite",old)
    with closing(sqlite3.connect(snapshot)) as backup, closing(restored.connect()) as out:
        backup.backup(out)
        assert out.execute("PRAGMA integrity_check").fetchone()[0]=="ok"
        assert not out.execute("PRAGMA foreign_key_check").fetchall()
        assert not out.execute("SELECT 1 FROM sqlite_master WHERE name='supplier_evidence_links'").fetchone()
    restored.migrate()
    assert CaseRepository(restored).require_case(cid)==before
    assert CaseRepository(restored).require_supplier(cid,sid)["name"]=="Fictional Chairs"
    assert not restored.fetch_all("SELECT * FROM evidence")
