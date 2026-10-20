"""Native-preserving frozen offline evaluation. No runtime activation or promotion.

Pass a permitted SQLite snapshot, case/actor and independent label JSON. The source
snapshot is opened read-only and cloned privately; real/fixture classes, native IDs,
ACLs, dates and source policy are never relabelled. Private outputs stay outside Git.
"""
import argparse
from contextlib import closing
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import tempfile
from time import monotonic
from unittest.mock import patch
from saqr.contracts.retrieval import RerankerManifest,RerankingControl,RetrievalControl
from saqr.model_service.reranking import local_reranker,RerankerUnavailable
from saqr.model_service.embeddings import LocalEncoder
from saqr.storage.database import Database
from saqr.storage.directory import InternalDirectory
from saqr.storage.repository import CaseRepository
from saqr.storage.supplier_index import SupplierIndex
from saqr.storage.vector_index import VectorIndex,source_id,digest
from saqr.integrations.search.owned_index import SupplierIndexAdapter
from saqr.workflows.reranking import RerankingSession,prepare,source_candidates,window
from saqr.workflows.research_retrieval import select_passages
from hybrid_search import metrics,clustered_interval

POOLS=('internal_directory','public_index')


def implementation_digest():
    root=Path(__file__).parents[2]
    paths=['evaluations/research/reranking.py','evaluations/research/hybrid_search.py',
        *['backend/src/saqr/'+p for p in ('contracts/retrieval.py','workflows/reranking.py',
        'model_service/reranking.py','workflows/hybrid_retrieval.py','workflows/research_retrieval.py',
        'workflows/research_order.py','workflows/market_research.py','integrations/search/owned_index.py',
        'storage/database.py','storage/directory.py','storage/supplier_index.py','storage/vector_index.py')]]
    return digest({p:sha256((root/p).read_bytes()).hexdigest() for p in paths})


def validate(data):
    if data.get('schema_version')!='native-reranking-v1' or not data.get('reuse_basis','').strip():raise ValueError('Supply a permitted native-reranking-v1 label snapshot')
    if data.get('primary_base') not in {'bm25','hybrid'}:raise ValueError('Freeze one primary base using development data')
    if data.get('split') not in {'dev','test'}:raise ValueError('Declare dev or test')
    if not 1<=len(data['queries'])<=200:raise ValueError('Use finite query labels')
    registries=[{}, {}, {}];ids=set()
    for q in data['queries']:
        if q['split'] not in {'dev','test'} or not 1<=len(q['text'])<=2000:raise ValueError('Use bounded native queries and grouped splits')
        if q['id'] in ids:raise ValueError('Duplicate query ID')
        ids.add(q['id'])
        for key,registry in zip((q['family_id'],q['near_duplicate_group'],' '.join(q['text'].casefold().split())),registries,strict=True):
            if not key or key in registry and registry[key]!=q['split']:raise ValueError('Family or exact-query split leakage')
            registry[key]=q['split']
        if set(q['judgments'])!=set(POOLS):raise ValueError('Judge both pools, including explicitly empty pools')
        for grades in q['judgments'].values():
            if any(type(g) is not int or not 0<=g<=3 for g in grades.values()):raise ValueError('Use independent 0..3 supplier grades')
    return digest({k:v for k,v in data.items() if k!='split'})


