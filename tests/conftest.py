from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from saqr.api.app import create_app
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository


@pytest.fixture
def app_paths(tmp_path: Path) -> dict[str, Path]:
    return {
        "database": tmp_path / "saqr.db",
        "documents": tmp_path / "documents",
        "mailbox": tmp_path / "mailbox",
        "web": tmp_path / "missing-web",
    }


@pytest.fixture
def client(app_paths: dict[str, Path]) -> TestClient:
    app = create_app(
        database_path=app_paths["database"],
        document_path=app_paths["documents"],
        mailbox_path=app_paths["mailbox"],
        web_path=app_paths["web"],
    )
    return TestClient(app)


@pytest.fixture
def repository(app_paths: dict[str, Path]) -> CaseRepository:
    database = Database(app_paths["database"])
    database.migrate()
    return CaseRepository(database)


def create_case(repository: CaseRepository, *, title: str = "Test sourcing case") -> str:
    return repository.create_case(
        title=title,
        description="Source a test item using controlled development data.",
        category="test-category",
        jurisdiction="UAE",
        language="en",
        mandate={
            "allowed_actions": ["sandbox_send", "clarify_terms", "follow_up", "request_revision"],
            "max_follow_ups": 2,
            "max_negotiation_rounds": 2,
            "purchase_authority": False,
        },
        completion={"minimum_comparable_quotes": 1},
        requirements=[
            {
                "key": "lead_time_days",
                "label": "Maximum delivery time",
                "value": 10,
                "mandatory": True,
                "operator": "lte",
                "unit": "days",
            }
        ],
        unresolved=[],
        data_label="development_fixture",
    )


@pytest.fixture(autouse=True)
def offline_network_guard(monkeypatch):
    """The isolated validation must never reach live providers or suppliers."""
    import socket
    def blocked(*args, **kwargs):
        raise AssertionError("Live network is disabled in isolated tests")
    monkeypatch.setattr(socket.socket, 'connect', blocked)
    for key in ('SAQR_MODEL_BASE_URL','SAQR_MODEL_API_KEY','SAQR_MODEL_ID','TAVILY_API_KEY'):
        monkeypatch.delenv(key, raising=False)
