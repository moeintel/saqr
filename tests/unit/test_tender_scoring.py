"""Constructed scoring counterexamples, not supplier-quality labels."""
from copy import deepcopy
from decimal import Decimal
from saqr.storage.database import utc_now
import pytest
from pydantic import ValidationError
from saqr.contracts.tender import TenderPolicy, CriterionAssessment, technical_result
from saqr.agents.commercial_comparison import compare
from unit.test_commercial_controls import reviewed_terms


def policy():
    return {'criteria': [dict(key=k,label=label,weight=weight,guidance='Review exact evidence for '+label)
        for k,label,weight in [('understanding','Understanding',20),('design','Design',15),
            ('venue','Venue and technical',20),('team','Team',20),('governance','Governance',15),('presentation','Presentation',10)]],
        'minimum_technical_score':'75','technical_weight':70,'commercial_weight':30,'source_note':'Constructed six-criterion SOW-shaped policy'}


def assessment(scores):
    return {'criteria':[dict(key=c['key'],score=score,rationale='Reviewed constructed evidence',sources=[{'evidence_id':'source','excerpt':'Constructed evidence'}] if score is not None else []) for c,score in zip(policy()['criteria'],scores)]}


def inputs(scores=('75','95'), prices=('100','110')):
    suppliers=[{'id':'supplier-'+str(i),'name':'Constructed '+str(i)} for i in range(len(scores))]
    quotes=[dict(id='quote-'+s['id'],supplier_id=s['id'],revision=1,currency='AED',unit_price=prices[i],quantity=1,delivery_charge='0',source_evidence_id='source-'+s['id']) for i,s in enumerate(suppliers)]
    evidence=[dict(id=q['source_evidence_id'],supplier_id=q['supplier_id'],claim_key='quotation',value={},evidence_status='supported') for q in quotes]
    reviewed_terms(quotes,evidence)
    for supplier in suppliers:
        evidence.append(dict(id='issuer-'+supplier['id'], supplier_id=supplier['id'], claim_key='licence',
            value=True, evidence_status='supported', observed_at=utc_now(),
            passage=supplier['name']+' holds the required licence.',
            review_origin=dict(family='issuer', verified=True, supplier_name=supplier['name'])))
    return dict(requirements=[dict(key='licence',label='Required licence',mandatory=True,operator='true',value=True)],
        suppliers=suppliers,quotations=quotes,evidence=evidence,minimum_comparable_quotes=1,minimum_qualified_suppliers=1,
        completion={'tender_scoring':policy()},tender_assessments=[dict(supplier_id=s['id'],quotation_id=quotes[i]['id'],assessment=assessment([score]*6),assessment_id='review-'+str(i),is_stale=False) for i,(s,score) in enumerate(zip(suppliers,scores))])


def test_six_weighted_criteria_and_7030_can_select_the_costlier_better_offer():
    result=compare(**inputs())
    assert result['recommendation']['supplier_id']=='supplier-1'
    row=result['comparison'][1]
    assert Decimal(row['tender_scoring']['technical_score'])==95
    expected=Decimal(95)*Decimal('.7')+Decimal(100)/Decimal(110)*100*Decimal('.3')
    assert abs(Decimal(row['ranking']['score'])-expected)<Decimal('1e-24')
    assert [Decimal(c['contribution']) for c in row['tender_scoring']['criteria']]==[Decimal(x) for x in ('19','14.25','19','19','14.25','9.5')]


def test_different_criterion_scores_use_each_declared_weight_by_key():
    result=technical_result(policy(),assessment(['80','70','90','75','85','60']))
    assert result['technical_score']=='78.25'
    reversed_policy=policy();reversed_policy['criteria'].reverse()
    assert technical_result(reversed_policy,assessment(['80','70','90','75','85','60']))['technical_score']=='78.25'


@pytest.mark.parametrize('value,status',[('74.999','fail'),('75','pass'),('75.001','pass'),('0','fail'),(None,'pending')])
def test_threshold_boundary_is_not_rounded_or_missing_converted_to_zero(value,status):
    result=technical_result(policy(),assessment([value]*6))
    assert result['status']==status
    assert (result['technical_score'] is None)==(value is None)


