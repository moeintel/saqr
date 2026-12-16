"""Disposable native API/storage and legacy transition checks; network is forbidden."""
from copy import deepcopy
import json

from saqr.storage.database import utc_now
import pytest

from conftest import create_case
from saqr.contracts.money import HEADER, VERSION
from saqr.storage.working_brief import WorkingBrief, purchase_budget_aed
from test_goal_first_intake import enable


def new_case(client, amount, currency='AED', basis=None):
    actor=enable(client)
    goal=f'Buyer amount {currency} {amount}'+(f' / {basis}' if basis else '')
    response=client.post('/api/sourcing-tasks',json={'goal':goal,'request_key':'exact-money-create'})
    assert response.status_code==201,response.text
    case=response.json()
    fact=dict(key='price',label='Buyer amount',role='buyer_fact',value=amount,value_type='money',currency=currency,
              origin='buyer_statement',sources=[dict(kind='goal',id=case['id'],passage=goal)],unit=basis)
    return actor,case,fact


@pytest.mark.parametrize('amount',['160000.25','9007199254740993.01','9007199254740993','0','-0.00','-1.005','0.00000000000000000001'])
@pytest.mark.parametrize('currency',['AED','USD'])
def test_exact_money_survives_native_api_versioned_storage_and_reads(client,amount,currency):
    actor,case,fact=new_case(client,amount,currency,'hour');base=f"/api/cases/{case['id']}/working-brief"
    response=client.patch(base,json={'request_key':'exact-save','expected_draft_version':1,'facts':[fact]})
    assert response.status_code==200,response.text
    projected=client.get(base)
    assert projected.headers[HEADER]==VERSION
    saved=projected.json()['facts'][0]
    assert (saved['value'],saved['value_type'],saved['currency'],saved['unit'])==(amount,'money',currency,'hour')
    native=WorkingBrief(client.app.state.repository).projection(case['id'])['facts'][0]
    assert native==saved
    db=client.app.state.database
    raw=db.fetch_one('SELECT facts_json FROM working_brief_versions WHERE case_id=? AND version=2',(case['id'],))
    assert json.loads(raw['facts_json'])[0]['value']==amount
    assert db.fetch_all('SELECT * FROM model_calls')==[]


def test_old_and_mismatched_clients_reject_before_new_write_but_saved_receipt_replays(client):
    actor,case,fact=new_case(client,'160000.25')
    base=f"/api/cases/{case['id']}/working-brief"
    payload=dict(request_key='saved-command',expected_draft_version=1,facts=[fact])
    first=client.patch(base,json=payload);assert first.status_code==200,first.text
    db=client.app.state.database
    before=db.fetch_one('SELECT COUNT(*) count FROM working_brief_commands')['count']
    client.headers.pop(HEADER)
    assert client.patch(base,json=payload).status_code==200
    assert db.fetch_one('SELECT COUNT(*) count FROM working_brief_commands')['count']==before
    for headers in [{},{HEADER:'future-v99'}]:
        response=client.patch(base,headers=headers,json={**payload,'request_key':'new-key','expected_draft_version':2})
        assert response.status_code==409 and response.json()['code']=='money_contract_required'
    assert client.get(f"/api/cases/{case['id']}").status_code==409
    assert WorkingBrief(client.app.state.repository).projection(case['id'])['draft_version']==2
    stopped=client.post(f"/api/cases/{case['id']}/stop",json={'reason':'Buyer safety exit'})
    assert stopped.status_code==200 and stopped.json()['status']=='stopped'


def test_ordinary_legacy_read_stays_available_without_a_money_header(client):
    repo=client.app.state.repository;ident=create_case(repo)
    client.headers.pop(HEADER)
    response=client.get(f'/api/cases/{ident}')
    assert response.status_code==200,response.text
    assert response.json()['requirements']['requirements'][0]['value']==10
    before=repo.require_case(ident)
    response=client.post(f'/api/cases/{ident}/compare',json={})
    assert response.status_code==409 and response.json()['code']=='money_contract_required'
    assert repo.require_case(ident)==before


@pytest.mark.parametrize('change',['currency','source','case','stale','numeric','precision'])
def test_money_source_and_version_failures_are_atomic(client,change):
    actor,case,fact=new_case(client,'9007199254740993.01','AED','hour')
    base=f"/api/cases/{case['id']}/working-brief";payload=dict(request_key='invalid-money',expected_draft_version=1,facts=[fact])
    if change=='currency':fact['currency']='USD'
    elif change=='source':fact['sources'][0]['passage']='AED 1.00 / hour'
    elif change=='case':fact['sources'][0]['id']='case_other'
    elif change=='stale':payload['expected_draft_version']=2
    elif change=='numeric':fact['value']=9007199254740993
    else:
        fact.update(key='budget',value='1'*29)
    response=client.patch(base,json=payload)
    assert response.status_code in {403,409,422},response.text
    assert WorkingBrief(client.app.state.repository).projection(case['id'])['draft_version']==1
    assert client.app.state.database.fetch_all('SELECT * FROM working_brief_commands')==[]


@pytest.mark.parametrize('currency,amount,unit,expected',[
    ('AED','160000.25',None,'160000.25'),('USD','160000.25',None,None),
    ('AED','0.00',None,'0.00'),('AED','0.00000000000000000001',None,None),
    ('AED','5.00','hour',None),
])
def test_only_supported_source_exact_aed_totals_can_be_purchase_caps(client,currency,amount,unit,expected):
    actor,case,fact=new_case(client,amount,currency,unit);fact['key']='budget'
    response=client.patch(f"/api/cases/{case['id']}/working-brief",json={'request_key':'cap','expected_draft_version':1,'facts':[fact]})
    if len(amount.partition('.')[2])>2:
        assert response.status_code in {409,422}
    else:assert response.status_code==200,response.text
    assert purchase_budget_aed(client.app.state.repository,case['id'])==expected


def test_unknown_currency_is_retained_and_cannot_become_a_usable_cap(client):
    actor,case,fact=new_case(client,'5.00');fact.update(key='budget',currency=None)
    response=client.patch(f"/api/cases/{case['id']}/working-brief",json={'request_key':'unknown-currency','expected_draft_version':1,'facts':[fact]})
    assert response.status_code==200,response.text
    projection=client.get(f"/api/cases/{case['id']}/working-brief").json()
    assert projection['facts'][0]['value']=='5.00' and projection['facts'][0].get('currency') is None
    assert projection['context_fields']['purchase_budget']['status']=='unknown'
    assert purchase_budget_aed(client.app.state.repository,case['id']) is None


def test_source_read_permission_precedes_monetary_projection(client):
    from saqr.controls.access import AccessService
    actor,case,fact=new_case(client,'5.00')
    assert client.patch(f"/api/cases/{case['id']}/working-brief",json={'request_key':'save','expected_draft_version':1,'facts':[fact]}).status_code==200
    AccessService(client.app.state.database).revoke_case(actor,case['id'])
    assert client.get(f"/api/cases/{case['id']}").status_code==403


def test_adopting_current_native_money_requirements_preserves_metadata_and_exact_native_provenance(client):
    actor=enable(client);repo=client.app.state.repository;ident=create_case(repo)
    money=dict(key='price',label='Price',value='9007199254740993.01',currency='AED',value_type='money',unit='hour',operator='lte',mandatory=True,tolerance='0.01')
    repo.revise_requirements(ident,[money],[], 'Reviewed exact buyer requirement',1)
    before=deepcopy(repo.requirement_versions(ident))
    case=repo.require_case(ident)
    response=client.post(f'/api/cases/{ident}/working-brief/adopt',json=dict(request_key='adopt-money',expected_context_fingerprint=repo.context_fingerprint(ident),expected_native_requirement_version=2,expected_authority_version=case['active_authority_version']))
    assert response.status_code==200,response.text
    projection=client.get(f'/api/cases/{ident}/working-brief').json();fact=projection['facts'][0]
    assert (fact['value'],fact['value_type'],fact['currency'],fact['unit'])==('9007199254740993.01','money','AED','hour')
    response=client.patch(f'/api/cases/{ident}/working-brief',json=dict(request_key='keep-native-money',expected_draft_version=1,facts=[{**fact,'state':'proposed'}]))
    assert response.status_code==200,response.text
    assert repo.requirement_versions(ident)==before


