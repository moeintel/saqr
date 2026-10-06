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
            root = ElementTree.fromstring(archive.read("word/document.xml"))
        return "\n".join(node.text or "" for node in root.iter() if node.tag.endswith("}t"))
    raise UnsupportedDocument(f"Unsupported document type: {media_type or suffix}")