class FrozenWork:
    """Evaluation receipts are in memory; the disposable snapshot is never activated."""
    def __init__(self,db,actor,case_id):
        self.db=db;self.actor=actor;self.case_id=case_id;self.expected=self.binding();self.known=0;self.uncertain=0;self.tokens=0;self.batches=[]
    def binding(self):
        with closing(self.db.connect(timeout=.05)) as c:
            return [tuple(r) for r in c.execute('SELECT pool,revision FROM research_corpus_revisions ORDER BY pool')]
    def guard(self,*,deadline=None,candidates=()):
        timeout=min(.05,max(0,deadline-monotonic())) if deadline is not None else .05
        try:
            # Do not reuse the candidate snapshot for the final access/date check.
            with self.db.read_snapshot(fresh=True,timeout=timeout) as c:
                current=[tuple(r) for r in c.execute('SELECT pool,revision FROM research_corpus_revisions ORDER BY pool')]
                if current!=self.expected:raise PermissionError('Frozen native inputs/access changed')
                directory=InternalDirectory(self.db,self.actor)
                if self.case_id not in directory._case_ids(self.actor,operate=True):raise PermissionError('Frozen actor cannot operate this case')
                private=[s for s in candidates if s.get('directory_record_id')]
                if private:
                    records,_,refs=directory._all();retired=directory._superseded_ids()
                    if any(s['directory_record_id'] not in records or not directory._eligible(s['directory_record_id'],records,refs,retired=retired) for s in private):
                        raise PermissionError('Frozen native candidate eligibility expired')
        except sqlite3.OperationalError as exc:
            if (exc.sqlite_errorcode & 255) not in {sqlite3.SQLITE_BUSY,sqlite3.SQLITE_LOCKED}:raise
            raise RerankerUnavailable('Frozen local scoring database busy within its finite allowance') from exc
    def checkpoint(self,event,*,count=0,tokens=0,deadline=None,**kw):
        if event=='before':
            self.guard(deadline=deadline)
            if self.uncertain or self.known+count>80:raise ValueError('Frozen pair allowance exhausted or uncertain')
            self.uncertain+=count;self.batches.append({'pairs':count,'tokens':tokens,'state':'reserved'})
        elif event=='after':self.uncertain-=count;self.known+=count;self.tokens+=tokens;self.batches[-1]['state']='known'
        else:self.batches[-1]['state']='uncertain'


def delivered(db,case_id,rankings,query):
    private,public=(rankings[p] for p in POOLS)
    sources=private[:max(3,6-len(public))];sources+=public[:6-len(sources)]
    sources=[{**s,'id':source_id(s),'retrieval_action_id':'offline'} for s in sources]
    return sources,select_passages(db,case_id,sources,query,retrieval_action_id='offline')


def prepared_base(query,candidates,scorer,control):
    _,owners,windows=prepare(query,candidates,scorer,control);out=[]
    for i,s in enumerate(candidates[:20]):
        options=[w for owner,w in zip(owners,windows,strict=True) if owner==i]
        w=next((w for w in options if w['origin']=='vector'),options[0]);item=deepcopy(s)
        item['retrieval_passage']={k:v for k,v in w.items() if k in {'start','end','text','hash','tokens'}};item.pop('retrieval_anchors',None);out.append(item)
    return out


def replay_ranked(candidates,receipt,*,limit=8):
    by_id={source_id(s):s for s in candidates};out=[]
    for ranked in receipt['ranked']:
        s=deepcopy(by_id[ranked['source_id']]);a,b=ranked['window_start'],ranked['window_end'];w=window(s['text'],a,b)
        if w['hash']!=ranked['window_hash']:raise ValueError('Frozen winning text changed')
        s['retrieval_passage']=w;s.pop('retrieval_anchors',None);out.append(s)
    return out[:limit]


