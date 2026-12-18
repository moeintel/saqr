"""Extract text from current supported document types."""

from __future__ import annotations

import csv
import io
import json
import math
import re
import zipfile
from unicodedata import category
from pathlib import Path
from xml.etree import ElementTree

from pypdf import PdfReader


class UnsupportedDocument(ValueError):
    pass


def _money_fragments(cells, ordinary):
    """Join adjacent printed money only when ordinary extraction proves it too."""
    output=[];index=0
    while index<len(cells):
        first=cells[index];parts=[first];end=index+1
        text=first['text']
        if text and category(text[0])=='Sc' and re.fullmatch(r'-?\d[\d.,]*',text[1:]):
            while end<len(cells):
                prior,following=parts[-1],cells[end]
                if (prior.get('_font') is None or prior.get('_font')!=following.get('_font')
                        or abs(prior['y']-following['y'])>.01
                        or abs(prior['_end_x']-following['x'])>prior['_tolerance']
                        or not re.fullmatch(r'[\d.,]+',following['text'])):break
                parts.append(following);end+=1
        joined=''.join(part['text'] for part in parts)
        if len(parts)>1 and re.search(r'(?<![\d.,])'+re.escape(joined)+r'(?![\d.,])',ordinary):
            output.append({'x':first['x'],'y':first['y'],'text':joined,
                'fragments':[{k:part[k] for k in ('x','y','text')} for part in parts]})
            index=end
        else:
            output.append({k:first[k] for k in ('x','y','text')});index+=1
    return output


def _check_archive_budget(archive: zipfile.ZipFile) -> None:
    if sum(member.file_size for member in archive.infolist()) > 25 * 1024 * 1024:
        raise UnsupportedDocument("Office document expands beyond the 25 MB read limit")


def _word_text(xml_bytes: bytes) -> str:
    """Join Word runs within paragraphs and retain paragraph and cell boundaries.

    Run boundaries are formatting details, not word or sentence boundaries.
    Walk the XML once, including text in nested drawing paragraphs; never
    silently drop a text run when processing a table or text box.
    """
    namespace = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    tag = lambda name: f"{{{namespace}}}{name}"
    parts: list[str] = []
    stack = [(ElementTree.fromstring(xml_bytes), False)]
    while stack:
        node, closing = stack.pop()
        if closing:
            if node.tag in {tag('p'), tag('tr')}:
                parts.append('\n')
            elif node.tag == tag('tc'):
                parts.append('\t')
            continue
        if node.tag == tag('t'):
            parts.append(node.text or '')
        elif node.tag == tag('tab'):
            parts.append('\t')
        elif node.tag in {tag('br'), tag('cr')}:
            parts.append('\n')
        else:
            stack.append((node, True))
            stack.extend((child, False) for child in reversed(node))
    return ''.join(parts).strip('\n\t')


def extract_text(path: str | Path, media_type: str) -> str:
    file_path = Path(path)
    suffix = file_path.suffix.lower()
    from saqr.integrations.search.market_feed import JSON_MEDIA, CSV_MEDIA, source_text
    if media_type in {JSON_MEDIA, CSV_MEDIA}:
        return source_text(file_path.read_text(encoding='utf-8'), 'json' if media_type == JSON_MEDIA else 'csv')
    if suffix == ".csv" or media_type == "text/csv":
        rows = csv.reader(io.StringIO(file_path.read_text(encoding="utf-8", errors="replace")))
        return "\n".join(" | ".join(row) for row in rows)
    if suffix in {".txt", ".md"} or media_type.startswith("text/"):
        return file_path.read_text(encoding="utf-8", errors="replace")
    if suffix == ".json" or media_type == "application/json":
        return json.dumps(json.loads(file_path.read_text(encoding="utf-8")), indent=2)
    if suffix == ".pdf" or media_type == "application/pdf":
        reader = PdfReader(str(file_path))
        return "\n\n".join((page.extract_text() or "") for page in reader.pages)
    if suffix == ".docx" or media_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        with zipfile.ZipFile(file_path) as archive:
            _check_archive_budget(archive)
            body = _word_text(archive.read("word/document.xml"))
            extras = []
            # Word stores these text-bearing parts outside document.xml. Label
            # each separately; their presence is not proof of page placement.
            for member in sorted(archive.namelist()):
                if (member.startswith(('word/header', 'word/footer')) or member in {'word/footnotes.xml', 'word/endnotes.xml'}) and member.endswith('.xml'):
                    text = _word_text(archive.read(member))
                    if text.strip():
                        extras.append(f"[Word {Path(member).stem}]\n{text}")
        return '\n\n'.join([body, *extras])
    raise UnsupportedDocument(f"Unsupported document type: {media_type or suffix}")


