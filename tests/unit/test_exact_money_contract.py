"""Authored software regressions only: no model, supplier or research execution."""
from copy import deepcopy
from dataclasses import replace
from decimal import Decimal, getcontext, localcontext

import pytest
from pydantic import ValidationError

from saqr.contracts.money import (MoneyError, MoneyPrecision, admitted, cents, decimal_string,
    financial_context, identity, project, selected_amount, source_amount)
from saqr.contracts.schemas import RequirementInput
from saqr.domain.models import QuoteValue
from saqr.language.matching.facts import bound_value, combine_gates
from saqr.language.matching.gates import evaluate_gate
from saqr.storage.database import json_text
from saqr.storage.repository import CaseRepository


def rule(value='9007199254740993.01', currency='AED', **changes):
    return dict(key='price', label='Unit price', value=value, value_type='money', currency=currency,
                unit='hour', operator='lte', mandatory=True, **changes)


@pytest.mark.parametrize('pages,aggregate,passage,page,expected', [
    ([{'page':1,'text':'USD 5'}], 'USD 5', 'USD 5', '1', 'USD 5'),
    ([{'page':0,'text':'USD\n5'}, {'page':2,'text':''}], ' USD  5\f', 'USD\n5', '0', 'USD\n5\n\n'),
    ([{'page':1,'text':''}, {'page':2,'text':'USD 5'}], '\fUSD 5', 'USD 5', None, '\n\nUSD 5'),
    ([{'page':1,'text':'USD 5 if available'}], 'USD 5', 'USD 5', '1', None),
    ([{'page':1,'text':'USD 5'}, {'page':2,'text':'if available'}], 'USD 5', 'USD 5', '1', None),
    ([{'page':1,'text':'USD 5'}], 'USD 5 if available', 'USD 5', '1', None),
    ([{'page':1,'text':'USD 5'}], 'USD 5 or USD 10', 'USD 5', '1', None),
    ([{'page':1,'text':'USD 5 / hour'}], 'USD 5', 'USD 5', '1', None),
    ([{'page':1,'text':'USD 5.'}], 'USD 5', 'USD 5', '1', None),
    ([{'page':1,'text':'>= USD 5'}], 'USD 5', 'USD 5', '1', None),
    ([{'page':1,'text':'USD 5'}], 'AED 5', 'USD 5', '1', None),
    ([{'page':1,'text':'USD 5'}, {'page':2,'text':'VAT included'}], 'VAT included USD 5', 'USD 5', '1', None),
    ([{'page':1,'text':'USD 5'}], 'USD 5', 'USD\n5', '1', None),
    ([{'page':1,'text':'USD 5'}], 'USD 5', 'USD 5', '2', None),
    ([{'page':1,'text':'USD 5'}, {'page':2,'text':'USD 5'}], 'USD 5\nUSD 5', 'USD 5', '1', None),
    ([{'text':'USD 5'}], 'USD 5', 'USD 5', None, None),
    ([{'page':'','text':'USD 5'}], 'USD 5', 'USD 5', None, None),
    ([{'page':'  ','text':'USD 5'}], 'USD 5', 'USD 5', None, None),
    ([{'page':False,'text':'USD 5'}], 'USD 5', 'USD 5', None, None),
    ([{'page':1.0,'text':'USD 5'}], 'USD 5', 'USD 5', None, None),
    ([{'page':1,'text':'USD 5'}, {'page':'1','text':''}], 'USD 5', 'USD 5', None, None),
    ([{'page':1,'text':None}], 'USD 5', 'USD 5', None, None),
    ([], 'USD 5', 'USD 5', None, None),
    ([{'page':1,'text':'USD 5'}], '', 'USD 5', '1', None),
    ([{'page':1,'text':'USD 5'}], None, 'USD 5', '1', None),
])
def test_money_document_reconciliation_preserves_complete_ordered_content(pages,aggregate,passage,page,expected):
    document=dict(extraction_status='extracted',pages_json=json_text(pages),extracted_text=aggregate)
    before=deepcopy(document)
    assert CaseRepository.reconciled_money_document_text(document,passage,page)==expected
    assert document==before


