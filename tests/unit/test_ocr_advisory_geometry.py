"""Source geometry is advisory; it cannot promote products, prices or questions."""
from copy import deepcopy
import json
from types import SimpleNamespace

import pytest

from saqr.integrations.documents import ocr
from saqr.integrations.documents.parser import UnsupportedDocument


class ImageObject:
    type=3

    def __init__(self,bounds,matrix=(1,0,0,1,0,0)):
        self.bounds=bounds;self.matrix=matrix

    def get_bounds(self):return self.bounds
    def get_matrix(self):return SimpleNamespace(get=lambda:self.matrix)


class Page:
    def __init__(self,objects,rotation=0,bounds=(0,0,300,200)):
        self.objects=objects;self.rotation=rotation;self.bounds=bounds;self.enumerated=0

    def get_rotation(self):return self.rotation
    def get_bbox(self):return self.bounds
    def get_objects(self,*,max_depth):
        assert max_depth==1
        for obj in self.objects:
            self.enumerated+=1;yield obj


RAW=SimpleNamespace(FPDFPage_CountObjects=lambda page:len(page.objects),
                    FPDF_PAGEOBJ_IMAGE=3,FPDF_PAGEOBJ_FORM=5)


def geometry(page):return ocr._image_geometry(page,300,200,RAW,1e20)


def cell(text,x,y,width=10,height=5):
    return dict(text=text,x=x,y=y,width=width,height=height,confidence=91)


def test_actual_rectangles_and_complete_word_extents_keep_independent_regions_separate():
    background=ImageObject((-1,-1,301,201))
    page=Page([background,ImageObject((0,0,140,200)),ImageObject((160,0,300,200))])
    result=geometry(page)
    rows=[{'cells':[cell('Variant-A',10,190),cell('Variant-B',170,190)]},
          {'cells':[cell('Only if the complete condition applies',170,160,width=95)]}]
    before=deepcopy(rows);ocr._geometry_cells(result,rows,1e20)
    assert result['advisory_only'] and result['product_ownership']=='unverified'
    assert result['status']=='separate_image_regions' and result['reasons']==[]
    assert result['image_objects'][0]['bounds']==[-1,-1,301,201]
    assert result['image_objects'][0]['visible_bounds']==[0,0,300,200]
    assert [r['image_id']for r in result['regions']]==['image_1','image_2']
    assert result['regions'][0]['cell_refs']==[[0,0]]
    assert result['regions'][1]['cell_refs']==[[0,1],[1,0]]
    assert rows==before and result['unassigned_cells']==[]


def test_a_crossing_word_and_boundary_rounding_are_unassigned_without_text_loss():
    result=geometry(Page([ImageObject((0,0,140,200)),ImageObject((160,0,300,200))]))
    rows=[{'cells':[cell('crosses',130,100,width=60),cell('edge',160,100),cell('inside',180,100)]}]
    before=deepcopy(rows);ocr._geometry_cells(result,rows,1e20)
    assert result['unassigned_cells']==[[0,0],[0,1]]
    assert result['regions'][1]['cell_refs']==[[0,2]] and rows==before


@pytest.mark.parametrize('page,reason',[
    (Page([ImageObject((0,0,300,200))]),'fewer_than_two_separate_images'),
    (Page([ImageObject((0,0,170,200)),ImageObject((160,0,300,200))]),'overlapping_image_regions'),
    (Page([ImageObject((0,0,140,200)),ImageObject((0,0,140,200))]),'overlapping_image_regions'),
    (Page([ImageObject((0,0,140,200)),ImageObject((160,0,300,200))],rotation=90),'rotated_page'),
    (Page([ImageObject((0,0,140,200)),ImageObject((160,0,300,200))],rotation=float('nan')),'invalid_page_rotation'),
    (Page([ImageObject((0,0,140,200),(1,.1,0,1,0,0)),ImageObject((160,0,300,200))]),'rotated_skewed_or_reflected_image'),
    (Page([ImageObject((0,0,140,200),(-1,0,0,1,0,0)),ImageObject((160,0,300,200))]),'rotated_skewed_or_reflected_image'),
    (Page([ImageObject((0,0,140,200)),ImageObject((160,0,300,200))],bounds=(10,0,310,200)),'unsupported_page_bounds'),
    (Page([ImageObject((0,0,140,200)),ImageObject((160,0,300,200))],bounds=(0,0,float('nan'),200)),'unsupported_page_bounds'),
    (Page([ImageObject((0,0,0,200)),ImageObject((160,0,300,200))]),'invalid_image_geometry'),
    (Page([ImageObject((float('nan'),0,140,200)),ImageObject((160,0,300,200))]),'invalid_image_geometry'),
    (Page([ImageObject((0,0,140,200),(1,float('nan'),0,1,0,0)),ImageObject((160,0,300,200))]),'invalid_image_geometry'),
    (Page([SimpleNamespace(type=5),ImageObject((0,0,140,200)),ImageObject((160,0,300,200))]),'form_geometry_unresolved'),
])
def test_unsupported_or_ambiguous_geometry_never_assigns_a_cell(page,reason):
    result=geometry(page);rows=[{'cells':[cell('A',10,190),cell('qualified condition',170,100)]}]
    ocr._geometry_cells(result,rows,1e20)
    assert result['status']=='ambiguous' and reason in result['reasons']
    assert result['regions']==[] and result['unassigned_cells']==[[0,0],[0,1]]
    assert len(result['image_objects'])==sum(obj.type==3 for obj in page.objects)
    json.dumps(result,allow_nan=False)