def parse_image_pages(value: str) -> tuple[int, ...]:
    """Decode an explicit finite list of one-based PDF pages to read as images."""
    from .ocr import MAX_OCR_PAGES
    if not isinstance(value, str):
        raise UnsupportedDocument('Image page selection must be a comma-separated list of page numbers')
    if not value.strip():
        return ()
    parts = [part.strip() for part in value.split(',')]
    if len(parts) > MAX_OCR_PAGES or any(not re.fullmatch(r'[1-9][0-9]*', part) for part in parts):
        raise UnsupportedDocument('Select at most twenty distinct positive PDF page numbers')
    try:
        pages = tuple(int(part) for part in parts)
    except ValueError as exc:
        raise UnsupportedDocument('Image page selection contains an invalid page number') from exc
    if len(set(pages)) != len(pages):
        raise UnsupportedDocument('Image page selection contains duplicate page numbers')
    return pages


def extract_pages(path: str | Path, media_type: str, *, image_pages: tuple[int, ...] = (), image_inputs: bool = False) -> list[dict]:
    return _extract_pages(path, media_type, image_pages, image_inputs, numbered_scans=False)


def extract_commercial_pages(path: str | Path, media_type: str) -> list[dict]:
    """Read a new commercial upload without treating packet numbers as a text layer."""
    return _extract_pages(path, media_type, (), False, numbered_scans=True)


