import json
from pathlib import Path
import pytest
from saqr.contracts.retrieval import RerankerManifest,RetrievalControl
from saqr.contracts.research import RetrievalChannel


def real_manifest():return json.loads((Path(__file__).parents[2]/'config/reranking.example.json').read_text())['reranking']['manifest']

@pytest.mark.parametrize('change',[{'files':{'../secret':'0'*64}},{'runtime_versions':{}},{'id':'../escape'},{'model_tokens':1024},{'score':'probability'},{'model':'unreviewed'}])
def test_manifest_rejects_unreviewed_or_unbounded_inputs(change):
    with pytest.raises(ValueError):RerankerManifest.model_validate(real_manifest()|change)


def test_old_receipt_roundtrip_omits_unused_new_stage():
    data={'requested_method':'bm25','actual_method':'bm25','fallback_reason':'','lexical':[],'vector':[],'fused':[],'coverage':{},'query_ms':0,'query_tokens':0,'context_policy':'legacy','cost':'unpriced'}
    assert RetrievalChannel.model_validate(data).model_dump()==data
    assert RetrievalControl().reranking.mode=='off'
    from saqr.storage.vector_index import digest
    enabled=RetrievalControl(reranking={'mode':'shadow','manifest':real_manifest()})
    canonical=enabled.model_dump()
    assert canonical['reranking']['passage_policy']=='exact-channel-anchors-v1'
    old=dict(canonical);old['reranking']={k:v for k,v in canonical['reranking'].items() if k!='passage_policy'}
    assert digest(canonical)!=digest(old)


def test_missing_or_changed_artifact_never_reaches_optional_runtime(tmp_path,monkeypatch):
    from hashlib import sha256
    from saqr.model_service import reranking as module
    manifest=RerankerManifest.model_validate(real_manifest())
    monkeypatch.setattr(module,'version',lambda _:pytest.fail('Unverified artifact reached runtime check'))
    with pytest.raises(module.RerankerUnavailable,match='missing or changed'):module.LocalReranker(manifest,root=tmp_path)
    folder=tmp_path/manifest.id
    for name in manifest.files:
        p=folder/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b'wrong artifact')
    with pytest.raises(module.RerankerUnavailable,match='missing or changed'):module.LocalReranker(manifest,root=tmp_path)
    files={name:sha256(b'wrong artifact').hexdigest() for name in manifest.files}
    manifest=manifest.model_copy(update={'files':files})
    monkeypatch.setattr(module,'version',lambda _:'unreviewed')
    with pytest.raises(module.RerankerUnavailable,match='version changed'):module.LocalReranker(manifest,root=tmp_path)


def test_busy_scorer_respects_lock_wait_and_never_runs_model():
    from threading import Lock
    from time import monotonic
    from saqr.model_service.reranking import LocalReranker,RerankerUnavailable
    scorer=LocalReranker.__new__(LocalReranker);scorer.lock=Lock();scorer.lock.acquire()
    try:
        with pytest.raises(RerankerUnavailable,match='busy'):scorer.score([('q','p')],deadline=monotonic()+.001)
    finally:scorer.lock.release()


def test_expired_stage_cannot_start_loading(monkeypatch):
    from time import monotonic
    from saqr.model_service import reranking as module
    monkeypatch.setattr(module,'LocalReranker',lambda *a,**k:pytest.fail('Expired work loaded a model'))
    with pytest.raises(module.RerankerUnavailable,match='before initialization'):module.local_reranker(RerankerManifest.model_validate(real_manifest()),deadline=monotonic()-1)
