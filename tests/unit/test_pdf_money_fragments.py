"""Authored PDF money fragments; complete source and independent reading required."""
from copy import deepcopy
from pathlib import Path
import pytest
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject,NameObject,DecodedStreamObject,ArrayObject,NumberObject
from saqr.integrations.documents.parser import extract_pages,extract_text,_money_fragments
from saqr.language.extraction.commercial import extract_table_offer,validate_sources
from saqr.agents.commercial_analysis import analyse_offer


def fragmented_pdf(path,*,gap=0,encoding='/WinAnsiEncoding',spacing=0):
    writer=PdfWriter();page=writer.add_blank_page(width=612,height=792)
    font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),
        NameObject('/BaseFont'):NameObject('/Helvetica'),NameObject('/Encoding'):NameObject(encoding),
        NameObject('/FirstChar'):NumberObject(32),NameObject('/LastChar'):NumberObject(126),
        NameObject('/Widths'):ArrayObject([NumberObject(500) for _ in range(95)])})
    page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):writer._add_object(font)})})
    stream=DecodedStreamObject();stream.set_data((
        'BT /F1 10 Tf 1 0 0 1 20 350 Tm (Equipment Cost with Installation) Tj ET '
        f'BT /F1 10 Tf {spacing} Tc 1 0 0 1 200 350 Tm ($1) Tj ET '
        f'BT /F1 10 Tf 1 0 0 1 {210+gap} 350 Tm (41) Tj ET '
        f'BT /F1 10 Tf 1 0 0 1 {220+gap} 350 Tm (,226.00) Tj ET '
        'BT /F1 10 Tf 1 0 0 1 20 330 Tm (Grand Total:) Tj ET '
        'BT /F1 10 Tf 1 0 0 1 200 330 Tm ($141,226.00) Tj ET').encode())
    page[NameObject('/Contents')]=writer._add_object(stream);writer.write(path)


def test_exact_adjacent_money_is_proved_by_font_metrics_and_ordinary_text(tmp_path):
    path=tmp_path/'authored-money.pdf';fragmented_pdf(path)
    ordinary=extract_text(path,'application/pdf');pages=extract_pages(path,'application/pdf')
    assert '$141,226.00' in ordinary
    row=pages[0]['rows'][0];assert row['text']=='Equipment Cost with Installation | $141,226.00'
    assert [f['text'] for f in row['cells'][-1]['fragments']]==['$1','41',',226.00']
    offer=extract_table_offer(pages);validate_sources(offer,pages)
    assert len(offer.lines)==1 and offer.lines[0].quoted_total=='141226.00'
    assert offer.lines[0].rate_basis=='unknown' and offer.lines[0].quantity is None and offer.currency is None
    assert analyse_offer(offer,source_context={})['commercial_action']=='HOLD'


@pytest.mark.parametrize('kwargs',[{'gap':5},{'encoding':'/MacRomanEncoding'},{'spacing':1}])
def test_gaps_unknown_encoding_or_changed_character_spacing_never_guess_a_join(tmp_path,kwargs):
    path=tmp_path/'separate-money.pdf';fragmented_pdf(path,**kwargs)
    cells=extract_pages(path,'application/pdf')[0]['rows'][0]['cells']
    assert not any('fragments' in c for c in cells)


def test_geometry_alone_never_replaces_an_absent_original_amount():
    cells=[dict(x=10,y=20,text='$1',_end_x=20,_font=(1,10,1),_tolerance=.2),
           dict(x=20,y=20,text='41',_end_x=30,_font=(1,10,1),_tolerance=.2)]
    assert [c['text'] for c in _money_fragments(cells,'Original says $1 41')]==['$1','41']
    assert [c['text'] for c in _money_fragments(cells,'Original says $1410')]==['$1','41']


def test_plain_numbers_and_separate_currency_amounts_remain_separate():
    cells=[dict(x=10,y=20,text='10',_end_x=20,_font=(1,10,1),_tolerance=.2),dict(x=20,y=20,text='20',_end_x=30,_font=(1,10,1),_tolerance=.2)]
    assert [c['text'] for c in _money_fragments(cells,'1020')]==['10','20']
    cells[0]['text']='$10';cells[1]['text']='$20'
    assert [c['text'] for c in _money_fragments(cells,'$10$20')]==['$10','$20']


def test_explicit_summary_copies_cost_without_rate_quantity_or_currency_conversion():
    text='Equipment cost with installation | GBP 100\nGrand total | GBP 100'
    pages=[{'page':1,'text':text,'rows':[{'text':r,'cells':[{'text':c.strip()} for c in r.split('|')]} for r in text.splitlines()]}]
    result=extract_table_offer(pages);validate_sources(result,pages)
    assert result.currency=='GBP' and result.lines[0].quoted_total=='100'
    assert result.lines[0].quantity is None and result.lines[0].unit_rate is None
    pages[0]['rows'][0]['cells'][0]['text']='Unit price per chair'
    pages[0]['rows'][0]['text']='Unit price per chair | GBP 100';pages[0]['text']='Unit price per chair | GBP 100\nGrand total | GBP 100'
    assert extract_table_offer(pages).lines==[]
