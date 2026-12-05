"""Actual installed OCR on authored mixed-size price/qualifier artwork."""
import io
import shutil
import subprocess
import pytest
from PIL import Image,ImageDraw,ImageFont
from saqr.integrations.documents import ocr
from saqr.integrations.documents.parser import extract_pages,retained_document_text,UnsupportedDocument


@pytest.fixture
def mixed_size_scan(tmp_path):
    if not shutil.which('tesseract'):pytest.skip('Optional local OCR engine unavailable')
    pytest.importorskip('pypdfium2')
    def build(price):
        image=Image.new('RGB',(2100,1500),'white');draw=ImageDraw.Draw(image)
        draw.text((100,60),'AUTHORED SOFTWARE TEST INPUT',font=ImageFont.load_default(size=35),fill='black')
        draw.text((670,310),'GBP',font=ImageFont.load_default(size=65),fill='black')
        draw.text((900,170),price,font=ImageFont.load_default(size=210),fill='#8d2999')
        draw.text((1470,330),'+ VAT',font=ImageFont.load_default(size=43),fill='#9f499f')
        draw.text((780,470),'One time fee per site',font=ImageFont.load_default(size=45),fill='black')
        draw.text((100,700),'Warranty not stated.',font=ImageFont.load_default(size=45),fill='black')
        output=io.BytesIO();image.save(output,'PDF',resolution=150);image.close()
        path=tmp_path/(price+'.pdf');path.write_bytes(output.getvalue());return path
    return build


@pytest.mark.parametrize('amount',['1499','3999'])
def test_small_VAT_qualifier_is_retained_without_inventing_a_tax_amount(mixed_size_scan,amount):
    from saqr.language.extraction.commercial import extract_table_offer,validate_sources
    path=mixed_size_scan(amount);pages=extract_pages(path,'application/pdf');text=pages[0]['text']
    assert amount in text and 'VAT' in text
    assert retained_document_text(path,'application/pdf',pages)==text
    assert pages[0]['reading']['original_review_required']
    offer=extract_table_offer(pages);validate_sources(offer,pages)
    assert not any(charge.kind=='tax' and charge.amount is not None for charge in offer.charges)


def test_failure_of_the_planned_coverage_pass_withholds_the_entire_page(mixed_size_scan,monkeypatch):
    path=mixed_size_scan('1499');original=ocr.subprocess.run;passes=[]
    def fail_second(command,**kwargs):
        if '--psm' in command:
            mode=command[command.index('--psm')+1];passes.append(mode)
            if mode=='6':raise subprocess.TimeoutExpired(command,1)
        return original(command,**kwargs)
    monkeypatch.setattr(ocr.subprocess,'run',fail_second)
    with pytest.raises(UnsupportedDocument,match='no partial extraction was accepted'):
        extract_pages(path,'application/pdf')
    assert passes[0]=='3' and passes[-1]=='6'
    assert passes.count('3')==passes.count('6')==1 and len(passes)<=ocr.MAX_NORMALIZED_REGIONS+2