@pytest.mark.parametrize('currency,basis,passage,accepted',[
    ('USD',None,'5 USDC',False),
    ('USD',None,'USDC 5',False),
    ('USD',None,'5 USD.',True),
    ('USD',None,'From USD 5',False),
    ('USD',None,'About USD 5',False),
    ('USD',None,'Approx. USD 5',False),
    ('USD',None,'At most USD 5',False),
    ('USD',None,'>= USD 5',False),
    ('USD',None,'From\nUSD 5',False),
    ('USD',None,'− 5 USD',False),
    ('USD',None,'Minus USD 5',False),
    ('USD',None,'As low as USD 5',False),
    ('USD',None,'As little as USD 5',False),
    ('AED','hour','AED 5 / hour / person',False),
    ('AED','hour','AED 5 per hour per person',False),
    ('AED','hour / person','AED 5 / hour',False),
    ('AED','hour / person','AED 5 / hour / person.',True),
    ('AED','hour','(AED 5 / hour).',True),
    ('AED',None,'AED 5 or AED 10',False),
    ('AED',None,'AED 5 if available',False),
])
def test_native_evidence_and_qualification_require_complete_money(client,currency,basis,passage,accepted):
    requirement=dict(key='price',label='Price',value='5',value_type='money',currency=currency,unit=basis,
                     operator='equals',mandatory=True)
    response=client.post('/api/cases',json=dict(title='Isolated monetary source regression',
        description='Fictional source-bound Money requirement, no live work',category='test',jurisdiction='UAE',language='en',
        requirements=[requirement],mandate={'allowed_actions':[],'allowed_recipients':[]},
        completion={'minimum_comparable_quotes':1}))
    assert response.status_code==201,response.text
    case=response.json();ident=case['id'];repo=client.app.state.repository
    response=client.post(f'/api/cases/{ident}/suppliers',json={'name':'Fictional monetary supplier'})
    assert response.status_code==201,response.text
    supplier=response.json()['id']
    uploaded=client.post(f'/api/cases/{ident}/documents',params={'agent':'comparison','supplier_id':supplier},
                         files={'file':('exact-source.txt',passage.encode(),'text/plain')})
    assert uploaded.status_code==201,uploaded.text
    evidence=dict(supplier_id=supplier,document_id=uploaded.json()['id'],claim_key='price',claim_type='commercial_terms',evidence_status='supplier_stated',
        source_label='Fictional regression source',passage=passage,scope='case',value=dict(value_type='money',value='5',
        currency=currency,unit=basis,subject_kind='case',subject_ref=supplier,case_id=ident,
        requirement_version=case['active_requirement_version']))
    response=client.post(f'/api/cases/{ident}/evidence',json=evidence)
    assert client.post(f'/api/cases/{ident}/qualify').status_code==200
    view=repo.get_case_view(ident)
    qualified=view['qualifications'][0]['qualification_status']=='qualified'
    assert (response.status_code,qualified)==((201,True) if accepted else (422,False)),response.text
    assert len(view['evidence'])==int(accepted)
    assert client.app.state.database.fetch_all('SELECT * FROM model_calls')==[]


@pytest.mark.parametrize('nested_type',['text','number',None])
def test_native_patch_cannot_downgrade_money_to_a_nonfinancial_requirement(client,nested_type):
    actor,case,fact=new_case(client,'5.00','AED','hour');ident=case['id']
    fact.update(role='supplier_requirement',requirement=dict(key='price',label='Price',value='5.00',
        unit='hour',operator='equals',mandatory=True))
    if nested_type is not None:fact['requirement']['value_type']=nested_type
    repo=client.app.state.repository;before=deepcopy(repo.requirement_versions(ident))
    response=client.patch(f'/api/cases/{ident}/working-brief',json=dict(request_key='reject-downgrade',expected_draft_version=1,facts=[fact]))
    assert response.status_code==422,response.text
    assert WorkingBrief(repo).projection(ident)['draft_version']==1
    assert repo.requirement_versions(ident)==before
    assert client.app.state.database.fetch_all('SELECT * FROM working_brief_commands')==[]


@pytest.mark.parametrize('stage',['proposal','confirmation'])
@pytest.mark.parametrize('corruption',['text','number','untyped','currency','basis','missing_basis','outer_type'])
def test_saved_contradictory_money_cannot_create_a_decision_or_confirmed_version(client,stage,corruption):
    actor,case,fact=new_case(client,'5.00','AED','hour');ident=case['id'];base=f'/api/cases/{ident}/working-brief'
    fact.update(role='supplier_requirement',requirement=dict(key='price',label='Price',value='5.00',value_type='money',
        currency='AED',unit='hour',operator='equals',mandatory=True))
    assert client.patch(base,json=dict(request_key='save-consistent',expected_draft_version=1,facts=[fact])).status_code==200
    repo=client.app.state.repository;db=client.app.state.database;service=WorkingBrief(repo);state=service.projection(ident)
    body=dict(request_key='propose-consistent',expected_draft_version=2,expected_confirmed_requirement_version=None,
        expected_native_requirement_version=1,selected_fact_ids=[state['facts'][0]['id']])
    decision=None
    if stage=='confirmation':
        response=client.post(base+'/decisions',json=body);assert response.status_code==200,response.text
        decision=response.json()
    # Simulate an unchanged saved predecessor draft; production code must revalidate it.
    saved=deepcopy(state['facts']);bad=saved[0]
    if corruption in {'text','number','untyped'}:
        bad['requirement'].pop('currency');bad['requirement'].pop('value_type')
        if corruption!='untyped':bad['requirement']['value_type']=corruption
    elif corruption=='currency':bad['currency']='USD'
    elif corruption=='basis':bad['unit']='hour / person'
    elif corruption=='missing_basis':bad.pop('unit')
    else:bad.pop('value_type');bad.pop('currency')
    db.execute('UPDATE working_brief_versions SET facts_json=? WHERE case_id=? AND version=2',(json.dumps(saved),ident))
    if decision:
        # A predecessor could already have issued a pending decision for this
        # draft. Keep its context current so staleness cannot mask the defect.
        db.execute('UPDATE working_decisions SET basis_json=? WHERE id=?',
            (json.dumps({'context':repo.context_fingerprint(ident)}),decision['decision_id']))
    before=deepcopy(repo.requirement_versions(ident));draft_before=deepcopy(service.projection(ident))
    commands=db.fetch_all('SELECT * FROM working_brief_commands')
    if stage=='proposal':response=client.post(base+'/decisions',json=body)
    else:
        response=client.post(base+'/confirm',json={**body,'request_key':'confirm-inconsistent','decision_id':decision['decision_id'],
            'expected_decision_version':decision['decision_version'],'correction_note':'Buyer reviewed source-bound requirement'})
    assert response.status_code in {409,422},response.text
    assert repo.requirement_versions(ident)==before
    assert service.projection(ident)==draft_before
    assert db.fetch_all('SELECT * FROM working_brief_commands')==commands
    assert db.fetch_all('SELECT * FROM model_calls')==[]


