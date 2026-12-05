"""Complementary OCR is finite source reading, never price correction."""
import pytest
from saqr.integrations.documents.ocr import _supplement,_read_words
from saqr.integrations.documents.parser import UnsupportedDocument


def word(text,x,y,w,h,*,line=('1','1','1')):
    return dict(text=text,x=x,y=y,w=w,h=h,confidence=90,line=line)


def test_small_qualifier_inside_a_merged_large_word_is_retained_in_its_visual_frame():
    price=word('GBP 1499.',100,100,300,100)
    groups,alternatives,added=_supplement([price],[word('+',310,175,10,15),word('VAT',330,172,60,20)])
    assert [w['text'] for w in groups[0]]==['GBP 1499.','+','VAT'] and added==2
    assert groups[0][0] is price and alternatives==[]


def test_alternate_price_never_replaces_or_duplicates_the_primary_amount():
    primary=word('GBP 250.00',10,10,200,40)
    groups,alternatives,added=_supplement([primary],[word('GBP 750.00',10,10,200,40)])
    assert groups==[[primary]] and added==0
    assert alternatives[0]['primary_text']==['GBP 250.00']
    assert alternatives[0]['alternate_text']=='GBP 750.00'


def test_same_glyph_reading_and_numeric_fragments_are_not_extra_occurrences():
    primary=word('GBP 250.00',10,10,200,100)
    groups,alternatives,added=_supplement([primary],[word('250.00',40,80,120,20)])
    assert groups==[[primary]] and alternatives==[] and added==0


def test_uncovered_clause_keeps_its_original_line_and_word_positions():
    primary=word('Offer',10,10,200,40)
    extra=word('Excludes',20,100,80,20,line=('2','1','1'))
    groups,alternatives,added=_supplement([primary],[extra])
    assert len(groups)==2 and groups[1][0]['text']=='Excludes'
    assert groups[1][0]['x']==20 and groups[1][0]['coverage'] and added==1


def test_assembly_keeps_the_original_deadline(monkeypatch):
    with pytest.raises(UnsupportedDocument,match='original deadline'):
        _supplement([],[word('VAT',1,1,2,2)],deadline=0)


def test_disagreement_bound_fails_complete_work_without_truncation(monkeypatch):
    from saqr.integrations.documents import ocr
    monkeypatch.setattr(ocr,'MAX_ALTERNATE_READINGS',1)
    with pytest.raises(UnsupportedDocument,match='disagreements exceed'):
        _supplement([word('GBP 250',0,0,100,20)],[word('GBP 350',0,0,100,20),word('GBP 450',0,0,100,20)])


@pytest.mark.parametrize('width,height',[(0,100),(-1,100),(float('nan'),100)])
def test_invalid_dimensions_are_rejected(width,height):
    raw=f'level\tblock_num\tpar_num\tline_num\tleft\ttop\twidth\theight\tconf\ttext\n1\t0\t0\t0\t0\t0\t{width}\t{height}\t-1\t\n'.encode()
    with pytest.raises(UnsupportedDocument):_read_words(raw)


def test_overlapping_price_magnitude_conflict_is_visible_even_when_digits_share_a_prefix():
    primary=word('GBP 250',0,0,100,30)
    groups,alternatives,added=_supplement([primary],[word('GBP 2500',0,0,100,30)])
    assert groups==[[primary]] and added==0
    assert alternatives[0]['alternate_text']=='GBP 2500'


@pytest.mark.parametrize('text',['GBP 1499 + VAT','GBP 1499+VAT','Price GBP 1499. + VAT','GBP 1499 plus VAT','GBP 1499 excluding VAT'])
def test_a_price_excluding_VAT_is_never_the_VAT_charge_amount(text):
    from saqr.contracts.commercial import OfferCharge,SourceLocation
    from saqr.language.extraction.commercial import validate_charge
    charge=OfferCharge(kind='tax',description='VAT',amount='1499',source=SourceLocation(page=1,excerpt=text))
    with pytest.raises(ValueError,match='need explicit source reconciliation'):
        validate_charge(charge)


def test_punctuation_masks_cannot_hide_a_qualifier_or_its_plus_operator():
    original=word('...',0,0,60,30)
    groups,alternatives,added=_supplement([original],[word('+',0,0,12,25),word('VAT',20,0,35,30)])
    assert [x['text'] for x in groups[0]]==['...','+','VAT'] and added==2
    assert len(alternatives)==2 and all(x['reason']=='punctuation-mask coverage' for x in alternatives)


def test_currency_symbols_are_not_punctuation_masks_for_an_alternate_currency():
    original=word('£',0,0,60,30)
    groups,alternatives,added=_supplement([original],[word('USD',0,0,60,30)])
    assert groups==[[original]] and added==0 and alternatives[0]['alternate_text']=='USD'


