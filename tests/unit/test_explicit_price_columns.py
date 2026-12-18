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


def test_offset_price_header_with_qty_on_next_row_keeps_number_columns_separate():
    p=pages([[(30,'Sl.'),(483,'Unit Price'),(534,'Total Amount')],
             [(69,'Item name'),(276,'Description'),(453,'Qty')],
             [(29,'No'),(487,'(AED)'),(544,'(AED)')],
             [(29,'1'),(33,'5'),(455,'12'),(488,'1,000.00'),(549,'12,000.00')],
             [(461,'Total Price in AED'),(549,'12,000.00')]])
    offer=extract_table_offer(p);validate_sources(offer,p)
    line,=offer.lines
    assert (line.quantity,line.unit_rate,line.quoted_total)==('12','1000.00','12000.00')
    assert line.source.excerpt==p[0]['rows'][3]['text'] and line.unit is None
    p[0]['rows'][1]['y']-=40
    assert not extract_table_offer(p).lines


def test_wrapped_currency_columns_keep_separate_and_fused_cells_with_original_sources():
    p=pages([[(620,'Unit'),(682,'Total')],
             [(70,'Item Description'),(500,'Part No. Qty Unit')],
             [(619,'Price (AED)'),(682,'Price (AED)')],
             [(65,'1 Support'),(350,'Series A 2 EA AED 1,250.00  AED   2,500.00')],
             [(65,'2'),(150,'Monitor'),(560,'4'),(595,'EA'),(619,'AED 25.00'),(680,'AED 99.00')],
             [(65,'3 Headset 1 EA AED 80.00 USD 80.00')],
             [(65,'4 Adapter -1 EA AED 80.00 AED 80.00')],
             [(65,'5 Cables EA AED 40.00 AED 40.00')],
             [(65,'Total AED 2,599.00')],
             [(65,'6 Not an item 2 EA AED 100.00 AED 200.00')]])
    offer=extract_table_offer(p)
    assert [(l.quantity,l.unit,l.unit_rate,l.quoted_total) for l in offer.lines]==[
        ('2','EA','1250.00','2500.00'),('4','EA','25.00','99.00')]
    assert [l.source.excerpt for l in offer.lines]==[r['text'] for r in p[0]['rows'][3:5]]
    with pytest.raises(ValueError,match='currencies conflict'):
        validate_sources(offer,p)
    p=pages([[(c['x'],c['text']) for c in r['cells']] for r in p[0]['rows'][:5]])
    offer=extract_table_offer(p);validate_sources(offer,p)
    from saqr.agents.commercial_analysis import analyse_offer
    assessment=analyse_offer(offer)
    assert assessment['commercial_action']=='HOLD'
    assert any(f['code']=='arithmetic_mismatch' for f in assessment['flags'])


@pytest.mark.parametrize('head',['Qty','Qty Unit Discount','Item Count','Quantity Unit Rate'])
def test_incomplete_wrapped_headers_do_not_guess_quantities(head):
    p=pages([[(620,'Unit'),(682,'Total')],[(70,'Item Description '+head)],
             [(619,'Price (AED)'),(682,'Price (AED)')],
             [(65,'1 Support 1 EA AED 50 AED 50')]])
    assert not extract_table_offer(p).lines


def test_large_schedule_preserves_context_and_repeated_items_without_double_counting_sections():
    rows=[[(620,'Unit'),(682,'Total')],[(70,'Item Description Qty Unit')],
          [(619,'Price (AED)'),(682,'Price (AED)')]]
    for i in range(1,125):
        rows.extend([[(80,f'Component note {i}')],[(65,f'{i} Widget 2 EA AED 25 AED 50')]])
    p=pages(rows)
    offer=extract_table_offer(p);validate_sources(offer,p)
    assert len(offer.lines)==124
    assert offer.quoted_grand_total is None and offer.unresolved
    for i in range(1,125):
        assert any(f'Component note {i}' in c.text for c in offer.conditions)
    assert all(c.text in p[0]['text'] for c in offer.conditions)


def test_read_a_unit_only_from_an_unambiguous_printed_unit_column():
    p=pages([[(20,'Description'),(150,'Qty'),(200,'Unit'),(310,'Unit Price'),(450,'Total Amount')],
             [(20,'Widget'),(150,'2'),(200,'EA'),(310,'AED 12'),(450,'AED 24')],
             [(20,'Widget B'),(150,'1'),(200,'EA'),(210,'pack'),(310,'AED 10'),(450,'AED 10')]])
    offer=extract_table_offer(p);validate_sources(offer,p)
    assert [line.unit for line in offer.lines]==['EA',None]
