"""Fictional transformed PDF forms; preserve the original pinned page tests."""
import pytest
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject, ArrayObject, FloatObject
from saqr.integrations.documents.parser import extract_pages, UnsupportedDocument


def form_pdf(path, *, nested=False, repeated=False):
    """A fictional wide quotation placed in a scaled, bounded PDF form."""
    writer=PdfWriter()
    page=writer.add_blank_page(width=612,height=792)
    font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),
        NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
    resources=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):writer._add_object(font)})})
    form=DecodedStreamObject()
    form.update({NameObject('/Type'):NameObject('/XObject'),NameObject('/Subtype'):NameObject('/Form'),
        NameObject('/BBox'):ArrayObject([FloatObject(x) for x in (0,0,1100,800)]),
        NameObject('/Matrix'):ArrayObject([FloatObject(x) for x in (1,0,0,1,10,20)]),
        NameObject('/Resources'):resources})
    form.set_data(b'BT /F1 16 Tf 1 0 0 1 900 700 Tm (NET 45) Tj ET '
        b'BT /F1 16 Tf 1 0 0 1 900 650 Tm (Expires 2099-12-31) Tj ET '
        b'BT /F1 16 Tf 1 0 0 1 900 600 Tm (Extended USD 5000.00) Tj ET '
        b'BT /F1 16 Tf 1 0 0 1 900 550 Tm (Total USD 5250.00) Tj ET '
        b'BT /F1 16 Tf 1 0 0 1 1200 550 Tm (Outside form 99999) Tj ET '
        b'q BT /F1 16 Tf 3 Tr 1 0 0 1 900 500 Tm (Invisible 88888) Tj ET Q '
        b'q 0 0 800 800 re W n '
        b'BT /F1 16 Tf 1 0 0 1 900 450 Tm (Clipped 77777) Tj ET Q')
    reference=writer._add_object(form)
    if nested:
        outer=DecodedStreamObject()
        outer.update({NameObject('/Type'):NameObject('/XObject'),NameObject('/Subtype'):NameObject('/Form'),
            NameObject('/BBox'):ArrayObject([FloatObject(x) for x in (0,0,1300,900)]),
            NameObject('/Matrix'):ArrayObject([FloatObject(x) for x in (.8,0,0,.8,25,15)]),
            NameObject('/Resources'):DictionaryObject({NameObject('/XObject'):DictionaryObject({NameObject('/Inner'):reference})})})
        outer.set_data(b'q 1 0 0 1 15 10 cm /Inner Do Q')
        reference=writer._add_object(outer)
    page[NameObject('/Resources')]=DictionaryObject({**resources,
        NameObject('/XObject'):DictionaryObject({NameObject('/Quote'):reference})})
    stream=DecodedStreamObject()
    data=b'q .5 0 0 .5 20 300 cm /Quote Do Q '
    if repeated:data+=b'q .5 0 0 .5 20 -100 cm /Quote Do Q '
    data+=b'BT /F1 10 Tf 1 0 0 1 20 50 Tm (Page footer after form) Tj ET'
    stream.set_data(data)
    page[NameObject('/Contents')]=writer._add_object(stream)
    writer.write(path)


def test_scaled_form_preserves_text_columns_bounds_and_hidden_text(tmp_path):
    path=tmp_path/'scaled-form.pdf';form_pdf(path)
    page=extract_pages(path,'application/pdf')[0]
    for value in ['NET 45','Expires 2099-12-31','Extended USD 5000.00','Total USD 5250.00','Page footer after form']:
        assert page['text'].count(value)==1
    assert all(value not in page['text'] for value in ['Outside form','Invisible','Clipped'])
    assert all(0<=c['x']<=612 and 0<=c['y']<=792 for row in page['rows'] for c in row['cells'])


def test_nested_form_matrices_and_repeated_draws_preserve_each_visible_occurrence(tmp_path):
    path=tmp_path/'nested-form.pdf';form_pdf(path,nested=True,repeated=True)
    page=extract_pages(path,'application/pdf')[0]
    for value in ['NET 45','Expires 2099-12-31','Extended USD 5000.00','Total USD 5250.00']:
        assert page['text'].count(value)==2
    assert page['text'].count('Page footer after form')==1
    assert all(value not in page['text'] for value in ['Outside form','Invisible','Clipped'])


def test_rotated_form_bbox_does_not_use_its_larger_enclosing_rectangle(tmp_path):
    writer=PdfWriter();page=writer.add_blank_page(width=400,height=400)
    font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),
        NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
    form=DecodedStreamObject()
    form.update({NameObject('/Type'):NameObject('/XObject'),NameObject('/Subtype'):NameObject('/Form'),
        NameObject('/BBox'):ArrayObject([FloatObject(x) for x in (0,0,100,100)]),
        NameObject('/Matrix'):ArrayObject([FloatObject(x) for x in (.707,.707,-.707,.707,200,200)]),
        NameObject('/Resources'):DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):writer._add_object(font)})})})
    form.set_data(b'BT /F1 6 Tf 1 0 0 1 20 20 Tm (Visible rotated amount) Tj ET '
                  b'BT /F1 6 Tf 1 0 0 1 -10 80 Tm (Hidden corner amount) Tj ET')
    page[NameObject('/Resources')]=DictionaryObject({NameObject('/XObject'):DictionaryObject({NameObject('/Quote'):writer._add_object(form)})})
    stream=DecodedStreamObject();stream.set_data(b'/Quote Do')
    page[NameObject('/Contents')]=writer._add_object(stream)
    path=tmp_path/'rotated-form.pdf';writer.write(path)
    text=extract_pages(path,'application/pdf')[0]['text']
    assert 'Visible rotated amount' in text
    assert 'Hidden corner amount' not in text


def test_malformed_form_cannot_be_silently_imported_as_a_partial_page(tmp_path):
    path=tmp_path/'malformed-form.pdf';form_pdf(path)
    writer=PdfWriter(clone_from=PdfReader(path))
    writer.pages[0]['/Resources']['/XObject']['/Quote'][NameObject('/Matrix')]=ArrayObject([FloatObject(1)])
    broken=tmp_path/'broken.pdf';writer.write(broken)
    with pytest.raises(UnsupportedDocument,match='completely read'):
        extract_pages(broken,'application/pdf')
