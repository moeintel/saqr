from decimal import Decimal
from saqr.storage.database import utc_now
from test_commercial_controls import reviewed_terms
from saqr.agents.commercial_comparison import compare


def inputs():
    quotes,sources=reviewed_terms([
        {'supplier_id':key,'revision':1,'currency':'AED','unit_price':cost,'quantity':1,'delivery_charge':'0','source_evidence_id':key+'-quote'}
        for key,cost in [('basic','100'),('premium','110')]
    ],[{'id':key+'-quote','supplier_id':key,'claim_key':'available','value':True,'evidence_status':'supported'} for key in ['basic','premium']])
    sources.extend({'id':key+'-quality','supplier_id':key,'claim_key':'quality','value':quality,'observed_at':utc_now(),'evidence_status':'supported'} for key,quality in [('basic','standard'),('premium','premium')])
    return dict(requirements=[{'key':'available','label':'Available','value':True,'operator':'true','mandatory':True}],suppliers=[{'id':key,'name':key} for key in ['basic','premium']],quotations=quotes,evidence=sources,minimum_comparable_quotes=2)


def test_declared_preference_changes_ranking_with_inspectable_contributions():
    data=inputs();assert compare(**data)['recommendation']['supplier_id']=='basic'
    data['requirements'].append({'key':'quality','label':'Premium quality','value':'premium','operator':'equals','mandatory':False,'weight':2})
    result=compare(**data)
    assert result['recommendation']['supplier_id']=='premium'
    row=next(r for r in result['comparison'] if r['supplier_id']=='premium')
    assert row['ranking']['criteria'][1]['evidence_id']=='premium-quality'
    assert row['ranking']['criteria'][1]['utility']=='1'


def test_unweighted_or_unsupported_preferences_stay_on_hold():
    data=inputs();data['requirements'].append({'key':'quality','label':'Premium','value':'premium','operator':'equals','mandatory':False})
    assert compare(**data)['status']=='incomplete'
    data['requirements'][-1]['weight']=1
    data['evidence']= [e for e in data['evidence'] if e['id']!='premium-quality']
    result=compare(**data)
    row=next(r for r in result['comparison'] if r['supplier_id']=='premium')
    assert not row['eligible'] and 'Preference needs current evidence' in row['unknowns'][0]


def test_preference_cannot_override_a_failed_mandatory_condition():
    data=inputs();data['requirements'].append({'key':'quality','label':'Premium','value':'premium','operator':'equals','mandatory':False,'weight':1000})
    next(e for e in data['evidence'] if e['id']=='premium-quote')['value']=False
    assert compare(**data)['recommendation']['supplier_id'] is None
    assert next(r for r in compare(**data)['comparison'] if r['supplier_id']=='premium')['commercial_action']=='REJECT'


def test_lifecycle_scope_changes_ranking_and_never_double_counts_included_cost():
    data=inputs();data['completion']={'tco':{'years':3,'components':[{'key':'maintenance','label':'Maintenance','period':'annual'}]}}
    for key,cost,included in [('basic','20',False),('premium','5',True)]:
        data['evidence'].append({'id':key+'-maintenance','case_id':'unit-case','supplier_id':key,'claim_key':'maintenance','scope':'offer:unit-'+key,'observed_at':'2026-01-01T00:00:00+00:00','value':{'amount':cost,'currency':'AED','period':'annual','included_in_offer':included},'evidence_status':'supported'})
    # Arithmetic unit fixture supplies the internal native-bound context explicitly.
    # End-to-end source reconstruction is tested by the commercial source journeys.
    data['financial_source_contexts'] = {row['id']:dict(evidence_id=row['id'],case_id=row['case_id'],
        supplier_id=row['supplier_id'],version=1,subject_quotation_id='unit-'+row['supplier_id'],observed_at=row['observed_at'],valid_until=None,
        costs={'maintenance':{**row['value'],'coverage_years':3 if row['value']['included_in_offer'] else None}}) for row in data['evidence'] if row['claim_key']=='maintenance'}
    result=compare(**data)
    assert result['recommendation']['supplier_id']=='premium'
    assert [Decimal(r['tco']['total']) for r in result['comparison']]==[Decimal('160'),Decimal('110')]
    data['evidence'][-1]['value']['currency']='USD'
    assert compare(**data)['status']=='incomplete'


def test_lifecycle_unknown_is_not_zero_and_expired_evidence_is_not_used():
    data=inputs();data['completion']={'tco':{'years':3,'components':[{'key':'maintenance','label':'Maintenance','period':'annual'}]}}
    assert compare(**data)['status']=='incomplete'
    assert all(r['tco']['total'] is None for r in compare(**data)['comparison'])
    data['evidence'].append({'id':'old-cost','supplier_id':'basic','claim_key':'maintenance','value':{'amount':'0','currency':'AED','period':'annual','included_in_offer':False},'valid_until':'2000-01-01','evidence_status':'supported'})
    assert compare(**data)['status']=='incomplete'