@pytest.mark.parametrize('mutation',['missing','stale','different_quote','one_pending'])
def test_missing_or_stale_assessment_never_ranks(mutation):
    data=inputs()
    if mutation=='missing':data['tender_assessments']=[]
    elif mutation=='stale':data['tender_assessments'][1]['is_stale']=True
    elif mutation=='different_quote':data['tender_assessments'][1]['quotation_id']='old-quote'
    else:data['tender_assessments'][1]['assessment']['criteria'][0]['score']=None
    result=compare(**data);row=result['comparison'][1]
    assert row['tender_scoring']['technical_score'] is None
    assert row['ranking'] is None and row['commercial_action']=='HOLD'


@pytest.mark.parametrize('failure',['technical','mandatory'])
def test_ineligible_lowest_cost_does_not_distort_the_commercial_baseline(failure):
    data=inputs(scores=('74','80'),prices=('1','100'))
    if failure=='mandatory':
        data['tender_assessments'][0]['assessment']=assessment(['100']*6)
        licence=next(row for row in data['evidence'] if row['id']=='issuer-supplier-0')
        licence.update(value=False, passage='Constructed 0 does not hold the required licence.')
    result=compare(**data)
    assert result['recommendation']['supplier_id']=='supplier-1'
    assert Decimal(result['comparison'][1]['tender_scoring']['commercial_score'])==100
    assert result['comparison'][0]['ranking'] is None
    assert result['comparison'][0]['commercial_action']=='REJECT'


def test_supplier_qualification_and_technically_eligible_offer_counts_are_independent():
    data=inputs(scores=('74','95'));data['minimum_qualified_suppliers']=2;data['minimum_comparable_quotes']=2
    result=compare(**data)
    assert result['completion']['qualified_supplier_count']==2
    assert result['completion']['comparable_offer_count']==1
    assert result['status']=='incomplete'


def test_tied_highest_scores_keep_buyer_selection_pending():
    result=compare(**inputs(scores=('80','80.000'),prices=('100','100')))
    assert result['status']=='incomplete' and result['recommendation']['supplier_id'] is None
    assert 'tied' in result['recommendation']['reason']


def test_zero_cost_is_explicit_and_never_divides_by_zero():
    result=compare(**inputs(scores=('80','90'),prices=('0','100')))
    assert result['recommendation']['supplier_id']=='supplier-0'
    assert result['comparison'][0]['tender_scoring']['commercial_score']=='100'
    assert Decimal(result['comparison'][1]['tender_scoring']['commercial_score'])==0


def test_different_currencies_have_no_commercial_or_overall_ranking():
    import json
    data=inputs();data['quotations'][1]=json.loads(json.dumps(data['quotations'][1]).replace('AED','USD'))
    data['evidence'][1]['passage']=data['evidence'][1]['passage'].replace('AED','USD')
    result=compare(**data)
    assert result['status']=='incomplete' and 'different currencies' in result['recommendation']['reason']
    assert all(r['ranking'] is None and r['tender_scoring']['overall_score'] is None for r in result['comparison'])


def test_no_matrix_preserves_the_existing_price_ranking():
    data=inputs();data['completion']={};data.pop('tender_assessments')
    assert compare(**data)['recommendation']['supplier_id']=='supplier-0'


@pytest.mark.parametrize('value',['-1','100.001','101','NaN','Infinity','',True,75,75.1,'75.0001'])
def test_invalid_scores_are_rejected(value):
    with pytest.raises(ValidationError):CriterionAssessment(key='team',score=value,rationale='Reviewed score',sources=[{'evidence_id':'source','excerpt':'Exact source'}])


@pytest.mark.parametrize('mutation',['duplicate','weights','mix','unknown_field'])
def test_invalid_policy_never_falls_back_to_price_scoring(mutation):
    value=policy()
    if mutation=='duplicate':value['criteria'][1]['key']=value['criteria'][0]['key']
    elif mutation=='weights':value['criteria'][0]['weight']=21
    elif mutation=='mix':value['commercial_weight']=31
    else:value['implicit_pass']=True
    with pytest.raises(ValidationError):TenderPolicy.model_validate(value)


def test_known_score_requires_a_source_and_unknown_accepts_pending_rationale():
    with pytest.raises(ValidationError):CriterionAssessment(key='team',score='80',rationale='No supporting source')
    assert CriterionAssessment(key='team',score=None,rationale='Awaiting source').score is None