@pytest.mark.parametrize('change', [
    {'pages_json':'{'}, {'pages_json':'null'}, {'pages_json':'{}'},
    {'pages_json':None}, {'extraction_status':'failed'},
])
def test_money_document_reconciliation_leaves_unusable_extractions_unresolved(change):
    document=dict(extraction_status='extracted',pages_json='[{"page":1,"text":"USD 5"}]',extracted_text='USD 5')
    assert CaseRepository.reconciled_money_document_text(document|change,'USD 5','1') is None


@pytest.mark.parametrize('value', ['160000.25','9007199254740993.01','9007199254740993','0','0.00','-0.00','-1.005','+2.00','0.00000000000000000001','1'+'0'*99])
def test_plain_decimal_retains_exact_source_text(value):
    assert str(decimal_string(value)) == str(Decimal(value))
    assert decimal_string(value).is_zero() is (set(value.replace('.','').replace('-','').replace('+','')) == {'0'})


@pytest.mark.parametrize('value', [1,1.2,True,None,'',' 1','1 ','1e-330','1,000.00','AED 1','NaN','Infinity','١.٠','1' * 101])
def test_money_rejects_coercion_and_unsupported_transport(value):
    with pytest.raises(MoneyError): decimal_string(value)


def test_identity_does_not_round_under_an_ambient_decimal_context():
    with localcontext() as context:
        context.prec=2
        assert identity('9007199254740993.01') != identity('9007199254740993.02')
        assert identity('-0.00') == identity('0')
        assert identity('1.00') == identity('1')


def test_exact_operations_and_intentional_cent_rounding_have_separate_contexts():
    before=getcontext().copy()
    assert cents(Decimal('1.005'))=='1.01' and cents(Decimal('-1.005'))=='-1.01'
    with financial_context():
        assert cents(Decimal('0.00000000000000000001'))=='0.00'
        assert Decimal('0.00000000000000000001') != 0
    for operation in [lambda: Decimal('9'*28)+Decimal('0.1'), lambda:Decimal('9'*28)*Decimal('1.1')]:
        with pytest.raises(MoneyPrecision), financial_context(): operation()
    assert getcontext().prec==before.prec and getcontext().flags==before.flags
    assert admitted(Decimal('1'+'0'*90)) == Decimal('1'+'0'*90)
    with pytest.raises(MoneyPrecision):admitted(Decimal('1'*29))


@pytest.mark.parametrize('amount,currency,basis,passage,expected',[
    ('9007199254740993.01','AED','hour','AED 9,007,199,254,740,993.01 / hour',True),
    ('5.00','USD','hour','AED 5.00 / hour',False),
    ('5.00','AED',None,'AED 5.00 / hour',False),
    ('5.00','AED','hour','AED 5.00 / day',False),
    ('0.00000000000000000001','AED',None,'AED 0.00000000000000000001',True),
    ('0','AED',None,'AED 0.00000000000000000001',False),
])
def test_source_amount_keeps_currency_basis_and_tiny_nonzero(amount,currency,basis,passage,expected):
    assert source_amount(amount,currency,basis,passage) is expected


def test_selected_source_span_does_not_use_float():
    assert selected_amount('AED 9,007,199,254,740,993.01 / hour') == ('9007199254740993.01','AED','hour')
    with pytest.raises(MoneyError):selected_amount('AED 1 and USD 1')


@pytest.mark.parametrize('currency', ['AED','USD'])
def test_monetary_rule_validates_exact_amount_tolerance_and_currency(currency):
    native=RequirementInput.model_validate(rule(currency=currency,tolerance='0.00000000000000000001'))
    assert native.value=='9007199254740993.01' and native.currency==currency
    assert native.tolerance=='0.00000000000000000001'
    for changes in [dict(currency=None),dict(value=1),dict(tolerance=0.1),dict(tolerance='-1'),dict(operator='contains')]:
        with pytest.raises(ValueError):RequirementInput.model_validate(rule()|changes)


def test_money_gates_are_exact_and_unsupported_precision_is_unknown():
    assert evaluate_gate(rule('1',tolerance='0.00000000000000000001'),'1.00000000000000000001').status.value=='pass'
    assert evaluate_gate(rule('0'),'0.00000000000000000001').status.value=='fail'
    assert evaluate_gate(rule('9'*28,tolerance='0.1'),'1').status.value=='unknown'
    assert evaluate_gate(rule(),9007199254740993).status.value=='unknown'


