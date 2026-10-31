"""Synthetic Word structures retain text and boundaries without treating runs as lines."""
import zipfile

from saqr.integrations.documents.parser import extract_pages, extract_text


NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'


def test_word_runs_tables_breaks_and_separate_text_parts_are_preserved(tmp_path):
    path=tmp_path/'scope.docx'
    body=f'''<w:document xmlns:w="{NS}"><w:body>
      <w:p><w:r><w:t>Supp</w:t></w:r><w:r><w:t>lier must</w:t></w:r>
        <w:r><w:tab/><w:t>provide</w:t><w:br/><w:t>two units.</w:t></w:r></w:p>
      <w:tbl><w:tr><w:tc><w:p><w:r><w:t>Fixed</w:t></w:r></w:p></w:tc>
        <w:tc><w:p><w:r><w:t>Optional</w:t></w:r></w:p></w:tc></w:tr></w:tbl>
      <w:p><w:r><w:t>Before </w:t><w:p><w:r><w:t>nested box</w:t></w:r></w:p>
        <w:t>after</w:t></w:r></w:p>
    </w:body></w:document>'''
    header=f'<w:hdr xmlns:w="{NS}"><w:p><w:r><w:t>Header condition</w:t></w:r></w:p></w:hdr>'
    footer=f'<w:ftr xmlns:w="{NS}"><w:p><w:r><w:t>Footer note</w:t></w:r></w:p></w:ftr>'
    note=f'<w:footnotes xmlns:w="{NS}"><w:footnote><w:p><w:r><w:t>Footnote text</w:t></w:r></w:p></w:footnote></w:footnotes>'
    with zipfile.ZipFile(path,'w') as z:
        z.writestr('word/document.xml',body)
        z.writestr('word/header1.xml',header)
        z.writestr('word/footer1.xml',footer)
        z.writestr('word/footnotes.xml',note)
    text=extract_text(path,'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    assert 'Supplier must\tprovide\ntwo units.' in text
    assert text.index('Fixed') < text.index('Optional') < text.index('nested box') < text.index('after')
    assert text.count('nested box')==1
    assert '[Word header1]\nHeader condition' in text
    assert '[Word footer1]\nFooter note' in text
    assert '[Word footnotes]\nFootnote text' in text
    assert extract_pages(path,'application/vnd.openxmlformats-officedocument.wordprocessingml.document')[0]['text']==text


def test_deep_word_markup_does_not_exhaust_python_recursion(tmp_path):
    path=tmp_path/'deep.docx'
    body=(f'<w:document xmlns:w="{NS}"><w:body><w:p>' + '<w:r>'*2000 +
          '<w:t>Deep text remains readable.</w:t>' + '</w:r>'*2000 + '</w:p></w:body></w:document>')
    with zipfile.ZipFile(path,'w') as z:
        z.writestr('word/document.xml',body)
    assert extract_text(path,'application/vnd.openxmlformats-officedocument.wordprocessingml.document')=='Deep text remains readable.'
