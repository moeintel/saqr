from test_settings_center import client_for,sign_in,active_config


def test_collection_routes_have_explicit_permissions(tmp_path):
    client=client_for(tmp_path)
    _,csrf=sign_in(client,'buyer','buyer')
    assert client.get('/api/settings/research-index').status_code==403
    assert client.post('/api/settings/research-index/jobs',json={},headers={'X-CSRF-Token':csrf}).status_code==403
    assert client.post('/api/settings/research-index/jobs/unknown/control',json={'action':'resume'},headers={'X-CSRF-Token':csrf}).status_code==403


def test_owned_index_activation_is_separate_from_live_collection(tmp_path):
    client=client_for(tmp_path)
    _,csrf=sign_in(client,'owner','workspace_admin','operator','release_owner','researcher')
    base=active_config(client,csrf)['config']
    base['integrations']['supplier_index']={'enabled':True,'public_read':False,'collection':False,'sources':[]}
    headers={'X-CSRF-Token':csrf}
    draft=client.post('/api/settings/configurations',json={'config':base,'reason':'Offline owned-index test'},headers=headers)
    assert draft.status_code==201
    ident=draft.json()['id']
    assert client.post(f'/api/settings/configurations/{ident}/validate',headers=headers).json()['validation']['valid']
    assert client.post(f'/api/settings/configurations/{ident}/activate',headers=headers).status_code==200
    snapshot=client.get('/api/settings/research-index').json()
    assert snapshot['configuration']['enabled'] and not snapshot['configuration']['collection']
    assert client.app.state.flow.search.provider=='supplier_index'
    assert snapshot['coverage']['validated_live'] is False


def test_live_collection_cannot_be_enabled_without_resource_prices(tmp_path):
    client=client_for(tmp_path)
    _,csrf=sign_in(client,'owner','workspace_admin','release_owner')
    base=active_config(client,csrf)['config']
    base['integrations']['supplier_index']={'enabled':True,'public_read':True,'collection':True,'live_approved':True,'permission_basis':'Fixture review','budget_window':'test'}
    assert client.post('/api/settings/configurations',json={'config':base,'reason':'Missing price guard'},headers={'X-CSRF-Token':csrf}).status_code==422


def test_configuration_removal_revokes_source_access_atomically(tmp_path):
    client=client_for(tmp_path)
    _,csrf=sign_in(client,'owner','workspace_admin','operator','release_owner','researcher')
    headers={'X-CSRF-Token':csrf}
    base=active_config(client,csrf)['config']
    source={'id':'test-hub','label':'Synthetic hub','kind':'trusted_hub','permission':'permitted','permission_basis':'Synthetic offline source only','fixture':True,'seed_urls':['https://example.com/']}
    def activate(sources,reason):
        base['integrations']['supplier_index']={'enabled':True,'sources':sources}
        draft=client.post('/api/settings/configurations',json={'config':base,'reason':reason},headers=headers)
        assert draft.status_code==201,draft.text
        ident=draft.json()['id']
        assert client.post(f'/api/settings/configurations/{ident}/validate',headers=headers).json()['validation']['valid']
        assert client.post(f'/api/settings/configurations/{ident}/activate',headers=headers).status_code==200
    activate([source],'Admit fixture source')
    assert client.get('/api/settings/research-index').json()['profiles']
    activate([],'Remove fixture permission')
    assert not client.get('/api/settings/research-index').json()['profiles']
    activate([source],'Explicitly restore reviewed fixture permission')
    assert client.get('/api/settings/research-index').json()['profiles'][0]['id']=='test-hub'


def test_collection_scope_cannot_expand_by_disabling_index_search(tmp_path):
    client=client_for(tmp_path)
    _,csrf=sign_in(client,'owner','workspace_admin','operator','release_owner')
    active=active_config(client,csrf)
    base=active['config'];headers={'X-CSRF-Token':csrf}
    base['integrations']['supplier_index']={'enabled':False,'public_read':True,'area':'London','live_approved':True,'permission_basis':'Synthetic guard test','budget_window':'guard-test'}
    draft=client.post('/api/settings/configurations',json={'config':base,'reason':'Scope bypass regression test'},headers=headers)
    assert draft.status_code==201
    path='/api/settings/configurations/'+draft.json()['id']
    validation=client.post(path+'/validate',headers=headers).json()['validation']
    assert not validation['valid']
    assert 'The supplier index must match the reviewed scope for this release.' in validation['errors']
    assert client.post(path+'/activate',headers=headers).status_code==409
    assert active_config(client,csrf)['id']==active['id']


def test_single_role_collection_operator_can_read_start_and_control(tmp_path):
    client=client_for(tmp_path)
    _,csrf=sign_in(client,'operator-only','operator')
    headers={'X-CSRF-Token':csrf}
    assert client.get('/api/settings/research-index').status_code==200
    from saqr.storage.supplier_index import SupplierIndex
    SupplierIndex(client.app.state.repository.database).save_profile({'id':'operator-fixture','label':'Operator fixture','kind':'trusted_hub','permission':'permitted','permission_basis':'Offline fixture only','fixture':True,'seed_urls':['https://example.com/']},actor='test')
    config_id=client.get('/api/settings/research-index').json()['config_id']
    created=client.post('/api/settings/research-index/jobs',json={'source_id':'operator-fixture','expected_config_id':config_id,'request_key':'operator-job','fixture':True},headers=headers)
    assert created.status_code==201,created.text
    job_id=created.json()['id']
    assert client.post(f'/api/settings/research-index/jobs/{job_id}/control',json={'action':'pause'},headers=headers).json()['status']=='paused'
    assert client.post('/api/settings/research-index/jobs/unknown/control',json={'action':'pause'},headers=headers).status_code==404
    assert client.post('/api/settings/configurations',json={},headers=headers).status_code==403


def test_single_role_researcher_can_read_but_cannot_collect(tmp_path):
    client=client_for(tmp_path)
    _,csrf=sign_in(client,'researcher-only','researcher')
    assert client.get('/api/settings/research-index').status_code==200
    assert client.post('/api/settings/research-index/jobs',json={},headers={'X-CSRF-Token':csrf}).status_code==403