def test_currency_and_native_subject_version_are_independent_evidence_checks():
    native=rule('5.00')
    raw=dict(value='5.00',value_type='money',currency='AED',unit='hour',subject_kind='case',subject_ref='supplier',case_id='case',requirement_version=2)
    row=dict(id='evidence',supplier_id='supplier',scope='case',value=raw,passage='AED 5.00 / hour')
    context=dict(case_id='case',supplier_id='supplier',requirement_version=2,text='AED 5.00 / hour')
    assert bound_value(row,case_id='case',requirement_version=2,source_context=context)==('5.00','hour')
    assert combine_gates(native,[(row,'5.00','hour',None)]).status.value=='pass'
    for changes in [dict(currency='USD'),dict(currency=None),dict(value_type='number')]:
        changed={**row,'value':raw|changes}
        assert combine_gates(native,[(changed,'5.00','hour',None)]).status.value=='unknown'
    with pytest.raises(ValueError):bound_value(row,case_id='other',requirement_version=2)
    with pytest.raises(ValueError):bound_value(row,case_id='case',requirement_version=3)


def test_read_projection_preserves_stored_data_and_rejects_an_unsafe_old_reader():
    stored={'goal_first':{'facts':[{'id':'fact','key':'budget','value':9007199254740993}]}}
    original=deepcopy(stored)
    with pytest.raises(MoneyError):project(stored,None)
    projected=project(stored,'decimal-v1')
    assert projected['goal_first']['facts'][0]['value']=='9007199254740993'
    assert projected['_money_contract']['legacy_values'][0]['original_input_precision']=='unverified'
    assert stored==original
    assert project({'count':9007199254740993},None)=={'count':9007199254740993}


def test_legacy_float_projection_does_not_claim_recovered_digits():
    stored={'key':'budget','value':float('9007199254740993.01')}
    projected=project(stored,'decimal-v1')
    assert projected['value']==str(stored['value'])
    assert projected['value']!='9007199254740993.01'
    assert projected['_money_contract']['legacy_values'][0]['editable'] is False


def test_research_currency_annotation_is_case_and_version_bound_and_read_only():
    check={'requirement_key':'req:price','status':'unknown','exclusion_applied':False,'actual':None}
    data={'id':'case','active_requirement_version':2,'requirements':{'requirements':[rule(tolerance='0.00000000000000000001')]},
          'research':{'report':{'request':{'case_id':'case','brief_version':2},'suppliers':[{'requirement_checks':[check]}]}}}
    original=deepcopy(data);output=project(data,'decimal-v1')
    annotated=output['research']['report']['suppliers'][0]['requirement_checks'][0]
    assert annotated['expected_currency']=='AED' and annotated['status']=='unknown' and annotated['exclusion_applied'] is False
    assert annotated['expected_tolerance']=='0.00000000000000000001'
    assert data==original
    for changes in [{'case_id':'other'},{'brief_version':1}]:
        altered=deepcopy(data);altered['research']['report']['request'].update(changes)
        unbound=project(altered,'decimal-v1')['research']['report']['suppliers'][0]['requirement_checks'][0]
        assert 'expected_currency' not in unbound and 'expected_tolerance' not in unbound


def test_money_research_screening_never_excludes_a_supplier():
    from saqr.workflows.research_requirements import compare
    condition=rule()|{'expected':'9007199254740993.01','text':'Unit price'}
    result=compare(condition,'9007199254740993.01','hour',source_ref='source',fact_ref='fact')
    assert result['status']=='unknown' and result['exclusion_applied'] is False


def test_unsupported_flat_quote_total_stays_unknown():
    assert QuoteValue('AED',Decimal('9'*28),2,Decimal('0')).total is None
    assert QuoteValue('AED',Decimal('9007199254740993.01'),1,Decimal('0')).total==Decimal('9007199254740993.01')


