import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import tarfile
import pytest
from fastapi.testclient import TestClient
from saqr.handoff import demonstration_app,verify_release

ROOT=Path(__file__).resolve().parents[2]


def test_fresh_demo_uses_native_case_and_blocks_external_actions(tmp_path):
    workspace=tmp_path/'private-demo';app,_,marker=demonstration_app(workspace,4314)
    client=TestClient(app,headers={'Origin':'http://127.0.0.1:4314','Host':'127.0.0.1:4314','X-Saqr-Money-Contract':'decimal-v1'},base_url='http://127.0.0.1:4314')
    status=client.get('/api/runtime-status').json();assert status['demonstration'] and not status['model_configured']
    case=client.get('/api/cases/'+marker['case_id']).json();assert case['data_label']=='development_fixture'
    result=client.post('/api/cases/'+marker['case_id']+'/compare');assert result.status_code==200,result.text
    from decimal import Decimal
    body=result.json();assert body['status']=='decision_ready'
    selected=next(row for row in body['comparison'] if row['supplier_id']==body['recommendation']['supplier_id'])
    assert Decimal(selected['total'])==Decimal('83200.00') and any(not row['eligible'] for row in body['comparison'])
    assert client.post('/api/cases/'+marker['case_id']+'/messages',json={}).status_code==403
    assert client.post('/api/sourcing-tasks',json={}).status_code==403
    assert client.post('/api/cases/'+marker['case_id']+'/research',json={}).status_code==403
    assert not app.state.database.fetch_all('SELECT * FROM model_calls')
    assert not app.state.database.fetch_all('SELECT * FROM outbox')


def test_an_existing_private_folder_is_never_opened_or_reinitialized(tmp_path):
    private=tmp_path/'private';private.mkdir(mode=0o700);(private/'case.db').write_bytes(b'Private retained bytes')
    with pytest.raises(ValueError,match='empty demonstration'):demonstration_app(private,4314)
    assert (private/'case.db').read_bytes()==b'Private retained bytes'


def test_changed_delivery_file_is_detected_before_starting(tmp_path):
    (tmp_path/'app.py').write_text('original')
    (tmp_path/'HANDOFF_MANIFEST.json').write_text(json.dumps({'source_commit':'x','files':[{'path':'app.py','sha256':hashlib.sha256(b'original').hexdigest()}]}))
    assert verify_release(tmp_path)['verified_files']==1
    (tmp_path/'app.py').write_text('changed')
    with pytest.raises(ValueError,match='Delivery source changed'):verify_release(tmp_path)


def test_safe_source_alias_is_preserved_and_escape_rejected(tmp_path):
    (tmp_path/'source').write_text('kept');(tmp_path/'alias').symlink_to('source')
    def manifest(target):
        (tmp_path/'HANDOFF_MANIFEST.json').write_text(json.dumps({'source_commit':'x','files':[{'path':'alias','kind':'symlink','sha256':hashlib.sha256(target.encode()).hexdigest()}]}))
    manifest('source');assert verify_release(tmp_path)['verified_files']==1
    (tmp_path/'alias').unlink();(tmp_path/'alias').symlink_to('../outside');manifest('../outside')
    with pytest.raises(ValueError,match='invalid source path'):verify_release(tmp_path)


def test_source_package_comes_only_from_the_pinned_commit(tmp_path):
    root=tmp_path/'source';root.mkdir();subprocess.run(['git','init','-q',str(root)],check=True)
    (root/'app.py').write_text('committed source');(root/'.env.example').write_text('KEY=')
    (root/'var/documents').mkdir(parents=True);(root/'var/documents/.gitkeep').write_bytes(b'\n')
    subprocess.run(['git','-C',str(root),'add','.'],check=True)
    subprocess.run(['git','-C',str(root),'-c','user.name=Software test','-c','user.email=test@example.invalid','commit','-qm','authored fixture'],check=True)
    (root/'.env').write_text('private runtime value');(root/'app.py').write_text('uncommitted value')
    spec=importlib.util.spec_from_file_location('handoff_build',ROOT/'scripts/build_handoff.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    output=tmp_path/'output';receipt=module.build(output,root=root)
    extracted=tmp_path/'unpacked';extracted.mkdir()
    with tarfile.open(output/receipt['archive']) as archive:archive.extractall(extracted,filter='data')
    release=extracted/'Saqr';assert (release/'app.py').read_text()=='committed source' and not (release/'.env').exists()
    assert verify_release(release)['packaged_release']
    assert (release/'var/documents/.gitkeep').read_bytes()==b'\n'
