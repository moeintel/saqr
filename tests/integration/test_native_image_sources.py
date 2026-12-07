"""Authored image sources retain pixels and uncertainty, never invented text."""
from copy import deepcopy
from io import BytesIO
from pathlib import Path
import hashlib
import random

import pytest
from PIL import Image
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject

from conftest import create_case
from test_goal_first_intake import enable
from saqr.controls.operations import acting_as
from saqr.integrations.documents import images, ocr
from saqr.integrations.documents.parser import extract_pages, retained_document_text, UnsupportedDocument
from saqr.storage.database import json_text, read_json


def png_bytes(size=(80, 40), *, noise=False):
    image = (Image.frombytes('RGB', size, random.Random(7).randbytes(size[0]*size[1]*3))
             if noise else Image.new('RGB', size, 'white'))
    output = BytesIO()
    image.save(output, 'PNG')
    image.close()
    return output.getvalue()


def pdf_bytes(count=1):
    writer = PdfWriter()
    for index in range(count):
        page = writer.add_blank_page(width=400, height=300)
        font = DictionaryObject({NameObject('/Type'): NameObject('/Font'),
            NameObject('/Subtype'): NameObject('/Type1'), NameObject('/BaseFont'): NameObject('/Helvetica')})
        page[NameObject('/Resources')] = DictionaryObject({NameObject('/Font'):
            DictionaryObject({NameObject('/F1'): writer._add_object(font)})})
        stream = DecodedStreamObject()
        stream.set_data(f'BT /F1 12 Tf 20 250 Td (Native drawing note {index+1}) Tj ET'.encode())
        page[NameObject('/Contents')] = writer._add_object(stream)
    output = BytesIO(); writer.write(output)
    return output.getvalue()


def missing_ocr(*args, **kwargs):
    raise UnsupportedDocument('Image-only PDF needs local Tesseract with English data; no OCR was attempted')


def test_raster_has_pixels_and_no_fabricated_OCR_or_financial_text(tmp_path):
    path = tmp_path/'drawing.png'; raw = png_bytes(); path.write_bytes(raw)
    pages = extract_pages(path, 'image/png')
    assert len(pages) == 1 and pages[0]['text'] == '' and pages[0]['rows'] == []
    reading = pages[0]['reading']
    assert reading['method'] == 'native_image' and reading['original_review_required'] is True
    assert 'OCR' in reading['notice'] and retained_document_text(path, 'image/png', pages) == ''
    descriptor = reading['image_input']
    number, data, regenerated = images.render_inputs(raw, 'image/png', '.png')[0]
    assert number == 1 and descriptor == regenerated
    assert descriptor['original_sha256'] == hashlib.sha256(raw).hexdigest()
    assert descriptor['image_sha256'] == hashlib.sha256(data).hexdigest()
    assert (descriptor['width'], descriptor['height']) == (80, 40)
    assert set(descriptor).isdisjoint({'data', 'path', 'text'})


def test_jpeg_orientation_is_explicit_and_full_page_is_preserved():
    source = Image.new('RGB', (20, 40), 'white'); exif = Image.Exif(); exif[274] = 6
    output = BytesIO(); source.save(output, 'JPEG', exif=exif); source.close()
    _, data, descriptor = images.render_inputs(output.getvalue(), 'image/jpeg', '.jpg')[0]
    with Image.open(BytesIO(data)) as decoded:
        assert decoded.size == (40, 20)
    assert descriptor['settings']['orientation'] == 'exif_transpose'


def test_large_raster_keeps_entire_page_with_recorded_resize():
    _, data, descriptor = images.render_inputs(png_bytes((1600, 1200)), 'image/png', '.png')[0]
    with Image.open(BytesIO(data)) as decoded:
        assert decoded.size == (1280, 960)
    assert descriptor['settings']['resize'] == 'lanczos_full_page'


def test_unbounded_encoded_page_is_rejected_without_quality_search_or_cropping():
    with pytest.raises(UnsupportedDocument):
        images.render_inputs(png_bytes((400, 400), noise=True), 'image/png', '.png')


