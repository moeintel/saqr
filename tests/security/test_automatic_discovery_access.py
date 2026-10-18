import pytest
from saqr.storage.supplier_index import SupplierIndex
from saqr.storage.database import json_text
from test_settings_center import client_for,sign_in
from test_automatic_supplier_discovery import automatic,drive


def test_source_withdrawal_during_selection_fences_descendants(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch)
    def withdrawn(payload):
        result=fixture(payload);profile=flow.index.profile('auto-web').model_dump()
        flow.index.save_profile({**profile,'version':2,'permission':'withdrawn'},actor='test');return result
    flow.collection_fetch=withdrawn;done=flow.step(job['id'])
    assert done['status']=='partial' and not done['state']['releases']
    assert done['usage']['bytes']>0 and done['usage']['reserved_bytes']==0


def test_robots_denial_keeps_historical_leads_and_never_reads_current_site(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch)
    def denied(payload):
        if payload['kind']=='robots':
            fixture.calls.append(payload);return {'body':b'User-agent: *\nDisallow: /','headers':{'content-type':'text/plain'},'status':200}
        return fixture(payload)
    flow.collection_fetch=denied;done=drive(flow,job)
    assert done['status']=='partial' and done['state']['coverage']['archived_leads']==3
    assert done['state']['coverage']['current_pages']==0
    assert not any(c['kind']=='page' for c in fixture.calls)


def test_read_only_role_can_inspect_items_but_not_start_automatic_jobs(tmp_path):
    client=client_for(tmp_path);_,csrf=sign_in(client,'researcher','researcher')
    assert client.get('/api/settings/research-index/jobs/missing/items').status_code==404
    assert client.get('/api/settings/research-index/jobs/missing/items?limit=0').status_code==422
    assert client.post('/api/settings/research-index/jobs',json={'mode':'automatic_wider_web'},headers={'X-CSRF-Token':csrf}).status_code==403


def test_buyer_cannot_read_shared_discovery_items(tmp_path):
    client=client_for(tmp_path);sign_in(client,'buyer','buyer')
    assert client.get('/api/settings/research-index/jobs/missing/items').status_code==403


def test_operator_can_queue_auto_fixture_without_archive_input_but_live_is_disabled(tmp_path):
    client=client_for(tmp_path);_,csrf=sign_in(client,'operator','operator');headers={'X-CSRF-Token':csrf}
    index=SupplierIndex(client.app.state.repository.database)
    index.save_profile({'id':'auto-fixture','label':'Offline automatic recipe','kind':'automatic_wider_web','permission':'permitted','permission_basis':'Synthetic offline only','fixture':True},actor='test')
    cfg=client.get('/api/settings/research-index').json()['config_id']
    payload={'source_id':'auto-fixture','mode':'automatic_wider_web','fixture':True,'expected_config_id':cfg,'request_key':'auto-api'}
    response=client.post('/api/settings/research-index/jobs',json=payload,headers=headers)
    assert response.status_code==201,response.text
    job=response.json();assert not job['state']['releases']
    assert client.get('/api/settings/research-index/jobs/'+job['id']+'/items').json()['total']==1
    assert not index.configuration()[1].collection and not index.configuration()[1].live_approved


def test_no_private_case_data_is_sent_during_public_collection(repository,monkeypatch):
    from conftest import create_case
    case=create_case(repository)
    flow,fixture,job,config=automatic(repository,monkeypatch);done=drive(flow,job)
    assert done['status']=='completed'
    assert case not in str(fixture.calls)
    assert not repository.database.fetch_all('SELECT id FROM research_actions')
    assert not repository.database.fetch_all('SELECT id FROM messages')


def test_hub_snapshot_retains_its_own_permission_and_withdrawal(repository,monkeypatch):
    from test_supplier_index import profile
    flow,fixture,job,config=automatic(repository,monkeypatch)
    hub=profile(flow.index,'independent-hub',seed_urls=['https://venue.example.com/'])
    fixture.pages['https://venue.example.com/']=b'<html><body><main><h1>Venue supplier guide</h1><p>Our event photography guide lists teams for Dubai conferences. Check each current website and confirm availability in writing.</p><a href="https://amber.ae/">Amber event photography</a></main></body></html>'
    # Start after the hub has been reviewed so its exact version enters frozen work.
    job=flow.start({**job['input'],'request_key':'hub-permission-binding'},actor='test')
    done=drive(flow,job)
    assert done['status']=='completed',done['reason']
    rows=repository.database.fetch_all("SELECT source_id,source_version FROM index_documents WHERE url='https://venue.example.com/'")
    assert rows and all(r['source_id']=='independent-hub' and r['source_version']==1 for r in rows)
    flow.index.save_profile({**hub,'version':2,'permission':'withdrawn'},actor='test')
    assert not any(h['url']=='https://venue.example.com/' for h in flow.index.search('photography',category='Marketing & Media',area='Dubai',fixture=True))


def test_live_manual_archive_source_cannot_pass_configuration_validation(tmp_path):
    from test_settings_center import active_config
    client=client_for(tmp_path);_,csrf=sign_in(client,'owner','workspace_admin','operator','release_owner')
    headers={'X-CSRF-Token':csrf};base=active_config(client,csrf)['config']
    base['integrations']['supplier_index']={'enabled':True,'collection':True,'live_approved':True,'permission_basis':'Synthetic validation only; no live access','budget_window':'test','maintenance_budget_aed':'10','request_cost_aed':'.001','mib_cost_aed':'.001','sources':[{'id':'old-live','label':'Historical manual source','kind':'wider_web_archive','permission':'permitted','permission_basis':'Historical recorded permission','fixture':False}]}
    draft=client.post('/api/settings/configurations',json={'config':base,'reason':'Retired live source validation'},headers=headers);assert draft.status_code==201,draft.text
    result=client.post('/api/settings/configurations/'+draft.json()['id']+'/validate',headers=headers).json()['validation']
    assert not result['valid'] and any('manual archive sources are retired' in e for e in result['errors'])
