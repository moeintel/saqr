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
    assert old['id'] not in {h['id'] for h in directory.search('photography rehearsal')}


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
    flow.start(target,payload,principal_id=OWNER)
    result=flow.step(target)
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


def test_case_only_directory_records_cannot_cross_cases_even_for_same_owner(directory):
    first=case(directory,'Case A');second=case(directory,'Case B')
    record=company(directory,**{'Access Scope':'Case only','Case Reference':first})
    assert directory.search('photography',case_id=first)
    assert not directory.search('photography',case_id=second)
    with pytest.raises(PermissionError):directory.link_supplier(record['id'],second,expected_version=1,identity_reviewed=True)
    dependent=directory.save({'kind':'Knowledge','fields':{'Knowledge ID':'KCASE','Knowledge Type':'Question','Title':'Photo question',
        'Supplier ID':'SUP001','Reusable Content':'photography follow-up','Access Scope':'Restricted'}})
    assert dependent['id'] not in {r['id'] for r in directory.search('photography',case_id=second)}


def test_conflicting_case_bindings_and_unrecognized_reference_metadata_are_rejected(directory):
    first=case(directory,'Case label');second=case(directory,'Different access case')
    with pytest.raises(ValueError,match='case'):
        directory.save({'kind':'Suppliers','case_id':second,'fields':{'Supplier ID':'SC','Supplier Name':'Scope mismatch','Products or Services':'photography',
            'Access Scope':'Case only','Case Reference':first}})
    with pytest.raises(ValueError,match='reference'):
        directory.save({'kind':'Suppliers','references':{'Supplier Name':'silently ignored'},'fields':{'Supplier ID':'UNKNOWN','Supplier Name':'Name','Products or Services':'photography'}})


def test_supersession_is_durable_after_replacement_archival_and_edit(directory):
    old=directory.save({'kind':'Knowledge','fields':{'Knowledge ID':'OLD','Knowledge Type':'Lesson','Title':'Photo note','Reusable Content':'photography obsolete approach','Access Scope':'Restricted'}})
    new=directory.save({'kind':'Knowledge','fields':{'Knowledge ID':'NEW','Knowledge Type':'Lesson','Title':'Photo note','Reusable Content':'photography revised approach','Access Scope':'Restricted','Replaces Knowledge ID':'OLD'}})
    edited=directory.save({'kind':'Knowledge','expected_version':1,'fields':{**new['fields'],'Replaces Knowledge ID':None}},new['id'])
    assert old['id'] not in {r['id'] for r in directory.search('photography')}
    directory.archive(new['id'],edited['version'])
    assert old['id'] not in {r['id'] for r in directory.search('photography')}
    assert directory.get(old['id']) and directory.versions(old['id'])['items']


def test_replacements_must_keep_supplier_binding_and_cannot_form_cycles(directory):
    company(directory)
    old=directory.save({'kind':'Knowledge','fields':{'Knowledge ID':'KOLD','Knowledge Type':'Question','Title':'Photo note','Supplier ID':'SUP001','Reusable Content':'photography approach','Access Scope':'Restricted'}})
    with pytest.raises(ValueError,match='supplier'):
        directory.save({'kind':'Knowledge','fields':{'Knowledge ID':'UNBOUND','Knowledge Type':'Question','Title':'Unbound replacement','Reusable Content':'photography revised','Access Scope':'Restricted','Replaces Knowledge ID':'KOLD'}})
    new=directory.save({'kind':'Knowledge','fields':{'Knowledge ID':'KNEW','Knowledge Type':'Question','Title':'Photo note','Supplier ID':'SUP001','Reusable Content':'photography revised','Access Scope':'Restricted','Replaces Knowledge ID':'KOLD'}})
    with pytest.raises(ValueError,match='cycle'):
        directory.save({'kind':'Knowledge','expected_version':1,'fields':{**old['fields'],'Replaces Knowledge ID':'KNEW'}},old['id'])


