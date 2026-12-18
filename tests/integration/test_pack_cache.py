"""Read-only acceleration never gives cached material authority over a changed source."""
from pathlib import Path

import pytest

from saqr.workflows import pack_cache, quote_results
from test_trade_in_quotes import LEFT, RIGHT, saved_pair


@pytest.fixture()
def opened(client, monkeypatch, tmp_path):
    _, case, base, _, docs, ids = saved_pair(client, monkeypatch, tmp_path, (LEFT, RIGHT))
    url = base+"/agent-analyses/"+ids[0]+"?paired_with="+ids[1]
    db = client.app.state.database
    original = db.fetch_all("SELECT * FROM agent_analyses WHERE case_id=? ORDER BY id", (case,))
    counts = {"comparisons":0, "reads":0}
    compare = quote_results.compare_readings
    from saqr.integrations.documents import ocr
    read = ocr.read_page

    def counting(*args):
        counts["comparisons"] += 1
        return compare(*args)

    def scan(*args, **kwargs):
        counts["reads"] += 1
        return read(*args, **kwargs)

    monkeypatch.setattr(quote_results, "compare_readings", counting)
    monkeypatch.setattr(ocr, "read_page", scan)
    response = client.get(url+"&pack_version=open")
    assert response.status_code == 200, response.text
    first = response.json()
    stamp = first.pop("pack_version")
    assert len(stamp) == 64 and first["saved"]
    assert counts == {"comparisons":1, "reads":0}
    yield db, case, docs, ids, url, stamp, counts, first
    assert db.fetch_all("SELECT * FROM agent_analyses WHERE case_id=? ORDER BY id", (case,)) == original
    assert not db.fetch_all("SELECT * FROM outbox")


def test_switch_reopen_and_expiry(client, opened, monkeypatch):
    db, case, docs, ids, url, stamp, counts, saved = opened
    for _ in range(5):
        assert client.get(url+"&pack_version="+stamp).json() == {"unchanged":True, "pack_version":stamp}
    assert client.get(url+"&pack_version=unknown").json() == {"unchanged":False}
    assert client.get(url).json() == saved
    assert counts == {"comparisons":1, "reads":0}
    # Expiry changes at the clock boundary even without an edit.
    monkeypatch.setattr(pack_cache, "quotation_validity", lambda offer: {"status":"expired"})
    assert client.get(url+"&pack_version="+stamp).json() == {"unchanged":False}


def test_original_replacement_and_revocation(client, opened):
    db, case, docs, ids, url, stamp, counts, saved = opened
    path = Path(db.fetch_one("SELECT storage_path FROM documents WHERE id=?", (docs[0],))["storage_path"])
    raw = path.read_bytes()
    path.write_bytes(bytes([raw[0]^1])+raw[1:])
    assert client.get(url+"&pack_version="+stamp).status_code == 409
    assert client.get(url).status_code == 409
    path.write_bytes(raw)
    assert client.get(url).json() == saved
    db.execute("DELETE FROM case_access WHERE case_id=?", (case,))
    assert client.get(url+"&pack_version="+stamp).status_code == 403
    assert client.get(url).status_code == 403


def test_page_tamper_stops_before_display(client, opened):
    db, case, docs, ids, url, stamp, counts, saved = opened
    db.execute("UPDATE documents SET pages_json=json_set(pages_json, '$[0].text','changed') WHERE id=?", (docs[1],))
    # Native context marks the entire case stale before any OCR is allowed.
    assert client.get(url+"&pack_version="+stamp).status_code == 409
    assert client.get(url).status_code == 409
    assert counts["reads"] == 0


def test_reader_revision_forces_full_verification(client, opened, monkeypatch):
    db, case, docs, ids, url, stamp, counts, saved = opened
    monkeypatch.setattr(pack_cache, "READER", "changed")
    assert client.get(url+"&pack_version="+stamp).json() == {"unchanged":False}
    assert client.get(url).json() == saved
    assert counts == {"reads":2,"comparisons":2}
    db.execute("UPDATE working_briefs SET control_state='paused' WHERE case_id=?", (case,))
    assert client.get(url).status_code == 409