@pytest.mark.parametrize('version,mode',[
    ('document-brief-packet-v3','json_object'),('document-brief-packet-v11','json_schema'),
    ('document-brief-packet-v12-exact-money','json_object'),('document-brief-packet-v13-exact-money-spans','json_schema'),
    ('goal-first-brief-v15','json_object'),('goal-first-brief-v22-exact-money','json_object'),
    ('goal-first-brief-v21-numeric-spans','json_schema'),('goal-first-brief-v23-exact-money-spans','json_schema'),
])
def test_old_and_successor_packet_modes_limits_and_terminal_usage_are_preserved(version,mode):
    from saqr.model_service.providers.openai import OpenAIProvider
    from saqr.workflows.document_preparation import PassageProposal,typed_passage_schema
    from saqr.workflows.goal_first import _without_schema_annotations
    from saqr.model_service.service import ModelRequest,incomplete_brief_tool_attempt
    schema=typed_passage_schema(_without_schema_annotations(PassageProposal.model_json_schema()))
    request=ModelRequest('intake','Offline data',schema,agent='lead',capability='brief',prompt_version=version,
                         max_output_tokens=32768,timeout_seconds=120,reasoning_effort='high')
    provider=OpenAIProvider(base_url='https://api.openai.com',api_key='offline')
    body=provider.request_body(request)
    assert body['response_format']['type']==mode and body['max_completion_tokens']==32768
    assert body['reasoning_effort']=='high' and body['stream_options']=={'include_usage':True}
    assert body['store'] is False and request.timeout_seconds==120
    call=dict(provider='openai_compatible',model_id='gpt-6-luna',agent='lead',capability='brief',task='intake',prompt_version=version,provider_outcome='interrupted',role_contract_version=2)
    assert incomplete_brief_tool_attempt(call)
    assert not incomplete_brief_tool_attempt(call|{'provider_outcome':'response'})


def test_unsent_rfq_retains_money_meaning_and_ordinary_requirement_text():
    from saqr.agents.outreach_negotiation import draft_rfq
    body=draft_rfq({'title':'Offline fixture'},{'id':'supplier'},[rule('5.00',tolerance='0.01'),dict(label='Capacity',value=5,unit='kg',mandatory=True)])['body']
    assert 'at most AED 5.00 / hour (absolute tolerance 0.01)' in body
    assert 'Capacity — 5 kg' in body and body.count('AED')==1


@pytest.mark.parametrize('before,after',[
    ('goal-first-brief-v15','goal-first-brief-v22-exact-money'),
    ('document-brief-packet-v3','document-brief-packet-v12-exact-money'),
    ('document-brief-packet-v11','document-brief-packet-v13-exact-money-spans'),
])
def test_compatible_adapter_successors_keep_the_predecessor_wire(before,after):
    from test_brief_preparation_json import provider, request
    from saqr.workflows.document_preparation import PassageProposal,typed_passage_schema
    from saqr.workflows.goal_first import _without_schema_annotations
    schema=typed_passage_schema(_without_schema_annotations(PassageProposal.model_json_schema()))
    native=replace(request(),response_schema=schema,prompt_version=before)
    selected=provider()
    assert selected.request_body(native)==selected.request_body(replace(native,prompt_version=after))
    assert selected._observed_brief_preparation_request(native)==selected._observed_brief_preparation_request(replace(native,prompt_version=after))


def test_unsupported_offer_precision_retains_source_lines_and_returns_hold():
    from test_commercial_intelligence import offer
    from saqr.contracts.commercial import CommercialOffer
    from saqr.agents.commercial_analysis import analyse_offer
    data=offer();data['lines'][0]['unit_rate']='9'*29
    native=CommercialOffer.model_validate(data);result=analyse_offer(native)
    assert result['commercial_action']=='HOLD' and result['conditional_total'] is None
    assert result['lines'][0]['unit_rate']=='9'*29
    assert result['lines'][0]['source']==data['lines'][0]['source']
    assert len(result['lines'])==len(data['lines'])


@pytest.mark.parametrize('passage',['AED 5.00 each','AED 5.00 /','AED 5.00 per'])
def test_unresolved_rate_basis_cannot_become_a_total(passage):
    assert not source_amount('5.00','AED',None,passage)
    with pytest.raises(MoneyError):selected_amount(passage)


