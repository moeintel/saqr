"""Exact native source fields, with explicit identifiers kept outside money facts."""
from copy import deepcopy
import pytest
from saqr.language.extraction.offer_selection import assemble,catalogue
from saqr.language.extraction.commercial import validate_sources


def selected(text,quantity=0,rate=1,total=2):
    body='GBP\n'+text+'\nSubtotal GBP 200\nGrand total GBP 200 including tax.\nTax GBP 0.\nValid until 2099-12-31 UTC.'
    pages=[{'page':1,'text':body,'rows':[]}]
    packet={'lines':[dict(source=1,description_source=None,description_cell=None,parent_source=None,
        quantity=quantity,duration=None,rate=rate,total=total)],
        'conditions':[],'subtotal_source':2,'total_source':3,'observations':[]}
    return pages,catalogue(pages),packet


@pytest.mark.parametrize('prefix',['1) ','SKU 7: ','Chair model 7: ','Item 7: ','Item number 7: ','#7 '])
def test_explicit_leading_identifiers_never_become_commercial_fields_or_disappear(prefix):
    pages,refs,packet=selected(prefix+'Chair: 2 units GBP 100 GBP 200',1,2,3)
    offer=assemble(packet,pages,refs)
    line=offer.lines[0]
    assert (line.quantity,line.unit_rate,line.quoted_total,line.unit,line.rate_basis)==('2','100','200','unit','quantity')
    assert line.description==line.source.excerpt==pages[0]['text'].splitlines()[1]
    validate_sources(offer,pages)  # The same source proof survives buyer recording.


def test_identifier_equal_to_actual_quantity_cannot_steal_the_unit_probe():
    pages,refs,packet=selected('SKU 2: Chair: 2 units GBP 100 GBP 200',1,2,3)
    offer=assemble(packet,pages,refs)
    assert offer.lines[0].unit=='unit' and offer.lines[0].quantity=='2'
    packet['lines'][0]['quantity']=0
    with pytest.raises(ValueError,match='ordinal or SKU'):assemble(packet,pages,refs)


@pytest.mark.parametrize('unit',['units','items','pieces','kg','sets','sessions','litres','years','users','devices'])
def test_existing_native_literal_units_are_copied_without_conversion(unit):
    pages,refs,packet=selected('Goods: 2 '+unit+' GBP 100 GBP 200')
    line=assemble(packet,pages,refs).lines[0]
    assert line.rate_basis=='quantity' and line.unit is not None
    assert line.quantity=='2' and line.unit_rate=='100' and line.quoted_total=='200'


def test_item_prefix_before_a_literal_quantity_is_not_an_identifier():
    pages,refs,packet=selected('Item 2 units GBP 100 GBP 200')
    assert assemble(packet,pages,refs).lines[0].quantity=='2'


@pytest.mark.parametrize('text,quantity,rate,total',[
    ('1 Chair: 2 units GBP 100 GBP 200',1,2,3),
    ('SKU 7: Chair: 2 units GBP 100 GBP 200 plus GBP 50',1,2,3),
    ('SKU 7: Chair: 2 units GBP 100 GBP 200 8',1,2,3),
    ('Deposit GBP 7 Chair: 2 units GBP 100 GBP 200',1,2,3),
])
def test_ambiguous_identifiers_extra_prices_and_unselected_numbers_still_fail(text,quantity,rate,total):
    pages,refs,packet=selected(text,quantity,rate,total)
    with pytest.raises(ValueError):assemble(packet,pages,refs)


def test_monetary_rows_cannot_hide_inside_identifier_proofs_or_conditions():
    pages,refs,packet=selected('SKU 7: Chair: 2 units GBP 100 GBP 200',1,2,3)
    pages[0]['text']+='\nOther goods GBP 50'
    packet['conditions']=[{'first':6,'last':6}]
    with pytest.raises(ValueError,match='price occurrence'):assemble(packet,pages,catalogue(pages))
    pages,refs,packet=selected('SKU 7: Chair: 2 units GBP 100 GBP 200',1,2,3)
    packet['lines'][0]['rate']=0
    with pytest.raises(ValueError,match='ordinal or SKU'):assemble(packet,pages,refs)
