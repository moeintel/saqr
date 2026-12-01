"""Composite source wording stays readable and cannot establish a point charge."""
import pytest
from saqr.contracts.commercial import CommercialOffer, OfferCharge
from saqr.language.extraction.commercial import extract_table_offer,validate_sources,validate_charge,unresolved_charge_source
from saqr.agents.commercial_analysis import analyse_offer


@pytest.mark.parametrize('clause',[
    'Abortive fee AED 200 per half day or AED 400 per full day.',
    'Service price AED 149 plus VAT.',
    'Tax 5% or 10% applies after confirmation.',
    'Fee AED 25 plus tax 5%.',
])
def test_ambiguous_clauses_are_retained_without_inventing_a_charge(clause):
    pages=[{'page':1,'text':'AED\n'+clause,'rows':[]}]
    result=extract_table_offer(pages)
    validate_sources(result,pages)
    assert not result.charges
    assert result.conditions[0].text==clause
    assert result.conditions[0].kind=='other'
    assert result.unresolved
    # Native source review still holds even if a model omits its Unknown label.
    result.unresolved=[]
    assessment=analyse_offer(result,source_context={'pages':pages})
    assert assessment['commercial_action']=='HOLD'
    assert any(clause in item for item in assessment['unknowns'])


def test_alternative_fee_cannot_be_recorded_as_one_fixed_charge():
    clause='Abortive fee AED 200 per half day or AED 400 per full day.'
    charge=OfferCharge(description='Abortive fee',kind='fee',amount='200',source={'page':1,'excerpt':clause})
    with pytest.raises(ValueError,match='Combined charge'):validate_charge(charge)


def test_price_plus_tax_cannot_be_recorded_as_the_tax_amount():
    clause='Service price AED 149 plus VAT.'
    charge=OfferCharge(description='VAT',kind='tax',amount='149',source={'page':1,'excerpt':clause})
    with pytest.raises(ValueError,match='Combined charge'):validate_charge(charge)


def test_simple_tax_cannot_be_hidden_in_a_generic_condition():
    clause='VAT 5% on subtotal.'
    offer=CommercialOffer(conditions=[{'kind':'other','text':clause,'percent':'5','source':{'page':1,'excerpt':clause}}])
    with pytest.raises(ValueError,match='every source fee'):validate_sources(offer,[{'page':1,'text':clause,'rows':[]}])


def test_explicit_tax_calculation_base_stays_separate_from_the_charge():
    clause='VAT 5% on subtotal AED 1000.'
    assert not unresolved_charge_source(clause)
    charge=OfferCharge(description='VAT',kind='tax',percent='5',base='subtotal',base_status='stated',source={'page':1,'excerpt':clause})
    validate_charge(charge)


def test_validity_duration_and_vat_exclusion_are_not_a_tax_amount():
    clause='Prices are valid for 30 days and exclude VAT.'
    pages=[{'page':1,'text':clause,'rows':[]}]
    result=extract_table_offer(pages)
    validate_sources(result,pages)
    assert not result.charges
    assert any(c.kind=='validity' and c.text==clause for c in result.conditions)


def test_one_clause_can_state_both_a_tax_percentage_and_expiry():
    clause='VAT 5% on subtotal; valid until 2099-12-31 UTC.'
    pages=[{'page':1,'text':clause,'rows':[]}]
    result=extract_table_offer(pages)
    validate_sources(result,pages)
    assert result.charges[0].percent=='5'
    assert any(c.kind=='validity' and c.text==clause for c in result.conditions)
