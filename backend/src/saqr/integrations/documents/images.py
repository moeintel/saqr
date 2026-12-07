"""Bounded full-page pixels with native original/selection provenance."""
from __future__ import annotations

from io import BytesIO
from pathlib import Path
import hashlib
import importlib.metadata
import math
import os
import stat
from time import monotonic

from saqr.model_service.images import (ModelImage, MAX_IMAGES, MAX_IMAGE_BYTES,
    MAX_TOTAL_IMAGE_BYTES, MAX_IMAGE_PIXELS, MAX_DIMENSION)
from saqr.storage.database import read_json, json_digest

MAX_ORIGINAL_BYTES = 25 * 1024 * 1024
MAX_SOURCE_PIXELS = 12_000_000


def _unsupported(message):
    from .parser import UnsupportedDocument
    return UnsupportedDocument(message)


def is_raster(path, media_type):
    return Path(path).suffix.lower() in {'.png', '.jpg', '.jpeg'} or media_type in {'image/png', 'image/jpeg'}


def _png(image, *, original_sha256, page, renderer, orientation):
    from PIL import Image, __version__ as pillow_version
    if image.width < 1 or image.height < 1 or image.width * image.height > MAX_SOURCE_PIXELS:
        raise _unsupported('Image source exceeds the complete-page pixel bound')
    image = image.convert('RGBA' if 'A' in image.getbands() or 'transparency' in image.info else 'RGB')
    try:
        image.thumbnail((MAX_DIMENSION, MAX_DIMENSION), Image.Resampling.LANCZOS)
        width, height = image.size
        if width * height > MAX_IMAGE_PIXELS:
            raise _unsupported('Rendered image exceeds the model-input pixel bound')
        output = BytesIO()
        image.save(output, format='PNG', compress_level=9, optimize=False)
        data = output.getvalue()
    finally:
        image.close()
    if len(data) > MAX_IMAGE_BYTES:
        raise _unsupported('Complete page PNG exceeds the image-input byte bound; no page was cropped or skipped')
    descriptor = {'version': 1, 'page': page, 'original_sha256': original_sha256,
        'image_sha256': hashlib.sha256(data).hexdigest(), 'media_type': 'image/png',
        'width': width, 'height': height,
        'renderer': {**renderer, 'pillow_version': pillow_version},
        'settings': {'max_dimension': MAX_DIMENSION, 'resize': 'lanczos_full_page',
                     'encoding': 'PNG', 'compress_level': 9, 'orientation': orientation}}
    return page, data, descriptor


def render_inputs(raw, media_type, suffix, *, pages=()):
    """Render every selected page, or reject the entire bounded selection."""
    if not isinstance(raw, bytes) or not raw or len(raw) > MAX_ORIGINAL_BYTES:
        raise _unsupported('Original image source exceeds the retained-byte bound')
    original_sha256 = hashlib.sha256(raw).hexdigest()
    deadline = monotonic() + 60
    if is_raster('source' + suffix, media_type):
        from PIL import Image, ImageOps, UnidentifiedImageError
        if pages:
            raise _unsupported('PDF page selection cannot be applied to a raster image')
        try:
            with Image.open(BytesIO(raw)) as source:
                if source.format not in {'PNG', 'JPEG'} or getattr(source, 'n_frames', 1) != 1:
                    raise _unsupported('Only single-frame PNG and JPEG image originals are supported')
                if source.width * source.height > MAX_SOURCE_PIXELS:
                    raise _unsupported('Image source exceeds the complete-page pixel bound')
                oriented = ImageOps.exif_transpose(source)
                try:
                    result = [_png(oriented, original_sha256=original_sha256, page=1,
                        renderer={'name': 'pillow', 'version': importlib.metadata.version('Pillow')},
                        orientation='exif_transpose')]
                finally:
                    oriented.close()
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
            raise _unsupported('The complete raster original could not be decoded') from exc
    else:
        if suffix.lower() != '.pdf' and media_type != 'application/pdf':
            raise _unsupported('Direct image input requires a PNG, JPEG or explicitly selected PDF page')
        if (not isinstance(pages, (tuple, list)) or not 1 <= len(pages) <= MAX_IMAGES
                or any(type(number) is not int or number < 1 for number in pages)
                or len(set(pages)) != len(pages)):
            raise _unsupported('Select at most four distinct PDF pages for direct image input')
        try:
            import pypdfium2 as pdfium
        except ImportError as exc:
            raise _unsupported('Install the document-ocr extra for bounded PDF image rendering') from exc
        result = []
        try:
            with pdfium.PdfDocument(raw) as document:
                if max(pages) > len(document):
                    raise _unsupported('Image page selection is outside this PDF document')
                for number in sorted(pages):
                    if monotonic() > deadline:
                        raise _unsupported('Complete image rendering exceeded its finite deadline')
                    page = document[number - 1]
                    bitmap = None
                    try:
                        width, height = page.get_size()
                        if not all(math.isfinite(v) and v > 0 for v in (width, height)):
                            raise _unsupported('PDF page dimensions are invalid')
                        bitmap = page.render(scale=MAX_DIMENSION / max(width, height))
                        image = bitmap.to_pil()
                        try:
                            result.append(_png(image, original_sha256=original_sha256, page=number,
                                renderer={'name': 'pypdfium2', 'version': importlib.metadata.version('pypdfium2')},
                                orientation='pdf_page_rotation'))
                        finally:
                            image.close()
                    finally:
                        if bitmap is not None:
                            bitmap.close()
                        page.close()
        except (ValueError, RuntimeError) as exc:
            raise _unsupported('The complete selected PDF image input could not be rendered') from exc
    if len(result) > MAX_IMAGES or sum(len(data) for _, data, _ in result) > MAX_TOTAL_IMAGE_BYTES:
        raise _unsupported('Complete selected images exceed the model-input bound; no image was skipped')
    if monotonic() > deadline:
        raise _unsupported('Complete image rendering exceeded its finite deadline')
    return tuple(result)


