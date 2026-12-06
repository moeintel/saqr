"""Explicit image-page reading has one primary source and one shared OCR budget."""

from copy import deepcopy
from time import monotonic

import pytest
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject, NumberObject

from saqr.integrations.documents import ocr
from saqr.integrations.documents.parser import UnsupportedDocument, extract_pages, extract_text, retained_document_text


def _pdf(tmp_path, layers):
    writer = PdfWriter()
    for text, image in layers:
        page = writer.add_blank_page(width=400, height=400)
        font = DictionaryObject({NameObject('/Type'): NameObject('/Font'),
            NameObject('/Subtype'): NameObject('/Type1'), NameObject('/BaseFont'): NameObject('/Helvetica')})
        resources = DictionaryObject({NameObject('/Font'): DictionaryObject({NameObject('/F1'): writer._add_object(font)})})
        content = f'BT /F1 10 Tf 1 0 0 1 20 350 Tm ({text}) Tj ET '.encode()
        if image:
            bitmap = DecodedStreamObject()
            bitmap.set_data(b'\xff\xff\xff')
            bitmap.update({NameObject('/Type'): NameObject('/XObject'), NameObject('/Subtype'): NameObject('/Image'),
                NameObject('/Width'): NumberObject(1), NameObject('/Height'): NumberObject(1),
                NameObject('/ColorSpace'): NameObject('/DeviceRGB'), NameObject('/BitsPerComponent'): NumberObject(8)})
            resources[NameObject('/XObject')] = DictionaryObject({NameObject('/Im1'): writer._add_object(bitmap)})
            content += b'q 100 0 0 100 20 100 cm /Im1 Do Q'
        page[NameObject('/Resources')] = resources
        stream = DecodedStreamObject(); stream.set_data(content)
        page[NameObject('/Contents')] = writer._add_object(stream)
    path = tmp_path/'layers.pdf'; writer.write(path)
    return path


def _fake_ocr(monkeypatch, *, fail_at=None):
    calls = []
    identity = {'engine': 'authored-local-test'}

    def read(path, index, budget):
        calls.append((index, id(budget), budget['deadline'], budget['pages'], budget['pixels']))
        if index == fail_at:
            raise UnsupportedDocument('Authored image-page failure; no partial result')
        if budget['pages'] >= ocr.MAX_OCR_PAGES:
            raise UnsupportedDocument('PDF exceeds the twenty-page OCR bound')
        budget['pages'] += 1; budget['pixels'] += 100
        budget['engine'] = identity
        text = f'OCR page {index+1}: GBP 100.00; dimension 1500 mm'
        rows = [{'y': 300, 'text': text, 'cells': [{'x': 20, 'y': 300, 'text': text, 'confidence': 90}]}]
        return {'page': index+1, 'label': f'Page {index+1} · OCR draft', 'text': text, 'rows': rows,
                'reading': {'method': 'local_ocr', 'version': 2, 'original_review_required': True}}

    monkeypatch.setattr(ocr, 'read_page', read)
    monkeypatch.setattr(ocr, 'engine_identity', lambda **kwargs: ('authored-test', identity))
    return calls


def test_explicit_mixed_page_replaces_primary_and_retains_native_layer_exactly(tmp_path, monkeypatch):
    path = _pdf(tmp_path, [('Native price GBP 100.00', True)])
    native = extract_pages(path, 'application/pdf')[0]
    calls = _fake_ocr(monkeypatch)
    pages = extract_pages(path, 'application/pdf', image_pages=(1,))
    selected = pages[0]
    assert [call[0] for call in calls] == [0]
    assert selected['reading']['selection'] == 'explicit_page'
    assert selected['reading']['native_text_layer'] == {'text': native['text'], 'rows': native['rows']}
    assert selected['reading']['original_review_required']
    assert 'Native price' not in selected['text']
    assert selected['text'].count('100.00') == 1
    assert len(selected['rows']) == 1 and selected['rows'][0]['cells'][0]['confidence'] == 90
    assert retained_document_text(path, 'application/pdf', pages) == selected['text']
    # Comparison data is not a second canonical price or a mutation of the prior read.
    assert native['text'] == 'Native price GBP 100.00'
    assert 'native_text_layer' not in native['reading']


