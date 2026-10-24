"""Read-only, explicitly published repository documents and legacy web links."""

from __future__ import annotations

import json
from pathlib import Path, PurePosixPath
from urllib.parse import quote

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles


PUBLISHED_FILES = json.loads(Path(__file__).with_name("documentation-files.json").read_text())


def _regular_file(root: Path, name: str) -> Path:
    """Reject traversal and changed symlinks, including links into private state."""
    parts = PurePosixPath(name).parts
    if not parts or "\\" in name or any(part.startswith(".") for part in parts):
        raise HTTPException(status_code=404, detail="Documentation artifact unavailable")
    expected = root.resolve().joinpath(*parts)
    try:
        actual = expected.resolve(strict=True)
    except (OSError, RuntimeError):
        raise HTTPException(status_code=404, detail="Documentation artifact unavailable")
    if actual != expected or not actual.is_relative_to(root.resolve()) or not actual.is_file():
        raise HTTPException(status_code=404, detail="Documentation artifact unavailable")
    return actual


def _published_file(root: Path, name: str) -> Path:
    target = PUBLISHED_FILES.get(name)
    if target is None:
        raise HTTPException(status_code=404, detail="Documentation artifact unavailable")
    return _regular_file(root, target)


def install_documentation_routes(
    app: FastAPI, root: Path, web: Path, *, api_reference: bool,
    static_files: StaticFiles | None = None,
) -> None:
    # /api/ uses the application's existing identity/access middleware. This is a
    # finite source-file allowlist, never a repository or runtime directory mount.
    @app.get("/api/documentation/{document_path:path}", include_in_schema=False)
    def documentation(document_path: str) -> FileResponse:
        return FileResponse(_published_file(root, document_path))

    def source_redirect(request: Request) -> RedirectResponse:
        if api_reference and request.url.path.rstrip("/") == "/docs":
            return RedirectResponse("/openapi.json")
        name = request.url.path.lstrip("/")
        _published_file(root, name)
        suffix = "?" + request.url.query if request.url.query else ""
        return RedirectResponse("/api/documentation/" + quote(name, safe="/") + suffix)

    for path in ("/course-map.html", "/AGENTS.md"):
        app.add_api_route(path, source_redirect, methods=["GET"], include_in_schema=False)
    for prefix in ("docs", "backend", "tests", "evaluations", "deploy"):
        app.add_api_route(
            "/" + prefix + "/{document_path:path}", source_redirect,
            methods=["GET"], include_in_schema=False,
        )

    def web_file(name: str) -> Path:
        key = "web/src/" + name
        if key in PUBLISHED_FILES and PUBLISHED_FILES[key] != key:
            return _published_file(root, key)
        return _regular_file(web, name)

    if static_files is not None:
        def published_asset(request: Request) -> Response:
            path = request.url.path
            key = "web" + path if path.startswith("/src/") else "web/src" + path
            target = _published_file(root, key)
            return static_files.file_response(target, target.stat(), request.scope)

        # Exact legacy URLs share one preserved original. Register before the
        # static mounts; never allow arbitrary symlinks outside the web tree.
        for name, target in PUBLISHED_FILES.items():
            if not name.startswith("web/src/") or name == target:
                continue
            paths = [name.removeprefix("web")]
            if name.startswith("web/src/assets/"):
                paths.append(name.removeprefix("web/src"))
            for path in paths:
                app.add_api_route(
                    path, published_asset, methods=["GET", "HEAD"], include_in_schema=False,
                )

    def legacy_project_file(request: Request) -> RedirectResponse:
        name = request.url.path.lstrip("/")
        web_file("ai-project/" + name)
        suffix = "?" + request.url.query if request.url.query else ""
        return RedirectResponse("/src/ai-project/" + quote(name, safe="/") + suffix)

    for prefix in ("proposal-pdfs", "PROJECTS", "COURSES"):
        app.add_api_route(
            "/" + prefix + "/{document_path:path}", legacy_project_file,
            methods=["GET"], include_in_schema=False,
        )

    @app.get("/web/src/{asset_path:path}", include_in_schema=False)
    def legacy_web_file(asset_path: str) -> RedirectResponse:
        web_file(asset_path)
        return RedirectResponse("/src/" + quote(asset_path, safe="/"))

    if api_reference:
        # The generated schema works under the existing self-only content policy;
        # CDN/inline Swagger and ReDoc pages do not. Keep the policy unchanged.
        def schema_redirect() -> RedirectResponse:
            return RedirectResponse("/openapi.json")

        for path in ("/docs", "/redoc"):
            app.add_api_route(path, schema_redirect, methods=["GET"], include_in_schema=False)