def test_multiframe_and_non_raster_disguised_as_png_are_rejected():
    first = Image.new('RGB', (20, 20), 'white'); second = Image.new('RGB', (20, 20), 'black')
    output = BytesIO(); first.save(output, 'PNG', save_all=True, append_images=[second])
    with pytest.raises(UnsupportedDocument):
        images.render_inputs(output.getvalue(), 'image/png', '.png')
    output = BytesIO(); first.save(output, 'GIF')
    with pytest.raises(UnsupportedDocument):
        images.render_inputs(output.getvalue(), 'image/png', '.png')
    first.close(); second.close()


def test_new_selected_pdf_has_real_full_page_pixels_when_OCR_is_unavailable(tmp_path, monkeypatch):
    monkeypatch.setattr(ocr, 'read_page', missing_ocr)
    path = tmp_path/'drawing.pdf'; path.write_bytes(pdf_bytes(2))
    pages = extract_pages(path, 'application/pdf', image_pages=(2,), image_inputs=True)
    assert len(pages) == 2 and 'image_input' not in pages[0].get('reading', {})
    selected = pages[1]
    assert selected['text'] == 'Native drawing note 2' and selected['rows']
    assert selected['reading']['method'] == 'native_image'
    assert selected['reading']['selection'] == 'explicit_page'
    assert selected['reading']['native_text_layer']['text'] == selected['text']
    assert selected['reading']['image_text'] == 'not_read'
    assert selected['reading']['image_input']['page'] == 2
    assert selected['reading']['image_input']['renderer']['name'] == 'pypdfium2'
    assert selected['reading']['image_input']['original_sha256'] == hashlib.sha256(path.read_bytes()).hexdigest()


def test_selected_blank_pdf_is_honestly_visual_only_without_OCR(tmp_path, monkeypatch):
    writer = PdfWriter(); writer.add_blank_page(width=200, height=400)
    path = tmp_path/'image-only.pdf'; writer.write(path)
    monkeypatch.setattr(ocr, 'read_page', missing_ocr)
    pages = extract_pages(path, 'application/pdf', image_pages=(1,), image_inputs=True)
    assert pages[0]['text'] == '' and pages[0]['rows'] == []
    assert retained_document_text(path, 'application/pdf', pages) == ''
    assert pages[0]['reading']['original_review_required'] is True


def test_failed_or_partial_OCR_is_not_misreported_as_missing_installation(tmp_path, monkeypatch):
    path = tmp_path/'drawing.pdf'; path.write_bytes(pdf_bytes())
    def partial(*args):
        raise UnsupportedDocument('OCR disagreements exceed the complete-page bound')
    monkeypatch.setattr(ocr, 'read_page', partial)
    with pytest.raises(UnsupportedDocument, match='disagreements'):
        extract_pages(path, 'application/pdf', image_pages=(1,), image_inputs=True)


def test_old_selected_pdf_keeps_old_OCR_path_and_no_automatic_image_descriptor(tmp_path, monkeypatch):
    path = tmp_path/'legacy.pdf'; path.write_bytes(pdf_bytes(5))
    def legacy(path, index, budget):
        return {'page':index+1, 'label':'OCR draft', 'text':f'Prior OCR {index}', 'rows':[],
                'reading':{'method':'local_ocr','original_review_required':True}}
    monkeypatch.setattr(ocr, 'read_page', legacy)
    pages = extract_pages(path, 'application/pdf', image_pages=(1,2,3,4,5))
    assert len(pages) == 5 and all('image_input' not in p['reading'] for p in pages)
    with pytest.raises(UnsupportedDocument):
        extract_pages(path, 'application/pdf', image_pages=(1,2,3,4,5), image_inputs=True)


def test_all_four_selected_full_pages_are_returned_in_native_order():
    result = images.render_inputs(pdf_bytes(4), 'application/pdf', '.pdf', pages=(4,2,3,1))
    assert [number for number, _, _ in result] == [1,2,3,4]
    assert all(descriptor['page'] == number and data.startswith(b'\x89PNG\r\n\x1a\n')
               for number, data, descriptor in result)


def test_small_compressed_source_still_obeys_decoded_pixel_limit():
    with pytest.raises(UnsupportedDocument, match='pixel bound'):
        images.render_inputs(png_bytes((4000, 3100)), 'image/png', '.png')