def test_native_page_with_image_discloses_unread_images_without_running_ocr(tmp_path, monkeypatch):
    path = _pdf(tmp_path, [('Specifications', True), ('Plain native text', False)])
    monkeypatch.setattr(ocr, 'read_page', lambda *args: pytest.fail('Unselected native pages do not start OCR'))
    pages = extract_pages(path, 'application/pdf')
    assert pages[0]['text'] == 'Specifications'
    assert pages[0]['reading'] == {'method': 'native_pdf', 'image_text': 'not_read', 'original_review_required': True}
    assert 'reading' not in pages[1]
    assert retained_document_text(path, 'application/pdf', pages) == extract_text(path, 'application/pdf')


def test_selected_page_need_not_contain_an_image_resource(tmp_path, monkeypatch):
    path = _pdf(tmp_path, [('Noisy native or vector page', False)])
    calls = _fake_ocr(monkeypatch)
    page = extract_pages(path, 'application/pdf', image_pages=(1,))[0]
    assert [call[0] for call in calls] == [0]
    assert page['reading']['native_text_layer']['text'] == 'Noisy native or vector page'
    assert page['reading']['selection'] == 'explicit_page'


def test_automatic_and_selected_image_reads_share_original_budget_and_page_order(tmp_path, monkeypatch):
    path = _pdf(tmp_path, [('', True), ('Specifications', True), ('Native text', True)])
    calls = _fake_ocr(monkeypatch)
    before = monotonic()
    pages = extract_pages(path, 'application/pdf', image_pages=(2,))
    assert [call[0] for call in calls] == [0, 1]
    assert calls[0][1:3] == calls[1][1:3]
    assert before < calls[0][2] <= monotonic()+ocr.OCR_SECONDS
    assert [(call[3], call[4]) for call in calls] == [(0, 0), (1, 100)]
    assert 'selection' not in pages[0]['reading']
    assert 'native_text_layer' not in pages[0]['reading']
    assert pages[1]['reading']['selection'] == 'explicit_page'
    assert pages[2]['reading']['image_text'] == 'not_read'
    assert [page['page'] for page in pages] == [1, 2, 3]
    assert retained_document_text(path, 'application/pdf', pages) == '\n\n'.join(page['text'] for page in pages)


@pytest.mark.parametrize('selection', [(0,), (-1,), (True,), (1.0,), (1, 1), (3,), '1', None,
                                       tuple(range(1, 22))])
def test_bad_selection_is_rejected_before_any_image_read(tmp_path, monkeypatch, selection):
    path = _pdf(tmp_path, [('Native 1', True), ('Native 2', True)])
    monkeypatch.setattr(ocr, 'read_page', lambda *args: pytest.fail('Invalid selection must be rejected before OCR'))
    with pytest.raises(UnsupportedDocument):
        extract_pages(path, 'application/pdf', image_pages=selection)


def test_non_pdf_selection_is_rejected_without_reading_the_source(tmp_path):
    with pytest.raises(UnsupportedDocument, match='only for PDF'):
        extract_pages(tmp_path/'absent.txt', 'text/plain', image_pages=(1,))


def test_later_selected_page_failure_withholds_the_whole_new_read(tmp_path, monkeypatch):
    path = _pdf(tmp_path, [('Native 1', True), ('Native 2', True)])
    original = deepcopy(extract_pages(path, 'application/pdf'))
    calls = _fake_ocr(monkeypatch, fail_at=1)
    with pytest.raises(UnsupportedDocument, match='no partial result'):
        extract_pages(path, 'application/pdf', image_pages=(1, 2))
    assert [call[0] for call in calls] == [0, 1]
    assert original[0]['text'] == 'Native 1' and original[1]['text'] == 'Native 2'
    assert all(page['reading']['image_text'] == 'not_read' for page in original)


def test_automatic_pages_also_count_against_the_twenty_page_bound(tmp_path, monkeypatch):
    path = _pdf(tmp_path, [('', True), *[('Native page', True)]*20])
    calls = _fake_ocr(monkeypatch)
    with pytest.raises(UnsupportedDocument, match='twenty-page'):
        extract_pages(path, 'application/pdf', image_pages=tuple(range(2, 22)))
    assert len(calls) == 21 and calls[-1][3] == 20