def raster_page(path, media_type):
    with Path(path).open('rb') as stream:
        raw = stream.read(MAX_ORIGINAL_BYTES + 1)
    _, _, descriptor = render_inputs(raw, media_type, Path(path).suffix)[0]
    return {'page': 1, 'label': 'Image 1 · original review required', 'text': '', 'rows': [],
        'reading': {'method': 'native_image', 'selection': 'uploaded_image',
            'original_review_required': True, 'image_input': descriptor,
            'notice': 'Visual-only original; no OCR text or financial facts have been extracted.'}}


def _current_document(repository, case_id, document_id):
    repository.require_result_read(case_id)
    repository.require_case(case_id)
    doc = repository.database.fetch_one('SELECT * FROM documents WHERE id=? AND case_id=?', (document_id, case_id))
    if not doc or doc['extraction_status'] != 'extracted':
        raise ValueError('The retained image document is unavailable in this case')
    if doc.get('supplier_id'):
        repository.require_supplier(case_id, doc['supplier_id'])
    return doc


def _original(repository, case_id, document_id, doc):
    configured = getattr(repository.database, 'document_root', None)
    if configured is None:
        raise ValueError('The native document storage root is not bound')
    root = Path(configured)
    source = Path(doc['storage_path'])
    expected = root / case_id
    try:
        if (not root.is_absolute() or root.is_symlink() or root.resolve(strict=True) != root
                or expected.parent != root or expected.is_symlink() or source.is_symlink()
                or source.resolve(strict=True).parent != expected or source.parent != expected
                or not source.name.startswith(document_id + '-')):
            raise ValueError('The original image source is outside its native case storage')
        fd = os.open(source, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(fd, 'rb') as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError('The original image source is not a regular file')
            raw = stream.read(MAX_ORIGINAL_BYTES + 1)
    except (OSError, RuntimeError):
        raise ValueError('The retained original image source is unavailable') from None
    if len(raw) > MAX_ORIGINAL_BYTES or hashlib.sha256(raw).hexdigest() != doc['sha256']:
        raise ValueError('The original image source bytes changed')
    return raw


def document_images(repository, case_id, document_id):
    """Return only newly recorded exact image inputs, under current native rights."""
    doc = _current_document(repository, case_id, document_id)
    pages = read_json(doc['pages_json'], [])
    selected = [page for page in pages if 'image_input' in page.get('reading', {})]
    if not selected:
        return ()  # Historical OCR selection alone never enables pixel disclosure.
    if not 1 <= len(selected) <= MAX_IMAGES:
        raise ValueError('The complete recorded image selection exceeds its bound')
    raster = is_raster(doc['storage_path'], doc['media_type'])
    explicit = [page['page'] for page in pages if page.get('reading', {}).get('selection') == 'explicit_page']
    numbers = [page['page'] for page in selected]
    if (any(type(number) is not int or number < 1 for number in numbers)
            or len(set(numbers)) != len(numbers)
            or any(page['reading'].get('original_review_required') is not True
                   or page['reading'].get('method') not in {'native_image', 'local_ocr'} for page in selected)
            or (raster and (len(pages) != 1 or numbers != [1] or explicit
                           or selected[0]['reading'].get('selection') != 'uploaded_image'
                           or selected[0]['reading'].get('method') != 'native_image'))
            or (not raster and sorted(numbers) != sorted(explicit))):
        raise ValueError('The complete recorded image selection is inconsistent')
    receipts = repository.database.fetch_all("SELECT detail_json FROM audit_log WHERE case_id=? AND event_type='document_uploaded' AND json_extract(detail_json,'$.document_id')=?", (case_id, document_id))
    if len(receipts) != 1 or read_json(receipts[0]['detail_json']).get('image_pages') != sorted(explicit):
        raise ValueError('The native image upload selection receipt is unavailable')
    raw = _original(repository, case_id, document_id, doc)
    rendered = render_inputs(raw, doc['media_type'], Path(doc['storage_path']).suffix,
                             pages=tuple(numbers) if not raster else ())
    retained = {page['page']: page['reading']['image_input'] for page in selected}
    if any(json_digest(retained[number]) != json_digest(descriptor) for number, _, descriptor in rendered):
        raise ValueError('The immutable recorded image representation changed')
    images = tuple(ModelImage(document_id=document_id, page=number, original_sha256=doc['sha256'],
        media_type=descriptor['media_type'], data=data, width=descriptor['width'], height=descriptor['height'])
        for number, data, descriptor in rendered)
    current_raw = _original(repository, case_id, document_id, doc)
    latest = _current_document(repository, case_id, document_id)
    if latest != doc or current_raw != raw:
        raise ValueError('The image source changed during native verification')
    return images
