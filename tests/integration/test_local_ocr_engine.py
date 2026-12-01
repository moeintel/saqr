import io
import shutil
from time import monotonic
import pytest
from PIL import Image,ImageDraw,ImageFont
from pypdf import PdfWriter
from saqr.integrations.documents.parser import extract_pages,retained_document_text,UnsupportedDocument
from saqr.integrations.documents import ocr


from ocr_fixtures import scan_bytes


@pytest.fixture
def scan(tmp_path):
    if not shutil.which('tesseract'):pytest.skip('Optional local OCR system dependency is not installed')
    pytest.importorskip('pypdfium2')
    path=tmp_path/'authored-scan.pdf';path.write_bytes(scan_bytes());return path


def test_actual_local_ocr_preserves_words_positions_confidence_and_identity(scan):
    pages=extract_pages(scan,'application/pdf');page=pages[0]
    assert 'GBP 250.00' in page['text'] and 'Warranty 24 months' in page['text']
    assert page['reading']['method']=='local_ocr' and page['reading']['original_review_required']
    assert len(page['reading']['engine_sha256'])==len(page['reading']['data_sha256'])==64
    assert all('confidence' in c for r in page['rows'] for c in r['cells'])
    assert retained_document_text(scan,'application/pdf',pages)==page['text']
    assert extract_pages(scan,'application/pdf')==pages


def test_missing_local_engine_is_explicit_and_never_downloads(scan,monkeypatch):
    monkeypatch.setattr(ocr.shutil,'which',lambda name:None)
    with pytest.raises(UnsupportedDocument,match='local Tesseract'):extract_pages(scan,'application/pdf')


@pytest.mark.parametrize('budget',[{'pages':20,'pixels':0,'deadline':1e20},{'pages':0,'pixels':0,'deadline':0},{'pages':0,'pixels':80_000_000,'deadline':1e20}])
def test_native_ocr_bounds_reject_complete_work_instead_of_skipping_pages(scan,budget):
    with pytest.raises(UnsupportedDocument):ocr.read_page(scan,0,budget)


def test_textless_vector_page_does_not_require_ocr(tmp_path,monkeypatch):
    p=tmp_path/'blank.pdf';w=PdfWriter();w.add_blank_page(100,100);w.write(p)
    monkeypatch.setattr(ocr,'read_page',lambda *a:pytest.fail('A blank vector page is not a scan'))
    assert extract_pages(p,'application/pdf')[0]['text']==''


def test_engine_change_after_reading_withholds_the_entire_document(scan,monkeypatch):
    original=ocr.engine_identity
    count=0
    def changed(**kwargs):
        nonlocal count
        command,identity=original(**kwargs);count+=1
        if count>1:identity={**identity,'data_sha256':'0'*64}
        return command,identity
    monkeypatch.setattr(ocr,'engine_identity',changed)
    with pytest.raises(UnsupportedDocument,match='changed during reading'):
        extract_pages(scan,'application/pdf')
