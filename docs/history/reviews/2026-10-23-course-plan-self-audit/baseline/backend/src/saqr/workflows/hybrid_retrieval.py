"""Permission-first pool fusion. RRF is fixed arithmetic, never a learned reranker."""
from time import monotonic
from saqr.model_service.embeddings import EncoderUnavailable, LocalEncoder
from saqr.storage.vector_index import VectorIndex, source_id


def reference(source):
    window = source.get('retrieval_passage') or {}
    return {'source_id': source_id(source), 'bm25_rank': source.get('bm25_rank'),
            'cosine_similarity': source.get('cosine_similarity'), 'rrf_score': source.get('rrf_score'),
            'window_start': window.get('start'), 'window_end': window.get('end')}


def fuse(lexical, semantic, *, k=60, limit=8, capture_anchors=False):
    """Collapse to native IDs before ranks; semantic winner supplies its exact source window."""
    candidates = {}; scores = {}
    for channel in (lexical, semantic):
        seen = set()
        for source in channel:
            ident = source_id(source)
            if ident in seen: continue
            seen.add(ident)
            scores[ident] = scores.get(ident, 0) + 1 / (k + len(seen))
            previous=candidates.get(ident,{})
            candidates[ident] = {**previous, **source}
            if capture_anchors:
                anchors=list(previous.get('retrieval_anchors',[]))
                if source.get('retrieval_passage'):anchors.append({**source['retrieval_passage'],'origin':'lexical' if channel is lexical else 'vector'})
                candidates[ident]['retrieval_anchors']=anchors[:2]
            if source.get('bm25_rank') is None and previous.get('bm25_rank') is not None:
                candidates[ident]['bm25_rank']=previous['bm25_rank']
    ordered = sorted(candidates, key=lambda ident: (-scores[ident], ident))
    return [{**candidates[ident], 'rrf_score': scores[ident]} for ident in ordered[:limit]]