@pytest.mark.parametrize('value,expected',[(1500,'1500'),(int('1'*29),None)])
def test_legacy_budget_precision_is_admitted_before_it_can_be_usable(monkeypatch,repository,value,expected):
    from conftest import create_case
    from saqr.storage.working_brief import WorkingBrief,purchase_budget_aed
    ident=create_case(repository);goal=f'Buyer budget AED {value}'
    with repository.database.transaction() as con:
        WorkingBrief(repository).initialize(con,ident,goal,'fixture:unit')
    projection={'context_fields':{'purchase_budget':{'status':'known','value':value,'fact_ids':['fact']}},
                'facts':[{'id':'fact','key':'budget','role':'buyer_fact','sources':[{'kind':'goal','id':ident,'passage':goal}]}]}
    monkeypatch.setattr(WorkingBrief,'projection',lambda self,case:projection)
    assert purchase_budget_aed(repository,ident)==expected


@pytest.mark.parametrize('amount,currency,basis,passage',[
    ('5','USD',None,'5 USDC'),
    ('5','USD',None,'USDC 5'),
    ('5','USD',None,'XUSD 5'),
    ('5','USD',None,'5 USDX'),
    ('5','USD',None,'As low as USD 5'),
    ('5','USD',None,'As little as USD 5'),
    ('5','USD',None,'From\nUSD 5'),
    ('5','USD',None,'At\nmost USD 5'),
    ('5','USD',None,'− 5 USD'),
    ('5','USD',None,'–5 USD'),
    ('5','USD',None,'-\n5 USD'),
    ('5','USD',None,'Minus USD 5'),
    ('5','USD',None,'Negative USD 5'),
    ('0','USD',None,'1\n000 USD'),
    ('0','USD',None,'1.\n000 USD'),
    ('0','USD',None,'1,\n000 USD'),
    ('1','USD',None,'0.000000\n0001 USD'),
    ('5','AED',None,'USD\nAED 5'),
    ('5','AED','hour','AED 5 / hour / person'),
    ('5','AED','hour','AED 5 per hour per person'),
    ('5','AED','hour / person','AED 5 / hour'),
    ('5','AED','hour','AED 5 / hourly'),
    ('5','AED',None,'AED 5 hourly'),
    ('5','AED',None,'AED 5 million'),
    ('5','AED',None,'AED 5 USD'),
    ('5','AED',None,'USD AED 5'),
    ('5','AED',None,'usd AED 5'),
    ('5','AED',None,'USD: AED 5'),
    ('5','AED',None,'USD (AED 5)'),
    ('5','AED',None,'USD, AED 5'),
    ('5','AED',None,'10, AED 5'),
    ('5','AED',None,'per person: AED 5'),
    ('5','AED',None,'AED 5 or AED 10'),
    ('5','AED',None,'AED 5. USD 10.'),
    ('5','AED','hour','AED 5 / hour. USD 10 / hour.'),
    ('5','AED',None,'AED 5 or 10'),
    ('5','AED','hour','AED 5 / hour or day'),
    ('5','AED','hour','AED 5 / hour, per person'),
    ('5','AED','hour','AED 5 / hour. Per person'),
    ('5','AED','hour','AED 5 / hour (per person)'),
    ('5','AED',None,'AED 5 if stock is available'),
    ('5','AED',None,'Not AED 5.'),
    ('5','AED',None,'AED 5; subject to confirmation'),
    ('5','AED','hour','AED 5 / hour /'),
    ('5','AED','hour','AED 5 / hour per'),
    ('5','AED',None,'AED 5.0001'),
    ('5','AED',None,'AED 5e2'),
    ('5','AED',None,'AED 5,00'),
    ('5','AED',None,'5'),
])
def test_money_source_rejects_partial_ambiguous_or_conditional_meaning(amount,currency,basis,passage):
    assert not source_amount(amount,currency,basis,passage)


