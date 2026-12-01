import pytest
from saqr.language.extraction.commercial import extract_table_offer,validate_sources


def pages(rows):
    native=[{'y':100-i*15,'cells':[{'x':x,'text':t} for x,t in cells],'text':' | '.join(t for _,t in cells)} for i,cells in enumerate(rows)]
    return [{'page':1,'text':'\n'.join(r['text'] for r in native),'rows':native}]


def test_centered_header_does_not_confuse_description_with_quantity():
    p=pages([[(10,'Item'),(50,'Part #'),(100,'Qty'),(250,'Description'),(430,'CLIN'),(470,'Price'),(510,'Extended Price')],
             [(30,'1'),(98,'1000'),(124,'Source item, no inferred unit'),(475,'$12.30'),(527,'$12,300.00')]])
    offer=extract_table_offer(p);validate_sources(offer,p)
    assert len(offer.lines)==1
    line=offer.lines[0]
    assert (line.quantity,line.unit_rate,line.quoted_total)==('1000','12.30','12300.00')
    assert line.unit is None and offer.currency is None
    assert line.description==line.source.excerpt==p[0]['rows'][1]['text']


def test_single_price_column_never_invents_a_rate_or_price_basis():
    p=pages([[(10,'Qty'),(60,'Ref'),(120,'Equipment'),(450,'Price')],[(10,'1'),(60,'A'),(120,'A source package'),(450,'£600.00')]])
    offer=extract_table_offer(p);validate_sources(offer,p)
    line=offer.lines[0];assert line.quantity=='1' and line.quoted_total=='600.00'
    assert line.unit_rate is None and line.unit is None and line.rate_basis=='unknown'
    assert offer.currency is None and offer.unresolved


@pytest.mark.parametrize('bad',[[(90,'2'),(110,'3')],[(98,'-10')],[(98,'SKU-10')]])
def test_ambiguous_signed_or_identifier_quantity_is_not_repaired(bad):
    p=pages([[(10,'Item'),(100,'Qty'),(250,'Description'),(470,'Unit Price'),(510,'Extended Price')],[(10,'1'),*bad,(250,'Item'),(470,'$20'),(510,'$200')]])
    assert not extract_table_offer(p).lines


def test_unlabelled_money_or_conditional_offer_is_not_a_product_line():
    for first in ['Total','Prompt Payment Offer','Tax','Inspection count total']:
        p=pages([[(10,first),(100,'15')]])
        assert not extract_table_offer(p).lines
        assert extract_table_offer(p).quoted_grand_total is None


def test_section_subtotals_are_not_the_global_subtotal():
    p=pages([[(10,'Qty'),(120,'Description'),(450,'Price')],[(10,'1'),(120,'Part one'),(450,'GBP 100')],[(10,'Sub Total'),(450,'GBP 100')],
             [(10,'Qty'),(120,'Description'),(450,'Price')],[(10,'2'),(120,'Part two'),(450,'GBP 250')],[(10,'Sub Total'),(450,'GBP 250')]])
    offer=extract_table_offer(p);validate_sources(offer,p)
    assert len(offer.lines)==2 and offer.quoted_subtotal is None
    assert any('Several section subtotals' in s for s in offer.unresolved)
    assert len([c for c in offer.conditions if 'Sub Total' in c.text])==2
