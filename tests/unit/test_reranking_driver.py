"""The driver feeds exact checked arrays to one local session; no model files needed."""
from threading import Lock
from time import monotonic
from types import SimpleNamespace
import json
from pathlib import Path
import pytest
from saqr.contracts.retrieval import RerankerManifest
from saqr.model_service.reranking import LocalReranker,RerankerUnavailable

class Tokenizer:
    def encode(self,q,p,**kw):
        qids=[sum(map(ord,t)) for t in q.split()];pids=[sum(map(ord,t)) for t in p.split()]
        return SimpleNamespace(ids=[101,*qids,102,*pids,102],attention_mask=[1]*(len(qids)+len(pids)+3),type_ids=[0]*(len(qids)+2)+[1]*(len(pids)+1))
    def encode_batch(self,pairs):
        values=[self.encode(*p) for p in pairs];length=max(len(e.ids) for e in values)
        return [SimpleNamespace(ids=e.ids+[0]*(length-len(e.ids)),attention_mask=e.attention_mask+[0]*(length-len(e.ids)),type_ids=e.type_ids+[0]*(length-len(e.ids))) for e in values]

def driver(output=None):
    np=pytest.importorskip('numpy');scorer=LocalReranker.__new__(LocalReranker)
    manifest=json.loads((Path(__file__).parents[2]/'config/reranking.example.json').read_text())['reranking']['manifest']
    scorer.manifest=RerankerManifest.model_validate(manifest);scorer.lock=Lock();scorer.tokenizer=Tokenizer();scorer._inference_tokenizer=Tokenizer();scorer._np=np;scorer._output_name='logits';calls=[]
    def run(names,inputs):calls.append((names,inputs));return [np.array(output if output is not None else [[-2.],[3.]],dtype=np.float32)]
    scorer._session=SimpleNamespace(run=run)
    return scorer,calls

def test_exact_checked_arrays_are_the_actual_inference_inputs():
    scorer,calls=driver();pairs=[('camera crew','Dubai'),('camera crew','NOT AVAILABLE in Dubai')]
    assert scorer.score(pairs,deadline=monotonic()+1)==[-2.,3.]
    assert len(calls)==1 and calls[0][0]==['logits'];inputs=calls[0][1]
    assert set(inputs)=={'input_ids','attention_mask','token_type_ids'}
    for i,pair in enumerate(pairs):
        assert inputs['input_ids'][i][inputs['attention_mask'][i].astype(bool)].tolist()==scorer.tokenizer.encode(*pair).ids
    assert all(str(a.dtype)=='int64' for a in inputs.values())

@pytest.mark.parametrize('output',[[1.,2.],[[1.,2.],[3.,4.]],[[1.]],[[float('nan')],[1.]],[[float('inf')],[1.]]])
def test_bad_model_shape_or_nonfinite_scores_never_escape(output):
    scorer,calls=driver(output)
    with pytest.raises(RerankerUnavailable,match='invalid local scoring output'):
        scorer.score([('camera','Dubai'),('camera','London')],deadline=monotonic()+1)
    assert len(calls)==1

@pytest.mark.parametrize('pairs',[[],[('q','p')]*9,[('q','p'*16385)],[('q',4)],['not a pair']])
def test_unbounded_or_malformed_batches_stop_before_inference(pairs):
    scorer,calls=driver()
    with pytest.raises(RerankerUnavailable,match='finite allowance'):scorer.score(pairs,deadline=monotonic()+1)
    assert not calls

def test_changed_inference_tokenizer_cannot_silently_clip_a_pair():
    scorer,calls=driver();actual=scorer._inference_tokenizer.encode_batch
    def truncate(pairs):
        values=actual(pairs)
        for e in values:e.ids=e.ids[:2];e.attention_mask=e.attention_mask[:2]
        return values
    scorer._inference_tokenizer.encode_batch=truncate
    with pytest.raises(RerankerUnavailable,match='differs from the full reviewed pair'):
        scorer.score([('camera','NOT AVAILABLE in Dubai')],deadline=monotonic()+1)
    assert not calls

def test_oversize_full_pair_stops_before_inference():
    scorer,calls=driver()
    with pytest.raises(RerankerUnavailable,match='model positions'):
        scorer.score([('camera '*600,'NOT AVAILABLE')],deadline=monotonic()+1)
    assert not calls

def test_non_float_model_output_is_rejected():
    scorer,_=driver();scorer._session.run=lambda *a:[scorer._np.array([[1]],dtype=scorer._np.int64)]
    with pytest.raises(RerankerUnavailable,match='invalid local scoring output'):
        scorer.score([('camera','Dubai')],deadline=monotonic()+1)

def test_expired_verification_never_touches_runtime_or_missing_files(tmp_path,monkeypatch):
    from saqr.model_service import reranking as module
    scorer,_=driver();monkeypatch.setattr(module,'version',lambda _:pytest.fail('Expired verification reached runtime'))
    with pytest.raises(RerankerUnavailable,match='verification exhausted'):
        LocalReranker(scorer.manifest,root=tmp_path,deadline=monotonic()-1)
