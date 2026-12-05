"""Documentation links use exact saved files without publishing private runtime state."""

from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
import posixpath
import re
from unicodedata import normalize
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from pypdf import PdfReader

from saqr.api.app import create_app
from saqr.api.documentation import PUBLISHED_FILES, _published_file
from saqr.controls.identity import AuthSettings


PROPOSAL_READER_URL = "/api/documentation/docs/reference/fall-2026/saqr-fall-2026-final.pdf"
ROOT = Path(__file__).parents[2]


def test_v29_native_reader_links_and_pdf_publish_exact_files(tmp_path):
    reader = json.loads((ROOT / "web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_9_2026-10-26.json").read_text())
    class Targets(HTMLParser):
        def __init__(self):
            super().__init__()
            self.paths = set()
        def handle_starttag(self, tag, attributes):
            for key, value in attributes:
                if key in {"href", "src"} and value:
                    url = urlsplit(value)
                    if url.path and not url.scheme and not url.netloc:
                        self.paths.add(url.path)
    targets = Targets()
    targets.feed("".join(reader["pages"]))
    assert len(reader["pages"]) == 50
    assert len(targets.paths) > 20
    record = json.loads((ROOT / "docs/exports/reference-v2.9/EXPORT.json").read_text())
    pdf_url = "/src/ai-project/proposal-pdfs/reference-v2.9/" + Path(record["pdf"]).name
    with _reader(tmp_path) as client:
        for path in targets.paths:
            assert client.get(path).status_code == 200, path
        response = client.get(pdf_url)
        assert response.status_code == 200
        assert response.content == (ROOT / record["pdf"]).read_bytes()
        assert client.get("/api/documentation/" + record["source_lock"]).status_code == 200


def _reader(tmp_path, **overrides):
    return TestClient(create_app(
        database_path=tmp_path / "fixture.db", document_path=tmp_path / "documents",
        mailbox_path=tmp_path / "mailbox", web_path=ROOT / "web/src", **overrides,
    ))


def test_assignment_three_reader_exposes_pack_files_without_the_source_archive(tmp_path):
    prefix = '/api/documentation/docs/assessments/ai_in_production/assignment-3/'
    with _reader(tmp_path) as client:
        index = client.get(prefix + 'index.html')
        assert index.status_code == 200
        assert 'Proposal-to-implementation matrix' in index.text
        assert client.get(prefix + '04-traceability.html').status_code == 200
        assert client.get(prefix + 'evidence/photography.json').json()['revisions'][-1]['total_aed'] == '5775.00'
        assert client.get(prefix + 'evidence/saqr-photography-demo.mp4', headers={'Range': 'bytes=0-31'}).status_code == 206
        assert client.get(prefix + 'saqr-496d1691.bundle').status_code == 404


def test_final_proposal_reader_serves_the_locked_pdf_and_all_annex_pages(tmp_path):
    lock_path = "docs/governance/fall-2026-final/SOURCE_LOCK.json"
    with _reader(tmp_path) as client:
        lock = client.get("/api/documentation/" + lock_path).json()
        assert PROPOSAL_READER_URL == "/api/documentation/" + lock["canonicalPath"]
        response = client.get(PROPOSAL_READER_URL)
        assert response.status_code == 200
        assert sha256(response.content).hexdigest() == lock["canonicalSha256"]
        pdf = PdfReader(BytesIO(response.content))
        annex = lock["architectureAnnex"]
        assert len(pdf.pages) == lock["pages"] == 19
        pages = [" ".join(normalize("NFKC", page.extract_text()).split()) for page in pdf.pages]
        assert "two fictional R6 Scholar research robot arms" in pages[4]
        assert "R6 Scholar robot-arm sourcing and supplier evidence for Abu Dhabi" in pages[8]
        assert all("photograph" not in text.casefold() for text in pages)
        assert all(arm in pages[8] for arm in ("BM25", "Hybrid search", "TinyBERT", "MiniLM"))
        assert all(f"A–{folio} / A–7" in pages[11 + folio] for folio in range(1, 8))
        assert "Source two R6 Scholar arms in Abu Dhabi." in pages[15]
        assert "40 episodes: 12 development, eight validation and 20 held out" in pages[9]
        predecessor = lock["predecessor"]
        prior_pdf = (ROOT / predecessor["pdf"]).read_bytes()
        prior_lock = json.loads((ROOT / predecessor["sourceLock"]).read_bytes())
        assert sha256(prior_pdf).hexdigest() == predecessor["sha256"] == prior_lock["canonicalSha256"]
        assert "Requirements and design choices" in pdf.pages[annex["firstPhysicalPage"] - 1].extract_text()
        assert "What passed and what still needs GPU access" in pdf.pages[annex["lastPhysicalPage"] - 1].extract_text()
        assert response.headers["x-frame-options"] == "DENY"
        assert "frame-ancestors 'none';" in response.headers["content-security-policy"]
        partial = client.get(PROPOSAL_READER_URL, headers={"Range": "bytes=0-4"})
        assert partial.status_code == 206 and partial.content == b"%PDF-"
        assert partial.headers["x-frame-options"] == "DENY"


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
        denied = client.get(PROPOSAL_READER_URL)
        assert denied.status_code == 401
        assert client.get('/api/documentation/docs/reference/fall-2026-successor-v0.10/saqr-fall-2026-v0.10-architecture-r1.pdf').status_code == 401
        assert denied.headers["x-frame-options"] == "DENY"
        assert client.get("/api/documentation/course-map.html").status_code == 401
        assert client.get("/api/documentation/docs/history/governance/implementation/core-truthfulness-2026-10-28/REPORT.md").status_code == 401
        assert client.get("/course-map.html").status_code == 401
        for path in ("/docs", "/redoc", "/openapi.json"):
            assert client.get(path).status_code == 404


