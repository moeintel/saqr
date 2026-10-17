from test_settings_center import client_for, sign_in
from conftest import create_case
from saqr.storage.repository import CaseRepository


def test_category_edit_and_logo_routes_keep_independent_permissions(tmp_path):
    client=client_for(tmp_path)
    repo=CaseRepository(client.app.state.database);case=create_case(repo)
    _,csrf=sign_in(client,'catalogue-buyer','buyer',case_id=case,access_level='owner')
    headers={'X-CSRF-Token':csrf}
    assert client.get('/api/categories').status_code==200
    assert 'usage_count' not in client.get('/api/categories').json()[0]
    assert client.post('/api/categories',json={'name':'No authority'},headers=headers).status_code==403
    assert client.put(f'/api/cases/{case}/category',json={'category_id':'cat-01','expected_version':1},headers=headers).status_code==200
    _,csrf=sign_in(client,'catalogue-admin','workspace_admin')
    headers={'X-CSRF-Token':csrf}
    assert client.post('/api/categories',json={'name':'Managed category'},headers=headers).status_code==201
    assert client.put(f'/api/cases/{case}/category',json={'category_id':'cat-02','expected_version':2},headers=headers).status_code==403
    _,csrf=sign_in(client,'catalogue-viewer','operator',case_id=case,access_level='view')
    assert client.post('/api/catalogue-assets',params={'case_id':case},files={'file':('logo.png',b'x','image/png')},headers={'X-CSRF-Token':csrf}).status_code==403


def test_supplier_artwork_is_not_readable_without_a_case_grant(tmp_path):
    from io import BytesIO
    from PIL import Image
    client=client_for(tmp_path);repo=CaseRepository(client.app.state.database);case=create_case(repo)
    _,csrf=sign_in(client,'logo-owner','buyer',case_id=case,access_level='owner')
    data=BytesIO();Image.new('RGB',(8,8),'red').save(data,format='PNG')
    asset=client.post('/api/catalogue-assets',params={'case_id':case},files={'file':('logo.png',data.getvalue(),'image/png')},headers={'X-CSRF-Token':csrf}).json()
    sign_in(client,'unassigned-buyer','buyer')
    assert client.get(asset['url']).status_code==403
