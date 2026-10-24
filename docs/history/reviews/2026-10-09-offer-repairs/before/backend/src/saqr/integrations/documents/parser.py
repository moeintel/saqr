"""Extract text from current supported document types."""

from __future__ import annotations

import csv
import io
import json
import zipfile
from pathlib import Path
from xml.etree import ElementTree

from pypdf import PdfReader


class UnsupportedDocument(ValueError):
    pass


def _check_archive_budget(archive: zipfile.ZipFile) -> None:
    if sum(member.file_size for member in archive.infolist()) > 25 * 1024 * 1024:
        raise UnsupportedDocument("Office document expands beyond the 25 MB read limit")


def extract_text(path: str | Path, media_type: str) -> str:
    file_path = Path(path)
    suffix = file_path.suffix.lower()
    if suffix in {".txt", ".md"} or media_type.startswith("text/"):
        return file_path.read_text(encoding="utf-8", errors="replace")
    if suffix == ".json" or media_type == "application/json":
        return json.dumps(json.loads(file_path.read_text(encoding="utf-8")), indent=2)
    if suffix == ".csv" or media_type == "text/csv":
        rows = csv.reader(io.StringIO(file_path.read_text(encoding="utf-8", errors="replace")))
        return "\n".join(" | ".join(row) for row in rows)
    if suffix == ".pdf" or media_type == "application/pdf":
        reader = PdfReader(str(file_path))
        return "\n\n".join((page.extract_text() or "") for page in reader.pages)
    if suffix == ".docx" or media_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        with zipfile.ZipFile(file_path) as archive:
            _check_archive_budget(archive)
            root = ElementTree.fromstring(archive.read("word/document.xml"))
        return "\n".join(node.text or "" for node in root.iter() if node.tag.endswith("}t"))
    raise UnsupportedDocument(f"Unsupported document type: {media_type or suffix}")


def extract_pages(path: str | Path, media_type: str) -> list[dict]:
    """Retain visible PDF table rows and page locations without flattening groups."""
    file_path = Path(path)
    if file_path.suffix.lower() == ".pdf" or media_type == "application/pdf":
        result = []
        for number, page in enumerate(PdfReader(str(file_path)).pages, 1):
            cells = []
            box = page.cropbox

            def capture(text, cm, tm, font, size):
                x = tm[4] * cm[0] + tm[5] * cm[2] + cm[4]
                y = tm[4] * cm[1] + tm[5] * cm[3] + cm[5]
                if text.strip() and float(box.left) <= x <= float(box.right) and float(box.bottom) <= y <= float(box.top):
                    for index, line in enumerate(text.splitlines()):
                        if line.strip():
                            cells.append({"x": round(x, 2), "y": round(y-index*size, 2), "text": line.strip()})

            page.extract_text(visitor_text=capture)
            rows = []
            for cell in sorted(cells, key=lambda c: (-c["y"], c["x"])):
                row = next((r for r in rows[-2:] if abs(r["y"]-cell["y"]) < 1.8), None)
                if row is None:
                    row = {"y": cell["y"], "cells": []}
                    rows.append(row)
                row["cells"].append(cell)
            for row in rows:
                row["cells"].sort(key=lambda c: c["x"])
                row["text"] = " | ".join(c["text"] for c in row["cells"])
            result.append({"page": number, "label": f"Page {number}", "text": "\n".join(r["text"] for r in rows), "rows": rows})
        return result
    if file_path.suffix.lower() == ".xlsx":
        return _workbook_pages(file_path)
    return [{"page": 1, "label": "Document text", "text": extract_text(path, media_type), "rows": []}]


def _workbook_pages(path: Path) -> list[dict]:
    """Read stored XLSX cell values; never evaluate workbook formulas or macros."""
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    rel_ns = "http://schemas.openxmlformats.org/package/2006/relationships"
    with zipfile.ZipFile(path) as archive:
        _check_archive_budget(archive)
        shared = []
        if "xl/sharedStrings.xml" in archive.namelist():
            shared = ["".join(t.text or "" for t in si.iter() if t.tag.endswith("}t")) for si in ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))]
        relations = {r.attrib["Id"]: r.attrib["Target"] for r in ElementTree.fromstring(archive.read("xl/_rels/workbook.xml.rels")) if r.tag == f"{{{rel_ns}}}Relationship"}
        workbook = ElementTree.fromstring(archive.read("xl/workbook.xml"))
        pages = []
        for number, sheet in enumerate(workbook.findall("s:sheets/s:sheet", ns), 1):
            rid = sheet.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
            target = relations[rid].lstrip("/")
            target = target if target.startswith("xl/") else "xl/" + target
            rows = []
            for row in ElementTree.fromstring(archive.read(target)).findall("s:sheetData/s:row", ns):
                values = []
                for cell in row.findall("s:c", ns):
                    value = cell.find("s:v", ns)
                    text = value.text if value is not None and value.text else ""
                    if cell.attrib.get("t") == "s" and text:
                        text = shared[int(text)]
                    elif cell.attrib.get("t") == "inlineStr":
                        text = "".join(t.text or "" for t in cell.iter() if t.tag.endswith("}t"))
                    if cell.find("s:f", ns) is not None and not text:
                        text = "[Formula has no stored result; requires verification]"
                    values.append(f"{cell.attrib.get('r','cell')}: {text}")
                rows.append(" | ".join(values))
            pages.append({"page": number, "label": sheet.attrib["name"], "text": "\n".join(rows), "rows": []})
        return pages