@pytest.mark.parametrize("tree", ["src", "dist"])
def test_current_report_links_publish_exact_files_without_opening_checkpoint_trees(tmp_path, tree):
    targets = {}
    for source in ("docs/architecture.md", "docs/implementation-status.md", "docs/runbook.md"):
        for href in re.findall(r"\]\(([^)]+)\)", (ROOT / source).read_text()):
            parsed = urlsplit(href)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            name = posixpath.normpath(str(Path(source).parent / parsed.path))
            if "/governance/implementation/" in name and (
                Path(name).name in {"REPORT.md", "SCOPE.md"} or name.endswith(".json")
            ):
                targets[name] = (ROOT / name).read_bytes()
    assert len(targets) >= 15
    app = create_app(database_path=tmp_path / "fixture.db", document_path=tmp_path / "documents",
                     mailbox_path=tmp_path / "mailbox", web_path=ROOT / "web" / tree)
    with TestClient(app) as client:
        for name, expected in targets.items():
            for prefix in ("/", "/api/documentation/"):
                response = client.get(prefix + name)
                assert response.status_code == 200, name
                assert response.content == expected, name
        for name in (
            "docs/history/governance/implementation/specialist-entry-actions-2026-10-28/before/web/src/app.js",
            "docs/history/governance/implementation/core-truthfulness-2026-10-28/phase-2-documentation/before/docs/architecture.md",
            "docs/history/governance/implementation/specialist-entry-actions-2026-10-28/CHANGE.patch",
            "docs/history/governance/implementation/specialist-entry-actions-2026-10-28/",
            "var/saqr.db", "var/model-usage-receipts/",
        ):
            assert client.get("/api/documentation/" + name).status_code == 404, name


def test_native_course_map_opens_without_a_session_and_preserves_source_records(tmp_path):
    settings = AuthSettings(
        environment="production", mode="oidc", issuer="https://issuer.example",
        client_id="fixture", client_secret="fixture-secret",
        redirect_uri="https://saqr.example/api/auth/callback", cookie_secure=True,
    )
    with _reader(tmp_path, auth_settings=settings) as client:
        response = client.get("/src/ai-project/assets/course-map/content.json")
        assert response.status_code == 200
        bundle = response.json()
        assert bundle["html"] == (ROOT / "course-map.html").read_text()
        edition = ROOT / "docs/reviews/2026-10-22-combined-course-plan"
        assert bundle["css"] == (edition / "review.css").read_text()
        record = json.loads((ROOT / "docs/course-map/2026-10-24/map.json").read_text())
        assert bundle["topicIds"] == [row["id"] for row in record["rows"]]
        assert len(bundle["topicIds"]) == 98
        image = client.get("/src/ai-project/assets/course-map/topic-icons.png")
        assert image.status_code == 200
        assert image.content == (edition / "assets/course-topic-icons-v1.png").read_bytes()
        assert client.get("/web/src/assets/fonts/Introduction-Inter.woff2").status_code == 200
        # Publishing this static course view does not expose workspace or source APIs.
        for path in ("/api/cases", "/api/settings", "/api/documentation/docs/course-map/2026-10-24/map.json"):
            assert client.get(path).status_code == 401


