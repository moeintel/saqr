import json
from pathlib import Path
from decimal import Decimal
import pytest
from fastapi.testclient import TestClient
from saqr.api.app import create_app
from saqr.contracts.directory import FIELD_MODELS
from saqr.storage.database import Database, utc_now
from saqr.storage.directory import InternalDirectory
from saqr.controls.access import AccessService
from saqr.storage.repository import CaseRepository

OWNER='principal_development_owner'

@pytest.fixture
def directory(repository):
    AccessService(repository.database).ensure_development_principal()
    return InternalDirectory(repository.database,OWNER)

def company(directory,reference='SUP001',**changes):
    fields={'Supplier ID':reference,'Supplier Name':'Example Photo Studio '+reference,'Products or Services':'Event photography',
            'Website':'https://example.com/','Primary Category':'Marketing & Media','Areas Served':'Dubai','Access Scope':'Restricted',**changes}
    return directory.save({'kind':'Suppliers','fields':fields})

def other(database,ident='reader'):
    now=utc_now()
    database.execute("INSERT INTO principals VALUES (?,?,?,?,?,'active',?,?)",(ident,'test',ident,ident,None,now,now))
    database.execute('INSERT INTO workspace_roles VALUES (?,?,?,?)',(ident,'buyer',OWNER,now))
    return InternalDirectory(database,ident)

def case(directory,title='Directory case'):
    repo=CaseRepository(directory.database)
    ident=repo.create_case(title=title,description='Directory test',category='Marketing & Media',jurisdiction='Dubai',language='en',
        mandate={'allowed_actions':[],'purchase_authority':False},completion={'minimum_comparable_quotes':1},requirements=[],unresolved=[])
    AccessService(directory.database).grant_case(OWNER,ident,'owner',granted_by='test')
    return ident

def test_all_157_headers_validate_and_round_trip(directory):
    schema=json.loads((Path(__file__).parents[2]/'config/internal-directory-template.json').read_text())
    count=0
    for sheet in schema['sheets']:
        fields={}
        for f in sheet['fields']:
            if f.get('choices'):value=f['choices'][0]
            elif f.get('type')=='date':value='2026-01-15'
            elif f.get('type') in {'amount','number'}:value='1234.567890123456'
            else:value=f.get('example') or 'Example text'
            if f['name']=='Supplier ID':value='SUP001'
            fields[f['name']]=value
        record=directory.save({'kind':sheet['name'],'fields':fields})
        assert set(record['fields'])=={f['name'] for f in sheet['fields']}
        expected=FIELD_MODELS[sheet['name']].model_validate(fields).model_dump(mode='json',by_alias=True)
        assert record['fields']==expected
        count+=len(fields)
    assert count==157

def test_unknown_columns_invalid_dates_and_inexact_numbers_rejected(directory):
    with pytest.raises(ValueError):company(directory,Unknown='not allowed')
    with pytest.raises(ValueError):company(directory,**{'Confirmation Date':'not a date'})
    with pytest.raises(ValueError):directory.save({'kind':'Capabilities','fields':{'Capability ID':'CAP1','Supplier ID':'SUP1','Capability Type':'Capacity','Statement':'Crew','Capacity Value':True}})
    with pytest.raises(ValueError):directory.save({'kind':'Offers','fields':{'Offer Record ID':'OFF1','Supplier ID':'SUP1','Item or Service':'Photo','Scope and Deliverables':'Event','Unit Price':'1e999999'}})

def test_duplicate_preparation_ids_version_history_and_archive(directory):
    record=company(directory)
    with pytest.raises(ValueError,match='already exists'):company(directory)
    with pytest.raises(ValueError,match='changed'):directory.save({'kind':'Suppliers','fields':record['fields'],'expected_version':0},record['id'])
    edited=directory.save({'kind':'Suppliers','fields':{**record['fields'],'Notes':'Retained note'},'expected_version':1},record['id'])
    assert edited['version']==2
    assert directory.database.fetch_one('SELECT count(*) AS n FROM directory_versions')['n']==2
    directory.archive(record['id'],2)
    assert not directory.list()['items']
    assert not directory.search('photography')
    assert directory.get(record['id'])['archived']

def test_access_filter_applies_before_bm25_limit_and_fixtures_are_separate(directory):
    reader=other(directory.database)
    private=[company(directory,f'PRIVATE{i}') for i in range(4)]
    visible=company(directory,'SHARED',**{'Access Scope':'Workspace'})
    assert [r['id'] for r in reader.search('photography',limit=1)]==[visible['id']]
    with pytest.raises(PermissionError):reader.get(private[0]['id'])
    fixture=directory.save({'kind':'Suppliers','data_label':'development_fixture','fields':{
        'Supplier ID':'FIX1','Supplier Name':'Fictional photographer','Products or Services':'Event photography','Access Scope':'Workspace'}})
    assert fixture['id'] not in {r['id'] for r in reader.search('photography')}
    assert [r['id'] for r in reader.search('photography',data_class='fixture')]==[fixture['id']]