def _extract_pages(path, media_type, image_pages, image_inputs, *, numbered_scans):
    """Retain visible PDF table rows and page locations without flattening groups."""
    file_path = Path(path)
    from .ocr import MAX_OCR_PAGES
    if (not isinstance(image_pages, (tuple, list)) or len(image_pages) > MAX_OCR_PAGES
            or any(type(number) is not int or number < 1 for number in image_pages)
            or len(set(image_pages)) != len(image_pages)):
        raise UnsupportedDocument('Select at most twenty distinct positive PDF page numbers')
    selected_pages = set(image_pages)
    if type(image_inputs) is not bool:
        raise UnsupportedDocument('Image input selection must be explicit')
    is_pdf = file_path.suffix.lower() == ".pdf" or media_type == "application/pdf"
    if selected_pages and not is_pdf:
        raise UnsupportedDocument('Image page selection is supported only for PDF documents')
    from .images import is_raster, raster_page
    if is_raster(file_path, media_type):
        return [raster_page(file_path, media_type)]
    if is_pdf:
        from time import monotonic
        from .ocr import OCR_SECONDS, image_resource, read_page
        ocr_budget={'pages':0,'pixels':0,'deadline':monotonic()+OCR_SECONDS}
        reader = PdfReader(str(file_path))
        if selected_pages and max(selected_pages) > len(reader.pages):
            raise UnsupportedDocument('Image page selection is outside this PDF document')
        image_descriptors = {}
        if image_inputs:
            from .images import render_inputs, MAX_ORIGINAL_BYTES
            with file_path.open('rb') as stream:
                image_original = stream.read(MAX_ORIGINAL_BYTES + 1)
            image_descriptors = {number: descriptor for number, _, descriptor in
                render_inputs(image_original, media_type, file_path.suffix, pages=tuple(sorted(selected_pages)))}
        result = []
        for number, page in enumerate(reader.pages, 1):
            cells = []
            identity = (1, 0, 0, 1, 0, 0)

            def multiply(a, b):
                return (a[0]*b[0]+a[1]*b[2], a[0]*b[1]+a[1]*b[3],
                        a[2]*b[0]+a[3]*b[2], a[2]*b[1]+a[3]*b[3],
                        a[4]*b[0]+a[5]*b[2]+b[4], a[4]*b[1]+a[5]*b[3]+b[5])

            def point(x, y, matrix):
                return (x*matrix[0]+y*matrix[2]+matrix[4],
                        x*matrix[1]+y*matrix[3]+matrix[5])

            def rectangle(bounds, matrix):
                left, bottom, right, top = map(float, bounds)
                return tuple(point(x, y, matrix) for x, y in
                             ((left,bottom), (right,bottom), (right,top), (left,top)))

            def contains(polygon, x, y):
                # Keep affine clipping exact; an enclosing axis-aligned box can
                # otherwise admit hidden text at the corners of a rotated form.
                area = sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(polygon, polygon[1:]+polygon[:1]))
                if abs(area) < 1e-9:
                    return False
                sides = [(b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0])
                         for a,b in zip(polygon, polygon[1:]+polygon[:1])]
                return all(value >= -1e-7 for value in sides) or all(value <= 1e-7 for value in sides)

            state = dict(prefix=identity, clip=(rectangle(page.cropbox, identity),),
                         graphics=[], rectangles=[], render_mode=0, spacing=(0,0,100))
            invoking_matrix = identity
            form_failures = []
            original_form_reader = page.extract_xform_text

            def read_form(form, *args, **kwargs):
                nonlocal state
                parent = state
                try:
                    prefix = multiply(form.get('/Matrix', identity), invoking_matrix)
                    state = dict(prefix=prefix,
                        clip=parent['clip']+(rectangle(form['/BBox'], prefix),),
                        graphics=[], rectangles=[], render_mode=parent['render_mode'],spacing=parent['spacing'])
                    original_form_reader(form, *args, **kwargs)
                except Exception:
                    # pypdf may catch a form error and continue the outer page.
                    # Do not turn that partial page into a successful import.
                    form_failures.append(True)
                    raise
                finally:
                    state = parent
                # The fragment visitors already captured this form. Returning
                # its aggregate text would visit every word a second time at
                # the form origin, without its real row/column coordinates.
                return ''

            def operand(operator, args, cm, tm):
                nonlocal invoking_matrix
                effective = multiply(cm, state['prefix'])
                if operator == b'q':
                    state['graphics'].append((state['clip'], state['render_mode'],state['spacing']))
                elif operator == b'Q' and state['graphics']:
                    state['clip'], state['render_mode'],state['spacing'] = state['graphics'].pop()
                elif operator == b'Tr':
                    state['render_mode'] = int(args[0])
                elif operator in {b'Tc',b'Tw',b'Tz'}:
                    values=list(state['spacing']);values[{b'Tc':0,b'Tw':1,b'Tz':2}[operator]]=float(args[0]);state['spacing']=tuple(values)
                elif operator == b'Do':
                    invoking_matrix = effective
                elif operator == b're':
                    x, y, width, height = map(float, args)
                    state['rectangles'].append(rectangle((x,y,x+width,y+height), effective))
                elif operator in {b'W', b'W*'} and len(state['rectangles']) == 1:
                    state['clip'] += (state['rectangles'][0],)
                if operator in {b'n', b'S', b's', b'f', b'F', b'f*', b'B', b'B*', b'b', b'b*'}:
                    state['rectangles'].clear()

            def capture(text, cm, tm, font, size):
                transform = multiply(tm, multiply(cm, state['prefix']))
                if text.strip() and state['render_mode'] not in {3, 7}:
                    for index, line in enumerate(text.splitlines()):
                        x, y = point(0, -index*size, transform)
                        if line.strip() and all(contains(polygon,x,y) for polygon in state['clip']):
                            cell={"x":round(x,2),"y":round(y,2),"text":line.strip()}
                            # Unsupported fonts, transforms or text spacing keep
                            # separate cells. Never estimate an average glyph width.
                            if (font and font.get('/Encoding')=='/WinAnsiEncoding' and '/Widths' in font and '/FirstChar' in font
                                    and transform[0]>0
                                    and transform[1]==transform[2]==0 and len(text.splitlines())==1):
                                widths=font['/Widths'];start=int(font['/FirstChar'])
                                literal=line.strip();char_space,word_space,hscale=state['spacing']
                                if all(0<=ord(char)-start<len(widths) for char in literal):
                                    advance=(sum(float(widths[ord(char)-start]) for char in literal)*size/1000
                                        +len(literal)*char_space+literal.count(' ')*word_space)*hscale*transform[0]/100
                                    if math.isfinite(advance):
                                        cell.update(_end_x=x+advance,_font=(id(font),size,transform[0],hscale),
                                            _tolerance=max(.1,abs(size*transform[0])*.02))
                            cells.append(cell)

            # This is one newly read page, never a shared reader/global patch.
            page.extract_xform_text = read_form
            try:
                ordinary=page.extract_text(visitor_text=capture, visitor_operand_before=operand) or ''
            finally:
                page.extract_xform_text = original_form_reader
            if form_failures:
                raise UnsupportedDocument('A PDF form could not be completely read; source review is required')
            rows = []
            for cell in sorted(cells, key=lambda c: (-c["y"], c["x"])):
                row = next((r for r in rows[-2:] if abs(r["y"]-cell["y"]) < 1.8), None)
                if row is None:
                    row = {"y": cell["y"], "cells": []}
                    rows.append(row)
                row["cells"].append(cell)
            for row in rows:
                row["cells"].sort(key=lambda c: c["x"])
                row['cells']=_money_fragments(row['cells'],ordinary)
                row["text"] = " | ".join(c["text"] for c in row["cells"])
            native = {"page": number, "label": f"Page {number}", "text": "\n".join(r["text"] for r in rows), "rows": rows}
            selected = number in selected_pages
            has_images = image_resource(page) if not selected else False
            # An agenda packet may stamp a page number onto an otherwise scanned
            # quote. Keep the native layer and the separate, full-page OCR draft.
            stamped = bool(numbered_scans and has_images and cells and re.fullmatch(
                r"(?:page\s*)?\d{1,5}(?:\s*(?:of|/)\s*\d{1,5})?", native["text"].strip(), re.I))
            if selected or stamped or (not cells and has_images):
                try:
                    reading = read_page(file_path, number-1, ocr_budget)
                    if numbered_scans and not stamped and not selected and len(reader.pages) == 1:
                        from .scan_table import check_table
                        check_table(file_path, reading, ocr_budget)
                except UnsupportedDocument as exc:
                    unavailable = str(exc) in {
                        'Image-only PDF needs local Tesseract with English data; no OCR was attempted',
                        'The local OCR installation could not be verified',
                        'Local English OCR data is unavailable; no download was attempted',
                        'Local English OCR data cannot be verified',
                    }
                    if not image_inputs or not unavailable or 'engine' in ocr_budget:
                        raise
                    reading = {**native, 'reading': {
                        'method': 'native_image' if selected else 'native_pdf',
                        'image_text': 'not_read', 'original_review_required': True,
                        'notice': 'Local OCR is unavailable. Native text, if present, and the original page remain; no image text was extracted.'}}
                except Exception as exc:
                    raise UnsupportedDocument('The complete image page could not be read locally; no partial extraction was accepted') from exc
                if stamped:
                    reading['reading'].update(selection='numbered_scan',
                        native_text_layer={'text': native['text'], 'rows': native['rows']})
                if selected:
                    reading['reading'].update(selection='explicit_page',
                        native_text_layer={'text': native['text'], 'rows': native['rows']})
                    if image_inputs:
                        reading['reading']['image_input'] = image_descriptors[number]
                result.append(reading)
            else:
                if has_images:
                    native['reading'] = {'method': 'native_pdf', 'image_text': 'not_read',
                                         'original_review_required': True}
                result.append(native)
        if ocr_budget['pages']:
            from .ocr import engine_identity
            _,identity=engine_identity(deadline=ocr_budget['deadline'])
            if identity!=ocr_budget['engine']:
                raise UnsupportedDocument('The local OCR engine or language data changed during reading; output was withheld')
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


def retained_document_text(path,media_type,pages):
    """OCR has no independent PDF text layer; retain its complete page draft."""
    if Path(path).suffix.lower()=='.xlsx' or any(p.get('reading',{}).get('method') in {'local_ocr', 'native_image'} for p in pages):
        return '\n\n'.join(p['text'] for p in pages)
    return extract_text(path,media_type)
