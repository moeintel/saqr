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
    return TestClient(app, headers={"X-Saqr-Money-Contract":"decimal-v1"})


@pytest.fixture
def repository(app_paths: dict[str, Path]) -> CaseRepository:
    database = Database(app_paths["database"])
    database.migrate()
    return CaseRepository(database)


@pytest.fixture
def legacy_repository(app_paths, tmp_path):
    """Seed original role rows under 034, then call migrate before exercising new code."""
    import shutil
    database = Database(app_paths['database'])
    migrations = database.migrations_path
    legacy = tmp_path / 'migrations-through-034'
    legacy.mkdir()
    for source in migrations.glob('*.sql'):
        if source.name < '035': shutil.copyfile(source, legacy / source.name)
    database.migrations_path = legacy
    database.migrate()
    database.migrations_path = migrations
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


def legacy_model_request(request):
    """Exact old wire vocabulary for frozen provider code; no current admission."""
    from types import SimpleNamespace
    return SimpleNamespace(**{**vars(request), 'agent': request.capability})


def before_four_role(path):
    """Retained approved baseline bytes for dated historical assertions only."""
    import base64, gzip, hashlib, json
    pack = json.loads(gzip.decompress((Path(__file__).parents[1] / 'docs/history/governance/four-role-refactor/PREDECESSORS.json.gz').read_bytes()))
    assert pack['baseline'] == 'd8aa46be20121ee4bb60ad4e795f6abf37bac728'
    item = pack['files'][path]; data = base64.b64decode(item['base64'])
    assert hashlib.sha256(data).hexdigest() == item['sha256']
    return data


def market_feed_record(**changes):
    value = dict(record_id='catalogue-1',record_type='catalogue_price',supplier_name='Fictional supplier',
        product_identity='CAT-001',product_name='Widget',specifications={'material':'steel'},unit='units',
        quantity='10',currency='AED',unit_price='0.10000000000000001',source_date='2026-11-01',
        valid_until='2099-12-31T23:59:59+00:00',price_excerpt='Price AED 0.10000000000000001 per units.',
        tax_basis='Tax included',delivery='Delivery included',payment='Payment invoice',scope='Scope domestic',
        timing='Timing 30 days')
    value.update(changes)
    return value