@pytest.fixture
def source(client):
    repository = client.app.state.repository
    actor = enable(client); case = create_case(repository)
    client.app.state.access.grant_case(actor, case, 'owner', granted_by=actor)
    raw = png_bytes()
    response = client.post(f'/api/cases/{case}/documents',
        files={'file':('authored-drawing.png', raw, 'image/png')})
    assert response.status_code == 201, response.text
    document = response.json()['id']
    row = repository.database.fetch_one('SELECT * FROM documents WHERE id=?', (document,))
    assert row['extraction_status'] == 'extracted'
    return client, repository, actor, case, document, row


def test_native_images_and_visual_only_verification_preserve_saved_rows_and_original(source):
    _, repo, actor, case, document, before = source
    with acting_as(actor):
        pixels = images.document_images(repo, case, document)
        verified = repo.verified_document_pages(case, document)
    assert len(pixels) == 1 and verified == read_json(before['pages_json'])
    assert pixels[0].metadata()['document_id'] == document
    assert pixels[0].metadata()['original_sha256'] == before['sha256']
    assert repo.database.fetch_one('SELECT * FROM documents WHERE id=?', (document,)) == before
    assert not repo.database.fetch_all('SELECT * FROM model_calls')
    assert not repo.database.fetch_all('SELECT * FROM outbox')


@pytest.mark.parametrize('damage', ['bytes','descriptor','typed_descriptor','no_review','audit','root','outside','symlink'])
def test_source_or_provenance_damage_never_returns_pixels(source, tmp_path, damage):
    _, repo, actor, case, document, row = source
    path = Path(row['storage_path'])
    if damage == 'bytes': path.write_bytes(path.read_bytes()+b'changed')
    elif damage in {'descriptor','typed_descriptor','no_review'}:
        pages = read_json(row['pages_json'])
        if damage == 'descriptor': pages[0]['reading']['image_input']['width'] += 1
        elif damage == 'typed_descriptor': pages[0]['reading']['image_input']['version'] = True
        else: pages[0]['reading']['original_review_required'] = False
        repo.database.execute('UPDATE documents SET pages_json=? WHERE id=?', (json_text(pages), document))
    elif damage == 'audit':
        repo.database.execute("DELETE FROM audit_log WHERE event_type='document_uploaded' AND json_extract(detail_json,'$.document_id')=?", (document,))
    elif damage == 'root': del repo.database.document_root
    else:
        outside = tmp_path/document; outside.write_bytes(path.read_bytes())
        if damage == 'symlink':
            linked = path.parent/(document+'-link.png'); linked.symlink_to(outside); outside = linked
        repo.database.execute('UPDATE documents SET storage_path=? WHERE id=?', (str(outside), document))
    with acting_as(actor), pytest.raises((ValueError, PermissionError)):
        images.document_images(repo, case, document)


def test_other_case_and_actor_are_denied_before_image_source_read(source, monkeypatch):
    client, repo, actor, case, document, _ = source
    other = create_case(repo)
    with acting_as(actor), pytest.raises((ValueError, PermissionError)):
        images.document_images(repo, other, document)
    stranger = client.app.state.access.upsert_oidc_principal(issuer='urn:test', subject='image-stranger',
        display_name='Authored stranger', email=None)
    client.app.state.access.assign_role(stranger.id, 'buyer', assigned_by=actor)
    def forbidden(*args): raise AssertionError('Source must not be opened')
    monkeypatch.setattr(images, '_original', forbidden)
    with acting_as(stranger.id), pytest.raises(PermissionError):
        images.document_images(repo, case, document)


def test_late_record_change_withholds_completed_pixels(source, monkeypatch):
    _, repo, actor, case, document, _ = source
    original = images.render_inputs
    def change(*args, **kwargs):
        result = original(*args, **kwargs)
        repo.database.execute('UPDATE documents SET filename=? WHERE id=?', ('changed.png', document))
        return result
    monkeypatch.setattr(images, 'render_inputs', change)
    with acting_as(actor), pytest.raises(ValueError, match='changed during'):
        images.document_images(repo, case, document)


