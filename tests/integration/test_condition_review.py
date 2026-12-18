"""Only synthetic labels and scanned PDF fixtures in an isolated case."""
import sqlite3
import pytest
from test_trade_in_quotes import saved_pair
from saqr.workflows.condition_review import evaluate, measures, Matches

CLAUSE = "Delivery within 14 days."
SCOPE = "Scope: Industrial coating removal"


def match(prediction, unit=None, **kwargs):
    return dict(prediction=prediction, match=unit, reason="Reviewed scope and deadline",
                citation_correct=True, false_critical_claim=False) | kwargs


def test_review_lifecycle(client, monkeypatch, tmp_path):
    _, case, base, _, _, ids = saved_pair(client, monkeypatch, tmp_path, (
        f"Western Plant\n{SCOPE}\nContract sum: USD 820\n{CLAUSE}",
        f"Eastern Plant\n{SCOPE}\nTotal: USD 500\nWarranty for one year."))
    api = base+"/quote-condition-reviews"
    url = api+f"?first={ids[0]}&second={ids[1]}"
    report = base+"/agent-analyses/"+ids[0]+"?paired_with="+ids[1]
    original = client.get(report).json()
    version = client.get(report+"&pack_version=open").json()["pack_version"]
    db = client.app.state.database
    first = client.get(url)
    assert first.status_code == 200, first.text
    data = first.json()
    assert data["stage"] == "new" and "predictions" not in data
    assert not db.fetch_one("SELECT * FROM quote_condition_reviews")
    units = [{"affected_term":"coating", "condition":{"kind":kind, "text":clause,
              "source":{"page":1,"excerpt":clause}}}
             for kind,clause in [("delivery",CLAUSE),("other","Warranty for one year.")]]
    sheets = [{"guide":"saqr-conditions-v1", "reviewer":person, "sha256":d["sha256"],
               "independent":True, "complete":True, "empty_reviewed":False, "units":[units[i]]}
              for person in ("Fixture alpha","Fixture beta") for i,d in enumerate(data["documents"])]
    sheets[3] = dict(sheets[3], units=[], empty_reviewed=True)

    def submit(step, *, bad=False, **override):
        nonlocal data
        response = client.post(api, json={k:data[k] for k in ("binding","version","first","second")}
                               | {"step":step} | override)
        if bad:
            assert response.status_code in (400,409,422), response.text
        else:
            assert response.status_code == 201, response.text
            data = response.json()
            assert client.get(url).json() == data

    labels = dict(action="labels", sheets=sheets, replace=False, permission_confirmed=True)
    for broken in ({"reviewer":" FIXTURE  beta "},{"independent":False},{"complete":False},
                   {"units":[]},{"sha256":"f"*64},{"units":[units[1]]},{"units":units[:1]*2}):
        submit(dict(labels,sheets=[dict(sheets[0],**broken),*sheets[1:]]),bad=True)
    submit(dict(labels,permission_confirmed=False),bad=True)
    submit(labels,bad=True,binding="f"*64)
    submit(labels)
    submit(labels,bad=True,version=0)
    assert "predictions" not in data and len(data["proposals"])==2
    assert "Fixture alpha" not in client.get(report).text
    score = dict(action="score", reviewer="Fixture judge", judgments=[], complete=True)
    submit(score,bad=True)
    decisions = [{"unit":u["unit"],"keep":True} for u in data["proposals"]]
    resolution = dict(action="reference", adjudicator="Fixture arbiter", complete=True,
                      reason="Verified the warranty separately", decisions=decisions)
    submit(dict(resolution,decisions=decisions[:1]),bad=True)
    submit(resolution)
    assert data["stage"] == "reference" and len(data["predictions"]) == 1, data["predictions"]
    submit(score,bad=True)
    judgments = [match("0:0", decisions[0]["unit"])]
    submit(dict(score,action="progress",complete=False,judgments=judgments))
    assert data["stage"] == "matching" and not data["scores"]
    submit(dict(score,judgments=judgments))
    assert data["scores"]["combined"] == measures(1,0,1)
    assert data["scores"]["errors"][0]["kind"]=="Missed"
    scored = client.get(report).json()
    assert scored.pop("condition_review")["scores"]["combined"]["f1"] == pytest.approx(2/3)
    assert scored == original and "Fixture judge" not in client.get(report).text
    warm = client.get(report+"&pack_version="+version).json()
    assert warm["unchanged"] and warm["condition_review"]["scores"]["combined"] == measures(1,0,1)
    assert "pair" not in warm and "Fixture judge" not in str(warm)
    assert not client.get(base).json()["quotations"] and not db.fetch_all("SELECT * FROM outbox")
    submit(labels,bad=True)
    submit(dict(labels,replace=True))
    assert data["history"][0]["counts"] == measures(1,0,1)
    assert "predictions" not in data
    for sql in ("DELETE FROM quote_condition_reviews", "UPDATE quote_condition_reviews SET version=500"):
        with pytest.raises(sqlite3.IntegrityError), db.transaction() as conn:
            conn.execute(sql)
    assert len(db.fetch_all("SELECT * FROM quote_condition_reviews"))==5
    with db.transaction() as conn:
        conn.execute("UPDATE case_access SET access_level='view' WHERE case_id=?", (case,))
    assert client.get(url).status_code == 403


def test_citation_and_empty_reference():
    gold = [{"unit":"a"*64,"side":0, "affected_term":"installation",
             "condition":{"source":{"page":1,"excerpt":CLAUSE}}}]
    candidates = [{"prediction":f"{i}:{n}", "side":i, "condition":gold[0]["condition"]}
                  for i,n in ((0,0),(0,1),(1,0))]
    pages = [{1:CLAUSE},{1:CLAUSE}]

    def check(rows):
        return evaluate(gold,candidates,Matches(action="score",reviewer="Test scorer",
                                                 judgments=rows,complete=True),pages)
    a,b,c = match("0:0","a"*64), match("0:1"), match("1:0")
    for row in (dict(b,match="a"*64),a,dict(c,match="a"*64),dict(b,match="b"*64)):
        with pytest.raises(ValueError):
            check([a,row,c])
    scores=check([dict(a,citation_correct=False),b,dict(c,false_critical_claim=True)])
    assert scores["combined"] == measures(1,2,0)
    assert scores["suppliers"][1] == measures(0,1,0)
    assert scores["critical_false"] == scores["citation_errors"] == scores["empty_reference_claims"] == 1
    assert measures(0,1,0)["f1"] is None and measures(0,0,1)["f1"] == 0
    assert all(measures(0,0,0)[k] is None for k in ("precision","recall","f1"))
    assert check([dict(a,match=None),b,c])["combined"] == measures(0,3,1)
    pages[0]={}
    with pytest.raises(ValueError,match="citation"):
        check([a,b,c])
