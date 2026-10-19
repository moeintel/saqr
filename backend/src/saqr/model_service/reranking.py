"""One reviewed local CPU scorer. No downloads, query cache or implicit truncation."""
from pathlib import Path
from importlib.metadata import version
from threading import Lock
from time import monotonic
import hashlib
import math
import os


class RerankerUnavailable(ValueError):
    pass


_LOAD_LOCK=Lock()
_INSTANCE=None


class LocalReranker:
    def __init__(self, manifest, root=None):
        self.manifest=manifest
        if manifest.fixture:raise RerankerUnavailable('Fixture scorers require explicit injection')
        base=Path(root or os.getenv('SAQR_RERANKER_ROOT',Path(__file__).parents[4]/'var'/'rerankers')).resolve()
        self.folder=(base/manifest.id).resolve()
        if self.folder.parent!=base:raise RerankerUnavailable('Invalid local reranker directory')
        try:
            for name,expected in manifest.files.items():
                path=(self.folder/name).resolve()
                if not path.is_relative_to(self.folder) or not path.is_file():raise RerankerUnavailable('Reviewed reranker artifact is missing or changed')
                with path.open('rb') as stream:
                    if hashlib.file_digest(stream,'sha256').hexdigest()!=expected:raise RerankerUnavailable('Reviewed reranker artifact is missing or changed')
            for package,expected in manifest.runtime_versions.items():
                if version(package)!=expected:raise RerankerUnavailable('Reranker dependency version changed')
            from tokenizers import Tokenizer
            from fastembed.rerank.cross_encoder import TextCrossEncoder
            self.tokenizer=Tokenizer.from_file(str(self.folder/'tokenizer.json'))
            self.tokenizer.no_truncation();self.tokenizer.no_padding()
            self._model=TextCrossEncoder(manifest.model,specific_model_path=str(self.folder),local_files_only=True,threads=2,providers=['CPUExecutionProvider'])
            actual=self._model.model.tokenizer
            actual.no_truncation()
            actual.enable_padding(pad_id=self.tokenizer.token_to_id('[PAD]'),pad_token='[PAD]')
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
            expected=[self.tokenizer.encode(q,p,add_special_tokens=True).ids for q,p in pairs]
            actual=self._model.model.tokenizer.encode_batch(pairs)
            if any([i for i,m in zip(e.ids,e.attention_mask,strict=True) if m]!=want for e,want in zip(actual,expected,strict=True)):
                raise RerankerUnavailable('Actual scoring input differs from the full reviewed pair')
            if any(len(ids)>self.manifest.model_tokens for ids in expected):raise RerankerUnavailable('Pair exceeds model positions')
            if monotonic()>=deadline:raise RerankerUnavailable('Local pair preflight exhausted its allowance')
            result=list(self._model.rerank_pairs(pairs,batch_size=8,parallel=None))
            if len(result)!=len(pairs) or any(not math.isfinite(float(x)) for x in result):raise RerankerUnavailable('Incomplete or invalid local scoring output')
            return [float(x) for x in result]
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
        _INSTANCE=LocalReranker(manifest)
        return _INSTANCE
    except (OSError,ImportError) as exc:raise RerankerUnavailable('Reviewed local scorer unavailable') from exc
    finally:_LOAD_LOCK.release()