def test_api_reference_links_open_the_working_schema_under_unchanged_csp(tmp_path):
    with _reader(tmp_path) as client:
        schema = client.get("/openapi.json").json()
        for path in ("/docs", "/docs/", "/redoc", "/redoc/"):
            response = client.get(path)
            assert response.status_code == 200
            assert response.json() == schema
            assert "script-src 'self';" in response.headers["content-security-policy"]


def test_duplicate_asset_urls_keep_exact_bytes_and_static_http_semantics(tmp_path):
    aliases = {name: target for name, target in PUBLISHED_FILES.items()
               if name.startswith("web/src/") and name != target}
    assert aliases
    with _reader(tmp_path) as client:
        for name, target in aliases.items():
            original = ROOT / target
            assert not original.is_symlink()
            assert (ROOT / name).is_symlink()
            assert (ROOT / name).read_bytes() == original.read_bytes()
            paths = [name.removeprefix("web"), "/" + name]
            if name.startswith("web/src/ai-project/proposal-pdfs/"):
                paths.append(name.removeprefix("web/src/ai-project"))
            if name.startswith("web/src/assets/"):
                paths.append(name.removeprefix("web/src"))
            for path in paths:
                response = client.get(path)
                assert response.status_code == 200, path
                assert response.content == original.read_bytes(), path
            path = paths[0]
            head = client.head(path)
            assert head.status_code == 200 and not head.content
            assert int(head.headers["content-length"]) == original.stat().st_size
            assert client.get(path, headers={"If-None-Match": head.headers["etag"]}).status_code == 304
            assert client.get(path, headers={"If-Modified-Since": head.headers["last-modified"]}).status_code == 304
            partial = client.get(path, headers={"Range": "bytes=0-15"})
            assert partial.status_code == 206
            assert partial.content == original.read_bytes()[:16]
            assert partial.headers["content-range"] == f"bytes 0-15/{original.stat().st_size}"


@pytest.mark.parametrize("tree", ["src", "dist"])
def test_asset_aliases_use_only_allowlisted_regular_originals(tmp_path, monkeypatch, tree):
    from fastapi import FastAPI
    from fastapi.staticfiles import StaticFiles
    import saqr.api.documentation as documentation
    root = tmp_path / "repository"
    original = root / "docs/export.pdf"
    original.parent.mkdir(parents=True)
    original.write_bytes(b"%PDF-preserved-original")
    web = root / "web" / tree
    web.mkdir(parents=True)
    (web / "export.pdf").symlink_to("../../docs/export.pdf")
    private = root / "private.pdf"
    private.write_bytes(b"private")
    (web / "unlisted.pdf").symlink_to(private)
    monkeypatch.setattr(documentation, "PUBLISHED_FILES", {"web/src/export.pdf": "docs/export.pdf"})
    app = FastAPI()
    files = StaticFiles(directory=web)
    documentation.install_documentation_routes(app, root, web, api_reference=False, static_files=files)
    app.mount("/src", files)
    with TestClient(app) as client:
        assert client.get("/src/export.pdf").content == original.read_bytes()
        assert client.get("/web/src/export.pdf").content == original.read_bytes()
        assert client.get("/src/unlisted.pdf").status_code == 404
        assert client.get("/web/src/unlisted.pdf").status_code == 404
        # Retargeting a publishing alias cannot expose a private file.
        (web / "export.pdf").unlink()
        (web / "export.pdf").symlink_to(private)
        assert client.get("/src/export.pdf").content == original.read_bytes()
        # The canonical target itself may never become a symlink.
        original.unlink()
        original.symlink_to(private)
        for path in ("/src/export.pdf", "/web/src/export.pdf", "/api/documentation/web/src/export.pdf"):
            assert client.get(path).status_code == 404, path


@pytest.mark.parametrize("tree", ["src", "dist"])
def test_preserved_mind_map_module_keeps_exact_script_and_mime(tmp_path, tree):
    from hashlib import sha256
    app = create_app(
        database_path=tmp_path / "fixture.db", document_path=tmp_path / "documents",
        mailbox_path=tmp_path / "mailbox", web_path=ROOT / "web" / tree,
    )
    path = "ai-project/STUDYBOOK/APP/ai-brain/mind-map-data.js"
    with TestClient(app) as client:
        for url in ("/src/" + path, "/web/src/" + path, "/api/documentation/web/src/" + path):
            response = client.get(url)
            assert response.status_code == 200
            assert sha256(response.content).hexdigest() == '96a8483cdd5ecf7da8bd9e4f8b5e4417dead594cdb15efea970eb94a1b82c60f'
            assert response.headers['content-type'].split(';')[0] == 'text/javascript'