@pytest.mark.parametrize('kind,value,unit,operator',[
    ('money','5.00','hour','lte'),('text','blue',None,'equals'),
    ('number',5,'kg','gte'),('boolean',True,None,'true'),(None,'blue',None,'equals'),
])
def test_native_confirm_preserves_money_and_ordinary_requirements_and_replays(client,kind,value,unit,operator):
    actor=enable(client)
    goal='Buyer requires at most AED 5.00 / hour' if kind=='money' else f'Buyer requires {value}'+(f' {unit}' if unit else '')
    response=client.post('/api/sourcing-tasks',json=dict(goal=goal,request_key='consistent-create'))
    assert response.status_code==201,response.text
    ident=response.json()['id'];base=f'/api/cases/{ident}/working-brief'
    requirement=dict(key='price',label='Reviewed condition',value=value,unit=unit,operator=operator,mandatory=True)
    if kind is not None:requirement['value_type']=kind
    fact=dict(key='price',label='Reviewed condition',role='supplier_requirement',value=value,origin='buyer_statement',
        sources=[dict(kind='goal',id=ident,passage=goal)],requirement=requirement)
    if kind=='money':fact.update(value_type='money',currency='AED',unit=unit);requirement.update(currency='AED',tolerance='0.01')
    response=client.patch(base,json=dict(request_key='save-consistent',expected_draft_version=1,facts=[fact]))
    assert response.status_code==200,response.text
    repo=client.app.state.repository;state=WorkingBrief(repo).projection(ident);authority=deepcopy(repo.require_case(ident)['mandate'])
    body=dict(request_key='propose-consistent',expected_draft_version=2,expected_confirmed_requirement_version=None,
        expected_native_requirement_version=1,selected_fact_ids=[state['facts'][0]['id']])
    response=client.post(base+'/decisions',json=body);assert response.status_code==200,response.text
    decision=response.json();payload={**body,'request_key':'confirm-consistent','decision_id':decision['decision_id'],
        'expected_decision_version':decision['decision_version'],'correction_note':'Buyer reviewed source-bound requirement'}
    response=client.post(base+'/confirm',json=payload);assert response.status_code==200,response.text
    assert response.json()['confirmed_requirement_version']==2
    saved=repo.requirement_versions(ident)[-1]['requirements'][0]
    assert saved['value']==value and saved.get('unit')==unit and saved['operator']==operator
    if kind=='money':assert (saved['value_type'],saved['currency'],saved['tolerance'])==('money','AED','0.01')
    assert repo.require_case(ident)['mandate']==authority
    assert client.post(base+'/confirm',json=payload).json()==response.json()
    assert len(repo.requirement_versions(ident))==2
    assert client.app.state.database.fetch_all('SELECT * FROM model_calls')==[]


@pytest.mark.parametrize('kind,passage,basis,refresh_status',[
    ('money','5 USDC',None,'unknown'),
    ('money','AED 5 / hour / person','hour','unknown'),
    ('money','5 USD',None,'qualified'),
    ('money','AED 5 / hour','hour','qualified'),
    ('money_evidence','5 USDC',None,'unknown'),
    ('text','Colour blue',None,'qualified'),
    ('number','Quantity 5',None,'qualified'),
])
def test_saved_money_results_need_refresh_without_rewriting_history_or_nonfinancial_fingerprints(client,monkeypatch,kind,passage,basis,refresh_status):
    from saqr.storage import repository as repository_module
    from saqr.storage.database import json_digest,json_text
    contexts=[]
    def observed_digest(value):
        if isinstance(value,dict) and 'commercial_controls_revision' in value:contexts.append(deepcopy(value))
        return json_digest(value)
    monkeypatch.setattr(repository_module,'json_digest',observed_digest)
    money=kind in {'money','money_evidence'};currency='AED' if basis else 'USD'
    requirement=dict(key='price',label='Reviewed condition',value='blue' if kind=='text' else 5 if kind in {'number','money_evidence'} else '5',
        value_type='money' if kind=='money' else 'text' if kind=='text' else 'number',unit=basis,operator='equals',mandatory=True)
    if kind=='money':requirement['currency']=currency
    response=client.post('/api/cases',json=dict(title='Saved result policy regression',description='Fictional predecessor record, no live work',
        category='test',jurisdiction='UAE',language='en',requirements=[requirement],mandate={'allowed_actions':[],'allowed_recipients':[]},
        completion={'minimum_comparable_quotes':1}))
    assert response.status_code==201,response.text
    ident=response.json()['id'];repo=client.app.state.repository;db=client.app.state.database
    response=client.post(f'/api/cases/{ident}/suppliers',json={'name':'Fictional predecessor supplier'});assert response.status_code==201,response.text
    supplier=response.json()['id']
    value=dict(value_type='money',value='5',currency=currency,unit=basis,subject_kind='case',subject_ref=supplier,
        case_id=ident,requirement_version=1) if money else requirement['value']
    # Restore the record shape accepted by the predecessor, bypassing only input
    # admission in this disposable fixture. Current reads and checks stay native.
    document=None
    if money:
        uploaded=client.post(f'/api/cases/{ident}/documents',params={'agent':'comparison','supplier_id':supplier},
                             files={'file':('predecessor-source.txt',passage.encode(),'text/plain')})
        assert uploaded.status_code==201,uploaded.text
        document=uploaded.json()['id']
    with db.transaction() as con:
        repo._add_evidence(con,ident,dict(supplier_id=supplier,document_id=document,claim_key='price',claim_type='commercial_terms',evidence_status='supplier_stated',
            source_label='Fictional predecessor source',observed_at=None if money else utc_now(),passage=passage,scope='case',value=value))
    current=repo.context_fingerprint(ident);old_context=contexts[-1]
    assert old_context['commercial_controls_revision']==('2026-11-23-exact-money-source-controls-r9' if money else '2026-11-02-source-bound-current-results-r7')
    old_context.pop('money_sources',None)
    old_context['commercial_controls_revision']='2026-11-02-source-bound-current-results-r7'
    predecessor=json_digest(old_context)
    assert (predecessor!=current) is money
    db.execute('UPDATE suppliers SET qualification_status=?,qualification_fingerprint=?,qualification_gates_json=?,qualification_checked_at=? WHERE id=?',
        ('qualified',predecessor,json_text([{'key':'price','status':'pass','actual':requirement['value']}]),'2026-11-22T00:00:00+00:00',supplier))
    raw_before=deepcopy(repo.require_supplier(ident,supplier));evidence_before=deepcopy(repo.evidence(ident))
    response=client.get(f'/api/cases/{ident}');assert response.status_code==200,response.text
    saved=response.json()['qualifications'][0]
    assert saved['qualification_status']==('needs_check' if money else 'qualified')
    assert saved['is_stale'] is money
    assert repo.require_supplier(ident,supplier)==raw_before
    assert repo.evidence(ident)==evidence_before
    assert client.post(f'/api/cases/{ident}/qualify').status_code==200
    refreshed=client.get(f'/api/cases/{ident}').json()['qualifications'][0]
    assert refreshed['qualification_status']==refresh_status and refreshed['is_stale'] is False
    assert repo.evidence(ident)==evidence_before
    assert db.fetch_all('SELECT * FROM model_calls')==[]


@pytest.mark.parametrize('prefix,operator,accepted',[
    ('At most','lte',True),('At least','gte',True),('From','gte',True),
    ('≤','lte',True),('Exactly','equals',True),('At least','lte',False),
    ('About','equals',False),('From','lte',False),('Under','lte',False),('Exactly','lte',False),
])
def test_native_money_requirement_source_comparison_is_confirmed_without_inference(client,prefix,operator,accepted):
    actor=enable(client);goal=f'Buyer price: {prefix} AED 5 / hour'
    response=client.post('/api/sourcing-tasks',json=dict(goal=goal,request_key='operator-create'))
    assert response.status_code==201,response.text
    ident=response.json()['id'];base=f'/api/cases/{ident}/working-brief';repo=client.app.state.repository
    requirement=dict(key='price',label='Price',value='5',value_type='money',currency='AED',unit='hour',
        operator=operator,tolerance='0.01',mandatory=True)
    fact=dict(key='price',label='Price',role='supplier_requirement',value='5',value_type='money',currency='AED',unit='hour',
        origin='buyer_statement',sources=[dict(kind='goal',id=ident,passage=goal)],requirement=requirement)
    before=deepcopy(repo.requirement_versions(ident))
    response=client.patch(base,json=dict(request_key='operator-save',expected_draft_version=1,facts=[fact]))
    assert response.status_code==(200 if accepted else 409),response.text
    if not accepted:
        assert WorkingBrief(repo).projection(ident)['draft_version']==1
        assert repo.requirement_versions(ident)==before
        assert client.app.state.database.fetch_all('SELECT * FROM working_brief_commands')==[]
    else:
        state=WorkingBrief(repo).projection(ident)
        body=dict(request_key='operator-propose',expected_draft_version=2,expected_confirmed_requirement_version=None,
            expected_native_requirement_version=1,selected_fact_ids=[state['facts'][0]['id']])
        response=client.post(base+'/decisions',json=body);assert response.status_code==200,response.text
        decision=response.json()
        response=client.post(base+'/confirm',json={**body,'request_key':'operator-confirm','decision_id':decision['decision_id'],
            'expected_decision_version':decision['decision_version'],'correction_note':'Buyer confirmed the source comparison'})
        assert response.status_code==200,response.text
        saved=repo.requirement_versions(ident)[-1]['requirements'][0]
        assert (saved['value'],saved['currency'],saved['unit'],saved['operator'],saved['tolerance'])==('5','AED','hour',operator,'0.01')
    assert client.app.state.database.fetch_all('SELECT * FROM model_calls')==[]