def evaluate(snapshot,labels,manifest,*,case_id,actor,scorer=None,embedding_manifest=None,encoder=None,floor=None,calibration=None):
    label_hash=validate(labels);snapshot=Path(snapshot).resolve()
    if Path(str(snapshot)+'-wal').exists() and Path(str(snapshot)+'-wal').stat().st_size:raise ValueError('Provide a checkpointed frozen SQLite backup, not an active WAL database')
    def file_hash():
        with snapshot.open('rb') as f:return __import__('hashlib').file_digest(f,'sha256').hexdigest()
    original_hash=file_hash()
    manifest=RerankerManifest.model_validate(manifest)
    protocol={'implementation_digest':implementation_digest(),'manifest_digest':manifest.digest,'embedding_manifest':digest(embedding_manifest) if embedding_manifest else None,'floor':floor,'policy':'exact-channel-anchors-v1','limits':RerankingControl(mode='shadow',manifest=manifest).model_dump(exclude={'manifest'})}
    if labels['split']=='test':
        if not calibration or calibration['label_snapshot_hash']!=label_hash or calibration['snapshot_hash']!=original_hash or calibration['manifest_digest']!=manifest.digest or calibration['primary_base']!=labels['primary_base'] or calibration.get('scoring_protocol')!=protocol:
            raise ValueError('Freeze the development protocol before held-out evaluation')
    rows=[];unavailable={};receipts=[];ceilings=[]
    with tempfile.TemporaryDirectory(prefix='saqr-native-rerank-') as folder,patch('socket.socket.connect',side_effect=AssertionError('Offline evaluation cannot connect')):
        target=Path(folder)/'frozen.db'
        with closing(sqlite3.connect(snapshot.as_uri()+'?mode=ro',uri=True)) as src,closing(sqlite3.connect(target)) as dest:src.backup(dest)
        db=Database(target);repo=CaseRepository(db);case=repo.require_case(case_id);directory=InternalDirectory(db,actor)
        if case['status']=='stopped' or case_id not in directory._case_ids(actor,operate=True):raise PermissionError('Use an active permitted frozen case')
        index=SupplierIndex(db);_,scope=index.configuration();fixture=case['data_label']=='development_fixture'
        if (scope.category,scope.area,scope.language)!=('Marketing & Media','Dubai','en'):raise ValueError('Frozen scope is outside the reviewed English pilot')
        scorer=scorer or local_reranker(manifest,deadline=monotonic()+5)
        adapter=SupplierIndexAdapter(db,fixture=fixture)
        inventory={
            'internal_directory':lambda:directory.research_inventory(case_id=case_id,fixture=fixture,category=scope.category,area=scope.area),
            'public_index':lambda:adapter.inventory()}
        control=RerankingControl(mode='shadow',manifest=manifest)
        vector_control=RetrievalControl(mode='hybrid_shadow',manifest=embedding_manifest,min_similarity=floor) if embedding_manifest else None
        if embedding_manifest:encoder=encoder or LocalEncoder(vector_control.manifest)
        for q in labels['queries']:
            if q['split']!=labels['split']:continue
            query_unavailable={}
            ranking={m:{} for m in ('A_current_bm25','B_bm25_common','C_bm25_reranked','D_hybrid_common','E_hybrid_reranked')}
            eligible={};candidates_by_base={base:{} for base in ('bm25','hybrid')}
            for pool in POOLS:
                items=inventory[pool]();eligible[pool]={labels['sources'][source_id(s)]['supplier_id'] for s in items}
                lex=directory.research_sources(case_id,q['text'],category=scope.category,area=scope.area,limit=20) if pool=='internal_directory' else adapter.sources(index.search(q['text'],category=scope.category,area=scope.area,language=scope.language,fixture=fixture,limit=20))
                ranking['A_current_bm25'][pool]=lex[:8] if pool=='internal_directory' else adapter.sources(index.search(q['text'],category=scope.category,area=scope.area,language=scope.language,fixture=fixture,limit=8),full_text=False)
                candidates_by_base['bm25'][pool]=source_candidates(lex,[],items)
                try:
                    if not vector_control:raise ValueError('No reviewed frozen embedding manifest/cache supplied')
                    vectors=encoder.embed(encoder.windows(q['text'],limit=8)) if items else []
                    semantic,_=VectorIndex(db).rank(pool,items,vectors,encoder,vector_control,deadline=monotonic()+5) if items else ([],{})
                    candidates_by_base['hybrid'][pool]=source_candidates(lex,semantic,items)
                except (ValueError,ImportError,OSError,RuntimeError) as exc:
                    query_unavailable[pool]='Hybrid unavailable: '+type(exc).__name__
                    unavailable[q['id']]=query_unavailable
            for base,left,right in (('bm25','B_bm25_common','C_bm25_reranked'),('hybrid','D_hybrid_common','E_hybrid_reranked')):
                if base=='hybrid' and query_unavailable:continue
                work=FrozenWork(db,actor,case_id);session=RerankingSession(control,deadline=monotonic()+5,scorer=scorer,work=work)
                count=sum(bool(candidates_by_base[base][p]) for p in POOLS)
                for pool in POOLS:
                    candidates=candidates_by_base[base][pool]
                    try:ranking[left][pool]=prepared_base(q['text'],candidates,scorer,control)[:8]
                    except RerankerUnavailable:ranking[left][pool]=candidates[:8]
                    positives={s for s,g in q['judgments'][pool].items() if g>0}&eligible[pool]
                    ceilings.append({'query_id':q['id'],'pool':pool,'base':base,'candidate_count':len(candidates),'recall_at_20':len({labels['sources'][source_id(s)]['supplier_id'] for s in candidates[:20]}&positives)/len(positives) if positives else None,'recall_at_upstream_40':len({labels['sources'][source_id(s)]['supplier_id'] for s in candidates[:40]}&positives)/len(positives) if positives else None})
                    _,receipt=session.run(q['text'],candidates,ranking[left][pool],pool_count=count,fixture=fixture)
                    ranking[right][pool]=replay_ranked(candidates,receipt) if receipt['actual_stage']=='shadow' else ranking[left][pool]
                    receipts.append({'query_id':q['id'],'base':base,'pool':pool,'receipt':receipt})
                    if labels['split']=='dev' and base==labels['primary_base']:
                        # Same scores/candidates; isolate ordering from winning-passage changes.
                        prepared=prepared_base(q['text'],candidates,scorer,control) if receipt['actual_stage']=='shadow' else ranking[left][pool]
                        originals={source_id(s):s for s in prepared}
                        ranking.setdefault('F_dev_order_only',{})[pool]=[originals[source_id(s)] for s in ranking[right][pool]]
                        winners={source_id(s):s for s in replay_ranked(candidates,receipt,limit=20)} if receipt['actual_stage']=='shadow' else originals
                        ranking.setdefault('G_dev_passage_only',{})[pool]=[winners[source_id(s)] for s in prepared[:8]]
            for method,pools in ranking.items():
                if set(pools)!=set(POOLS):continue
                # Reference A deliberately uses its legacy passage delivery.
                if method=='A_current_bm25':
                    private,public=(pools[p] for p in POOLS);sources=private[:max(3,6-len(public))]+public[:6-len(private[:max(3,6-len(public))])]
                    context=select_passages(db,case_id,[{**s,'id':source_id(s)} for s in sources],q['text'])
                else:sources,context=delivered(db,case_id,pools,q['text'])
                evidence=q.get('evidence',[]);found=sum(any(source_id(s)==e['source_id'] and e['passage'] in s['text'] for s in context) for e in evidence)
                rows.append({'query_id':q['id'],'family_id':q['family_id'],'method':method,'pools':{pool:metrics(pools[pool],q['judgments'][pool],labels['sources'],eligible[pool]) for pool in POOLS},'context_evidence_recall':found/len(evidence) if evidence else None,'tool_native_ids':[source_id(s) for s in sources],'context_native_ids':[source_id(s) for s in context]})
        original_classes={case_id:case['data_label']}
    assert file_hash()==original_hash,'Original snapshot changed'
    differences={};baseline='B_bm25_common' if labels['primary_base']=='bm25' else 'D_hybrid_common';challenger='C_bm25_reranked' if labels['primary_base']=='bm25' else 'E_hybrid_reranked'
    for row in rows:
        if row['method']!=challenger:continue
        other=next(x for x in rows if x['query_id']==row['query_id'] and x['method']==baseline)
        values=[row['pools'][p]['ndcg_at_8']-other['pools'][p]['ndcg_at_8'] for p in POOLS if row['pools'][p]['ndcg_at_8'] is not None and other['pools'][p]['ndcg_at_8'] is not None]
        if values:differences.setdefault(row['family_id'],[]).append(sum(values)/len(values))
    return {'schema_version':'native-reranking-report-v1','scoring_protocol':protocol,'snapshot_hash':original_hash,'label_snapshot_hash':label_hash,'manifest_digest':manifest.digest,'primary_base':labels['primary_base'],'split':labels['split'],'rows':rows,'candidate_ceilings':ceilings,'receipts':receipts,'assessment':assess(labels,rows,receipts,unavailable),'primary_family_interval':clustered_interval(differences),'unavailable':unavailable,'independent_labels_verified':False,'native_classes_preserved':original_classes,'runtime_database_modified':False,'original_snapshot_unchanged':True,'network_calls':0,'language_model_calls':0,'promoted':False,'total_cost_aed':None,'limitations':['Independent labels, per-pool non-inferiority, critical evidence challenges and target latency/cost must be reviewed separately.','Incomplete judgments remain unknown; missing hybrid cache is not a successful hybrid arm.','Case/source dates, native IDs and real/fixture classes are retained; no production activation or relabelled live data.']}