def test_unresolved_grants_do_not_share_and_grants_are_current(directory):
    reader=other(directory.database)
    record=company(directory,**{'Access Scope':'Named group','Allowed Users or Groups':'Unknown group'})
    assert not record['permission_resolved'] and record['unresolved']
    with pytest.raises(PermissionError):reader.get(record['id'])
    record=directory.save({'kind':'Suppliers','fields':{**record['fields'],'Allowed Users or Groups':'reader'},'expected_version':1},record['id'])
    assert reader.get(record['id'])['id']==record['id']
    directory.save({'kind':'Suppliers','fields':{**record['fields'],'Access Scope':'Restricted','Allowed Users or Groups':None},'expected_version':2},record['id'])
    with pytest.raises(PermissionError):reader.get(record['id'])

def test_contact_and_offer_values_never_enter_research_passages(directory):
    company(directory)
    directory.save({'kind':'Contacts','fields':{'Contact ID':'CON1','Supplier ID':'SUP001','Contact Name':'Private person','Email':'private-marker@example.com','Access Scope':'Restricted'}})
    directory.save({'kind':'Offers','fields':{'Offer Record ID':'OFF1','Supplier ID':'SUP001','Item or Service':'Private-price-marker','Scope and Deliverables':'Private offer','Unit Price':'123.000000000001','Access Scope':'Restricted'}})
    assert not directory.search('private-marker')
    assert not directory.search('private-price-marker')
    assert directory.list(kind='Offers')['items'][0]['fields']['Unit Price']=='123.000000000001'

def test_case_link_requires_identity_review_and_does_not_qualify(directory):
    record=company(directory);target=case(directory)
    with pytest.raises(ValueError,match='explicitly'):directory.link_supplier(record['id'],target,expected_version=1,identity_reviewed=False)
    link=directory.link_supplier(record['id'],target,expected_version=1,identity_reviewed=True)
    supplier=directory.database.fetch_one('SELECT * FROM suppliers WHERE id=?',(link['supplier_id'],))
    assert supplier['qualification_status']=='unknown'
    assert directory.link_supplier(record['id'],target,expected_version=1,identity_reviewed=True)['supplier_id']==supplier['id']
    reader=other(directory.database)
    AccessService(directory.database).grant_case('reader',target,'view',granted_by='test')
    second=company(directory,'PRIVATE2')
    with pytest.raises(PermissionError,match='disclosed'):directory.link_supplier(second['id'],target,expected_version=1,identity_reviewed=True)

def test_research_sources_require_all_case_readers_and_revoke_on_edit(directory):
    record=company(directory);target=case(directory)
    sources=directory.research_sources(target,'event photography')
    assert len(sources)==1 and sources[0]['type']=='historical_record'
    assert sources[0]['retrieved_at'] is None
    assert directory.source_current(sources[0])
    directory.save({'kind':'Suppliers','fields':{**record['fields'],'Products or Services':'Changed photography scope'},'expected_version':1},record['id'])
    assert not directory.source_current(sources[0])
    other(directory.database)
    AccessService(directory.database).grant_case('reader',target,'view',granted_by='test')
    assert not directory.research_sources(target,'photography')

def test_http_contract_and_migration_repeat(client):
    payload={'kind':'Suppliers','fields':{'Supplier ID':'SUP1','Supplier Name':'API studio','Products or Services':'Event photography','Access Scope':'Restricted'}}
    response=client.post('/api/directory/records',json=payload)
    assert response.status_code==201,response.text
    record=response.json()
    assert client.get('/api/directory/records').json()['total']==1
    assert client.get('/api/directory/records/'+record['id']).json()['fields']==record['fields']
    assert client.post('/api/directory/records',json={**payload,'unexpected':True}).status_code==422
    client.app.state.database.migrate()
    assert client.get('/api/directory/records').json()['total']==1
    assert client.app.state.database.fetch_one('PRAGMA integrity_check')['integrity_check']=='ok'


def test_resolved_replacement_retires_old_search_result_and_preserves_history(directory):
    company(directory)
    old=directory.save({'kind':'Knowledge','fields':{'Knowledge ID':'K1','Title':'Photo planning','Knowledge Type':'Lesson','Reusable Content':'photography old rehearsal advice','Access Scope':'Restricted'}})
    new=directory.save({'kind':'Knowledge','fields':{'Knowledge ID':'K2','Title':'Photo planning','Knowledge Type':'Lesson','Reusable Content':'photography new rehearsal advice','Replaces Knowledge ID':'K1','Access Scope':'Restricted'}})
    hits=directory.search('photography rehearsal')
    assert new['id'] in {h['id'] for h in hits} and old['id'] not in {h['id'] for h in hits}
    assert directory.versions(old['id'])['items'][0]['snapshot']['fields']['Knowledge ID']=='K1'
    directory.archive(new['id'],1)
    assert old['id'] in {h['id'] for h in directory.search('photography rehearsal')}