@pytest.mark.parametrize('passage,value,expected',[
    ('Buyer budget AED 5 / hour',5,None),('Buyer budget From AED 5',5,None),
    ('Buyer budget About AED 5',5,None),('Buyer budget AED 5',5,'5'),
    ('Buyer budget At most AED 5',5,'5'),('Buyer budget AED 5.000',5,None),
    ('Buyer budget AED 5.10',5.1,'5.1'),
])
def test_native_legacy_cap_reads_reuse_complete_source_verification_without_rewriting_records(client,passage,value,expected):
    enable(client)
    response=client.post('/api/sourcing-tasks',json=dict(goal=passage,request_key='legacy-cap-create'))
    assert response.status_code==201,response.text
    ident=response.json()['id'];db=client.app.state.database;repo=client.app.state.repository
    # Restore an as-stored predecessor Number fact; this is not a new Money write.
    fact=dict(id='legacy-cap-fact',key='budget',label='Buyer budget',role='buyer_fact',value=value,state='proposed',
        origin='buyer_statement',sources=[dict(kind='goal',id=ident,passage=passage,page=None)])
    db.execute('UPDATE working_brief_versions SET facts_json=? WHERE case_id=? AND version=1',(json.dumps([fact]),ident))
    raw_before=deepcopy(db.fetch_all('SELECT * FROM working_brief_versions WHERE case_id=?',(ident,)))
    response=client.get(f'/api/cases/{ident}');assert response.status_code==200,response.text
    assert response.json()['purchase_budget_aed']==expected
    assert purchase_budget_aed(repo,ident)==expected
    assert db.fetch_all('SELECT * FROM working_brief_versions WHERE case_id=?',(ident,))==raw_before
    assert WorkingBrief(repo).projection(ident)['facts'][0]['value']==value
    assert db.fetch_all('SELECT * FROM model_calls')==[]


@pytest.mark.parametrize('prefix,accepted',[('',True),('At least ',False)])
def test_saved_money_requirement_retains_the_existing_optional_equals_default(client,prefix,accepted):
    enable(client);goal=f'Buyer price: {prefix}AED 5 / hour'
    response=client.post('/api/sourcing-tasks',json=dict(goal=goal,request_key='optional-operator-create'))
    assert response.status_code==201,response.text
    ident=response.json()['id'];base=f'/api/cases/{ident}/working-brief';repo=client.app.state.repository;db=client.app.state.database
    fact=dict(id='saved-money-fact',key='price',label='Price',role='supplier_requirement',value='5',value_type='money',currency='AED',unit='hour',
        state='proposed',origin='buyer_statement',sources=[dict(kind='goal',id=ident,passage=goal)],
        requirement=dict(key='price',label='Price',value='5',value_type='money',currency='AED',unit='hour',mandatory=True))
    # Restore a valid predecessor input shape with its optional default omitted.
    db.execute('UPDATE working_brief_versions SET facts_json=? WHERE case_id=? AND version=1',(json.dumps([fact]),ident))
    before=deepcopy(WorkingBrief(repo).projection(ident))
    body=dict(request_key='optional-operator-propose',expected_draft_version=1,expected_confirmed_requirement_version=None,
        expected_native_requirement_version=1,selected_fact_ids=[fact['id']])
    response=client.post(base+'/decisions',json=body)
    assert response.status_code==(200 if accepted else 409),response.text
    if accepted:
        decision=response.json()
        response=client.post(base+'/confirm',json={**body,'request_key':'optional-operator-confirm','decision_id':decision['decision_id'],
            'expected_decision_version':decision['decision_version'],'correction_note':'Buyer confirmed the existing equals default'})
        assert response.status_code==200,response.text
        saved=repo.requirement_versions(ident)[-1]['requirements'][0]
        assert (saved['value_type'],saved['value'],saved['currency'],saved['unit'],saved.get('operator','equals'))==('money','5','AED','hour','equals')
    else:
        assert WorkingBrief(repo).projection(ident)==before
        assert repo.require_case(ident)['active_requirement_version']==1
        assert db.fetch_all('SELECT * FROM working_brief_commands')==[]
    assert db.fetch_all('SELECT * FROM model_calls')==[]


def native_money_source(client,text='USD 5',origin='document',passage='USD 5'):
    """Real local admission/evaluation, fictional sources, no model or delivery."""
    requirement=dict(key='price',label='Exact price',value='5',value_type='money',currency='USD',
                     unit=None,operator='equals',mandatory=True)
    response=client.post('/api/cases',json=dict(title='Native Money source integrity',description='Disposable fictional supplier',
        category='test',jurisdiction='UAE',language='en',requirements=[requirement],
        mandate={'allowed_actions':['compare_offers'],'allowed_recipients':[]},
        completion={'minimum_qualified_suppliers':1,'minimum_comparable_quotes':1}))
    assert response.status_code==201,response.text
    ident=response.json()['id'];base=f'/api/cases/{ident}';repo=client.app.state.repository;db=client.app.state.database
    response=client.post(base+'/suppliers',json={'name':'Fictional source integrity supplier'});assert response.status_code==201,response.text
    supplier=response.json()['id']
    from saqr.contracts.schemas import QuotationInput
    quotation=QuotationInput(supplier_id=supplier,currency='USD',unit_price='5',quantity=1,delivery_charge='0',
        lead_time_days=1,minimum_order_quantity=1,valid_until='2099-12-31').model_dump()
    message=None;document=None
    if origin=='reply':
        message='fictional-native-message-'+ident
        db.execute('INSERT INTO messages(id,case_id,supplier_id,direction,subject,body,status,dedupe_key,created_at) VALUES (?,?,?,?,?,?,?,?,?)',
            (message,ident,supplier,'inbound','Fictional exact price',text,'needs_review',message,'2026-11-23T00:00:00+00:00'))
        repo.review_inbound_message(ident,message,'Review fictional native source',quotation)
    else:
        if origin=='document':
            response=client.post(base+'/documents',params={'agent':'comparison','supplier_id':supplier},
                files={'file':('native-money-source.txt',text.encode(),'text/plain')})
            assert response.status_code==201,response.text
            document=response.json()['id']
        response=client.post(base+'/evidence',json=dict(supplier_id=supplier,document_id=document,claim_key='quotation',
            claim_type='commercial_terms',value=quotation,evidence_status='supplier_stated',source_label='Retained fictional original',
            passage=text,scope='supplier_reply' if origin=='fabricated' else 'quotation'))
        assert response.status_code==201,response.text
        quotation['source_evidence_id']=response.json()['id']
        response=client.post(base+'/quotations',json=quotation);assert response.status_code==201,response.text
    quote=repo.latest_quotations(ident)[0]
    record=dict(supplier_id=supplier,document_id=document,claim_key='price',claim_type='commercial_terms',
        evidence_status='supplier_stated',source_label='Fictional selected price',passage=passage,scope='offer:'+quote['id'],
        value=dict(value_type='money',value='5',currency='USD',unit=None,subject_kind='offer',subject_ref=quote['id'],
                   case_id=ident,requirement_version=1))
    return dict(id=ident,base=base,supplier=supplier,quote=quote,document=document,message=message,record=record)


