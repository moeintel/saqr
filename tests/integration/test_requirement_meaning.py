import pytest

from saqr.language.matching.gates import evaluate_gate


def test_numeric_tolerance_is_absolute_and_does_not_change_an_old_version(client):
    case=client.post('/api/demo').json();base=f"/api/cases/{case['id']}"
    requirements=case['requirements']['requirements']
    changed=[{**r,'value_type':'number','tolerance':1,'source_note':'Buyer allows one extra day','valid_until':'2999-12-31'} if r['key']=='lead_time_days' else r for r in requirements]
    response=client.put(base+'/requirements',json={'requirements':changed,'correction_note':'Buyer reviewed delivery tolerance','expected_version':1})
    assert response.status_code==200,response.text
    record=client.get(base).json()
    current=next(r for r in record['requirements']['requirements'] if r['key']=='lead_time_days')
    assert evaluate_gate(current,11).status.value=='pass'
    assert evaluate_gate(current,11.01).status.value=='fail'
    old=next(r for r in record['requirement_versions'][0]['requirements'] if r['key']=='lead_time_days')
    assert evaluate_gate(old,11).status.value=='fail'
    assert current['source_note']=='Buyer allows one extra day'
    assert current['valid_until'].startswith('2999-12-31')


def test_expired_requirement_is_unknown_even_with_matching_supplier_value():
    requirement={'key':'size','label':'Size','value':10,'value_type':'number','operator':'equals','mandatory':True,'tolerance':1,'valid_until':'2000-01-01'}
    assert evaluate_gate(requirement,10).status.value=='unknown'
    requirement['valid_until']='2999-12-31'
    assert evaluate_gate(requirement,'11').status.value=='pass'
    assert evaluate_gate(requirement,True).status.value=='unknown'


def test_requirement_source_must_belong_to_the_same_case(client):
    first=client.post('/api/demo').json();second=client.post('/api/demo').json()
    foreign=second['evidence'][0]['id']
    data={'requirements':[{**r,'source_evidence_id':foreign} for r in first['requirements']['requirements']],'correction_note':'Attempt a foreign source link'}
    assert client.put(f"/api/cases/{first['id']}/requirements",json=data).status_code==409
    own=first['evidence'][0]['id'];data['requirements'][0]['source_evidence_id']=own
    for row in data['requirements'][1:]: row['source_evidence_id']=None
    assert client.put(f"/api/cases/{first['id']}/requirements",json=data).status_code==200


@pytest.mark.parametrize('change',[{'value_type':'boolean','value':'true'},{'value_type':'number','value':True},{'value_type':'number','tolerance':-1},{'value_type':'text','tolerance':1},{'valid_until':'tomorrow'},{'operator':'true','value':False},{'value_type':'number','operator':'contains'},{'value_type':'boolean','value':True,'operator':'contains'}])
def test_invalid_typed_requirements_are_rejected(client,change):
    case=client.post('/api/demo').json()
    data={'requirements':[{'key':'condition','label':'Condition','value':10,'mandatory':True,'operator':'equals',**change}],'correction_note':'Invalid typed fixture'}
    assert client.put(f"/api/cases/{case['id']}/requirements",json=data).status_code==422
