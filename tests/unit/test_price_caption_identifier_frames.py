"""Header-bound captions and identifier wraps remain literal source context."""
from copy import deepcopy
import pytest
from saqr.language.extraction.price_tables import explicit_price_rows
from saqr.language.extraction.commercial import extract_table_offer,validate_sources


def quotation(identifier='Part #'):
    rows=[(110,[(10,'Item'),(50,identifier),(100,'Qty'),(250,'Description'),(430,'CLIN'),(470,'Price'),(510,'Extended Price')]),
        (98,[(124,'Platform P2 subscription per user')]),
        (93,[(48,'ABC-')]),
        (88,[(10,'7'),(98,'2'),(124,'Customer information:'),(225,'Market name: platform premium'),(475,'£30.00'),(525,'£60.00')]),
        (83,[(48,'12345')]),
        (78,[(124,'P2 - public sector edition')]),
        (63,[(48,'DEF-')]),
        (58,[(10,'8'),(98,'4'),(124,'Other product'),(475,'£20.00'),(525,'£80.00')]),
        (53,[(48,'99999')]),
        (38,[(10,'Sub Total'),(525,'£140.00')])]
    return pages(rows)


def pages(rows):
    native=[{'y':y,'cells':[{'x':x,'text':text} for x,text in cells],
             'text':' | '.join(text for _,text in cells)} for y,cells in rows]
    return [{'page':1,'text':'\n'.join(r['text'] for r in native),'rows':native}]


def refresh(p):
    for page in p:
        for row in page['rows']:row['text']=' | '.join(c['text'] for c in row['cells'])
        page['text']='\n'.join(row['text'] for row in page['rows'])


@pytest.mark.parametrize('identifier',['Part #','SKU','Item Code'])
def test_caption_and_identifier_wrap_keep_one_exact_contiguous_source(identifier):
    p=quotation(identifier);before=deepcopy(p)
    offer=extract_table_offer(p);validate_sources(offer,p)
    first=offer.lines[0]
    expected='\n'.join(row['text'] for row in p[0]['rows'][1:6])
    assert first.description==first.source.excerpt==expected
    assert first.source.excerpt in p[0]['text']
    assert (first.quantity,first.unit_rate,first.quoted_total)==('2','30.00','60.00')
    assert first.unit is None and first.rate_basis=='quantity'
    assert len(offer.lines)==2 and offer.lines[1].quoted_total=='80.00'
    assert 'DEF-' not in first.source.excerpt and 'Other product' not in first.source.excerpt
    assert not any(line.parent_id for line in offer.lines)
    assert p==before


@pytest.mark.parametrize('change',['left_column','financial_column','extra_column','second_caption',
                                    'other_price','header','missing_y','missing_identifier_header','other_header_column','oversized'])
def test_ambiguous_caption_or_identifier_context_is_not_assigned(change):
    p=quotation();r=p[0]['rows']
    if change=='left_column':r[1]['cells'][0]['x']=10
    elif change=='financial_column':r[1]['cells'][0]['x']=600
    elif change=='extra_column':r[2]['cells'].append({'x':600,'text':'Other column'})
    elif change=='second_caption':r.insert(2,{'y':96,'cells':[{'x':124,'text':'Competing product caption'}]})
    elif change=='other_price':r[2]['cells'].append({'x':475,'text':'£9.00'})
    elif change=='header':r.insert(3,deepcopy(r[0]))
    elif change=='missing_y':r[1]['y']=None
    elif change=='missing_identifier_header':
        for cell in r[0]['cells']:
            if cell['text'] in {'Item','Part #','CLIN'}:cell['text']='Unlabelled'
    elif change=='other_header_column':
        r[0]['cells'].insert(4,{'x':330,'text':'Contract'})
        r[1]['cells'][0]['x']=330
    else:r[1]['cells'][0]['text']='Platform '+('x'*1001)
    refresh(p);lines=explicit_price_rows(p)
    assert len(lines)==2
    assert 'Platform P2 subscription per user' not in lines[0]['description']
    assert lines[0]['source']['excerpt']==r[next(i for i,row in enumerate(r) if '£60.00' in row['text'])]['text']
    assert [(x['quantity'],x['unit_rate'],x['quoted_total']) for x in lines]==[('2','30.00','60.00'),('4','20.00','80.00')]


def test_caption_and_identifier_wrap_never_cross_pages():
    p=quotation();first=p[0]
    prior=deepcopy(first);prior['rows']=prior['rows'][:3]
    later=deepcopy(first);later['page']=2;later['rows']=[later['rows'][0],*later['rows'][3:]]
    p=[prior,later];refresh(p)
    lines=explicit_price_rows(p)
    assert len(lines)==2 and lines[0]['source']['page']==2
    assert 'Platform P2' not in lines[0]['description'] and 'ABC-' not in lines[0]['description']


def test_equidistant_caption_cannot_be_claimed_by_either_priced_row():
    p=quotation();r=p[0]['rows']
    r.insert(6,{'y':73,'cells':[{'x':124,'text':'Uncertain shared caption'}]})
    refresh(p);lines=explicit_price_rows(p)
    assert all('Uncertain shared caption' not in x['description'] for x in lines)
    assert 'Platform P2' in lines[0]['description']