def test_references_cannot_rebind_a_supplier_or_forge_preparation_identity(directory):
    first=company(directory)
    second=company(directory,'SUP2')
    payload={'kind':'Capabilities','fields':{'Capability ID':'CAP1','Supplier ID':'SUP001','Capability Type':'Service','Statement':'Event photography','Access Scope':'Restricted'}}
    cap=directory.save(payload)
    with pytest.raises(ValueError,match='immutable'):
        directory.save({**payload,'fields':{**payload['fields'],'Supplier ID':'SUP2'},'expected_version':1},cap['id'])
    with pytest.raises(ValueError,match='does not match'):
        directory.save({**payload,'fields':{**payload['fields'],'Capability ID':'CAP2'},'references':{'Supplier ID':second['id']}})
    assert cap['supplier_id']==first['id']
    with pytest.raises(ValueError,match='company website'):
        company(directory,'BADURL',Website='javascript:alert(1)')


def test_native_evidence_reuse_rechecks_original_case_access(directory):
    original=case(directory,'Original evidence case')
    repo=CaseRepository(directory.database)
    source_id=repo.add_evidence(original,{'source_type':'buyer_record','source_uri':'','source_label':'Photo planning note','claim_key':'photo','claim_type':'service',
        'passage':'photography exact prior note','evidence_status':'supported','confidentiality':'reusable'})
    record=directory.save({'kind':'Evidence','source_evidence_id':source_id,'fields':{'Evidence ID':'E1',
        'Source Reference':source_id,'Source Type':'Buyer record','Source Title':'Photo note','Exact Passage or Observation':'photography exact prior note',
        'Permission or Reuse Basis':'Owner permits internal reuse','Access Scope':'Restricted'}})
    assert record['source_evidence_id']==source_id
    assert directory.search('photography')
    directory.database.execute('DELETE FROM case_access WHERE case_id=? AND principal_id=?',(original,OWNER))
    with pytest.raises(PermissionError):directory.get(record['id'])
    assert not directory.search('photography')


def test_research_refresh_removes_revoked_sources_and_blocks_model_context(directory):
    from saqr.workflows.market_research import ResearchFlow,research_view
    from saqr.integrations.search.replay import DisabledSearchAdapter
    from saqr.model_service.service import UnavailableModelService
    record=company(directory);target=case(directory)
    flow=ResearchFlow(CaseRepository(directory.database),UnavailableModelService(),DisabledSearchAdapter())
    payload={'goal':'Find event photography in Dubai','location':'Dubai','mode':'suppliers','depth':'quick','request_key':'directory-test','max_requests':12,'minutes':5}
    result=flow.start(target,payload,principal_id=OWNER)
    assert result['state']['sources'][0]['directory_record_id']==record['id']
    tool=flow._tool('search',{'query':'photography'},target)
    assert tool['credits']==0 and tool['sources'][0]['directory_record_id']==record['id']
    # New case viewers must not receive private material, including model-derived text.
    other(directory.database)
    AccessService(directory.database).grant_case('reader',target,'view',granted_by=OWNER)
    redacted=research_view(flow.repository,target)
    assert redacted['status']=='needs_review' and not redacted['state']['sources'] and not redacted['actions']
    assert 'Example Photo' not in json.dumps(redacted)
    assert not flow._tool('search',{'query':'photography'},target)['sources']


def test_native_historical_context_checks_every_destination_case_viewer(directory):
    from saqr.workflows.research_methods import prepare_records
    original=case(directory,'Prior photography case');target=case(directory,'New photography case')
    repo=CaseRepository(directory.database)
    supplier=repo.add_supplier(original,name='Native Photo Studio',website='https://native.example.invalid/')
    evidence=repo.add_evidence(original,{'supplier_id':supplier,'claim_key':'photo','claim_type':'service','source_uri':'','source_label':'Prior source',
        'passage':'photography confidential prior evidence','evidence_status':'supported','confidentiality':'reusable'})
    sources,_=prepare_records(repo,target,'photography',OWNER)
    assert evidence in {s['id'] for s in sources}
    other(directory.database)
    AccessService(directory.database).grant_case('reader',target,'view',granted_by=OWNER)
    sources,_=prepare_records(repo,target,'photography',OWNER)
    assert evidence not in {s['id'] for s in sources}


