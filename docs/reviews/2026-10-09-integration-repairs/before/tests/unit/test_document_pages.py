"""Source pages preserve table order and stored workbook values."""
from zipfile import ZipFile

from pypdf import PdfWriter
from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject

from saqr.integrations.documents.parser import extract_pages


def test_pdf_rows_keep_page_and_column_order_and_exclude_off_page_text(tmp_path):
    writer = PdfWriter()
    for index in range(2):
        page = writer.add_blank_page(width=400, height=400)
        font = DictionaryObject({NameObject('/Type'): NameObject('/Font'), NameObject('/Subtype'): NameObject('/Type1'), NameObject('/BaseFont'): NameObject('/Helvetica')})
        page[NameObject('/Resources')] = DictionaryObject({NameObject('/Font'): DictionaryObject({NameObject('/F1'): writer._add_object(font)})})
        stream = DecodedStreamObject()
        stream.set_data((f'BT /F1 10 Tf 1 0 0 1 20 350 Tm (Service {index+1}) Tj ET '
                         'BT /F1 10 Tf 1 0 0 1 200 350 Tm (100) Tj ET '
                         'BT /F1 10 Tf 1 0 0 1 20 330 Tm (Second row) Tj ET '
                         'BT /F1 10 Tf 1 0 0 1 20 500 Tm (Off page hidden amount 999) Tj ET').encode())
        page[NameObject('/Contents')] = writer._add_object(stream)
    path = tmp_path/'table.pdf'
    writer.write(path)
    pages = extract_pages(path, 'application/pdf')
    assert [page['page'] for page in pages] == [1, 2]
    assert pages[0]['rows'][0]['text'] == 'Service 1 | 100'
    assert pages[1]['rows'][0]['text'] == 'Service 2 | 100'
    assert 'Second row' in pages[0]['text']
    assert '999' not in pages[0]['text']


def test_xlsx_reads_cached_formula_values_and_flags_missing_results(tmp_path):
    path = tmp_path/'offer.xlsx'
    with ZipFile(path, 'w') as archive:
        archive.writestr('xl/workbook.xml', '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Services" sheetId="1" r:id="rId1"/></sheets></workbook>')
        archive.writestr('xl/_rels/workbook.xml.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>')
        archive.writestr('xl/sharedStrings.xml', '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><si><t>Lunch</t></si></sst>')
        archive.writestr('xl/worksheets/sheet1.xml', '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="inlineStr"><is><t>AED</t></is></c><c r="C1"><v>100</v></c><c r="D1"><f>C1*2</f><v>200</v></c><c r="E1"><f>C1*3</f></c></row></sheetData></worksheet>')
    pages = extract_pages(path, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    assert pages[0]['label'] == 'Services'
    assert 'A1: Lunch | B1: AED | C1: 100 | D1: 200' in pages[0]['text']
    assert 'E1: [Formula has no stored result; requires verification]' in pages[0]['text']
    assert '300' not in pages[0]['text']


def test_pdf_honours_transformed_clipping_restore_and_invisible_text(tmp_path):
    writer = PdfWriter()
    page = writer.add_blank_page(width=400, height=400)
    font = DictionaryObject({NameObject('/Type'): NameObject('/Font'), NameObject('/Subtype'): NameObject('/Type1'), NameObject('/BaseFont'): NameObject('/Helvetica')})
    page[NameObject('/Resources')] = DictionaryObject({NameObject('/Font'): DictionaryObject({NameObject('/F1'): writer._add_object(font)})})
    stream = DecodedStreamObject()
    stream.set_data(b'q 1 0 0 1 20 20 cm 0 200 300 150 re W n '
                    b'BT /F1 10 Tf 1 0 0 1 20 300 Tm (Visible price) Tj ET '
                    b'BT /F1 10 Tf 1 0 0 1 20 100 Tm (Clipped duplicate payment) Tj ET '
                    b'q 0 250 300 100 re W n '
                    b'BT /F1 10 Tf 1 0 0 1 20 230 Tm (Nested clipped text) Tj ET Q '
                    b'BT /F1 10 Tf 1 0 0 1 20 230 Tm (Restored outer clip) Tj ET Q '
                    b'BT /F1 10 Tf 1 0 0 1 20 100 Tm (Visible after restore) Tj ET '
                    b'q BT /F1 10 Tf 3 Tr 1 0 0 1 20 80 Tm (Invisible price) Tj ET Q')
    page[NameObject('/Contents')] = writer._add_object(stream)
    path = tmp_path/'clipped.pdf'
    writer.write(path)
    text = extract_pages(path, 'application/pdf')[0]['text']
    assert all(value in text for value in ['Visible price', 'Restored outer clip', 'Visible after restore'])
    assert all(value not in text for value in ['Clipped duplicate', 'Nested clipped', 'Invisible price'])


def test_csv_is_decoded_before_the_generic_text_media_type(tmp_path):
    path=tmp_path/'offer.csv';path.write_text('"Stage, lighting",1,1000\n"- Venue hire is not included."\n')
    pages=extract_pages(path,'text/csv')
    assert pages[0]['text']=='Stage, lighting | 1 | 1000\n- Venue hire is not included.'