def test_native_source_links_cannot_be_removed_to_bypass_the_original_case(directory):
    original=case(directory,'Native source binding');repo=CaseRepository(directory.database)
    eid=repo.add_evidence(original,{'claim_key':'photo','claim_type':'service','source_label':'Private native source','passage':'photography private native facts',
        'evidence_status':'supported','confidentiality':'case'})
    row=directory.save({'kind':'Evidence','source_evidence_id':eid,'fields':{'Evidence ID':'ENATIVE','Source Type':'Buyer record','Source Title':'Native source',
        'Source Reference':eid,'Exact Passage or Observation':'photography private native facts','Permission or Reuse Basis':'Internal case use','Access Scope':'Restricted'}})
    with pytest.raises(ValueError,match='source'):
        directory.save({'kind':'Evidence','expected_version':1,'fields':row['fields']},row['id'])
    directory.database.execute('UPDATE evidence SET passage=? WHERE id=?',('Corrected native text',eid))
    assert row['id'] not in {r['id'] for r in directory.search('photography')}


def test_internal_retrieval_follows_reviewed_research_area_not_old_case_area(directory):
    from saqr.workflows.market_research import ResearchFlow
    from saqr.integrations.search.replay import DisabledSearchAdapter
    from saqr.model_service.service import UnavailableModelService
    dubai=company(directory,'DUBAI')
    other_area=company(directory,'ABUDHABI',**{'Areas Served':'Abu Dhabi'})
    target=case(directory)
    flow=ResearchFlow(CaseRepository(directory.database),UnavailableModelService(),DisabledSearchAdapter())
    result=flow.start(target,{'goal':'Find photography in Abu Dhabi','location':'Abu Dhabi','mode':'suppliers','depth':'quick','request_key':'area-override',
        'max_requests':12,'minutes':5,'area_override_confirmed':True},principal_id=OWNER)
    result=flow.step(target)
    hits={s['directory_record_id'] for s in result['state']['sources'] if s.get('directory_record_id')}
    assert other_area['id'] in hits and dubai['id'] not in hits
    assert {s['directory_record_id'] for s in flow._tool('search',{'query':'photography'},target)['sources']}==hits


def test_native_fixture_history_cannot_be_reused_as_real_supplier_evidence(directory):
    from saqr.workflows.research_methods import prepare_records
    from saqr.evidence.reuse import find_reusable_knowledge
    repo=CaseRepository(directory.database);target=case(directory)
    origin=repo.create_case(title='Fixture source',description='Fictional',category='Marketing & Media',jurisdiction='Dubai',language='en',
        mandate={'allowed_actions':[],'purchase_authority':False},completion={'minimum_comparable_quotes':1},requirements=[],unresolved=[],data_label='development_fixture')
    AccessService(directory.database).grant_case(OWNER,origin,'owner',granted_by='test')
    supplier=repo.add_supplier(origin,name='Fictional photographer',website='https://fixture.invalid/')
    eid=repo.add_evidence(origin,{'supplier_id':supplier,'claim_key':'photo','claim_type':'service','source_label':'Fixture photography','passage':'photography fixture facts',
        'evidence_status':'supported','confidentiality':'reusable'})
    assert eid not in {r['id'] for r in find_reusable_knowledge(repo,target)}
    assert eid not in {r['id'] for r in prepare_records(repo,target,'photography',OWNER)[0]}


def test_linking_an_existing_qualified_supplier_preserves_and_reports_its_status(directory):
    root=company(directory);target=case(directory);repo=CaseRepository(directory.database)
    supplier=repo.add_supplier(target,name=root['fields']['Supplier Name'],website=root['fields']['Website'])
    directory.database.execute("UPDATE suppliers SET qualification_status='qualified',qualification_fingerprint=? WHERE id=?",(repo.context_fingerprint(target),supplier))
    result=directory.link_supplier(root['id'],target,expected_version=1,identity_reviewed=True)
    assert result['supplier_id']==supplier and result['qualification_status']=='qualified'
    updated=directory.save({'kind':'Suppliers','expected_version':1,'fields':{**root['fields'],'Notes':'Identity unchanged'}},root['id'])
    result=directory.link_supplier(root['id'],target,expected_version=updated['version'],identity_reviewed=True)
    assert result['supplier_id']==supplier and result['qualification_status']=='qualified'