def test_the_object_bound_precedes_any_object_enumeration():
    page=Page([ImageObject((0,0,300,200))for _ in range(257)])
    result=geometry(page)
    assert result['status']=='ambiguous' and result['reasons']==['object_bound']
    assert page.enumerated==0 and result['image_objects']==[]


def test_exactly_256_objects_remain_bounded():
    page=Page([SimpleNamespace(type=1)for _ in range(254)]+
              [ImageObject((0,0,140,200)),ImageObject((160,0,300,200))])
    assert geometry(page)['status']=='separate_image_regions'
    assert page.enumerated==256


@pytest.mark.parametrize('part',['native','cells'])
def test_geometry_uses_the_original_deadline(part):
    with pytest.raises(UnsupportedDocument,match='original deadline'):
        if part=='native':ocr._image_geometry(Page([]),300,200,RAW,0)
        else:ocr._geometry_cells({'regions':[]},[{'cells':[cell('source',1,2)]}],0)


def test_native_geometry_failure_is_explicit_and_never_changes_source_text():
    page=Page([]);page.get_bbox=lambda:(_ for _ in ()).throw(RuntimeError('unavailable'))
    result=geometry(page)
    assert result['status']=='ambiguous' and 'native_geometry_unavailable'in result['reasons']


def test_new_reading_conserves_text_money_alternatives_and_native_withholding(tmp_path,monkeypatch):
    from PIL import Image
    from pypdf import PdfWriter
    from saqr.language.extraction.commercial import (extract_table_offer,validate_sources,
        _verify_question_batch,CommercialQuestionsWithheld)
    from saqr.contracts.commercial import CommercialReview
    path=tmp_path/'authored-geometry.pdf';writer=PdfWriter();writer.add_blank_page(300,200);writer.write(path)
    supplied=geometry(Page([ImageObject((0,110,300,200)),ImageObject((0,0,300,90))]))
    monkeypatch.setattr(ocr,'_image_geometry',lambda *a:deepcopy(supplied))
    calls=[]
    def recognize(image_path,mode,budget):
        calls.append(mode)
        with Image.open(image_path)as image:width,height=image.size
        def word(text,x,y,w,line):
            return dict(text=text,x=x*width/300,y=(200-y)*height/200,
                        w=w*width/300,h=8*height/200,confidence=91,line=(str(line),'1','1'))
        words=[word('Qty',10,180,15,1),word('Equipment',60,180,70,1),word('Price',250,180,40,1),
               word('1',10,150,5,2),word('Frame',60,150,30,2),
               word('£100.00'if mode==3 else'£900.00',250,150,45,2),
               word('Warranty 12 months unless otherwise stated',10,70,210,3)]
        return (width,height),words
    monkeypatch.setattr(ocr,'_recognize',recognize)
    budget={'pages':0,'pixels':0,'deadline':1e20,'engine':{'engine':'authored test only'}}
    page=ocr.read_page(path,0,budget)
    assert calls==[3,6] and budget['pages']==1
    assert page['reading']['version']==3 and page['reading']['original_review_required']is True
    assert page['reading']['alternate_readings'] and page['reading']['layout_geometry']['advisory_only']
    assert all(c['width']>0 and c['height']>0 for row in page['rows']for c in row['cells'])
    prior=deepcopy(page);prior['reading'].pop('layout_geometry');prior['reading']['version']=2
    for row in prior['rows']:
        for c in row['cells']:c.pop('width');c.pop('height')
    assert prior['text']==page['text'] and prior['reading']['alternate_readings']==page['reading']['alternate_readings']
    current=extract_table_offer([page]);previous=extract_table_offer([prior]);validate_sources(current,[page])
    assert current.model_dump()==previous.model_dump()
    assert len(current.lines)==1 and current.lines[0].quoted_total=='100.00'
    assert current.unresolved
    review=CommercialReview.model_validate({'observations':[{'dimension':'need','question':'Which variant is covered?', 'source_ids':['row']} ]})
    class NeverCalled:
        def complete(self,*a,**k):pytest.fail('OCR alternatives must withhold before any verifier dispatch')
    with pytest.raises(CommercialQuestionsWithheld)as held:
        _verify_question_batch(NeverCalled(),None,'offline','offline',review,{'row':current.lines[0].source},
                               {'source_pages':[page]},{'fact_method':'explicit_table'})
    assert held.value.reason=='source_reading_unresolved'
