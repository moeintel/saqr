from fastapi.testclient import TestClient


def test_approved_p4_category_is_the_default_operating_scope(
    client: TestClient,
) -> None:
    runtime = client.get("/api/runtime-status")
    authority = client.get("/api/authority-template")

    assert runtime.status_code == 200
    assert runtime.json()["validated_scope"] == {
        "category": "event photography services",
        "jurisdiction": "Abu Dhabi, UAE",
        "language": "en",
    }
    assert runtime.json()["external_actions"] == "disabled"

    assert authority.status_code == 200
    assert authority.json()["operating_scope"] == {
        "category": "event photography services",
        "jurisdiction": "Abu Dhabi, UAE",
        "language": "en",
        "mailbox": "filesystem sandbox",
        "external_actions": False,
    }