@pytest.mark.parametrize('amount,currency,basis,passage',[
    ('5','USD',None,'USD 5.'),
    ('5','USD',None,'5 USD,'),
    ('5','USD',None,'“5 USD”.'),
    ('5','AED','hour','“AED 5 / hour”.'),
    ('5','AED','hour','"AED 5 / hour",'),
    ('5.00','USD',None,'(5.00 usd).'),
    ('-1.005','AED',None,'AED −1.005'),
    ('+2.00','AED',None,'+2.00 AED;'),
    ('6000','AED',None,'My purchase budget is AED 6,000 including VAT.'),
    ('160000','AED',None,'Our all-in purchase budget is AED 160,000.'),
    ('1500','AED',None,'Breakfast in Abu Dhabi with an event budget of 1500 AED. Brief only.'),
    ('160000','AED',None,'Buy 2 R6 Scholar arms with ROS 2 Jazzy SDK. Buyer budget: AED 160,000.'),
    ('5.00','AED',None,'Quantity: 2 arms. AED 5.00 VAT included.'),
    ('5','AED','hour','(AED 5 / hour).'),
    ('5','AED','hour / person','AED 5 / hour / person.'),
    ('5','AED','hour per person','5 AED per hour per person;'),
    ('5','AED','kg per day','AED 5 / kg per day'),
    ('5','USD','maximum demand kW','USD 5 / maximum demand kW'),
    ('5','USD','container from dock','USD 5 / container from dock'),
    ('9007199254740993.01','AED','hour','AED 9,007,199,254,740,993.01 per hour.'),
    ('0.00000000000000000001','USD',None,'0.00000000000000000001 USD.'),
])
def test_one_source_parser_retains_complete_literal_money(amount,currency,basis,passage):
    # Budget sources are buyer declarations, never supplier point-price facts.
    assert source_amount(amount,currency,basis,passage,buyer='budget' in passage.casefold())
    selected,currency_found,basis_found=selected_amount(passage)
    assert Decimal(selected)==Decimal(amount)
    assert (currency_found,basis_found)==(currency,basis)


@pytest.mark.parametrize('passage',[
    '5 USDC','USDC 5','AED 5 USD','USD AED 5','usd AED 5','10, AED 5','per person: AED 5','AED 5 or AED 10','AED 5 or 10',
    'AED 5 if available','Not AED 5.','AED 5 / hour /','AED 5 / hour per',
    'AED 5 / hour, per person','AED 5 hourly','AED 5 million','AED 5e2','AED 5,00',
    'USD: AED 5','USD (AED 5)','USD, AED 5','AED 5 / hour. Per person','AED 5 / hour (per person)',
    'AED 5. USD 10.','AED 5 / hour. USD 10 / hour.',
])
def test_source_selection_rejects_the_same_unsupported_meaning(passage):
    with pytest.raises(MoneyError):selected_amount(passage)


@pytest.mark.parametrize('change',[
    {'requirement':{'value_type':'text','currency':None}},
    {'requirement':{'value_type':'number','currency':None}},
    {'requirement':{'value_type':None,'currency':None}},
    {'outer':{'value_type':None,'currency':None}},
    {'outer':{'currency':'USD'}},
    {'outer':{'currency':None}},
    {'outer':{'unit':None}},
    {'outer':{'unit':'hour / person'}},
    {'requirement':{'unit':None}},
    {'requirement':{'unit':'hour / person'}},
])
def test_money_fact_and_requirement_must_agree_in_both_directions(change):
    from saqr.contracts.goal_first import Fact
    fact=dict(key='price',label='Price',role='supplier_requirement',value='5.00',value_type='money',currency='AED',unit='hour',
              origin='buyer_statement',sources=[dict(kind='goal',id='case',passage='AED 5.00 / hour')],
              requirement=rule('5.00'))
    fact.update(change.get('outer',{}))
    fact['requirement'].update(change.get('requirement',{}))
    with pytest.raises(ValidationError):Fact.model_validate(fact)


@pytest.mark.parametrize('prefix',[
    'From','About','Approx.','At most','At least','Up to','Minimum','Maximum',
    '>=','<=','Under','Over','More than','Less than','Roughly',
])
def test_bounded_or_approximate_prices_are_not_exact_supplier_amounts(prefix):
    assert not source_amount('5','USD',None,f'{prefix} USD 5')


@pytest.mark.parametrize('prefix,operator,accepted',[
    ('At least','gte',True),('At most','lte',True),('From','gte',True),
    ('Up to','lte',True),('Minimum','gte',True),('Maximum','lte',True),
    ('>=','gte',True),('≤','lte',True),('Exactly','equals',True),
    ('At\nleast','gte',True),('At\nmost','lte',True),('From\n','gte',True),
    ('At least','lte',False),('At most','gte',False),('Exactly','lte',False),
    ('About','equals',False),('Approx.','equals',False),('Under','lte',False),
    ('<','lte',False),('At most','equals',False),
])
def test_buyer_money_source_preserves_the_declared_comparison(prefix,operator,accepted):
    assert source_amount('5','USD','hour',f'{prefix} USD 5 / hour',operators=(operator,)) is accepted