def restore_money_predecessor(client,case):
    # Explicit fixture restoration models bytes admitted by r8. It bypasses only
    # new admission; both native evaluators and all publication checks stay real.
    repo=client.app.state.repository
    with client.app.state.database.transaction() as con:
        return repo._add_evidence(con,case['id'],case['record'])


def assert_native_money_gates(client,case,expected):
    response=client.post(case['base']+'/qualify');assert response.status_code==200,response.text
    assessment=response.json()['assessments'][0]
    assert assessment['qualification_status']==('qualified' if expected=='pass' else 'unknown')
    assert next(g for g in assessment['gates'] if g['key']=='price')['status']==expected
    response=client.post(case['base']+'/compare');assert response.status_code==200,response.text
    row=response.json()['comparison'][0]
    assert next(g for g in row['gates'] if g['key']=='price')['status']==expected
    assert not any(g['key']=='price' and g['status']=='fail' for g in row['gates'])
    assert client.app.state.database.fetch_all('SELECT * FROM model_calls')==[]
    assert client.app.state.database.fetch_all('SELECT * FROM outbox')==[]


@pytest.mark.parametrize('origin',['document','reply'])
def test_complete_native_price_qualifies_and_source_context_stays_internal(client,origin):
    case=native_money_source(client,origin=origin);repo=client.app.state.repository
    before=deepcopy(repo.quotations(case['id']))
    response=client.post(case['base']+'/evidence',json=case['record']);assert response.status_code==201,response.text
    saved=response.json();context=repo.money_source_context(case['id'],saved)
    assert context['text']=='USD 5'
    assert bool(context['message_id']) is (origin=='reply')
    assert context['quotation_id']==case['quote']['id']
    assert_native_money_gates(client,case,'pass')
    assert repo.quotations(case['id'])==before
    for quote in repo.latest_quotations(case['id']):
        assert not {'text','message_id','money_source_contexts','money_sources'} & quote.keys()
    projected=client.get(case['base']);assert projected.status_code==200,projected.text
    assert 'money_source_contexts' not in projected.text and 'money_sources' not in projected.text
    assert next(e for e in repo.evidence(case['id']) if e['id']==case['quote']['source_evidence_id'])['passage']=='USD 5'


@pytest.mark.parametrize('origin',['document','reply','fabricated'])
@pytest.mark.parametrize('text',[
    'As low as USD 5','As little as USD 5','Indicative price USD 5','Starting from USD 5',
    'USD 5 if stock is available','USD 5\nSubject to approval.','USD 5 or USD 10','USD 5 / hour',
])
def test_native_cropped_sources_never_qualify_in_either_evaluator(client,origin,text):
    case=native_money_source(client,text,origin)
    before=deepcopy(client.app.state.repository.evidence(case['id']))
    response=client.post(case['base']+'/evidence',json=case['record'])
    assert response.status_code==422,response.text
    assert client.app.state.repository.evidence(case['id'])==before
    restore_money_predecessor(client,case)
    assert_native_money_gates(client,case,'unknown')
    assert client.app.state.repository.evidence(case['id'])[-1]['passage']==text


def test_fabricated_reply_labels_have_no_native_message_authority(client):
    case=native_money_source(client,origin='fabricated')
    assert client.app.state.database.fetch_all('SELECT * FROM messages')==[]
    assert client.app.state.repository.money_source_context(case['id'],case['record']) is None
    response=client.post(case['base']+'/evidence',json=case['record']);assert response.status_code==422,response.text
    restore_money_predecessor(client,case)
    assert_native_money_gates(client,case,'unknown')


@pytest.mark.parametrize('corruption',[
    'missing_message','wrong_message','wrong_supplier','wrong_quote','wrong_revision','duplicate_origin',
    'requirement_version','case','source_body','missing_origin',
])
def test_native_message_source_identity_must_remain_exact(client,corruption):
    from saqr.storage.database import json_text
    case=native_money_source(client,origin='reply');db=client.app.state.database;repo=client.app.state.repository
    response=client.post(case['base']+'/evidence',json=case['record']);assert response.status_code==201,response.text
    evidence=response.json()
    audit=db.fetch_one("SELECT * FROM audit_log WHERE case_id=? AND event_type='quotation_recorded'",(case['id'],))
    detail=json.loads(audit['detail_json'])
    if corruption=='missing_message':db.execute('DELETE FROM messages WHERE id=?',(case['message'],))
    elif corruption=='source_body':db.execute('UPDATE messages SET body=? WHERE id=?',('USD 5 if available',case['message']))
    elif corruption in {'requirement_version','case'}:
        raw=evidence['value'];raw['requirement_version' if corruption=='requirement_version' else 'case_id']=2 if corruption=='requirement_version' else 'other-case'
        db.execute('UPDATE evidence SET value_json=? WHERE id=?',(json_text(raw),evidence['id']))
    elif corruption=='missing_origin':db.execute('DELETE FROM audit_log WHERE id=?',(audit['id'],))
    elif corruption=='duplicate_origin':
        db.execute('INSERT INTO audit_log(id,case_id,actor,event_type,detail_json,created_at) VALUES (?,?,?,?,?,?)',
            ('duplicate-origin',case['id'],audit['actor'],audit['event_type'],audit['detail_json'],audit['created_at']))
    else:
        detail[{'wrong_message':'source_message_id','wrong_supplier':'supplier_id','wrong_quote':'quotation_id','wrong_revision':'revision'}[corruption]]=9 if corruption=='wrong_revision' else 'wrong-native-identity'
        db.execute('UPDATE audit_log SET detail_json=? WHERE id=?',(json_text(detail),audit['id']))
    assert repo.money_source_context(case['id'],next(e for e in repo.evidence(case['id']) if e['id']==evidence['id'])) is None
    assert_native_money_gates(client,case,'unknown')


@pytest.mark.parametrize('corruption',['missing_pages','duplicate_pages','wrong_page','wrong_supplier','unextracted','duplicate_text'])
def test_native_document_source_must_be_complete_and_unambiguous(client,corruption):
    from saqr.storage.database import json_text
    case=native_money_source(client);db=client.app.state.database
    if corruption=='missing_pages':db.execute('UPDATE documents SET pages_json=? WHERE id=?',('[]',case['document']))
    elif corruption=='duplicate_pages':db.execute('UPDATE documents SET pages_json=? WHERE id=?',(json_text([{'page':1,'text':'USD 5'},{'page':1,'text':'USD 5'}]),case['document']))
    elif corruption=='wrong_page':case['record']['page']='2'
    elif corruption=='wrong_supplier':db.execute('UPDATE documents SET supplier_id=NULL WHERE id=?',(case['document'],))
    elif corruption=='unextracted':db.execute('UPDATE documents SET extraction_status=? WHERE id=?',('failed',case['document']))
    else:db.execute('UPDATE documents SET extracted_text=? WHERE id=?',('USD 5\nUSD 5',case['document']))
    response=client.post(case['base']+'/evidence',json=case['record']);assert response.status_code==422,response.text
    restore_money_predecessor(client,case)
    assert_native_money_gates(client,case,'unknown')