def test_bounded_manual_directory_search_works_with_public_and_model_disabled(directory):
    from saqr.workflows.market_research import ResearchFlow
    from saqr.integrations.search.replay import DisabledSearchAdapter
    from saqr.model_service.service import UnavailableModelService
    record=company(directory);target=case(directory)
    flow=ResearchFlow(CaseRepository(directory.database),UnavailableModelService(),DisabledSearchAdapter())
    result=flow.manual_search(target,'photography',principal_id=OWNER)
    assert result['provider']=='internal_directory'
    assert result['candidates'],directory.database.fetch_one('SELECT * FROM market_research WHERE case_id=?',(target,))
    assert result['candidates'][0]['directory_record_id']==record['id']
    assert result['candidates'][0]['data_label']=='user_supplied'
    assert result['candidates'][0]['requires_recheck']
    audit=directory.database.fetch_one("SELECT * FROM audit_log WHERE case_id=? AND event_type='market_search_completed'",(target,))
    assert record['fields']['Supplier Name'] not in json.dumps(audit)
    assert directory.database.fetch_one("SELECT count(*) AS n FROM model_calls WHERE case_id=?",(target,))['n']==0
    action=directory.database.fetch_one('SELECT charged_credits,cost_aed FROM research_actions WHERE case_id=?',(target,))
    assert action['charged_credits']==0 and Decimal(action['cost_aed'])==0


def test_identical_knowledge_text_preserves_distinct_supplier_bindings(directory):
    from saqr.workflows.market_research import ResearchFlow
    from saqr.integrations.search.replay import DisabledSearchAdapter
    from saqr.model_service.service import UnavailableModelService
    expected=[]
    for n in [1,2]:
        supplier=company(directory,'SUP'+str(n));expected.append(supplier['id'])
        note=directory.save({'kind':'Knowledge','fields':{'Knowledge ID':'K'+str(n),'Knowledge Type':'Question',
            'Supplier ID':'SUP'+str(n),'Title':'Photo planning','Reusable Content':'photography same useful question','Access Scope':'Restricted'}})
        expected.append(note['id'])
    target=case(directory);flow=ResearchFlow(CaseRepository(directory.database),UnavailableModelService(),DisabledSearchAdapter())
    flow.manual_search(target,'photography',principal_id=OWNER)
    state=json.loads(directory.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(target,))['state_json'])
    assert {s['directory_record_id'] for s in state['sources']}==set(expected)


def test_case_only_native_evidence_never_gains_cross_case_reuse_from_directory_text(directory):
    original=case(directory,'Original private case');target=case(directory,'Other case')
    evidence=CaseRepository(directory.database).add_evidence(original,{'claim_key':'photo','claim_type':'service','source_label':'Case private source',
        'passage':'photography private prior text','evidence_status':'supported','confidentiality':'case'})
    row=directory.save({'kind':'Evidence','source_evidence_id':evidence,'fields':{'Evidence ID':'EPRIVATE','Source Type':'Buyer record','Source Title':'Private photo note',
        'Source Reference':evidence,'Exact Passage or Observation':'photography private prior text','Permission or Reuse Basis':'An entered label cannot widen source permission','Access Scope':'Restricted'}})
    assert directory.get(row['id'])
    assert not directory.search('photography',case_id=target)
    assert directory.search('photography',case_id=original)


def test_original_source_dates_and_identity_cannot_be_relabelled_by_directory_edits(directory):
    original=case(directory,'Original date case');repo=CaseRepository(directory.database)
    supplier=repo.add_supplier(original,name='Example Photo Studio SUP001',website='https://example.com/')
    source=repo.add_evidence(original,{'supplier_id':supplier,'claim_key':'photo','claim_type':'service','source_label':'Original photo note',
        'passage':'photography exact dated text','observed_at':'2026-01-02T12:00:00+00:00','evidence_status':'supported','confidentiality':'reusable'})
    parent=company(directory)
    payload={'kind':'Evidence','source_evidence_id':source,'fields':{'Evidence ID':'EDATE','Supplier ID':'SUP001','Source Type':'Buyer record',
        'Source Title':'Photo note','Source Reference':source,'Exact Passage or Observation':'photography exact dated text',
        'Permission or Reuse Basis':'Reusable internal evidence','Access Scope':'Restricted','Observed or Captured Date':'2026-10-19'}}
    with pytest.raises(ValueError,match='observation date'):directory.save(payload)
    row=directory.save({**payload,'fields':{**payload['fields'],'Observed or Captured Date':None}})
    sources=directory.research_sources(original,'photography')
    assert next(s for s in sources if s['directory_record_id']==row['id'])['retrieved_at']=='2026-01-02T12:00:00+00:00'
    directory.save({'kind':'Suppliers','expected_version':1,'fields':{**parent['fields'],'Supplier Name':'Different identity'}},parent['id'])
    assert row['id'] not in {h['id'] for h in directory.search('photography')}