def test_cross_owner_supplier_references_survive_a_read_edit_round_trip(directory):
    reader=other(directory.database)
    parent=company(directory,**{'Access Scope':'Named group','Allowed Users or Groups':'reader'})
    cap=reader.save({'kind':'Capabilities','references':{'Supplier ID':parent['id']},'fields':{
        'Capability ID':'SHARED-CAP','Supplier ID':'SUP001','Capability Type':'Service','Statement':'photography service','Access Scope':'Restricted'}})
    current=reader.get(cap['id'])
    assert current['references']['Supplier ID']==parent['id']
    edited=reader.save({'kind':'Capabilities','fields':{**current['fields'],'Notes':'Reviewed'},'references':current['references'],'expected_version':1},current['id'])
    assert edited['supplier_id']==parent['id']


def test_native_history_permissions_apply_before_the_twelve_record_cutoff(directory):
    from saqr.workflows.research_methods import prepare_records
    reader=other(directory.database);target=case(directory,'Shared destination')
    AccessService(directory.database).grant_case('reader',target,'view',granted_by=OWNER)
    repo=CaseRepository(directory.database);accessible=None
    for n in range(13):
        origin=case(directory,'Source '+str(n));supplier=repo.add_supplier(origin,name='Photo '+str(n),website='https://source'+str(n)+'.invalid/')
        eid=repo.add_evidence(origin,{'supplier_id':supplier,'claim_key':'photo','claim_type':'service','source_label':'Photography source',
            'passage':'photography supplier evidence','evidence_status':'supported','confidentiality':'reusable','observed_at':f'2026-01-{20-n:02d}'})
        if n==12:
            AccessService(directory.database).grant_case('reader',origin,'view',granted_by=OWNER);accessible=eid
    sources,_=prepare_records(repo,target,'photography',OWNER)
    assert accessible in {s['id'] for s in sources}
    assert len(sources)==1


def test_mixed_fixture_discovery_is_fenced_before_search_execution(directory):
    from saqr.workflows.market_research import ResearchFlow
    from saqr.integrations.search.replay import ReplaySearchAdapter
    from saqr.model_service.service import UnavailableModelService
    parent=company(directory);target=case(directory)
    adapter=ReplaySearchAdapter([])
    def forbidden(*args,**kwargs):raise AssertionError('Fixture search must not execute in a recorded case')
    adapter.execute=forbidden
    flow=ResearchFlow(CaseRepository(directory.database),UnavailableModelService(),adapter)
    flow.start(target,{'goal':'Find event photography in Dubai','location':'Dubai','mode':'suppliers','depth':'quick','request_key':'mixed',
        'max_requests':12,'minutes':5},principal_id=OWNER)
    result=flow._tool('search',{'query':'photography'},target)
    assert [s['directory_record_id'] for s in result['sources']]==[parent['id']]
    assert 'data class' in result['notice']


def test_source_packets_cannot_promote_historical_records_or_change_scope(directory):
    company(directory);target=case(directory)
    source=directory.research_sources(target,'photography')[0]
    assert not directory.source_current({**source,'type':'page'})
    assert not directory.source_current({**source,'fixture':True})
    assert not directory.source_current({**source,'directory_scope':{'category':'Marketing & Media','area':'Abu Dhabi'}})
    assert not directory.source_current(source,category='Marketing & Media',area='Abu Dhabi')


@pytest.mark.parametrize('expiry',['elapsed','invalid'])
def test_native_expiry_uses_the_exact_instant_and_invalid_history_fails_closed(directory,expiry):
    from datetime import datetime,UTC,timedelta
    target=case(directory);repo=CaseRepository(directory.database)
    valid_until=(datetime.now(UTC)-timedelta(minutes=1)).isoformat() if expiry=='elapsed' else 'not-a-source-date'
    eid=repo.add_evidence(target,{'claim_key':'photo','claim_type':'service','source_label':'Expiring source','passage':'photography expiry-bound facts',
        'evidence_status':'supported','confidentiality':'reusable','valid_until':valid_until})
    row=directory.save({'kind':'Evidence','source_evidence_id':eid,'fields':{'Evidence ID':'EXPIRY','Source Type':'Buyer record','Source Title':'Photo source',
        'Source Reference':eid,'Exact Passage or Observation':'photography expiry-bound facts','Permission or Reuse Basis':'Internal reuse',
        'Access Scope':'Restricted','Valid Until':'2099-12-31'}})
    assert row['id'] not in {r['id'] for r in directory.search('photography')}