@pytest.mark.parametrize('origin',['document','reply','fabricated'])
def test_r8_unsafe_saved_qualification_is_stale_then_unknown_without_source_rewrite(client,monkeypatch,origin):
    from saqr.storage import repository as module
    from saqr.storage.database import json_digest,json_text
    case=native_money_source(client,'USD 5 if available',origin);restore_money_predecessor(client,case)
    repo=client.app.state.repository;db=client.app.state.database;contexts=[]
    def capture(value):
        if isinstance(value,dict) and 'commercial_controls_revision' in value:contexts.append(deepcopy(value))
        return json_digest(value)
    monkeypatch.setattr(module,'json_digest',capture)
    current=repo.context_fingerprint(case['id']);old=contexts[-1]
    assert old['commercial_controls_revision']=='2026-11-23-exact-money-source-controls-r9'
    old.pop('money_sources');old['commercial_controls_revision']='2026-11-22-exact-money-source-controls-r8'
    assert json_digest(old)!=current
    db.execute('UPDATE suppliers SET qualification_status=?,qualification_fingerprint=?,qualification_gates_json=?,qualification_checked_at=? WHERE id=?',
        ('qualified',json_digest(old),json_text([{'key':'price','status':'pass','actual':'5'}]),'2026-11-22T00:00:00+00:00',case['supplier']))
    before=deepcopy(repo.evidence(case['id']));history=deepcopy(repo.quotations(case['id']))
    saved=client.get(case['base']).json()['qualifications'][0]
    assert saved['is_stale'] is True and saved['qualification_status']=='needs_check'
    assert_native_money_gates(client,case,'unknown')
    assert repo.evidence(case['id'])==before and repo.quotations(case['id'])==history


def test_unsupported_money_can_be_retained_as_unresolved_raw_evidence(client):
    case=native_money_source(client,'USD 5 if available')
    raw=deepcopy(case['record']);raw.update(value='USD 5 if available',passage='USD 5 if available',evidence_status='unresolved')
    response=client.post(case['base']+'/evidence',json=raw);assert response.status_code==201,response.text
    assert response.json()['passage']=='USD 5 if available'
    assert_native_money_gates(client,case,'unknown')


@pytest.mark.parametrize('body,accepted',[
    ('USD 5',True),('USD 5 VAT included',True),
    ('USD 5\nSubject to approval.',False),('USD 5\nIndicative only.',False),
    ('USD 5\nUSD 10 alternatively.',False),
])
def test_reply_review_uses_complete_native_message_and_rolls_back_unsupported_money(client,body,accepted):
    from saqr.contracts.schemas import QuotationInput
    case=native_money_source(client,origin='reply');db=client.app.state.database;repo=client.app.state.repository
    message='second-native-message'
    db.execute('INSERT INTO messages(id,case_id,supplier_id,direction,subject,body,status,dedupe_key,created_at) VALUES (?,?,?,?,?,?,?,?,?)',
        (message,case['id'],case['supplier'],'inbound','Fictional revised price',body,'needs_review',message,'2026-11-23T00:00:00+00:00'))
    quotation=QuotationInput(supplier_id=case['supplier'],currency='USD',unit_price='5',quantity=1,delivery_charge='0',
        lead_time_days=1,minimum_order_quantity=1,valid_until='2099-12-31').model_dump()
    selected=body if accepted else 'USD 5'
    before=(deepcopy(repo.quotations(case['id'])),deepcopy(repo.evidence(case['id'])))
    def review():
        repo.review_inbound_message(case['id'],message,'Buyer reviews native revised source',quotation,
            expected_requirement_version=1,requirement_evidence=[dict(requirement_key='price',passage=selected,value='5')])
    if accepted:
        review()
        assert len(repo.quotations(case['id']))==2
        assert db.fetch_one('SELECT status FROM messages WHERE id=?',(message,))['status']=='reviewed'
        assert_native_money_gates(client,case,'pass')
    else:
        with pytest.raises(ValueError):review()
        assert (repo.quotations(case['id']),repo.evidence(case['id']))==before
        assert db.fetch_one('SELECT status FROM messages WHERE id=?',(message,))['status']=='needs_review'
        assert_native_money_gates(client,case,'unknown')


def test_native_reply_cannot_borrow_another_cases_real_message_origin(client):
    from saqr.storage.database import json_text
    case=native_money_source(client,origin='reply');other=native_money_source(client,origin='reply')
    db=client.app.state.database
    response=client.post(case['base']+'/evidence',json=case['record']);assert response.status_code==201,response.text
    audit=db.fetch_one("SELECT * FROM audit_log WHERE case_id=? AND event_type='quotation_recorded'",(case['id'],))
    detail=json.loads(audit['detail_json']);detail['source_message_id']=other['message']
    db.execute('UPDATE audit_log SET detail_json=? WHERE id=?',(json_text(detail),audit['id']))
    assert_native_money_gates(client,case,'unknown')


@pytest.mark.parametrize('origin',['document','reply'])
def test_current_money_result_becomes_stale_if_its_native_source_stops_supporting_it(client,origin):
    case=native_money_source(client,origin=origin);repo=client.app.state.repository;db=client.app.state.database
    response=client.post(case['base']+'/evidence',json=case['record']);assert response.status_code==201,response.text
    assert_native_money_gates(client,case,'pass')
    assert client.get(case['base']).json()['qualifications'][0]['is_stale'] is False
    if origin=='document':db.execute('UPDATE documents SET extracted_text=? WHERE id=?',('USD 5 if available',case['document']))
    else:db.execute('UPDATE messages SET body=? WHERE id=?',('USD 5 if available',case['message']))
    saved=client.get(case['base']).json()['qualifications'][0]
    assert saved['is_stale'] is True and saved['qualification_status']=='needs_check'
    assert_native_money_gates(client,case,'unknown')


def test_working_brief_cannot_promote_a_cropped_existing_evidence_source(client):
    case=native_money_source(client,'USD 5 if available');enable(client)
    # This independent WorkingBrief adopts the current native requirement first.
    repo=client.app.state.repository;native=repo.require_case(case['id'])
    response=client.post(case['base']+'/working-brief/adopt',json=dict(request_key='adopt-cropped-source',
        expected_context_fingerprint=repo.context_fingerprint(case['id']),expected_native_requirement_version=1,
        expected_authority_version=native['active_authority_version']))
    assert response.status_code==200,response.text
    parent=next(e for e in repo.evidence(case['id']) if e['id']==case['quote']['source_evidence_id'])
    fact=dict(key='price',label='Exact price',role='supplier_requirement',value='5',value_type='money',currency='USD',
        origin='existing_record',sources=[dict(kind='evidence',id=parent['id'],passage='USD 5')],
        requirement=dict(key='price',label='Exact price',value='5',value_type='money',currency='USD',unit=None,operator='equals',mandatory=True))
    response=client.patch(case['base']+'/working-brief',json=dict(request_key='reject-cropped-source',expected_draft_version=1,facts=[fact]))
    assert response.status_code==409,response.text
    assert WorkingBrief(repo).projection(case['id'])['draft_version']==1


def test_offer_money_currency_cannot_conflict_with_the_native_quotation(client):
    case=native_money_source(client,origin='reply');db=client.app.state.database
    db.execute('UPDATE quotations SET currency=? WHERE id=?',('AED',case['quote']['id']))
    response=client.post(case['base']+'/evidence',json=case['record']);assert response.status_code==422,response.text
    restore_money_predecessor(client,case)
    assert_native_money_gates(client,case,'unknown')


def test_saved_money_cannot_qualify_a_nonfinancial_requirement_by_losing_its_type(client):
    case=native_money_source(client);restore_money_predecessor(client,case);repo=client.app.state.repository;db=client.app.state.database
    repo.revise_requirements(case['id'],[dict(key='price',label='Count',value=5,value_type='number',unit=None,
        operator='equals',mandatory=True)],[], 'Buyer changes to a nonfinancial condition',1)
    # Restore a legacy Money record under the current version so that the type
    # guard, rather than an unrelated version mismatch, must reject it.
    child=next(e for e in repo.evidence(case['id']) if e['claim_key']=='price')
    raw=child['value'];raw['requirement_version']=2
    from saqr.storage.database import json_text
    db.execute('UPDATE evidence SET value_json=? WHERE id=?',(json_text(raw),child['id']))
    assert_native_money_gates(client,case,'unknown')


