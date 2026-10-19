"""One reviewed local encoder; lazy optional imports, no runtime provisioning."""
from pathlib import Path
import hashlib
import math
import os
import struct
from importlib.metadata import version
from saqr.contracts.retrieval import EmbeddingManifest


class EncoderUnavailable(ValueError):
    pass


def vector_bytes(value,dimensions=384):
    values=list(value)
    if len(values)!=dimensions or any(not math.isfinite(float(v)) for v in values):raise EncoderUnavailable('Invalid encoder vector')
    norm=math.sqrt(sum(float(v)**2 for v in values))
    if not 0.999 <= norm <= 1.001:raise EncoderUnavailable('Encoder vector must be normalized and nonzero')
    return struct.pack('<'+str(dimensions)+'f',*values)


class LocalEncoder:
    """Only explicit build/query work initializes this object, never health/startup."""
    def __init__(self,manifest: EmbeddingManifest,root=None):
        self.manifest=manifest
        if manifest.fixture:raise EncoderUnavailable('Fixture encoders require explicit injection')
        base=Path(root or os.getenv('SAQR_EMBEDDING_ROOT',Path(__file__).parents[4]/'var'/'models')).resolve()
        folder=(base/manifest.id).resolve()
        if folder.parent!=base:raise EncoderUnavailable('Invalid encoder directory')
        try:
            for name,expected in manifest.files.items():
                path=folder/name
                if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:raise EncoderUnavailable('Local encoder artifact is missing or changed')
            for package,expected in manifest.runtime_versions.items():
                if version(package)!=expected:raise EncoderUnavailable('Encoder dependency version changed: '+package)
            from tokenizers import Tokenizer
            from fastembed import TextEmbedding
            self.tokenizer=Tokenizer.from_file(str(folder/'tokenizer.json'))
            self.tokenizer.no_truncation();self.tokenizer.no_padding()
            self._model=TextEmbedding(manifest.model,specific_model_path=str(folder),local_files_only=True,threads=2)
        except EncoderUnavailable:raise
        except (ImportError,OSError,ValueError,RuntimeError) as exc:raise EncoderUnavailable('Reviewed local encoder unavailable: '+type(exc).__name__) from exc

    def windows(self,text,limit=100000):
        encoded=self.tokenizer.encode(text,add_special_tokens=False)
        offsets=encoded.offsets
        if not offsets:return []
        result=[];step=self.manifest.content_tokens-self.manifest.overlap_tokens
        for start in range(0,len(offsets),step):
            end=min(len(offsets),start+self.manifest.content_tokens)
            a,b=offsets[start][0],offsets[end-1][1];piece=text[a:b]
            count=len(self.tokenizer.encode(piece,add_special_tokens=True).ids)
            if not piece or count>self.manifest.model_tokens:raise EncoderUnavailable('Exact source window exceeds the reviewed tokenizer bound')
            result.append({'start':a,'end':b,'text':piece,'tokens':count,'hash':hashlib.sha256((str(a)+':'+str(b)+':'+piece).encode()).hexdigest()})
            if len(result)>limit:raise EncoderUnavailable('Encoder window limit exceeded; no text was silently truncated')
            if end==len(offsets):break
        return result

    def embed(self,windows):
        try:
            values=list(self._model.embed([w['text'] for w in windows],batch_size=16,parallel=None))
            if len(values)!=len(windows):raise EncoderUnavailable('Incomplete encoder batch')
            for value in values:vector_bytes(value,self.manifest.dimensions)
            return values
        except EncoderUnavailable:raise
        except Exception as exc:
            raise EncoderUnavailable('Local inference failed: '+type(exc).__name__) from exc
