"""Offline local retrieval controls. Similarity never grants source authority."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator, model_serializer
import hashlib
import json


class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid')


class EmbeddingManifest(Strict):
    id: str = Field(pattern=r'^[a-z0-9][a-z0-9_-]{2,79}$')
    model: Literal['sentence-transformers/all-MiniLM-L6-v2'] = 'sentence-transformers/all-MiniLM-L6-v2'
    repository: Literal['Qdrant/all-MiniLM-L6-v2-onnx'] = 'Qdrant/all-MiniLM-L6-v2-onnx'
    revision: str = Field(pattern=r'^[a-f0-9]{40}$')
    licence: Literal['Apache-2.0'] = 'Apache-2.0'
    files: dict[str,str]
    runtime_versions: dict[str,str] = Field(default_factory=dict)
    dimensions: Literal[384] = 384
    dtype: Literal['float32-le'] = 'float32-le'
    pooling: Literal['masked_mean_l2'] = 'masked_mean_l2'
    content_tokens: Literal[220] = 220
    overlap_tokens: Literal[32] = 32
    model_tokens: Literal[256] = 256
    projection: Literal['native-research-text-v1'] = 'native-research-text-v1'
    fixture: bool = False

    @field_validator('files')
    @classmethod
    def checked_files(cls,value):
        import re
        required={'model.onnx','tokenizer.json','config.json','tokenizer_config.json','special_tokens_map.json','vocab.txt'}
        if set(value)!=required or any(not re.fullmatch(r'[a-f0-9]{64}',v) for v in value.values()):
            raise ValueError('Supply the exact reviewed encoder file hashes')
        return value

    @model_validator(mode='after')
    def checked_runtime(self):
        required={'fastembed','numpy','onnxruntime','tokenizers'}
        if not self.fixture and (set(self.runtime_versions)!=required or any(not v.strip() for v in self.runtime_versions.values())):
            raise ValueError('Review exact versions for all four local encoder dependencies')
        return self

    @property
    def digest(self):
        return hashlib.sha256(json.dumps(self.model_dump(),sort_keys=True,separators=(',',':')).encode()).hexdigest()


class RerankerManifest(Strict):
    id: str = Field(pattern=r'^[a-z0-9][a-z0-9_-]{2,79}$')
    model: Literal['Xenova/ms-marco-MiniLM-L-6-v2','Xenova/ms-marco-TinyBERT-L-2-v2'] = 'Xenova/ms-marco-MiniLM-L-6-v2'
    repository: Literal['Xenova/ms-marco-MiniLM-L-6-v2','Xenova/ms-marco-TinyBERT-L-2-v2'] = 'Xenova/ms-marco-MiniLM-L-6-v2'
    revision: str = Field(pattern=r'^[a-f0-9]{40}$')
    licence: Literal['Apache-2.0'] = 'Apache-2.0'
    files: dict[str,str]
    runtime_versions: dict[str,str]
    model_tokens: Literal[512] = 512
    score: Literal['raw_logit'] = 'raw_logit'
    fixture: bool = False

    @model_validator(mode='after')
    def reviewed(self):
        import re
        if self.repository!=self.model:
            raise ValueError('Review matching model and artifact lineage')
        required={'onnx/model.onnx','tokenizer.json','config.json','tokenizer_config.json','special_tokens_map.json','vocab.txt'}
        if set(self.files)!=required or any(not re.fullmatch(r'[a-f0-9]{64}',v) for v in self.files.values()):
            raise ValueError('Supply all six reviewed reranker file hashes')
        if not self.fixture and (set(self.runtime_versions)!={'fastembed','numpy','onnxruntime','tokenizers'} or any(not v.strip() for v in self.runtime_versions.values())):
            raise ValueError('Supply all four reviewed reranker dependency versions')
        return self

    @property
    def digest(self):
        return hashlib.sha256(json.dumps(self.model_dump(),sort_keys=True,separators=(',',':')).encode()).hexdigest()


class RerankingControl(Strict):
    passage_policy: Literal['exact-channel-anchors-v1'] = 'exact-channel-anchors-v1'
    mode: Literal['off','shadow','experiment'] = 'off'
    recorded_data_approval: str | None = Field(default=None,min_length=20,max_length=1000,exclude_if=lambda value:value is None)
    manifest: RerankerManifest | None = None
    candidates_per_pool: Literal[20] = 20
    passages_per_candidate: Literal[2] = 2
    max_pairs_per_action: Literal[80] = 80
    batch_size: Literal[8] = 8
    max_query_tokens: Literal[128] = 128
    max_passage_tokens: Literal[320] = 320
    max_pair_tokens: Literal[512] = 512
    max_pair_bytes: Literal[16384] = 16384
    deadline_ms: Literal[1000] = 1000

    @model_validator(mode='after')
    def configured(self):
        if self.mode!='off' and self.manifest is None:raise ValueError('Review a local reranker manifest first')
        if self.recorded_data_approval is not None:
            if len(self.recorded_data_approval.strip())<20 or self.mode!='experiment' or not self.manifest or self.manifest.fixture:
                raise ValueError('Recorded-data reranking activation needs applied mode, real artifacts and an explicit approval note')
        return self


class RetrievalControl(Strict):
    mode: Literal['bm25','hybrid_shadow','hybrid'] = 'bm25'
    recorded_data_approval: str | None = Field(default=None,min_length=20,max_length=1000,exclude_if=lambda value:value is None)
    manifest: EmbeddingManifest | None = None
    offline_only: Literal[True] = True
    candidate_depth: Literal[20] = 20
    output_per_pool: Literal[8] = 8
    rrf_k: Literal[60] = 60
    context_policy: Literal['legacy','retrieval_windows'] = 'legacy'
    min_similarity: float | None = Field(default=None,ge=-1,le=1,allow_inf_nan=False)
    query_windows: int = Field(default=8,ge=1,le=8)
    query_deadline_ms: int = Field(default=5000,ge=100,le=5000)
    max_vector_windows: int = Field(default=100000,ge=1,le=100000)
    max_vector_bytes: int = Field(default=536870912,ge=1536,le=536870912)
    reranking: RerankingControl = Field(default_factory=RerankingControl)

    @model_validator(mode='after')
    def configured(self):
        if self.mode!='bm25' and self.manifest is None:raise ValueError('Review a local encoder manifest first')
        if self.mode=='hybrid' and self.min_similarity is None:raise ValueError('Hybrid requires a reviewed development-calibrated similarity floor')
        if self.mode=='hybrid_shadow' and self.reranking.mode=='experiment':raise ValueError('Hybrid shadow cannot apply reranked output')
        if self.recorded_data_approval is not None:
            if len(self.recorded_data_approval.strip())<20 or self.mode!='hybrid' or not self.manifest or self.manifest.fixture:
                raise ValueError('Recorded-data hybrid activation needs hybrid mode, real artifacts and an explicit approval note')
        return self


class EmbeddingBuild(Strict):
    @model_serializer(mode='wrap')
    def preserve_legacy(self,handler):
        value=handler(self)
        if self.parent_authorization is None:value.pop('parent_authorization',None)
        if not self.this_case_only:value.pop('this_case_only',None)
        if not self.meaningful_leads:value.pop('meaningful_leads',None)
        return value

    expected_config_id: str = Field(min_length=1,max_length=160)
    request_key: str = Field(min_length=3,max_length=160)
    pool: Literal['public_index','internal_directory','saved_case']
    case_id: str | None = Field(default=None,min_length=3,max_length=160)
    parent_authorization: str | None = Field(default=None,pattern=r'^[a-f0-9]{64}$')
    this_case_only: bool = False
    meaningful_leads: bool = False
    category: str = Field(default='Marketing & Media',min_length=2,max_length=120)
    area: str = Field(default='Dubai',min_length=2,max_length=160)
    language: Literal['en'] = 'en'
    fixture: bool = False
    max_sources: int = Field(default=5000,ge=1,le=5000)
    max_windows: int = Field(default=10000,ge=1,le=100000)
    batch_size: int = Field(default=16,ge=1,le=16)
    seconds: int = Field(default=300,ge=1,le=1800)


class EmbeddingBuildControl(Strict):
    action: Literal['pause','resume','stop']