def test_caller_cannot_inject_a_trusted_source_context_through_the_evidence_api(client):
    case=native_money_source(client,origin='fabricated')
    record={**case['record'],'source_context':dict(text='USD 5',message_id='invented'),
            'money_source_contexts':{'invented':{'text':'USD 5'}}}
    response=client.post(case['base']+'/evidence',json=record);assert response.status_code==422,response.text
    assert client.app.state.database.fetch_all('SELECT * FROM model_calls')==[]


def test_unsupported_source_precision_preserves_the_existing_api_error_code(client):
    value='9'*29
    case=native_money_source(client,'USD '+value)
    record=deepcopy(case['record'])
    record.update(scope='case',passage='USD '+value)
    record['value'].update(value=value,subject_kind='case',subject_ref=case['supplier'])
    before=deepcopy(client.app.state.repository.evidence(case['id']))
    response=client.post(case['base']+'/evidence',json=record)
    assert response.status_code==422,response.text
    assert response.json()['code']=='unsupported_money_precision'
    assert client.app.state.repository.evidence(case['id'])==before


@pytest.mark.parametrize('field,value',[
    ('requirement_version',2),('case_id','other-case'),('subject_ref','other-quote'),
])
def test_money_evidence_keeps_the_existing_native_binding_conflict_status(client,field,value):
    case=native_money_source(client)
    record=deepcopy(case['record']);record['value'][field]=value
    before=deepcopy(client.app.state.repository.evidence(case['id']))
    response=client.post(case['base']+'/evidence',json=record)
    assert response.status_code==409,response.text
    assert client.app.state.repository.evidence(case['id'])==before


@pytest.mark.parametrize('scope',['offer','case'])
@pytest.mark.parametrize('pages,aggregate,passage,page,accepted', [
    ([{'page':1,'text':'USD 5'}], 'USD 5', 'USD 5', '1', True),
    ([{'page':1,'text':'USD 5 if available'}], 'USD 5 if available', 'USD 5', '1', False),
    ([{'page':1,'text':'USD 5 if available'}], 'USD 5', 'USD 5', '1', False),
    ([{'page':1,'text':'USD 5'}, {'page':2,'text':'if available'}], 'USD 5', 'USD 5', '1', False),
    ([{'page':1,'text':'USD 5'}], 'USD 5 if available', 'USD 5', '1', False),
    ([{'page':1,'text':'USD\n5'}], ' USD  5 ', 'USD\n5', '1', True),
    ([{'page':0,'text':'USD 5'}, {'page':2,'text':''}], 'USD 5\f', 'USD 5', '0', True),
    ([{'page':1,'text':''}, {'page':2,'text':'USD 5'}], '\fUSD 5', 'USD 5', '2', True),
    ([{'text':'USD 5'}], 'USD 5', 'USD 5', None, False),
    ([{'page':'','text':'USD 5'}], 'USD 5', 'USD 5', None, False),
    ([{'page':1,'text':'USD 5'}, {'page':'1','text':''}], 'USD 5', 'USD 5', '1', False),
    ([{'page':1,'text':'USD 5'}, {'page':2,'text':'USD 5'}], 'USD 5\nUSD 5', 'USD 5', '1', False),
    ([{'page':1,'text':'USD 5'}], '', 'USD 5', '1', False),
])
def test_native_document_reconciliation_governs_admission_and_both_evaluators(client,scope,pages,aggregate,passage,page,accepted):
    from saqr.storage.database import json_text
    case=native_money_source(client);repo=client.app.state.repository;db=client.app.state.database
    # Restore fictional retained representations to exercise the trust boundary,
    # rather than assuming every historical extractor produced identical text.
    db.execute('UPDATE documents SET pages_json=?,extracted_text=? WHERE id=?',
        (json_text(pages),aggregate,case['document']))
    case['record'].update(passage=passage,page=page)
    if scope=='case':
        case['record']['scope']='case'
        case['record']['value'].update(subject_kind='case',subject_ref=case['supplier'])
    before=deepcopy(repo.evidence(case['id']));quotes=deepcopy(repo.quotations(case['id']))
    document=db.fetch_one('SELECT * FROM documents WHERE id=?',(case['document'],))
    response=client.post(case['base']+'/evidence',json=case['record'])
    assert response.status_code==(201 if accepted else 422),response.text
    if accepted:
        assert repo.money_source_context(case['id'],response.json())['text']=='\n\n'.join(p['text'] for p in pages)
    else:
        assert repo.evidence(case['id'])==before
        restore_money_predecessor(client,case)
    assert_native_money_gates(client,case,'pass' if accepted else 'unknown')
    assert client.post(case['base']+'/qualify').status_code==200
    assert repo.get_case_view(case['id'])['qualifications'][0]['qualification_status']==('qualified' if accepted else 'unknown')
    assert db.fetch_one('SELECT * FROM documents WHERE id=?',(case['document'],))==document
    assert repo.quotations(case['id'])==quotes


def test_r9_page_aggregate_disagreement_invalidates_a_previously_qualified_result(client,monkeypatch):
    case=native_money_source(client,'USD 5 if available');repo=client.app.state.repository;db=client.app.state.database
    db.execute('UPDATE documents SET extracted_text=? WHERE id=?',('USD 5',case['document']))
    # The predecessor checked this unique retained page but governed from the
    # aggregate. Reproduce only that rule to persist a real r9 qualified result.
    with monkeypatch.context() as predecessor:
        predecessor.setattr(type(repo),'reconciled_money_document_text',staticmethod(lambda document,passage,page=None:document['extracted_text']))
        response=client.post(case['base']+'/evidence',json=case['record']);assert response.status_code==201,response.text
        assert_native_money_gates(client,case,'pass')
        fingerprint=repo.context_fingerprint(case['id'])
        assert client.get(case['base']).json()['qualifications'][0]['is_stale'] is False
    evidence=deepcopy(repo.evidence(case['id']));quotes=deepcopy(repo.quotations(case['id']))
    document=db.fetch_one('SELECT * FROM documents WHERE id=?',(case['document'],))
    old=db.fetch_one('SELECT * FROM suppliers WHERE id=?',(case['supplier'],))
    assert old['qualification_fingerprint'] is not None
    assert repo.context_fingerprint(case['id'])!=fingerprint
    saved=client.get(case['base']).json()['qualifications'][0]
    assert saved['is_stale'] is True and saved['qualification_status']=='needs_check'
    assert db.fetch_one('SELECT * FROM suppliers WHERE id=?',(case['supplier'],))==old
    assert_native_money_gates(client,case,'unknown')
    assert repo.evidence(case['id'])==evidence and repo.quotations(case['id'])==quotes
    assert db.fetch_one('SELECT * FROM documents WHERE id=?',(case['document'],))==document


def test_nonfinancial_context_does_not_use_money_document_reconciliation(client,monkeypatch):
    repo=client.app.state.repository;ident=create_case(repo)
    before=repo.context_fingerprint(ident)
    def unexpected(*args,**kwargs):
        pytest.fail('Nonfinancial inputs must retain their existing fingerprint path')
    monkeypatch.setattr(repo,'reconciled_money_document_text',unexpected)
    assert repo.context_fingerprint(ident)==before


def buyer_money_document(client):
    enable(client)
    response=client.post('/api/sourcing-tasks',json=dict(goal='Buy blue mugs with a source-bound buyer budget.',request_key='document-buyer'))
    assert response.status_code==201,response.text
    ident=response.json()['id'];base=f'/api/cases/{ident}'
    response=client.post(base+'/documents',params={'agent':'lead','capability':'brief'},
        files={'file':('fictional-buyer-budget.txt',b'Buyer budget AED 5','text/plain')})
    assert response.status_code==201,response.text
    document=response.json()['id']
    fact=dict(key='budget',label='Buyer budget',role='buyer_fact',value='5',value_type='money',currency='AED',
        origin='document_extraction',sources=[dict(kind='document',id=document,page='1',passage='Buyer budget AED 5')])
    return ident,base,document,fact


