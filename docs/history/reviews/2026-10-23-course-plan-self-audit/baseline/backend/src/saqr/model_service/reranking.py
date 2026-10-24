"""One reviewed local CPU scorer. No downloads, query cache or implicit truncation."""
from pathlib import Path
from importlib.metadata import version
from threading import Lock
from time import monotonic
import hashlib
import os


class RerankerUnavailable(ValueError):
    pass


_LOAD_LOCK=Lock()
_INSTANCE=None


class LocalReranker:
    def __init__(self, manifest, root=None, *, deadline=None):
        self.manifest=manifest
        if manifest.fixture:raise RerankerUnavailable('Fixture scorers require explicit injection')
        base=Path(root or os.getenv('SAQR_RERANKER_ROOT',Path(__file__).parents[4]/'var'/'rerankers')).resolve()
        self.folder=(base/manifest.id).resolve()
        if self.folder.parent!=base:raise RerankerUnavailable('Invalid local reranker directory')
        try:
            for name,expected in manifest.files.items():
                if deadline is not None and monotonic()>=deadline:raise RerankerUnavailable('Local verification exhausted its allowance')
                path=(self.folder/name).resolve()
                if not path.is_relative_to(self.folder) or not path.is_file():raise RerankerUnavailable('Reviewed reranker artifact is missing or changed')
                with path.open('rb') as stream:
                    if hashlib.file_digest(stream,'sha256').hexdigest()!=expected:raise RerankerUnavailable('Reviewed reranker artifact is missing or changed')
            for package,expected in manifest.runtime_versions.items():
                if version(package)!=expected:raise RerankerUnavailable('Reranker dependency version changed')
            if deadline is not None and monotonic()>=deadline:raise RerankerUnavailable('Local verification exhausted its allowance')
            from tokenizers import Tokenizer
            import numpy as np
            import onnxruntime as ort
            self.tokenizer=Tokenizer.from_file(str(self.folder/'tokenizer.json'))
            self.tokenizer.no_truncation();self.tokenizer.no_padding()
            self._inference_tokenizer=Tokenizer.from_file(str(self.folder/'tokenizer.json'))
            self._inference_tokenizer.no_truncation()
            pad=self.tokenizer.token_to_id('[PAD]')
            if pad is None:raise RerankerUnavailable('Reviewed padding token is missing')
            self._inference_tokenizer.enable_padding(pad_id=pad,pad_token='[PAD]')
            if deadline is not None and monotonic()>=deadline:raise RerankerUnavailable('Local runtime setup exhausted its allowance')
            options=ort.SessionOptions()
            options.graph_optimization_level=ort.GraphOptimizationLevel.ORT_ENABLE_ALL
            options.intra_op_num_threads=2;options.inter_op_num_threads=2
            self._session=ort.InferenceSession(str(self.folder/'onnx/model.onnx'),sess_options=options,providers=['CPUExecutionProvider'])
            if ({n.name for n in self._session.get_inputs()}!={'input_ids','attention_mask','token_type_ids'}
                or any(n.type!='tensor(int64)' for n in self._session.get_inputs())
                or len(self._session.get_outputs())!=1 or self._session.get_outputs()[0].type!='tensor(float)'):
                raise RerankerUnavailable('Reviewed local model input/output contract changed')
            self._output_name=self._session.get_outputs()[0].name;self._np=np
            self.signature=self.fingerprint()
            self.lock=Lock()
        except RerankerUnavailable:raise
        except Exception as exc:raise RerankerUnavailable('Local reranker unavailable: '+type(exc).__name__) from exc

    def fingerprint(self):
        return tuple((name,p.stat().st_dev,p.stat().st_ino,p.stat().st_size,p.stat().st_mtime_ns) for name in sorted(self.manifest.files) for p in [self.folder/name])

    def offsets(self,text):
        return self.tokenizer.encode(text,add_special_tokens=False).offsets

    def pair_tokens(self,query,passage):
        return len(self.tokenizer.encode(query,passage,add_special_tokens=True).ids)

    def score(self,pairs,*,deadline):
        if not self.lock.acquire(timeout=max(0,deadline-monotonic())):raise RerankerUnavailable('Local scorer busy within its finite allowance')
        try:
            if monotonic()>=deadline:raise RerankerUnavailable('Local scoring deadline exhausted')
            if (not isinstance(pairs,(list,tuple)) or not 1<=len(pairs)<=8
                or any(not isinstance(p,(list,tuple)) or len(p)!=2 or any(not isinstance(x,str) for x in p) for p in pairs)
                or any(len(q.encode())+len(p.encode())>16384 for q,p in pairs)):
                raise RerankerUnavailable('Scoring batch or pair exceeds its finite allowance')
            expected=[self.tokenizer.encode(q,p,add_special_tokens=True).ids for q,p in pairs]
            actual=self._inference_tokenizer.encode_batch(pairs)
            if any([i for i,m in zip(e.ids,e.attention_mask,strict=True) if m]!=want for e,want in zip(actual,expected,strict=True)):
                raise RerankerUnavailable('Actual scoring input differs from the full reviewed pair')
            if any(len(ids)>self.manifest.model_tokens for ids in expected):raise RerankerUnavailable('Pair exceeds model positions')
            if monotonic()>=deadline:raise RerankerUnavailable('Local pair preflight exhausted its allowance')
            # Inference consumes the very encodings checked above. No third tokenization.
            np=self._np
            inputs={name:np.array([getattr(e,attr) for e in actual],dtype=np.int64) for name,attr in
                (('input_ids','ids'),('attention_mask','attention_mask'),('token_type_ids','type_ids'))}
            if monotonic()>=deadline:raise RerankerUnavailable('Local input assembly exhausted its allowance')
            result=self._session.run([self._output_name],inputs)[0]
            if result.shape!=(len(pairs),1) or result.dtype!=np.float32 or not np.isfinite(result).all():raise RerankerUnavailable('Incomplete or invalid local scoring output')
            return [float(x) for x in result[:,0]]
        except PermissionError:raise
        except RerankerUnavailable:raise
        except Exception as exc:raise RerankerUnavailable('Local scoring failed: '+type(exc).__name__) from exc
        finally:self.lock.release()


def local_reranker(manifest,*,deadline):
    global _INSTANCE
    if monotonic()>=deadline:raise RerankerUnavailable('Local scorer deadline exhausted before initialization')
    if not _LOAD_LOCK.acquire(timeout=max(0,deadline-monotonic())):raise RerankerUnavailable('Local scorer initialization busy')
    try:
        if monotonic()>=deadline:raise RerankerUnavailable('Local scorer deadline exhausted before initialization')
        base=Path(os.getenv('SAQR_RERANKER_ROOT',Path(__file__).parents[4]/'var'/'rerankers')).resolve()
        if _INSTANCE and _INSTANCE.manifest.digest==manifest.digest and _INSTANCE.folder==(base/manifest.id).resolve():
            if _INSTANCE.fingerprint()==_INSTANCE.signature:return _INSTANCE
        _INSTANCE=None
        _INSTANCE=LocalReranker(manifest,deadline=deadline)
        return _INSTANCE
    except (OSError,ImportError) as exc:raise RerankerUnavailable('Reviewed local scorer unavailable') from exc
    finally:_LOAD_LOCK.release()