@pytest.mark.parametrize("tree", ["src", "dist"])
@pytest.mark.parametrize("path, expected_hash", [
    ('ai-project/sourcing-reference-appendix.js', 'bc4dd4e92e69ed8213c4c1721ae97a3a54223f804177d0c45d65005dfb86e5e1'),
    ('agents/guide.js', 'b9bb8fc34a7f264e424df51fc3c8aaecf0591be3bebcfc8a324f0904c14697b7'),
    ('introduction.js', '3ea44103a0306e751dd07a05e837e1374f6167adf7919a1ca64130a00f15328f'),
])
def test_preserved_runtime_modules_keep_exact_script_and_mime(tmp_path, tree, path, expected_hash):
    from hashlib import sha256
    app = create_app(
        database_path=tmp_path / "fixture.db", document_path=tmp_path / "documents",
        mailbox_path=tmp_path / "mailbox", web_path=ROOT / "web" / tree,
    )
    with TestClient(app) as client:
        for url in ("/src/" + path, "/web/src/" + path, "/api/documentation/web/src/" + path):
            response = client.get(url)
            assert response.status_code == 200
            assert sha256(response.content).hexdigest() == expected_hash
            assert response.headers['content-type'].split(';')[0] == 'text/javascript'


@pytest.mark.parametrize("tree", ["src", "dist"])
def test_current_guide_is_served_without_rewriting_its_historical_original(tmp_path, tree):
    from hashlib import sha256
    historical = ROOT / 'docs/history/reviews/2026-10-24-native-five-agent-guide/proposed-files/web/src/agents/guide-content.js'
    assert sha256(historical.read_bytes()).hexdigest() == 'f67b23a71218a1a9215799c6859dab0f9f5862746395be30de9e093d85bbfc98'
    current = ROOT / 'web/src/agents/guide-content.js'
    assert not current.is_symlink()
    assert b'The four roles provide five independently callable capabilities' in current.read_bytes()
    app = create_app(database_path=tmp_path/'fixture.db',document_path=tmp_path/'documents',
        mailbox_path=tmp_path/'mailbox',web_path=ROOT/'web'/tree)
    with TestClient(app) as client:
        for url in ('/src/agents/guide-content.js','/web/src/agents/guide-content.js',
                    '/api/documentation/web/src/agents/guide-content.js'):
            response=client.get(url)
            assert response.status_code==200
            assert response.content==current.read_bytes()
            assert response.headers['content-type'].split(';')[0]=='text/javascript'


@pytest.mark.parametrize("tree", ["src", "dist"])
def test_current_architecture_guide_preserves_prior_bytes_and_serves_current_source(tmp_path, tree):
    from hashlib import sha256
    historical = ROOT / 'docs/history/reviews/2026-10-24-native-five-agent-guide/proposed-files/web/src/agents/guide-architecture.js'
    assert sha256(historical.read_bytes()).hexdigest() == '796d5823f0cff026962e52b771b47f7960e57d0190dc45466a09e00cd853732c'
    current = ROOT / 'web/src/agents/guide-architecture.js'
    assert not current.is_symlink()
    assert b'Optional evidence ranking' in current.read_bytes()
    app = create_app(database_path=tmp_path/'fixture.db', document_path=tmp_path/'documents',
        mailbox_path=tmp_path/'mailbox', web_path=ROOT/'web'/tree)
    with TestClient(app) as client:
        for url in ('/src/agents/guide-architecture.js', '/web/src/agents/guide-architecture.js',
                    '/api/documentation/web/src/agents/guide-architecture.js'):
            response=client.get(url)
            assert response.status_code == 200
            assert response.content == current.read_bytes()
            assert response.headers['content-type'].split(';')[0] == 'text/javascript'