class HybridRetrieval:
    def __init__(self, database, control, *, fixture, encoder=None, scope_supported=True, deadline=None):
        self.database = database; self.control = control; self.fixture = fixture
        self.encoder = encoder; self.query_vectors = None; self.query_error = None
        self.scope_supported=scope_supported
        self.deadline = monotonic() + control.query_deadline_ms / 1000
        if deadline is not None:self.deadline = min(self.deadline, deadline)
        self.query_ms = 0; self.query_tokens = 0
        self.query_text=None
        self.reranking_candidates={}
        self.reranking_errors={}

    def _query(self, query):
        if self.query_text is not None and self.query_text!=query:raise EncoderUnavailable('Query changed inside one retrieval action')
        if self.query_error: raise EncoderUnavailable(self.query_error)
        if monotonic()>self.deadline:raise EncoderUnavailable('Local query time allowance exhausted before encoding')
        if self.query_vectors is None:
            begin = monotonic()
            try:
                self.encoder = self.encoder or LocalEncoder(self.control.manifest)
                if self.encoder.manifest.digest != self.control.manifest.digest:
                    raise EncoderUnavailable('Query encoder differs from the immutable cache manifest')
                if self.encoder.manifest.fixture and not self.fixture:
                    raise EncoderUnavailable('Fixture encoder cannot search recorded data')
                windows = self.encoder.windows(query, limit=self.control.query_windows)
                if not windows: raise EncoderUnavailable('Query has no encodable text')
                self.query_vectors = self.encoder.embed(windows)
                self.query_text=query
                self.query_tokens = sum(w['tokens'] for w in windows)
                self.query_ms = round((monotonic()-begin)*1000, 3)
                if monotonic() > self.deadline: raise EncoderUnavailable('Query encoder exceeded its finite time allowance')
            except PermissionError:raise
            except (EncoderUnavailable, ImportError, OSError, RuntimeError) as exc:
                self.query_error = str(exc); raise EncoderUnavailable(self.query_error) from exc
        return self.query_vectors

    def pool(self, pool, query, lexical, inventory):
        control = self.control
        semantic=[];eligible=None
        channel = {'requested_method': control.mode, 'actual_method': 'bm25', 'fallback_reason': '',
                   'lexical': [reference(s) for s in lexical[:control.candidate_depth]],
                   'vector': [], 'fused': [], 'coverage': {}, 'query_ms': 0, 'query_tokens': 0,
                   'context_policy': 'legacy' if control.mode == 'hybrid_shadow' else control.context_policy,
                   'cost': 'Local CPU/storage; no supplier search or language-model call. Infrastructure cost unpriced.'}
        if control.mode == 'bm25':
            selected = lexical[:8]
        elif not self.scope_supported:
            selected=lexical[:8];channel['fallback_reason']='Local encoder experiment is outside the reviewed English pilot scope'
        elif control.mode == 'hybrid' and not self.fixture and not control.recorded_data_approval:
            selected = lexical[:8]; channel['fallback_reason'] = 'Recorded-data promotion is not approved; hybrid remains an offline fixture experiment'
        else:
            try:
                eligible = inventory()
                allowed={source_id(s) for s in eligible}
                if any(source_id(s) not in allowed for s in lexical):
                    raise PermissionError('Lexical and vector source eligibility changed; review the permitted search')
                if eligible:
                    vectors = self._query(query)
                    semantic, coverage = VectorIndex(self.database).rank(pool, eligible, vectors, self.encoder, control, deadline=self.deadline)
                else:
                    semantic, coverage = [], {'eligible_sources': 0, 'windows': 0, 'scoring_ms': 0}
                fused = fuse(lexical, semantic, k=control.rrf_k, limit=40)
                channel.update(vector=[reference(s) for s in semantic], fused=[reference(s) for s in fused],
                               coverage=coverage, query_ms=self.query_ms, query_tokens=self.query_tokens)
                if control.mode == 'hybrid_shadow':
                    selected = lexical[:8]; channel['actual_method'] = 'bm25_shadow'
                else:
                    selected = fused[:8]; channel['actual_method'] = 'hybrid'
                    channel['context_policy'] = 'retrieval_windows'
            except PermissionError:raise
            except (EncoderUnavailable, ImportError, OSError, RuntimeError) as exc:
                selected = lexical[:8]; channel['fallback_reason'] = str(exc)
        if control.reranking.mode!='off' and self.scope_supported and not channel['fallback_reason']:
            from saqr.workflows.reranking import source_candidates,RerankerUnavailable
            try:
                if eligible is None:eligible=inventory()
                self.reranking_candidates[pool]=source_candidates(lexical,semantic if channel['actual_method']=='hybrid' else [],eligible)
            except PermissionError:raise
            except (RerankerUnavailable,EncoderUnavailable,ImportError,OSError,RuntimeError) as exc:
                self.reranking_errors[pool]=str(exc)[:800]
        for source in selected:
            source['retrieval_method'] = channel['actual_method']
        return selected, channel

    def rerank_pools(self,query,pools,*,work=None,scorer=None):
        if self.control.reranking.mode=='off':return pools
        from saqr.workflows.reranking import RerankingSession
        stage=RerankingSession(self.control.reranking,deadline=self.deadline,scorer=scorer,work=work)
        count=sum(bool(self.reranking_candidates.get(pool)) for pool,_,channel in pools if channel)
        result=[]
        quotas=None
        if len(pools)==3:
            sizes={p:min(20,len(self.reranking_candidates.get(p,[]))) for p,_,_ in pools}
            quotas={p:min(sizes[p],10 if p=='saved_case' else 15) for p in sizes}
            while sum(quotas.values())<40:
                changed=False
                for p in sizes:
                    if quotas[p]<sizes[p] and sum(quotas.values())<40:quotas[p]+=1;changed=True
                if not changed:break
        for pool,original,channel in pools:
            if channel is None:result.append((pool,original,channel));continue
            selected,receipt=stage.run(query,self.reranking_candidates.get(pool,[])[:quotas[pool]] if quotas is not None else self.reranking_candidates.get(pool,[]),original,pool_count=count,
                fixture=self.fixture,scope_supported=self.scope_supported,blocked_reason=channel['fallback_reason'] or self.reranking_errors.get(pool,''))
            if pool in self.reranking_errors:receipt['actual_stage']='fallback'
            if quotas is not None:
                channel['coverage']['ranking_policy']='three-pool-bounded-v3'
                channel['coverage']['reranking_admitted_sources']=quotas[pool]
                channel['coverage']['reranking_available_sources']=len(self.reranking_candidates.get(pool,[]))
                receipt['candidate_cutoff']=len(self.reranking_candidates.get(pool,[]))>quotas[pool]
            channel['reranking']=receipt
            if receipt['actual_stage']=='applied':channel['context_policy']='retrieval_windows'
            result.append((pool,selected,channel))
        return result
