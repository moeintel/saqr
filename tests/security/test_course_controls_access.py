from conftest import create_case
from test_identity_access import secure_client,sign_in


def test_buyer_cannot_change_shared_policy_or_approve_provider_data(tmp_path):
    client=secure_client(tmp_path);repo=client.app.state.repository;case=create_case(repo)
    _session,csrf=sign_in(client,subject='buyer',role='buyer',case_id=case,access_level='owner')
    assert client.post('/api/settings/runtime-control/drain',json={'reason':'Cannot grant own release role','expected_version':1},headers={'X-CSRF-Token':csrf}).status_code==403
    assert client.post(f'/api/cases/{case}/provider-data',json={'terms_confirmed':True,'tasks':['decision'],'reason':'Cannot grant own data-owner permission'},headers={'X-CSRF-Token':csrf}).status_code==403
    assert not repo.database.fetch_all('SELECT * FROM provider_data_approvals')


def test_release_control_requires_csrf_and_readiness_starts_no_model(tmp_path):
    client=secure_client(tmp_path);repo=client.app.state.repository
    _session,csrf=sign_in(client,subject='release',role='release_owner')
    before=repo.database.fetch_all('SELECT * FROM model_calls')
    ready=client.get('/api/readiness').json()
    assert ready['remote_readiness']=='unknown' and ready['provider']=='not_probed'
    assert repo.database.fetch_all('SELECT * FROM model_calls')==before
    state=client.get('/api/settings/runtime-control').json()
    payload={'expected_version':state['version'],'reason':'Controlled isolated shutdown'}
    assert client.post('/api/settings/runtime-control/drain',json=payload).status_code==403
    result=client.post('/api/settings/runtime-control/drain',json=payload,headers={'X-CSRF-Token':csrf})
    assert result.status_code==200
    assert client.get('/api/readiness').json()['ready'] is False


def test_authorized_case_report_cannot_read_another_buyers_case(tmp_path):
    client=secure_client(tmp_path);repo=client.app.state.repository
    allowed=create_case(repo);other=create_case(repo)
    sign_in(client,subject='buyer',role='buyer',case_id=allowed,access_level='owner')
    result=client.get('/api/model-usage',params={'case_id':allowed})
    assert result.status_code==200 and result.json()['case_measurements']['case_id']==allowed
    assert client.get('/api/model-usage',params={'case_id':other}).status_code==404


def test_operation_triage_filters_case_permissions_before_returning_ids(tmp_path):
    from saqr.controls.operations import RuntimeControl
    client=secure_client(tmp_path);repo=client.app.state.repository
    allowed=create_case(repo);other=create_case(repo)
    runtime=RuntimeControl(repo.database)
    visible=runtime.acquire(repo,kind='model',key='visible',case_id=allowed)
    hidden=runtime.acquire(repo,kind='model',key='hidden',case_id=other)
    sign_in(client,subject='operator',role='operator',case_id=allowed)
    result=client.get('/api/runtime-operations')
    assert result.status_code==200 and [r['id'] for r in result.json()['items']]==[visible]
    assert hidden not in result.text and other not in result.text


def test_malformed_runtime_review_never_changes_state(tmp_path):
    client=secure_client(tmp_path)
    _session,csrf=sign_in(client,subject='release',role='release_owner')
    before=client.get('/api/settings/runtime-control').json()
    for payload in ({'expected_version':before['version'],'reason':None},{'expected_version':True,'reason':'Invalid boolean state version'}):
        result=client.post('/api/settings/runtime-control/drain',json=payload,headers={'X-CSRF-Token':csrf})
        assert 400<=result.status_code<500
    after=client.get('/api/settings/runtime-control').json()
    assert after['state']==before['state'] and after['version']==before['version']