def test_current_closeout_projection_binds_completed_gates_without_rewriting_event_receipts(tmp_path):
    with _reader(tmp_path) as client:
        response = client.get('/api/documentation/docs/refactor-closeout.json')
        assert response.status_code == 200
        status = response.json()
        assert status['release_gates'] == {'G-A':'COMPLETE','Gate09':'COMPLETE','G-F':'COMPLETE','G-C':'NO-GO','G-D':'NO-GO','G-LIVE':'NO-GO'}
        assert status['accepted_software']['main_commit'] == '023eee74604645966c9115948aa8fbf453d86629'
        assert status['correction_candidate']['status'].endswith('USER FINAL ACCEPTANCE PENDING')
        for artifact in [*status['historical_event_records'].values(), *[status['current_editorial_publication'][k] for k in ('manuscript','pdf','reader','export')]]:
            assert sha256((ROOT / artifact['path']).read_bytes()).hexdigest() == artifact['sha256']
        export = client.get('/api/documentation/' + status['current_editorial_publication']['export']['path']).json()
        assert export['status'] == 'USER-APPROVED ARCHITECTURE R1 — LOCAL APP SYNCHRONIZATION'
        assert export['integration_status'] == 'LOCAL WORKING TREE — NOT COMMITTED OR DEPLOYED'
        archive = client.get('/api/documentation/' + export['archive']['export']['path']).json()
        assert 'FINAL G-F ACCEPTANCE PENDING' in archive['status']
        assert export['publication_pdf']['sha256'] == status['current_editorial_publication']['pdf']['sha256']
        lock = client.get('/api/documentation/' + status['historical_event_records']['source_lock']['path']).json()
        assert lock['PDF'] is None  # Truthful original adoption-event metadata remains preserved.


def test_architecture_r1_download_and_reader_preserve_every_other_page_and_archive(tmp_path):
    prefix = '/api/documentation/'
    current = 'docs/reference/fall-2026-successor-v0.10/saqr-fall-2026-v0.10-architecture-r1.pdf'
    previous = 'docs/reference/fall-2026-successor-v0.10/saqr-fall-2026-v0.10.pdf'
    reader = '/src/ai-project/assets/fall-2026-v0.10-architecture-r1-reader/'
    with _reader(tmp_path) as client:
        response = client.get(prefix + current)
        archived = client.get(prefix + previous)
        assert response.status_code == archived.status_code == 200
        assert sha256(response.content).hexdigest() == '87da0e5f9c5ff0eb1ac920276ee98fdd2b420b25d04e6fdf958962722f457a7a'
        assert sha256(archived.content).hexdigest() == '0cca10997285251f687c3697c8dfcd2645b3564c5c4a061f193c1725e2e9e4ef'
        new, old = PdfReader(BytesIO(response.content)), PdfReader(BytesIO(archived.content))
        assert len(new.pages) == len(old.pages) == 26
        for index in range(26):
            if index != 7:
                assert new.pages[index].get_contents().get_data() == old.pages[index].get_contents().get_data()
                assert new.pages[index].extract_text() == old.pages[index].extract_text()
        page = ' '.join(normalize('NFKC', new.pages[7].extract_text()).split())
        assert 'One shared sourcing case' in page
        assert 'Research' in page and 'Qualification' in page
        assert 'HOLD' in page and 'Not yet' in page
        document = client.get(reader + 'proposal.html')
        stylesheet = client.get(reader + 'publication.css')
        assert document.status_code == stylesheet.status_code == 200
        assert 'Architecture r1' in document.text and 'Archived v0.10 PDF' in document.text
        assert '@import url("../fall-2026-v0.10-reader/publication.css")' in stylesheet.text
        partial = client.get(prefix + current, headers={'Range': 'bytes=0-4'})
        assert partial.status_code == 206 and partial.content == b'%PDF-'
        export = client.get(prefix + 'docs/exports/fall-2026-architecture-r1/EXPORT.json').json()
        approval = client.get(prefix + export['approval']['path'])
        assert sha256(approval.content).hexdigest() == export['approval']['sha256']
        assert approval.json()['git_promotion_authorized'] is False
        assert approval.json()['deployment_authorized'] is False
        assert client.get(prefix + 'docs/exports/fall-2026-architecture-r1/').status_code == 404


def test_recovered_assignment_verification_is_exact_historical_evidence_and_no_archive_broadening(tmp_path):
    path = 'docs/history/governance/assignment-2-proposal-style-2026-11-03/VERIFICATION.json'
    with _reader(tmp_path) as client:
        response = client.get('/api/documentation/' + path)
        assert response.status_code == 200
        assert sha256(response.content).hexdigest() == '79edfe4ef3a4d37b2578696d7726dafdfc53399dedebe29e385e757f82311e14'
        assert response.json()['page_count'] == 14
        # These raw historical archive URLs are not current publication destinations.
        for candidate in ('/docs/reviews/2026-10-19-reranking-plan/index.html', '/docs/reviews/2026-10-20-master-evidence-feasibility/index.html'):
            assert client.get(candidate).status_code == 404