def test_stopped_cases_cannot_reaffirm_existing_directory_identity_links(directory):
    root=company(directory);target=case(directory)
    directory.link_supplier(root['id'],target,expected_version=1,identity_reviewed=True)
    edited=directory.save({'kind':'Suppliers','expected_version':1,'fields':{**root['fields'],'Notes':'Additional internal note'}},root['id'])
    CaseRepository(directory.database).stop_case(target,'Buyer stopped this case')
    with pytest.raises(ValueError,match='Stopped'):
        directory.link_supplier(root['id'],target,expected_version=edited['version'],identity_reviewed=True)


def test_case_only_owner_and_historical_versions_retain_the_bound_case_access_rule(directory):
    target=case(directory)
    root=company(directory,**{'Access Scope':'Case only','Case Reference':target})
    directory.database.execute('DELETE FROM case_access WHERE principal_id=? AND case_id=?',(OWNER,target))
    with pytest.raises(PermissionError):directory.get(root['id'])
    assert not directory.list()['items']
    AccessService(directory.database).grant_case(OWNER,target,'owner',granted_by='test')
    changed=directory.save({'kind':'Suppliers','expected_version':1,'fields':{**root['fields'],'Access Scope':'Workspace'}},root['id'])
    directory.database.execute('DELETE FROM case_access WHERE principal_id=? AND case_id=?',(OWNER,target))
    assert directory.get(changed['id'])
    old=next(v for v in directory.versions(changed['id'])['items'] if v['version']==1)
    assert old['snapshot']=={'notice':'Original record access is no longer available'}


def test_explicit_canonical_references_win_over_colliding_preparation_labels(directory):
    target=company(directory,'CANONICAL')
    company(directory,target['id'])
    record=directory.save({'kind':'Capabilities','fields':{'Capability ID':'COLLISION','Supplier ID':target['id'],'Capability Type':'Service',
        'Statement':'photography with explicit canonical identity','Access Scope':'Restricted'}})
    assert not record['unresolved'] and record['supplier_id']==target['id']


def test_blank_optional_metadata_is_unknown_and_versions_reject_booleans(client):
    payload={'kind':'Suppliers','case_id':'','source_evidence_id':'','source_quotation_id':'','fields':{
        'Supplier ID':'OPTIONAL-BLANK','Supplier Name':'Blank metadata example','Products or Services':'photography','Access Scope':'Restricted'}}
    response=client.post('/api/directory/records',json=payload)
    assert response.status_code==201,response.text
    row=response.json()
    assert row['case_id'] is None and row['source_evidence_id'] is None and row['source_quotation_id'] is None
    assert client.put('/api/directory/records/'+row['id'],json={**payload,'expected_version':True}).status_code==422


def test_source_changes_between_planning_and_reservation_stop_before_dispatch(directory):
    from saqr.workflows.market_research import ResearchFlow
    from saqr.integrations.search.replay import DisabledSearchAdapter
    from saqr.model_service.service import UnavailableModelService
    root=company(directory);target=case(directory)
    flow=ResearchFlow(CaseRepository(directory.database),UnavailableModelService(),DisabledSearchAdapter())
    flow.start(target,{'goal':'Find event photography in Dubai','location':'Dubai','mode':'suppliers','depth':'quick','request_key':'dispatch-race',
        'max_requests':12,'minutes':5},principal_id=OWNER)
    row=directory.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(target,));state=json.loads(row['state_json'])
    state['pending']={'action':'search','query':'photography','url':''}
    directory.database.execute("UPDATE market_research SET status='queued',state_json=? WHERE case_id=?",(json.dumps(state),target))
    flow.step(target)
    from test_market_research_loop import Planner
    flow.model=Planner()
    flow.control(target,{'action':'resume'})
    original=flow._reserve
    def changed(*args,**kwargs):
        directory.save({'kind':'Suppliers','expected_version':1,'fields':{**root['fields'],'Products or Services':'Changed scope after planning'}},root['id'])
        return original(*args,**kwargs)
    flow._reserve=changed
    result=flow.step(target)
    assert result['status']=='needs_review'
    assert directory.database.fetch_one('SELECT count(*) AS n FROM research_actions WHERE case_id=?',(target,))['n']==1


