"""Make a new local MoeView snapshot with the reviewed Saqr preview and import exceptions."""
import json
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
from base64 import b64encode
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
OFFICIAL = "web/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/"
RUBRIC = "docs/design/manzoor-rubric-previews/rubrics/proposal-evaluation.xlsx"
SIGNATURE = "web/src/branding/selected-concept.html"
PREVIEWS = (RUBRIC, OFFICIAL + "AI_in_Production_vLLM_Assignment_Kaggle_mk.docx",
            OFFICIAL + "maai-final-project-rules-2026.docx", SIGNATURE)
ARCHIVE = "docs/history/reviews/2026-10-24-native-five-agent-guide/proposed-files/web/src/"
ASSETS = "web/src/ai-project/assets/"
# Only these terminal references can cross the map's History and asset exclusions.
TARGETS = {
    ARCHIVE + "introduction.js", ARCHIVE + "agents/guide.js",
    "docs/history/reviews/2026-10-10-market-research-foundation/settings-proposed/web/src/agents/concepts.js",
    ASSETS + "aixora/cover-preview.js", ASSETS + "aixora/layout.js",
    ASSETS + "publication-v3.1-r2/paginate.js",
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def visible_text(node):
    return "".join(part.text or "" for part in node.findall(".//{*}t")).strip()


def office_xml(archive, name):
    if archive.getinfo(name).file_size > 4 * 1024 * 1024:
        raise ValueError("Recheck Office preview size")
    body = archive.read(name)
    if b"<!DOCTYPE" in body:
        raise ValueError("Unexpected document type")
    return ET.fromstring(body)


def preview(path, blob):
    if path == SIGNATURE:
        # Retain the four source lines, but never embed executable markup or the large assets.
        text, count = re.subn(r"data:(image/png|font/ttf);base64,[a-zA-Z0-9+/=]+",
                              r"[embedded \1 omitted]", blob.decode())
        if not count or "base64," in text or len(text) > 16000:
            raise ValueError("Check the signature assets")
        return "Compact HTML", "Read-only markup. Embedded images and fonts are omitted.", text.splitlines(), []
    with ZipFile(BytesIO(blob)) as archive:
        if path.endswith(".docx"):
            doc = office_xml(archive, "word/document.xml")
            if any(doc.findall(".//{*}" + tag) for tag in ("vanish", "del", "webHidden")):
                raise ValueError("Review hidden or deleted document content")
            rows, headings = [], []
            for paragraph in doc.findall(".//{*}p"):
                text = visible_text(paragraph)
                if not text:
                    continue
                rows.append(text)
                style = paragraph.find("./{*}pPr/{*}pStyle")
                if style is not None and any(v.startswith(("Heading", "Title")) for v in style.attrib.values()):
                    headings.append([text, len(rows)])
            return "Document text", "Text preview in paragraph order, including table cells.", rows, headings
        sheets = office_xml(archive, "xl/workbook.xml").findall(".//{*}sheet")
        if len(sheets) != 1 or sheets[0].get("state", "visible") != "visible":
            raise ValueError("Recheck the evaluation worksheet")
        strings = [visible_text(s) for s in office_xml(archive, "xl/sharedStrings.xml").findall("{*}si")]
        sheet = office_xml(archive, "xl/worksheets/sheet1.xml")
        if any(e.get("hidden") in ("1", "true") for e in sheet.iter()):
            raise ValueError("Review hidden worksheet cells")
        cells = []
        for cell in sheet.findall(".//{*}c"):
            value = cell.findtext("{*}v")
            if value:
                if cell.get("t") == "s":
                    value = strings[int(value)]
                cells.append(cell.get("r") + "  " + value)
        headings = [[text, n] for n, text in enumerate(cells, 1) if text.startswith(("B", "C"))]
        return "Worksheet", sheets[0].get("name") + " · populated cells in worksheet order.", cells, headings


def payload(repo, path, lines, lang, note, **extra):
    if not lines or path in repo["files"]:
        raise ValueError("Missing or duplicate source for " + path)
    data = json.dumps(lines, separators=(",", ":")).encode()
    name = "data/" + sha256(data).hexdigest()[:32] + ".json"
    repo["files"][path] = dict(source=name, lang=lang, note=note, symbols=[], landmarks=[], **extra)
    return name, data


def resolve(row, modes, revision):
    source, spec = row["path"], row["spec"]
    request = spec.split("?")[0]
    target = "web" + request if request.startswith("/src/") else posixpath.normpath(
        posixpath.join(posixpath.dirname(source), request))
    if modes.get(target) == "120000":
        dest = git("show", revision + ":" + target).decode()
        target = posixpath.normpath(posixpath.join(posixpath.dirname(target), dest))
    if target not in TARGETS or modes.get(target) not in ("100644", "100755"):
        raise ValueError("Unreviewed import target for " + spec)
    if target.startswith("docs/history/") and not source.startswith("web/tests/"):
        raise ValueError("History is only a test reference")
    lines = git("show", revision + ":" + source).decode().splitlines()
    pattern = re.compile(r"""^import\s*\{([^}]+)\}\s*from\s*['"]""" + re.escape(spec) + r"""['"];?\s*$""")
    matches = [(n, match[1]) for n, line in enumerate(lines, 1) if (match := pattern.match(line))]
    if len(matches) != 1:
        raise ValueError("Ambiguous import in " + source)
    line, names = matches[0]
    names = [name.strip() for name in names.split(",")]
    code = git("show", revision + ":" + target).decode().splitlines()
    exports = {m[1]: i for i, text in enumerate(code, 1)
               if (m := re.match(r"^export (?:async )?(?:const|function) (\w+)", text))}
    if not all(name in exports for name in names):
        raise ValueError("Missing export in " + target)
    reason = "Historical test reference" if target.startswith("docs/") else "Project reader asset"
    return dict(path=source, line=line, spec=spec, target=target, reason=reason,
                exports=[[name, exports[name]] for name in names]), code


def embedded(path, prefix, suffix):
    before, raw = path.read_text().split(prefix, 1)
    body, after = raw.split(suffix, 1)

    def write(value):
        safe = json.dumps(value, separators=(",", ":")).replace("<", r"\u003c")
        header = before
        if path.name == "floorplan.html":
            # Preserve the exporter's exact script policy. Only the graph literal changed.
            def stamp(data):
                script = (prefix + data + ";").encode()
                return "sha256-" + b64encode(sha256(script).digest()).decode()
            if header.count(stamp(body)) != 1:
                raise ValueError("Unexpected graph integrity stamp")
            header = header.replace(stamp(body), stamp(safe))
        path.write_text(header + prefix + safe + suffix + after)
    return json.loads(body), write


def supplement(directory, revision, original):
    def read(name):
        return json.loads((directory / name).read_bytes())

    page, write_page = embedded(directory / "index.html", '<script id="metadata" type="application/json">', "</script>")
    graph, write_graph = embedded(directory / "floorplan.html", "window.FLOORPLAN = ", ";</script>")
    audit = read("coverage.json")
    catalog = read("catalog.json")
    repo = read("code-reference/repository.json")
    if (page["mode"] != "reviewed" or page["project"]["name"] != "Saqr" or
            any(doc["revision"] != revision for doc in (page, graph["meta"], repo, audit))):
        raise ValueError("Expected one reviewed Saqr snapshot at the current commit")
    modes = {}
    for record in git("ls-tree", "-rz", revision).split(b"\0"):
        if record:
            meta, name = record.split(b"\t", 1)
            modes[name.decode()] = meta.split()[0].decode()
    items = catalog["items"]
    stats = audit["summary"]
    audit["originalScan"] = dict(snapshot=original, unresolvedImports=audit["unresolvedImports"])
    audit["reviewedImports"] = verified = []
    references = {}
    remaining = []
    for row in audit["unresolvedImports"]:
        if row.get("symlinkTarget", row.get("target", "web" + row["spec"].split("?")[0])) not in TARGETS:
            remaining.append(row)
            continue
        link, code = resolve(row, modes, revision)
        verified.append(link)
        references[link["target"]] = code

    def store(path, lines, lang, note, **extra):
        name, data = payload(repo, path, lines, lang, note, **extra)
        (directory / "code-reference" / name).write_bytes(data)

    for path in PREVIEWS:
        if modes.get(path) != "100644" or "f:" + path not in items:
            raise ValueError("Recheck preview path " + path)
        lang, note, lines, headings = preview(path, git("show", revision + ":" + path))
        store(path, lines, lang, note, preview=True, headings=headings)
        repo["files"][path]["symbols"] = [dict(line=n, label=label, kind="section", end=n) for label, n in headings]
        items["f:" + path]["note"] = note

    paths = {row["path"]: row for row in audit["paths"]}
    nodes = {row["id"]: row for row in graph["nodes"]}
    counts = graph["meta"]["counts"]
    for path, code in references.items():
        history = path.startswith("docs/history/")
        area = "support.tests" if history else "workspace.readers"
        note = ("Historical test reference. " if history else "Project reader asset. ") + "Only the reviewed incoming imports are mapped."
        name = posixpath.basename(path) + (" · historical test reference" if history else "")
        ref = "f:" + path
        if ref in items:
            raise ValueError("Already mapped " + path)
        store(path, code, "javascript", note, referenceOnly=True)
        items[ref] = dict(kind="file", name=name, path=path, owner="n:" + area, native=ref, note=note,
                          lines=len(code), language="javascript", referenceOnly=True)
        catalog["links"].append({"from": "n:" + area, "to": ref, "kind": "contains"})
        graph["files"].append(dict(p=path, n=area, r=".", l="javascript", loc=len(code), name=name, d=note))
        counts["files"] += 1
        counts["loc"] += len(code)
        while area:
            node = nodes[area]
            node["stats"]["files"] += 1
            node["stats"]["loc"] += len(code)
            node["stats"]["langs"]["javascript"] += len(code)
            area = node["parent"]
        info = paths[path]
        stats["scanned"] += int(info["status"] == "Outside scan")
        info.update(status="Mapped", originalExclusion=info.pop("reason"), referenceOnly=True)
        stats["partial"].append(dict(path=path, reason=note))

    for link in verified:
        start, end = "f:" + link["path"], "f:" + link["target"]
        names = [name for name, _ in link["exports"]]
        if start not in items or end not in items:
            raise ValueError("Missing graph endpoint")
        catalog["links"].append({"from": start, "to": end, "kind": "import", "line": link["line"], "label": ", ".join(names)})
        graph["links"].append(dict(a=start, b=end, k="import", w=1, names=names))
        symbols = repo["files"][link["target"]]["symbols"]
        for name, line in link["exports"]:
            if not any(s["label"] == name for s in symbols):
                symbols.append(dict(line=line, label=name, kind="export", end=line))

    audit["unresolvedImports"] = remaining
    audit["recoveredImports"].extend(verified)
    stats["unresolvedImports"] = len(remaining)
    stats["recovered"]["imports"] = len(audit["recoveredImports"])
    stats["relationships"] += len(references) + len(verified)
    stats["describedFiles"] += len(references)
    stats["paths"] = Counter(row["status"] for row in paths.values())
    stats["omissions"] = Counter(row["reason"] for row in paths.values() if row["status"] != "Mapped")
    page["coverage"] = stats
    page["counts"]["files"] = counts["files"]
    if counts["files"] != stats["paths"]["Mapped"] or len(repo["files"]) != counts["files"]:
        raise ValueError("Check source coverage")
    for filename, value in (("code-reference/repository.json", repo), ("coverage.json", audit), ("catalog.json", catalog)):
        (directory / filename).write_text(json.dumps(value, separators=(",", ":")))
    write_graph(graph)
    page["graphDigest"] = sha256((directory / "floorplan.html").read_bytes()).hexdigest()
    page["referenceDigest"] = sha256((directory / "code-reference/repository.json").read_bytes()).hexdigest()
    write_page(page)


def main():
    source = Path(sys.argv[1]).resolve()
    revision = git("rev-parse", "HEAD").decode().strip()
    if not re.fullmatch(revision + "-[a-f0-9]{12}", source.name) or any(p.is_symlink() for p in source.rglob("*")):
        raise ValueError("Choose an original, local snapshot of this checkout's HEAD")
    with tempfile.TemporaryDirectory(dir=source.parent) as scratch:
        stage = Path(scratch) / "reviewed"
        shutil.copytree(source, stage)
        supplement(stage, revision, source.name)
        token = revision + "-" + sha256((stage / "index.html").read_bytes()).hexdigest()[:12]
        output = source.parent / token
        if git("rev-parse", "HEAD").decode().strip() != revision:
            raise ValueError("HEAD changed during review")
        if not output.exists():
            stage.rename(output)
        print(output)


if __name__ == "__main__":
    main()
