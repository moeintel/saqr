"""Synthetic exercises stay separate from private ERP and promotion evidence."""
from pathlib import Path
import json
import sys
import pytest
sys.path.insert(0,str(Path(__file__).parents[2]/'evaluations/research'))
sys.path.insert(0,str(Path(__file__).parents[1]/'integration'))
from synthetic_completion import authored_requests,prepare
from benchmark import load
from reranking import validate
import reranking as native
from saqr.contracts.retrieval import EmbeddingManifest
from saqr.contracts.schemas import OperatingConfigInput
from saqr.storage.database import Database
from test_hybrid_retrieval import FixtureEncoder


def test_authored_requests_preserve_unknowns_and_do_not_claim_actual_cases():
    requests=authored_requests()
    assert len(requests)==10 and len({r['family_id'] for r in requests})==10
    assert {r['split'] for r in requests}=={'dev','test'}
    assert all(r['event_date'] is None and r['budget_aed'] is None and 'author_created_synthetic' in r['provenance'] for r in requests)


def test_prepared_exercise_keeps_native_classes_rights_and_controls(tmp_path):
    raw=load(Path(__file__).parents[2]/'config/retrieval.example.json')
    encoder=FixtureEncoder(EmbeddingManifest.model_validate(raw['manifest']))
    workspace=tmp_path/'exercise';result=prepare(workspace,encoder=encoder)
    labels=load(workspace/'labels-dev.json');validate(labels)
    assert len(labels['sources'])==20 and not labels['label_provenance']['independent']
    assert result['ERP_records_used']==result['network_calls']==0 and not result['promoted']
    assert all(b['status']=='completed' and b['input']['fixture'] for b in result['builds'])
    db=Database(workspace/'snapshot.db')
    assert db.fetch_one("SELECT count(*) n FROM directory_records WHERE data_label!='development_fixture'")['n']==0
    assert db.fetch_one('SELECT count(*) n FROM directory_grants')['n']==0
    assert [r['role'] for r in db.fetch_all('SELECT role FROM workspace_roles ORDER BY role')]==['buyer','operator']
    cfg=OperatingConfigInput.model_validate_json(db.fetch_one("SELECT config_json FROM operating_config_versions WHERE status='active'")['config_json'])
    assert cfg.retrieval.mode=='bm25' and cfg.retrieval.reranking.mode=='off'
    assert not cfg.integrations.search.enabled and not cfg.integrations.mailbox.enabled
    assert workspace.stat().st_mode&0o077==0 and (workspace/'snapshot.db').stat().st_mode&0o077==0
    with pytest.raises(FileExistsError):prepare(workspace,encoder=encoder)
    with pytest.raises(ValueError,match='outside every Git'):prepare(Path(__file__).parents[2]/'var'/'invalid-exercise',encoder=encoder)


@pytest.mark.parametrize('dependency',['controls/access.py','model_service/embeddings.py','workflows/embedding_build.py','contracts/directory.py','contracts/supplier_index.py','storage/repository.py','workflows/research_policy.py','workflows/research_methods.py','workflows/research_intake.py','evidence/reuse.py'])
def test_calibration_fingerprint_changes_with_authority_and_encoder_code(monkeypatch,dependency):
    before=native.implementation_digest()
    target=Path(__file__).parents[2]/'backend/src/saqr'/dependency
    original=Path.read_bytes
    def changed(path):
        value=original(path)
        return value+b'\n# changed dependency for frozen-protocol challenge\n' if path==target else value
    monkeypatch.setattr(Path,'read_bytes',changed)
    assert native.implementation_digest()!=before


@pytest.mark.parametrize('boundary',['snapshot','success_pack'])
def test_expired_preparation_never_leaves_a_success_manifest(tmp_path,monkeypatch,boundary):
    import synthetic_completion as preparation
    from time import monotonic
    clock=[monotonic()]
    monkeypatch.setattr(preparation,'monotonic',lambda:clock[0])
    raw=load(Path(__file__).parents[2]/'config/retrieval.example.json')
    encoder=FixtureEncoder(EmbeddingManifest.model_validate(raw['manifest']))
    original=preparation.backup if boundary=='snapshot' else preparation.save
    def late(*args,**kwargs):
        value=original(*args,**kwargs)
        if boundary=='snapshot' or Path(args[0]).name=='execution-pack.json':clock[0]+=121
        return value
    monkeypatch.setattr(preparation,'backup' if boundary=='snapshot' else 'save',late)
    workspace=tmp_path/'expired'
    with pytest.raises(TimeoutError,match='Original'):prepare(workspace,encoder=encoder)
    assert not (workspace/'execution-pack.json').exists()
    assert (workspace/'snapshot.db').is_file()  # completed inputs/build receipts stay inspectable


@pytest.mark.parametrize('dependency',['backend/src/saqr/new_guard.py','evaluations/research/new_helper.py','backend/migrations/099_new.sql','backend/uv.lock'])
def test_freeze_covers_new_modules_schema_and_dependency_lock(tmp_path,monkeypatch,dependency):
    evaluator=tmp_path/'evaluations/research/reranking.py';evaluator.parent.mkdir(parents=True);evaluator.write_text('# fixture evaluator')
    (tmp_path/'backend/src/saqr').mkdir(parents=True);(tmp_path/'backend/migrations').mkdir()
    role_contract=tmp_path/'backend/src/saqr/contracts/agent_roles.json'
    role_contract.parent.mkdir()
    role_contract.write_bytes((Path(__file__).parents[2]/'backend/src/saqr/contracts/agent_roles.json').read_bytes())
    (tmp_path/'backend/pyproject.toml').write_text('# fixture project');(tmp_path/'backend/uv.lock').write_text('# fixture lock')
    monkeypatch.setattr(native,'__file__',str(evaluator))
    before=native.implementation_digest();target=tmp_path/dependency;target.write_text('# changed local implementation')
    assert native.implementation_digest()!=before