def test_supplier_summary_is_permission_scoped_before_filter_and_paging(directory):
    reader=other(directory.database)
    for i in range(53):company(directory,f'PRIVATE{i:03}',**{'Relationship Status':'Needs review'})
    company(directory,'KNOWN',**{'Relationship Status':'Known'})
    company(directory,'UNKNOWN',**{'Relationship Status':None})
    first=directory.list(kind='Suppliers',limit=50)
    assert first['summary']=={'total_suppliers':55,'needs_review':53,'private_to_you':True}
    assert first['total']==55 and len(first['items'])==50 and first['next_offset']==50
    assert all(r['private_to_you'] for r in first['items'])
    last=directory.list(kind='Suppliers',review='needs_review',offset=50)
    assert last['total']==53 and len(last['items'])==3 and last['next_offset'] is None
    assert last['summary']==first['summary']
    assert directory.list(kind='Suppliers',query='no saved name')['summary']==first['summary']
    assert reader.list(kind='Suppliers')['summary']=={'total_suppliers':0,'needs_review':0,'private_to_you':False}
    shared=company(directory,'SHARED',**{'Access Scope':'Workspace','Relationship Status':'Needs review'})
    assert reader.list(kind='Suppliers')['summary']=={'total_suppliers':1,'needs_review':1,'private_to_you':False}
    assert directory.list(kind='Suppliers')['summary']['private_to_you'] is False
    directory.archive(shared['id'],shared['version'])
    assert reader.list(kind='Suppliers')['summary']['total_suppliers']==0


def test_supplier_browse_matches_values_not_keys_or_hidden_notes(directory):
    record=company(directory,**{'Website':None,'City':'Dubai','Notes':'hidden-import-marker'})
    for query in [' website ','hidden-import-marker','Supplier Name','Legal Name','%','_']:
        assert directory.list(kind='Suppliers',query=query)['total']==0
    for query in [' sup001 ',' DUBAI ','photography','Marketing & Media']:
        assert directory.list(kind='Suppliers',query=query)['items'][0]['id']==record['id']
    assert directory.list(kind='Suppliers',review='needs_review')['total']==0
    assert directory.list(kind='Suppliers')['summary']['needs_review']==0
    knowledge=directory.save({'kind':'Knowledge','fields':{'Knowledge ID':'KN1','Title':'Saved lesson','Knowledge Type':'Lesson','Reusable Content':'Use a run sheet','Notes':'hidden-import-marker','Access Scope':'Restricted'}})
    assert directory.list(kind='Knowledge',query='hidden-import-marker')['items'][0]['id']==knowledge['id']
    with pytest.raises(ValueError):directory.list(kind='Knowledge',review='needs_review')
    with pytest.raises(ValueError):directory.list(kind='Suppliers',review='approved')


def test_supplier_summary_rechecks_case_access_and_fixture_class(directory):
    bound=case(directory)
    directory.save({'kind':'Suppliers','case_id':bound,'fields':{'Supplier ID':'BOUND','Supplier Name':'Case-only example','Products or Services':'Saved services','Case Reference':bound,'Relationship Status':'Needs review','Access Scope':'Case only'}})
    reader=other(directory.database)
    assert reader.list(kind='Suppliers')['summary']['total_suppliers']==0
    AccessService(directory.database).grant_case(reader.principal_id,bound,'view',granted_by='test')
    assert reader.list(kind='Suppliers')['summary']['total_suppliers']==1
    directory.database.execute('DELETE FROM case_access WHERE principal_id=?',(reader.principal_id,))
    assert reader.list(kind='Suppliers')['summary']['total_suppliers']==0
    directory.save({'kind':'Suppliers','data_label':'development_fixture','fields':{'Supplier ID':'FIX-S','Supplier Name':'Fictional only','Products or Services':'Example','Access Scope':'Restricted','Relationship Status':'Needs review'}})
    assert directory.list(kind='Suppliers')['summary']['total_suppliers']==1
    assert directory.list(kind='Suppliers',data_class='fixture')['summary']['total_suppliers']==1