def test_literal_quotes_in_TSV_do_not_swallow_the_following_word():
    header='level\tblock_num\tpar_num\tline_num\tleft\ttop\twidth\theight\tconf\ttext\n'
    raw=header+'1\t0\t0\t0\t0\t0\t100\t100\t-1\t\n'+'5\t1\t1\t1\t0\t0\t10\t10\t90\t"\n'+'5\t1\t1\t1\t20\t0\t20\t10\t90\tVAT\n'
    dimensions,words=_read_words(raw.encode())
    assert dimensions==(100,100) and [w['text'] for w in words]==['"','VAT']


def test_normalized_region_mapping_keeps_parent_line_initial_reading_and_other_tokens(tmp_path,monkeypatch):
    from PIL import Image
    from saqr.integrations.documents import ocr
    image=tmp_path/'source.png';Image.new('RGB',(500,600),'white').save(image)
    original={**word('OYYY',100,200,140,200,line=('9','2','3')),'confidence':0}
    unchanged=word('GBP',10,400,60,30)
    def recognize(path,mode,budget):
        assert mode==7
        with Image.open(path) as im:width,height=im.size
        return (width,height),[word('3999',2,3,width-4,height-6)]
    monkeypatch.setattr(ocr,'_recognize',recognize)
    words,alternatives,count=ocr._recover_large_words([original,unchanged],image,{'deadline':1e20})
    assert count==1 and words[0]['text']=='3999' and words[0]['line']==original['line']
    assert 92<=words[0]['x']<248 and 192<=words[0]['y']<408
    assert words[1] is unchanged
    assert alternatives[0]['alternate_text']=='OYYY' and alternatives[0]['primary_text']==['3999']


def test_normalized_region_bound_withholds_complete_work_before_any_extra_read(tmp_path,monkeypatch):
    from saqr.integrations.documents import ocr
    monkeypatch.setattr(ocr,'_recognize',lambda *a:pytest.fail('No subset may be silently processed'))
    words=[{**word('OYYY',0,0,140,200),'confidence':0} for _ in range(ocr.MAX_NORMALIZED_REGIONS+1)]
    with pytest.raises(UnsupportedDocument,match='no partial page'):
        ocr._recover_large_words(words,tmp_path/'not-opened.png',{'deadline':1e20})


def test_ellipsis_between_a_base_price_and_plus_VAT_does_not_make_the_base_a_tax_charge():
    from saqr.contracts.commercial import OfferCharge,SourceLocation
    from saqr.language.extraction.commercial import validate_charge
    charge=OfferCharge(kind='tax',description='VAT',amount='1499',source=SourceLocation(page=1,excerpt='GBP 1499 ... + VAT'))
    with pytest.raises(ValueError,match='need explicit source reconciliation'):validate_charge(charge)


def test_padded_region_does_not_duplicate_an_unchanged_neighbour(tmp_path,monkeypatch):
    from PIL import Image
    from saqr.integrations.documents import ocr
    image=tmp_path/'source.png';Image.new('RGB',(500,600),'white').save(image)
    original={**word('OYYY',100,200,140,200,line=('9','2','3')),'confidence':0}
    # The crop's small padding reaches this separate existing token.
    neighbour=word('A',92,192,8,20,line=original['line'])
    def recognize(path,mode,budget):
        with Image.open(path) as im:width,height=im.size
        scale_x=width/156;scale_y=height/216
        return (width,height),[word('A',0,0,8*scale_x,20*scale_y),word('3999',20,10,20,30)]
    monkeypatch.setattr(ocr,'_recognize',recognize)
    words,_,_=ocr._recover_large_words([original,neighbour],image,{'deadline':1e20})
    assert [x['text'] for x in words]==['3999','A']
    assert words[1] is neighbour


@pytest.mark.parametrize('alternate',['GBP 7499','7499','USD','gbp'])
def test_smaller_overlapping_financial_reading_is_an_alternative_not_a_second_source_occurrence(alternate):
    primary=word('GBP1499.',100,100,300,100)
    groups,alternatives,added=_supplement([primary],[word(alternate,110,150,200,20)])
    assert groups==[[primary]] and added==0
    assert alternatives[0]['alternate_text']==alternate


def test_uncovered_monetary_region_is_not_dropped_by_the_overlap_guard():
    primary=word('GBP 1499',0,0,150,30)
    groups,alternatives,added=_supplement([primary],[word('GBP 250',0,100,150,30,line=('2','1','1'))])
    assert len(groups)==2 and groups[1][0]['text']=='GBP 250' and added==1 and alternatives==[]


@pytest.mark.parametrize('alternate',['USD.','USD/GBP','(usd)'])
def test_currency_punctuation_and_combined_currency_readings_remain_explicit_alternatives(alternate):
    primary=word('GBP',100,100,300,100)
    groups,alternatives,added=_supplement([primary],[word(alternate,110,150,200,20)])
    assert groups==[[primary]] and added==0 and alternatives[0]['alternate_text']==alternate


def test_a_fuller_qualifier_is_not_silently_treated_as_its_existing_fragment():
    primary=word('VAT',100,100,80,20)
    groups,alternatives,added=_supplement([primary],[word('+VAT',90,100,90,20)])
    assert groups==[[primary]] and added==0 and alternatives[0]['alternate_text']=='+VAT'
