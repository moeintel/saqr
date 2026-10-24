from pathlib import Path
import json
import pytest
from test_settings_center import client_for,sign_in,active_config
from saqr.storage.database import json_text
from saqr.workflows.embedding_build import EmbeddingBuilds

@pytest.mark.parametrize('role',['buyer','researcher','reviewer','workspace_admin','data_owner','release_owner'])
def test_only_operator_can_manage_local_builds(tmp_path,role):
    client=client_for(tmp_path);_,csrf=sign_in(client,role,role)
    assert client.post('/api/settings/retrieval/builds',json={},headers={'X-CSRF-Token':csrf}).status_code==403
    assert client.get('/api/settings/retrieval/builds/unknown').status_code==403
    assert client.post('/api/settings/retrieval/builds/unknown/control',json={'action':'resume'},headers={'X-CSRF-Token':csrf}).status_code==403

def test_build_actor_is_session_bound_and_csrf_protected(tmp_path):
    client=client_for(tmp_path);actor,csrf=sign_in(client,'operator','operator');active=active_config(client,csrf)
    db=client.app.state.database;config=active['config'];r=json.loads((Path(__file__).parents[2]/'config/retrieval.example.json').read_text())
    r['manifest']['fixture']=True;r['manifest']['id']='fixture-encoder';config['retrieval']=r
    db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json_text(config),active['id']))
    body={'pool':'public_index','expected_config_id':active['id'],'request_key':'api-build','fixture':True}
    assert client.post('/api/settings/retrieval/builds',json=body).status_code==403
    headers={'X-CSRF-Token':csrf}
    assert client.post('/api/settings/retrieval/builds',json={**body,'actor':'somebody'},headers=headers).status_code==422
    result=client.post('/api/settings/retrieval/builds',json=body,headers=headers)
    assert result.status_code==200,result.text
    job=result.json();assert job['actor_id']==actor
    assert client.post(f"/api/settings/retrieval/builds/{job['id']}/control",json={'action':'pause'},headers=headers).json()['status']=='paused'
    _,newcsrf=sign_in(client,'other-operator','operator')
    assert client.get(f"/api/settings/retrieval/builds/{job['id']}").status_code==403
    assert not client.get('/api/settings/administration').json()['retrieval']['jobs']

def test_local_retrieval_worker_never_constructs_caseflow(tmp_path,monkeypatch,capsys):
    import sys
    import saqr.worker as worker
    monkeypatch.setenv('SAQR_DATABASE_PATH',str(tmp_path/'worker.db'))
    monkeypatch.setattr(worker,'_open_flow',lambda:pytest.fail('Retrieval worker opened CaseFlow/mailbox/model'))
    monkeypatch.setattr(sys,'argv',['worker','--mode','retrieval','--queued','--once'])
    worker.run();assert 'idle' in capsys.readouterr().out