def test_supplier_list_http_summary_and_review_validation(client):
    payload={'kind':'Suppliers','fields':{'Supplier ID':'API-REVIEW','Supplier Name':'Review example','Products or Services':'Saved service','Access Scope':'Restricted','Relationship Status':'Needs review'}}
    assert client.post('/api/directory/records',json=payload).status_code==201
    data=client.get('/api/directory/records',params={'kind':'Suppliers','review':'needs_review'}).json()
    assert data['total']==1 and data['summary']=={'total_suppliers':1,'needs_review':1,'private_to_you':True}
    assert client.get('/api/directory/records',params={'kind':'Suppliers','review':'invented'}).status_code==422
    assert client.get('/api/directory/records',params={'kind':'Suppliers','q':'x'*201}).status_code==422


def test_supplier_reference_categories_and_global_sort_before_page(directory):
    for i in range(105,0,-1):
        company(directory,f'REF-{i}',**{'Supplier Name':f'Company {i}',
            'Primary Category':'Events; Food, Beverage & Hospitality\nMedia; Events',
            'Notes':json.dumps({'erp_supplier_number':f'{i:05}'})})
    first=directory.list(kind='Suppliers',sort='number',direction='asc',limit=100)
    last=directory.list(kind='Suppliers',sort='number',direction='asc',limit=100,offset=100)
    assert first['total']==105 and len(first['items'])==100 and first['next_offset']==100
    assert len(last['items'])==5 and last['next_offset'] is None
    rows=first['items']+last['items']
    assert [r['supplier_number'] for r in rows]==[f'{i:05}' for i in range(1,106)]
    assert len({r['id'] for r in rows})==105
    assert rows[0]['categories']==['Events','Food, Beverage & Hospitality','Media']
    assert directory.get(rows[0]['id'],browse=True)['supplier_number']=='00001'
    assert directory.list(kind='Suppliers',query='00001')['total']==1
    assert directory.list(kind='Suppliers',sort='name',direction='desc',limit=25)['items'][0]['fields']['Supplier Name']=='Company 105'
    assert directory.list(kind='Suppliers',sort='name',direction='asc',limit=25)['items'][0]['fields']['Supplier Name']=='Company 1'
    reader=other(directory.database)
    assert reader.list(kind='Suppliers',sort='number',direction='asc',limit=100)['total']==0


def test_supplier_sort_missing_last_and_ties_stable_without_changing_source(directory):
    a=company(directory,'A',**{'City':'Dubai','Notes':'ordinary note'})
    b=company(directory,'B',**{'City':'Dubai','Notes':'[]'})
    missing=company(directory,'M',**{'City':None,'Notes':'{"erp_supplier_number":123}'})
    for direction in ['asc','desc']:
        rows=directory.list(kind='Suppliers',sort='city',direction=direction)['items']
        assert [r['id'] for r in rows]==sorted([a['id'],b['id']])+[missing['id']]
    assert directory.get(missing['id'],browse=True)['supplier_number']=='M'
    assert directory.get(a['id'])['fields']==a['fields']
    assert 'supplier_number' not in directory.get(a['id'])
    assert 'categories' not in directory.get(a['id'])
    with pytest.raises(ValueError):directory.list(kind='Suppliers',sort='payload_json')
    with pytest.raises(ValueError):directory.list(kind='Suppliers',direction='sideways')
    with pytest.raises(ValueError):directory.list(kind='Knowledge',sort='name')


def test_supplier_sort_http_contract_and_bounds(client):
    assert client.get('/api/directory/records',params={'kind':'Suppliers','sort':'number','direction':'asc','limit':100}).status_code==200
    for params in [{'sort':'name; DROP TABLE directory_records'}, {'direction':'sideways'}, {'limit':101}, {'limit':0}]:
        assert client.get('/api/directory/records',params={'kind':'Suppliers',**params}).status_code==422