def assess(labels,rows,receipts,unavailable):
    from statistics import mean
    base='B_bm25_common' if labels['primary_base']=='bm25' else 'D_hybrid_common'
    candidate='C_bm25_reranked' if labels['primary_base']=='bm25' else 'E_hybrid_reranked'
    lookup={(r['query_id'],r['method']):r for r in rows};stats={};gaps=[];macro={}
    expected=[q for q in labels['queries'] if q['split']==labels['split']]
    for pool in POOLS:
        stats[pool]={}
        for metric in ('ndcg_at_8','supplier_recall_at_8','supplier_precision_at_8'):
            families={}
            for q in expected:
                a=lookup.get((q['id'],base));b=lookup.get((q['id'],candidate))
                if not a or not b:continue
                x,y=a['pools'][pool][metric],b['pools'][pool][metric]
                if x is None or y is None:continue
                families.setdefault(q['family_id'],[]).append(y-x)
            interval=clustered_interval(families);delta=mean(mean(v) for v in families.values()) if families else None
            stats[pool][metric]={'family_macro_delta':delta,'paired_family_interval_95':interval,'families':len(families)}
            if not families:gaps.append(pool+' '+metric+' is unjudged or unavailable')
            elif metric=='ndcg_at_8' and delta<0:gaps.append(pool+' ranking regression')
            elif metric!='ndcg_at_8' and (not interval or interval[0]<-.01):gaps.append(pool+' non-inferiority is not established for '+metric)
    for q in expected:
        a=lookup.get((q['id'],base));b=lookup.get((q['id'],candidate))
        if not a or not b:gaps.append('Primary comparison unavailable for '+q['id']);continue
        d=[]
        for pool in POOLS:
            for item in (a,b):
                if item['pools'][pool]['unjudged_suppliers']:gaps.append('Unjudged top-eight suppliers remain')
            x,y=a['pools'][pool]['ndcg_at_8'],b['pools'][pool]['ndcg_at_8']
            if x is not None and y is not None:d.append(y-x)
        if d:macro.setdefault(q['family_id'],[]).append(mean(d))
        if a['context_evidence_recall'] is None or b['context_evidence_recall'] is None:gaps.append('Exact evidence judgments missing')
        elif b['context_evidence_recall']<a['context_evidence_recall']:gaps.append('Exact context evidence regression for '+q['id'])
    interval=clustered_interval(macro);delta=mean(mean(v) for v in macro.values()) if macro else None
    if delta is None or delta<.03 or not interval or interval[0]<=0:gaps.append('Primary ranking improvement/confidence gate not met')
    if len({q['family_id'] for q in labels['queries'] if q['split']=='dev'})<20:gaps.append('Need 20 independent development families')
    if len({q['family_id'] for q in expected})<30 or labels['split']!='test':gaps.append('Need 30 independently judged held-out families')
    if len({s['supplier_id'] for s in labels['sources'].values()})<100:gaps.append('Supplier-label target not met')
    provenance=labels.get('label_provenance',{})
    if not provenance.get('independent') or not provenance.get('blinded'):gaps.append('Independent blinded judgment provenance missing')
    gaps+=['Human judgment provenance requires independent review; declared metadata alone is not verification','Target runtime latency/full costs and critical evidence/access challenges require separate evidence']
    if unavailable:gaps.append('Hybrid comparison has unavailable query/pool inputs')
    return {'primary_base':labels['primary_base'],'primary_macro_ndcg_delta':delta,'primary_interval_95':interval,'per_pool':stats,'reranking_fallbacks':sum(r['receipt']['actual_stage']=='fallback' for r in receipts),'gaps':sorted(set(gaps)),'promoted':False}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--snapshot',type=Path,required=True);p.add_argument('--labels',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--case-id',required=True);p.add_argument('--actor',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--calibrate',action='store_true');p.add_argument('--calibration',type=Path);p.add_argument('--embedding-manifest',type=Path);p.add_argument('--floor',type=float);a=p.parse_args()
    data=json.loads(a.labels.read_text());raw=json.loads(a.manifest.read_text());m=raw.get('manifest',raw.get('reranking',{}).get('manifest',raw));em=json.loads(a.embedding_manifest.read_text()) if a.embedding_manifest else None
    report=evaluate(a.snapshot,data,m,case_id=a.case_id,actor=a.actor,embedding_manifest=em.get('manifest',em) if em else None,floor=a.floor,calibration=json.loads(a.calibration.read_text()) if a.calibration else None)
    public_fixture_report=data.get('label_provenance',{}).get('synthetic',False) and set(report['native_classes_preserved'].values())=={'development_fixture'}
    if a.calibrate:
        if data['split']!='dev':p.error('Freeze calibration on development data only')
        report={k:report[k] for k in ('snapshot_hash','label_snapshot_hash','manifest_digest','primary_base','scoring_protocol')}|{'protocol':'native-reranking-v1','heldout_not_inspected':True}
    repo_root=Path(__file__).parents[2].resolve()
    if a.output.resolve().is_relative_to(repo_root) and not public_fixture_report:p.error('Real/private evaluation outputs must stay outside Git')
    a.output.write_text(json.dumps(report,indent=2)+'\n')