def test_original_byte_change_during_rendering_withholds_pixels(source, monkeypatch):
    _, repo, actor, case, document, row = source
    original = images.render_inputs
    def change(*args, **kwargs):
        result = original(*args, **kwargs)
        path = Path(row['storage_path']); path.write_bytes(path.read_bytes()+b'late change')
        return result
    monkeypatch.setattr(images, 'render_inputs', change)
    with acting_as(actor), pytest.raises(ValueError, match='bytes changed'):
        images.document_images(repo, case, document)


def test_rights_are_rechecked_after_the_final_original_byte_read(source, monkeypatch):
    _, repo, actor, case, document, _ = source
    original_read = images._original
    original_rights = repo.require_result_read
    reads = 0
    def read(*args):
        nonlocal reads
        result = original_read(*args)
        reads += 1
        return result
    def rights(*args, **kwargs):
        if reads == 2:
            raise PermissionError('Authored time-only source-access expiry during final read')
        return original_rights(*args, **kwargs)
    monkeypatch.setattr(images, '_original', read)
    monkeypatch.setattr(repo, 'require_result_read', rights)
    with acting_as(actor), pytest.raises(PermissionError, match='expiry'):
        images.document_images(repo, case, document)


def test_descriptor_omission_cannot_turn_an_old_saved_page_into_pixels(source):
    _, repo, actor, case, document, row = source
    pages = read_json(row['pages_json']); pages[0]['reading'].pop('image_input')
    repo.database.execute('UPDATE documents SET pages_json=? WHERE id=?', (json_text(pages), document))
    with acting_as(actor): assert images.document_images(repo, case, document) == ()


def test_new_pdf_upload_and_reread_keep_exact_descriptor_and_selection_receipt(client, monkeypatch):
    monkeypatch.setattr(ocr, 'read_page', missing_ocr)
    repo = client.app.state.repository; actor = enable(client); case = create_case(repo)
    client.app.state.access.grant_case(actor, case, 'owner', granted_by=actor)
    response = client.post(f'/api/cases/{case}/documents?image_pages=2',
        files={'file':('selected-drawing.pdf',pdf_bytes(2),'application/pdf')})
    assert response.status_code == 201, response.text
    document = response.json()['id']; before = repo.database.fetch_one('SELECT * FROM documents WHERE id=?', (document,))
    pages = read_json(before['pages_json'])
    with acting_as(actor):
        assert repo.verified_document_pages(case, document) == pages
        pixels = images.document_images(repo, case, document)
    assert [p.page for p in pixels] == [2]
    assert repo.database.fetch_one('SELECT * FROM documents WHERE id=?', (document,)) == before
    assert not repo.database.fetch_all('SELECT * FROM model_calls')


def test_legacy_descriptor_omission_is_transient_and_preserves_fresh_and_saved_pages(client, monkeypatch):
    import saqr.integrations.documents.parser as parser
    repo = client.app.state.repository; actor = enable(client); case = create_case(repo)
    client.app.state.access.grant_case(actor, case, 'owner', granted_by=actor)
    def authored_ocr(path, index, budget):
        return {'page':index+1,'label':'Page 1 · OCR draft','text':'Exact authored source', 'rows':[],
                'reading':{'method':'local_ocr','original_review_required':True}}
    monkeypatch.setattr(ocr, 'read_page', authored_ocr)
    response = client.post(f'/api/cases/{case}/documents?image_pages=1',
        files={'file':('legacy-selected.pdf',pdf_bytes(),'application/pdf')})
    assert response.status_code == 201
    document = response.json()['id']; row = repo.database.fetch_one('SELECT * FROM documents WHERE id=?', (document,))
    fresh = read_json(row['pages_json']); legacy = deepcopy(fresh)
    legacy[0]['reading'].pop('image_input')
    repo.database.execute('UPDATE documents SET pages_json=? WHERE id=?', (json_text(legacy), document))
    before = repo.database.fetch_one('SELECT * FROM documents WHERE id=?', (document,))
    monkeypatch.setattr(parser, 'extract_pages', lambda *args, **kwargs: fresh)
    with acting_as(actor):
        assert repo.verified_document_pages(case, document) == legacy
        assert images.document_images(repo, case, document) == ()
    assert fresh == read_json(row['pages_json'])
    assert repo.database.fetch_one('SELECT * FROM documents WHERE id=?', (document,)) == before
