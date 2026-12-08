"""Offline authored OCR smoke check for an exact built image; no native store is opened."""
from hashlib import sha256
from importlib.metadata import version
import io
import json
from pathlib import Path
import platform
import sqlite3
from tempfile import TemporaryDirectory
from time import monotonic
from unittest.mock import patch

from PIL import Image, ImageDraw, ImageFont
import pypdfium2
from saqr.integrations.documents import ocr
from saqr.integrations.documents.parser import UnsupportedDocument, extract_pages, retained_document_text
from saqr.language.extraction.commercial import extract_table_offer, validate_sources


def main():
    assert sqlite3.sqlite_version_info >= (3, 51, 3)
    with sqlite3.connect(':memory:') as con:
        con.execute('CREATE VIRTUAL TABLE probe USING fts5(text)')
    _, engine = ocr.engine_identity()
    assert engine['language'] == 'eng'
    for key in ('engine_sha256', 'data_sha256'):
        assert len(engine[key]) == 64
    image = Image.new('RGB', (1400, 1600), 'white')
    draw = ImageDraw.Draw(image)
    text = ('Fictional supplier offer\nQuantity 10 units\nUnit price GBP 25.00\n'
            'Total GBP 250.00\nVAT excluded. Warranty 24 months.')
    font = ImageFont.load_default(size=42)
    for number, line in enumerate(text.splitlines()):
        draw.text((90, 100 + number * 160), line, font=font, fill='black')
    stream = io.BytesIO()
    image.save(stream, 'PDF', resolution=150)
    image.close()
    raw = stream.getvalue()
    started = monotonic()
    with TemporaryDirectory(prefix='saqr-ocr-smoke-') as folder:
        path = Path(folder) / 'authored-scan.pdf'
        path.write_bytes(raw)
        pages = extract_pages(path, 'application/pdf')
        assert len(pages) == 1
        page = pages[0]
        assert 'GBP 250.00' in page['text'] and 'Warranty 24 months' in page['text']
        assert page['reading']['method'] == 'local_ocr'
        assert page['reading']['original_review_required'] is True
        assert page['reading']['engine_sha256'] == engine['engine_sha256']
        assert page['reading']['data_sha256'] == engine['data_sha256']
        assert retained_document_text(path, 'application/pdf', pages) == page['text']
        offer = extract_table_offer(pages)
        validate_sources(offer, pages)
        assert not any(charge.kind == 'tax' and charge.amount is not None for charge in offer.charges)
        with patch.object(ocr.shutil, 'which', return_value=None):
            try:
                extract_pages(path, 'application/pdf')
            except UnsupportedDocument as exc:
                assert 'local Tesseract' in str(exc)
            else:
                raise AssertionError('Missing OCR engine was accepted')
        assert sha256(path.read_bytes()).hexdigest() == sha256(raw).hexdigest()
    assert ocr.engine_identity()[1] == engine
    print(json.dumps({'status': 'passed', 'scope': 'authored offline image OCR smoke only',
        'platform': platform.machine(), 'python': platform.python_version(), 'sqlite': sqlite3.sqlite_version,
        'pypdfium2': version('pypdfium2'), 'pillow': version('pillow'), 'ocr': engine,
        'seconds': monotonic() - started, 'original_review_required': True,
        'independent_quality': 'not_established', 'native_store_opened': False}, sort_keys=True))


if __name__ == '__main__':
    main()