@pytest.mark.parametrize('pages,aggregate,page,accepted', [
    ([{'page':1,'text':'Buyer budget AED 5'}], 'Buyer budget AED 5', '1', True),
    ([{'page':1,'text':'Buyer budget AED 5 if approved'}], 'Buyer budget AED 5 if approved', '1', False),
    ([{'page':1,'text':'Buyer budget AED 5 if approved'}], 'Buyer budget AED 5', '1', False),
    ([{'page':1,'text':'Buyer budget AED 5'}, {'page':2,'text':'if approved'}], 'Buyer budget AED 5', '1', False),
    ([{'page':1,'text':'Buyer budget AED 5'}], 'Buyer budget AED 5 if approved', '1', False),
    ([{'page':0,'text':'Buyer budget AED 5'}, {'page':2,'text':''}], ' Buyer  budget AED 5\f', '0', True),
    ([{'page':'','text':'Buyer budget AED 5'}], 'Buyer budget AED 5', None, False),
])
def test_buyer_document_reconciliation_preserves_caps_or_rejects_atomically(client,pages,aggregate,page,accepted):
    from saqr.storage.database import json_text
    ident,base,document,fact=buyer_money_document(client)
    repo=client.app.state.repository;db=client.app.state.database;service=WorkingBrief(repo)
    db.execute('UPDATE documents SET pages_json=?,extracted_text=? WHERE id=?',(json_text(pages),aggregate,document))
    fact['sources'][0]['page']=page
    before=(deepcopy(service.projection(ident)),deepcopy(repo.require_case(ident)),deepcopy(repo.requirement_versions(ident)),
        db.fetch_all('SELECT * FROM working_brief_versions'),db.fetch_all('SELECT * FROM working_brief_commands'),
        db.fetch_all('SELECT * FROM working_decisions'))
    retained=db.fetch_one('SELECT * FROM documents WHERE id=?',(document,))
    response=client.patch(base+'/working-brief',json=dict(request_key='document-cap',expected_draft_version=1,facts=[fact]))
    assert response.status_code==(200 if accepted else 409),response.text
    assert purchase_budget_aed(repo,ident)==('5' if accepted else None)
    assert repo.require_case(ident)==before[1] and repo.requirement_versions(ident)==before[2]
    if not accepted:
        assert (service.projection(ident),repo.require_case(ident),repo.requirement_versions(ident),
            db.fetch_all('SELECT * FROM working_brief_versions'),db.fetch_all('SELECT * FROM working_brief_commands'),
            db.fetch_all('SELECT * FROM working_decisions'))==before
    assert db.fetch_one('SELECT * FROM documents WHERE id=?',(document,))==retained
    assert db.fetch_all('SELECT * FROM model_calls')==[] and db.fetch_all('SELECT * FROM outbox')==[]


@pytest.mark.parametrize('stage',['proposal','confirmation'])
def test_saved_document_money_is_rechecked_before_confirmation_and_cap_use(client,stage):
    ident,base,document,fact=buyer_money_document(client)
    repo=client.app.state.repository;db=client.app.state.database;service=WorkingBrief(repo)
    requirement=dict(key='price',label='Buyer price',value='5',value_type='money',currency='AED',unit=None,operator='equals',mandatory=True)
    fact.update(key='price',label='Buyer price',role='supplier_requirement',requirement=requirement)
    response=client.patch(base+'/working-brief',json=dict(request_key='save-document-rule',expected_draft_version=1,facts=[fact]))
    assert response.status_code==200,response.text
    body=dict(request_key='propose-document-rule',expected_draft_version=2,expected_confirmed_requirement_version=None,
        expected_native_requirement_version=1,selected_fact_ids=[service.projection(ident)['facts'][0]['id']])
    decision=None
    if stage=='confirmation':
        response=client.post(base+'/working-brief/decisions',json=body);assert response.status_code==200,response.text
        decision=response.json()
    db.execute('UPDATE documents SET pages_json=? WHERE id=?',
        (json.dumps([{'page':1,'text':'Buyer budget AED 5 if approved'}]),document))
    if decision:
        # Keep the decision current to exercise source revalidation directly.
        db.execute('UPDATE working_decisions SET basis_json=? WHERE id=?',
            (json.dumps({'context':repo.context_fingerprint(ident)}),decision['decision_id']))
    before=(deepcopy(service.projection(ident)),deepcopy(repo.require_case(ident)),deepcopy(repo.requirement_versions(ident)),
        db.fetch_all('SELECT * FROM working_brief_commands'),db.fetch_all('SELECT * FROM working_decisions'))
    if decision:
        response=client.post(base+'/working-brief/confirm',json={**body,'request_key':'confirm-document-rule',
            'decision_id':decision['decision_id'],'expected_decision_version':decision['decision_version'],
            'correction_note':'Buyer reviews exact document requirement'})
    else:response=client.post(base+'/working-brief/decisions',json=body)
    assert response.status_code==409,response.text
    assert (service.projection(ident),repo.require_case(ident),repo.requirement_versions(ident),
        db.fetch_all('SELECT * FROM working_brief_commands'),db.fetch_all('SELECT * FROM working_decisions'))==before
    assert purchase_budget_aed(repo,ident) is None


def test_saved_document_cap_becomes_unusable_without_rewriting_the_draft(client):
    ident,base,document,fact=buyer_money_document(client)
    repo=client.app.state.repository;db=client.app.state.database;service=WorkingBrief(repo)
    response=client.patch(base+'/working-brief',json=dict(request_key='save-document-cap',expected_draft_version=1,facts=[fact]))
    assert response.status_code==200,response.text
    assert purchase_budget_aed(repo,ident)=='5'
    before=deepcopy(service.projection(ident));authority=deepcopy(repo.require_case(ident))
    db.execute('UPDATE documents SET pages_json=? WHERE id=?',
        (json.dumps([{'page':1,'text':'Buyer budget AED 5 if approved'}]),document))
    assert purchase_budget_aed(repo,ident) is None
    assert service.projection(ident)==before and repo.require_case(ident)==authority


@pytest.mark.parametrize('operator,comparison',[('equals','Exactly'),('gte','At least'),('lte','At most')])
def test_reconciled_buyer_document_preserves_exact_minimum_and_maximum_confirmation(client,operator,comparison):
    ident,base,document,fact=buyer_money_document(client)
    repo=client.app.state.repository;db=client.app.state.database;service=WorkingBrief(repo)
    text=f'{comparison} AED 5'
    db.execute('UPDATE documents SET pages_json=?,extracted_text=? WHERE id=?',
        (json.dumps([{'page':0,'text':text},{'page':2,'text':''}]),text+'\f',document))
    requirement=dict(key='price',label='Buyer price',value='5',value_type='money',currency='AED',unit=None,
        operator=operator,tolerance='0.01',mandatory=True)
    fact.update(key='price',label='Buyer price',role='supplier_requirement',requirement=requirement)
    fact['sources'][0].update(page='0',passage=text)
    authority=deepcopy(repo.require_case(ident)['mandate'])
    response=client.patch(base+'/working-brief',json=dict(request_key='save-complete-document',expected_draft_version=1,facts=[fact]))
    assert response.status_code==200,response.text
    body=dict(request_key='propose-complete-document',expected_draft_version=2,expected_confirmed_requirement_version=None,
        expected_native_requirement_version=1,selected_fact_ids=[service.projection(ident)['facts'][0]['id']])
    response=client.post(base+'/working-brief/decisions',json=body);assert response.status_code==200,response.text
    decision=response.json()
    response=client.post(base+'/working-brief/confirm',json={**body,'request_key':'confirm-complete-document',
        'decision_id':decision['decision_id'],'expected_decision_version':decision['decision_version'],
        'correction_note':'Buyer confirms the complete source-bound monetary condition'})
    assert response.status_code==200,response.text
    saved=repo.requirement_versions(ident)[-1]['requirements'][0]
    assert all(saved[key]==value for key,value in requirement.items())
    assert repo.require_case(ident)['mandate']==authority and purchase_budget_aed(repo,ident) is None
    assert db.fetch_all('SELECT * FROM model_calls')==[] and db.fetch_all('SELECT * FROM outbox')==[]