@pytest.mark.parametrize('source',[
    'As low as USD 5','As little as USD 5','Starting from USD 5','Indicative price USD 5',
    'Pending terms. USD 5','USD 5 if stock is available','USD 5. Subject to approval.',
    'USD 5 or USD 10','USD 5 / hour if available','Price pending USD 5',
    'Unrecognized qualifier USD 5','USD 5 / hour only','USD 5 / hour /',
])
def test_closed_money_policy_checks_the_entire_source_even_when_excerpt_is_cropped(source):
    assert not source_amount('5','USD',None,'USD 5',source=source)
    with pytest.raises(MoneyError):selected_amount(source,buyer=False)


@pytest.mark.parametrize('source,basis',[
    ('USD 5',None),('Price: USD 5.',None),('Unit price equals USD 5 / hour','hour'),
    ('USD 5 / hour / person','hour / person'),('5 USD per kg per day','kg per day'),
])
def test_closed_money_policy_preserves_explicit_prices_and_complete_composite_basis(source,basis):
    assert source_amount('5','USD',basis,source,source=source)


def test_supplier_prices_cannot_borrow_buyer_budget_authority_or_ignore_absent_comparison():
    assert not source_amount('5','USD',None,'Buyer budget USD 5')
    assert source_amount('5','USD',None,'Buyer budget USD 5',buyer=True)
    assert not source_amount('5','USD',None,'USD 5',operators=('lte',),buyer=True)
    assert source_amount('5','USD',None,'At most USD 5',operators=('lte',),buyer=True)
    assert not source_amount('5','USD',None,'USD 5',source='USD 5\nUSD 5')


@pytest.mark.parametrize('context',[
    None,{},dict(case_id='case',supplier_id='supplier',requirement_version=2),
    dict(case_id='other',supplier_id='supplier',requirement_version=2,text='USD 5'),
    dict(case_id='case',supplier_id='other',requirement_version=2,text='USD 5'),
    dict(case_id='case',supplier_id='supplier',requirement_version=1,text='USD 5'),
    dict(case_id='case',supplier_id='supplier',requirement_version=2,text='USD 5 if available'),
])
def test_money_matcher_fails_closed_without_complete_bound_native_context(context):
    row=dict(id='evidence',supplier_id='supplier',scope='case',passage='USD 5',value=dict(
        value_type='money',value='5',currency='USD',unit=None,subject_kind='case',subject_ref='supplier',
        case_id='case',requirement_version=2))
    with pytest.raises(ValueError):bound_value(row,case_id='case',requirement_version=2,source_context=context)


@pytest.mark.parametrize('source',['Unit price USD 5','Unit rate USD 5','USD 5 / unknown_basis','USD 5'+' '*10000])
def test_money_source_does_not_infer_an_absent_or_unsupported_pricing_basis(source):
    assert not source_amount('5','USD',None,source)


@pytest.mark.parametrize('text,accepted',[
    ('I need desks. My purchase budget is USD 5. Delivery date is not decided.',True),
    ('The purchase budget is 5 USD.',True),
    ('If approved. My purchase budget is USD 5.',False),
    ('My purchase budget is USD 5. Subject to approval.',False),
    ('I need desks. My purchase budget is USD 5 if approved.',False),
    ('Buyer budget USD 5. Buyer budget USD 10.',False),
])
def test_buyer_budget_context_requires_one_complete_supported_declaration(text,accepted):
    assert source_amount('5','USD',None,text,buyer=True) is accepted


def test_original_short_robot_budget_remains_supported_only_as_a_buyer_limit():
    from test_short_openai_brief import GOAL
    assert source_amount('160000','AED',None,'Our all-in purchase budget is AED 160,000.',source=GOAL,buyer=True)
    assert not source_amount('160000','AED',None,'Our all-in purchase budget is AED 160,000.',source=GOAL)


def test_explicit_procurement_budget_remains_a_buyer_declaration():
    assert selected_amount('Procurement budget: 160,000.25 AED.')==('160000.25','AED',None)
    assert not source_amount('160000.25','AED',None,'Procurement budget: 160,000.25 AED.')
