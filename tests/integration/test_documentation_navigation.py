"""Documentation links use exact saved files without publishing private runtime state."""

from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from saqr.api.app import create_app
from saqr.api.documentation import PUBLISHED_FILES, _published_file
from saqr.controls.identity import AuthSettings


ROOT = Path(__file__).parents[2]


def _reader(tmp_path, **overrides):
    return TestClient(create_app(
        database_path=tmp_path / "fixture.db", document_path=tmp_path / "documents",
        mailbox_path=tmp_path / "mailbox", web_path=ROOT / "web/src", **overrides,
    ))


def test_all_published_map_and_reader_targets_are_exact_read_only_files(tmp_path):
    with _reader(tmp_path) as client:
        for name, physical in PUBLISHED_FILES.items():
            response = client.get("/api/documentation/" + name)
            assert response.status_code == 200, name
            assert response.content == (ROOT / physical).read_bytes(), name
            assert response.headers["cache-control"] == "no-store"
        response = client.get("/course-map.html")
        assert response.status_code == 200
        assert response.content == (ROOT / "course-map.html").read_bytes()
        class MapLinks(HTMLParser):
            def __init__(self):
                super().__init__()
                self.targets = set()
            def handle_starttag(self, tag, attributes):
                for key, value in attributes:
                    if key in {"href", "src"} and value:
                        parsed = urlsplit(value)
                        if parsed.path and not parsed.scheme and not parsed.netloc:
                            self.targets.add(value)
        links = MapLinks()
        links.feed(response.text)
        assert links.targets
        for target in links.targets:
            url = urljoin("http://testserver/api/documentation/course-map.html", target)
            assert client.get(url).status_code == 200, target
        for name in ("review.css", "view.js", "column-resize.js", "assets/course-topic-icons-v1.png"):
            response = client.get("/docs/reviews/2026-10-22-combined-course-plan/" + name + "?v=test")
            assert response.status_code == 200, name
        assert client.get("/web/src/assets/fonts/Introduction-Inter.woff2").status_code == 200


def test_legacy_reader_urls_use_the_existing_static_tree(tmp_path):
    with _reader(tmp_path) as client:
        for filename in (
            "autonomous-market-research-and-supplier-sourcing-full.pdf",
            "harness-executive-control-nlp.pdf", "harness-executive-control-production.pdf",
            "harness-executive-control-capstone.pdf",
        ):
            response = client.get("/proposal-pdfs/" + filename)
            assert response.status_code == 200
            assert response.content == (ROOT / "web/src/ai-project/proposal-pdfs" / filename).read_bytes()
        for name in (
            "PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_7_2026-10-24.md",
            "COURSES/APPLIED_NLP/SYLLABUS/MAAI7601_Applied_Natural_Language_Processing_Fall_2026-27.pdf",
        ):
            response = client.get("/" + name)
            assert response.status_code == 200
            assert response.content == (ROOT / "web/src/ai-project" / name).read_bytes()


def test_private_unlisted_and_traversal_paths_are_not_served(tmp_path):
    with _reader(tmp_path) as client:
        for name in (".env", "var/saqr.db", "backend/.venv/pyvenv.cfg", "docs/history/", "docs/", "../.env", "docs/%2e%2e/%2e%2e/.env"):
            assert client.get("/api/documentation/" + name).status_code == 404, name
        assert client.get("/docs/history/instructions/AGENTS_2026-10-24.md").status_code == 404
        assert client.get("/proposal-pdfs/../.env").status_code == 404
        assert client.get("/PROJECTS/../../.env").status_code == 404


def test_published_file_cannot_be_replaced_with_a_symlink(tmp_path, monkeypatch):
    import saqr.api.documentation as documentation
    monkeypatch.setattr(documentation, "PUBLISHED_FILES", {"saved.md": "saved.md"})
    (tmp_path / "private.md").write_text("private")
    (tmp_path / "saved.md").symlink_to(tmp_path / "private.md")
    with pytest.raises(HTTPException) as error:
        _published_file(tmp_path, "saved.md")
    assert error.value.status_code == 404


def test_document_sources_require_identity_and_production_hides_api_schema(tmp_path):
    settings = AuthSettings(
        environment="production", mode="oidc", issuer="https://issuer.example",
        client_id="fixture", client_secret="fixture-secret",
        redirect_uri="https://saqr.example/api/auth/callback", cookie_secure=True,
    )
    with _reader(tmp_path, auth_settings=settings) as client:
        assert client.get("/api/documentation/course-map.html").status_code == 401
        assert client.get("/course-map.html").status_code == 401
        for path in ("/docs", "/redoc", "/openapi.json"):
            assert client.get(path).status_code == 404


def test_api_reference_links_open_the_working_schema_under_unchanged_csp(tmp_path):
    with _reader(tmp_path) as client:
        schema = client.get("/openapi.json").json()
        for path in ("/docs", "/docs/", "/redoc", "/redoc/"):
            response = client.get(path)
            assert response.status_code == 200
            assert response.json() == schema
            assert "script-src 'self';" in response.headers["content-security-policy"]
