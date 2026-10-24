"""Matched offline retrieval experiment; no promotion or live actions.

Uses actual native SQLite indexes, cache builds, cosine/RRF and passage delivery.
A frozen calibration must name this corpus, encoder and development families.
Unjudged results are not treated as irrelevant. Independent labels remain external.
"""
import argparse
from collections import defaultdict
from contextlib import ExitStack
from itertools import count
import hashlib
import json
import math
from pathlib import Path
import platform
import random
import resource
import statistics
import tempfile
from time import perf_counter
from unittest.mock import patch
from urllib.parse import urlsplit
from saqr.contracts.retrieval import EmbeddingManifest, RetrievalControl
from saqr.controls.access import AccessService
from saqr.controls.settings import SettingsService
from saqr.integrations.search.owned_index import SupplierIndexAdapter
from saqr.model_service.embeddings import LocalEncoder
from saqr.storage.database import Database, json_text, read_json
from saqr.storage.directory import InternalDirectory
from saqr.storage.repository import CaseRepository
from saqr.storage.supplier_index import SupplierIndex
from saqr.storage.vector_index import VectorIndex, source_id, digest
from saqr.workflows.embedding_build import EmbeddingBuilds
from saqr.workflows.hybrid_retrieval import HybridRetrieval
from saqr.workflows.research_retrieval import select_passages
OWNER='principal_development_owner'
METHODS=('A_bm25_legacy','B_bm25_common','B_window_lexical','C_vector_only','D_hybrid','E_hybrid_legacy_context')
POOLS=('internal_directory','public_index')


def validate(data):
    if data.get('schema_version')!='supplier-hybrid-v1' or not data.get('reuse_basis','').strip():raise ValueError('Use a permitted frozen supplier-hybrid-v1 snapshot')
    queries=data['queries'];sources=data.get('documents',[])+data.get('directory_records',[])
    if not queries or len(queries)>200 or not sources or len(sources)>5000:raise ValueError('Use finite evaluation inputs')
    if len({q['id'] for q in queries})!=len(queries):raise ValueError('Duplicate query IDs')
    if len({s['id'] for s in sources})!=len(sources):raise ValueError('Source IDs must be globally unique')
    groups={};families={};exact_queries={}
    for q in queries:
        if q['split'] not in {'dev','test'} or not q.get('family_id') or not q.get('near_duplicate_group'):raise ValueError('Supply family, duplicate group and grouped split')
        normalized=' '.join(q['text'].casefold().split())
        if normalized in exact_queries and exact_queries[normalized]!=q['split']:raise ValueError('Exact query leakage across development and held-out test')
        exact_queries[normalized]=q['split']
        for key,registry in ((q['family_id'],families),(q['near_duplicate_group'],groups)):
            if key in registry and registry[key]!=q['split']:raise ValueError('Family/near-duplicate leakage across development and held-out test')
            registry[key]=q['split']
        if not q.get('judgments') or set(q['judgments'])!=set(POOLS):raise ValueError('Declare both pools, including empty judged pools')
        for labels in q['judgments'].values():
            if any(not isinstance(g,int) or isinstance(g,bool) or not 0<=g<=3 for g in labels.values()):raise ValueError('Use independent 0..3 supplier relevance grades')
    return digest(data)


def metrics(hits,labels,mapping,eligible_supplier_ids=None):
    ranked=list(dict.fromkeys(mapping[source_id(s)]['supplier_id'] for s in hits))
    unjudged=[s for s in ranked if s not in labels]
    positive={s for s,g in labels.items() if g>0}
    eligible=set(eligible_supplier_ids) if eligible_supplier_ids is not None else {d['supplier_id'] for d in mapping.values()}
    in_collection=positive & eligible
    recall=len(set(ranked)&in_collection)/len(in_collection) if in_collection else None
    precision=sum(labels[s]>0 for s in ranked)/8 if not unjudged else None
    ideal=sorted((grade for supplier,grade in labels.items() if supplier in eligible),reverse=True)[:8]
    idcg=sum((2**g-1)/math.log2(i+2) for i,g in enumerate(ideal))
    dcg=sum((2**labels[s]-1)/math.log2(i+2) for i,s in enumerate(ranked)) if not unjudged else None
    return {'supplier_recall_at_8':recall,'supplier_precision_at_8':precision,
            'ndcg_at_8':dcg/idcg if dcg is not None and idcg else None,'unjudged_suppliers':unjudged,'ranked_suppliers':ranked,'document_cutoff':8,'collection_misses':sorted(positive-eligible),'retrieval_misses':sorted(in_collection-set(ranked)),'recall_within_declared_labelled_pool':len(set(ranked)&positive)/len(positive) if positive else None}


def window_lexical(db,inventory,encoder,query):
    """Evaluation-only equal token-window lexical control; never a runtime search mode."""
    with db.transaction() as c:
        c.execute('CREATE VIRTUAL TABLE IF NOT EXISTS temp.window_control USING fts5(native UNINDEXED, start UNINDEXED, text)')
        c.execute('DELETE FROM temp.window_control')
        c.executemany('INSERT INTO temp.window_control VALUES (?,?,?)',((source_id(s),w['start'],w['text']) for s in inventory for w in encoder.windows(s['text'])))
        import re
        terms=list(dict.fromkeys(re.findall(r'[^\W_]{3,}',query.casefold())))[:32]
        rows=c.execute('SELECT *,bm25(window_control) rank FROM temp.window_control WHERE window_control MATCH ? ORDER BY rank,native,start',(' OR '.join('"'+t+'"' for t in terms),)).fetchall() if terms else []
    by_id={source_id(s):s for s in inventory};hits=[];seen=set()
    for row in rows:
        if row['native'] in seen:continue
        seen.add(row['native']);start=int(row['start'])
        hits.append({**by_id[row['native']],'bm25_rank':row['rank'],'retrieval_passage':{'text':row['text'],'start':start,'end':start+len(row['text'])}})
        if len(hits)==20:break
    return hits


def evaluate(data,manifest,*,floor,split='test',encoder=None):
    corpus_hash=validate(data);manifest=EmbeddingManifest.model_validate(manifest)
    with patch('socket.socket.connect',side_effect=AssertionError('Local encoder cannot connect to a network')):
        encoder=encoder or LocalEncoder(manifest)
    if encoder.manifest.digest!=manifest.digest:raise ValueError('Encoder manifest mismatch')
    timings=[];rows=[];builds=[];sequence=count();mapping={};cold_begin=perf_counter()
    def frozen_id(prefix):return prefix+'_'+hashlib.sha256(f'{corpus_hash}:{next(sequence)}'.encode()).hexdigest()[:24]
    with tempfile.TemporaryDirectory(prefix='saqr-hybrid-eval-') as folder, ExitStack() as stack:
        for module in ('saqr.storage.repository','saqr.storage.supplier_index','saqr.storage.directory','saqr.controls.settings','saqr.workflows.embedding_build'):
            stack.enter_context(patch(module+'.new_id',side_effect=frozen_id))
        stack.enter_context(patch('socket.socket.connect',side_effect=AssertionError('Offline evaluation cannot connect to a network')))
        db=Database(Path(folder)/'evaluation.db');db.migrate();repo=CaseRepository(db)
        AccessService(db).ensure_development_principal();settings=SettingsService(db,{'category':'Marketing & Media','jurisdiction':'Dubai','primary_language':'en'});settings.ensure_initial_config(OWNER)
        config_id=db.fetch_one("SELECT id FROM operating_config_versions WHERE status='active'")['id']
        control=RetrievalControl(mode='hybrid',manifest=manifest,min_similarity=floor,context_policy='retrieval_windows')
        row=db.fetch_one('SELECT config_json FROM operating_config_versions WHERE id=?',(config_id,));config=read_json(row['config_json']);config['retrieval']=control.model_dump()
        db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json_text(config),config_id))
        case_id=repo.create_case(title='Offline retrieval evaluation',description='Permitted disposable snapshot, not a live sourcing case',category='Marketing & Media',jurisdiction='Dubai',language='en',mandate={'allowed_actions':[],'purchase_authority':False},completion={'minimum_comparable_quotes':1},requirements=[],unresolved=[],data_label='development_fixture')
        AccessService(db).grant_case(OWNER,case_id,'owner',granted_by='offline_evaluation')
        index=SupplierIndex(db);directory=InternalDirectory(db,OWNER)
        for i,d in enumerate(data.get('documents',[])):
            ident='eval_'+str(i)
            index.save_profile({'id':ident,'label':'Frozen evaluation source','permission':'permitted','permission_basis':data['reuse_basis'],'kind':'trusted_hub','fixture':True,'seed_urls':[d['url']],'allowed_hosts':[urlsplit(d['url']).hostname]},actor=OWNER)
            native=index.publish(ident,{k:d[k] for k in ('url','title','text','supplier_name','supplier_website','captured_at','checked_at','archived') if k in d})
            mapping[native]=d
        for d in data.get('directory_records',[]):
            saved=directory.save({'kind':d['kind'],'fields':d['fields'],'data_label':'development_fixture'})
            mapping[saved['id']]=d
        inventory={
            'public_index':lambda:SupplierIndexAdapter(db,fixture=True).inventory(),
            'internal_directory':lambda:directory.research_inventory(case_id=case_id,fixture=True,category='Marketing & Media',area='Dubai')}
        for pool in POOLS:
            flow=EmbeddingBuilds(db,encoder=encoder);job=flow.start({'pool':pool,'fixture':True,'case_id':case_id,'expected_config_id':config_id,'request_key':'evaluation-'+pool,'seconds':1800,'max_windows':100000},actor=OWNER)
            for _ in range(100000):
                if flow.step(job['id'])['status'] not in {'queued','running'}:break
            saved=flow.get(job['id'],actor=OWNER);builds.append(saved)
            if saved['status']!='completed':raise ValueError('Evaluation cache build incomplete: '+saved['reason'])
        cold_seconds=perf_counter()-cold_begin
        for q in data['queries']:
            if q['split']!=split:continue
            start=perf_counter();hybrid=HybridRetrieval(db,control,fixture=True,encoder=encoder)
            lexical={};eligible_suppliers={};rankings={method:{} for method in METHODS}
            for pool in POOLS:
                items=inventory[pool]();eligible_suppliers[pool]={mapping[source_id(item)]['supplier_id'] for item in items}
                lex=directory.research_sources(case_id,q['text'],category='Marketing & Media',area='Dubai',limit=20) if pool=='internal_directory' else SupplierIndexAdapter(db,fixture=True).execute('search',query=q['text'],case_id=case_id,limit=20,full_text=True)['sources']
                lexical[pool]=lex
                fused,receipt=hybrid.pool(pool,q['text'],lex,lambda:items)
                if receipt['fallback_reason']:raise ValueError('Evaluation cannot compare fallback as hybrid: '+receipt['fallback_reason'])
                vectors=hybrid._query(q['text']) if items else []
                semantic,_=VectorIndex(db).rank(pool,items,vectors,encoder,control,deadline=hybrid.deadline) if items else ([],{})
                rankings['A_bm25_legacy'][pool]=lex[:8];rankings['B_bm25_common'][pool]=lex[:8]
                rankings['B_window_lexical'][pool]=window_lexical(db,items,encoder,q['text'])[:8]
                rankings['C_vector_only'][pool]=semantic[:8];rankings['D_hybrid'][pool]=fused;rankings['E_hybrid_legacy_context'][pool]=fused
            elapsed=(perf_counter()-start)*1000;timings.append(elapsed)
            for method in METHODS:
                private=rankings[method]['internal_directory'];public=rankings[method]['public_index']
                selected=private[:max(3,6-len(public))];selected+=public[:6-len(selected)]
                selected=[{**s,'id':source_id(s),'retrieval_action_id':'evaluation'} for s in selected]
                common=method not in {'A_bm25_legacy','E_hybrid_legacy_context'}
                context=select_passages(db,case_id,selected,q['text'],retrieval_action_id='evaluation' if common else None)
                wanted=q.get('evidence',[])
                found=sum(any(mapping[s['id']]['id']==e['source_id'] and e['passage'] in s['text'] for s in context) for e in wanted)
                rows.append({'query_id':q['id'],'family_id':q['family_id'],'method':method,'pools':{pool:metrics(rankings[method][pool],q['judgments'][pool],mapping,eligible_suppliers[pool]) for pool in POOLS},
                    'tool_supplier_recall_by_pool':{pool:metrics([item for item in selected if bool(item.get('directory_record_id'))==(pool=='internal_directory')],q['judgments'][pool],mapping,eligible_suppliers[pool])['supplier_recall_at_8'] for pool in POOLS},
                    'model_supplier_recall_by_pool':{pool:metrics([item for item in context if bool(item.get('directory_record_id'))==(pool=='internal_directory')],q['judgments'][pool],mapping,eligible_suppliers[pool])['supplier_recall_at_8'] for pool in POOLS},
                    'context_evidence_recall':found/len(wanted) if wanted else None,
                    'context_refs':[{'source_id':mapping[s['id']]['id'],'passage':s['text'],'locator':s['locator']} for s in context]})
        # Rebuild shows reuse and cache lifecycle cost without altering source evidence.
        rebuild_begin=perf_counter()
        for pool in POOLS:
            flow=EmbeddingBuilds(db,encoder=encoder);j=flow.start({'pool':pool,'fixture':True,'case_id':case_id,'expected_config_id':config_id,'request_key':'rebuild-'+pool,'seconds':1800,'max_windows':100000},actor=OWNER)
            for _ in range(100000):
                if flow.step(j['id'])['status'] not in {'queued','running'}:break
            builds.append(flow.get(j['id'],actor=OWNER))
        storage=sum(p.stat().st_size for p in Path(folder).glob('evaluation.db*'))
    return {'schema_version':'supplier-hybrid-report-v1','corpus_sha256':corpus_hash,'manifest_digest':manifest.digest,'floor':floor,'split':split,
        'provenance':data.get('label_provenance',{}),'independent_labels_verified':False,'rows':rows,
        'aggregate':aggregate(rows),'promotion':promotion(data,rows),'hardware':{'platform':platform.platform(),'python':platform.python_version(),'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},
        'measurements':{'initial_build_and_setup_seconds':cold_seconds,'cached_rebuild_seconds':perf_counter()-rebuild_begin,'database_and_wal_bytes':storage,'all_method_comparison_ms':{'median':statistics.median(timings) if timings else None,'max':max(timings) if timings else None},'build_usage':[j['usage'] for j in builds]},
        'network_calls':0,'language_model_calls':0,'reranking':False,'promoted':False,'total_cost_aed':None,
        'limitations':['Comparison timing includes all six methods, not a production checkpoint p95.','No automatic promotion; independent blinded labels, held-out approval, complete cost and target deployment remain gates.','Source evidence, permission and supplier suitability are not inferred from cosine.','Context excerpt retention is measured; final model grounding requires separately reviewed model-output evidence.']}


def aggregate(rows):
    result={}
    for method in METHODS:
        chosen=[r for r in rows if r['method']==method];result[method]={}
        for pool in POOLS:
            result[method][pool]={}
            for metric in ('supplier_recall_at_8','supplier_precision_at_8','ndcg_at_8'):
                values=[r['pools'][pool][metric] for r in chosen if r['pools'][pool][metric] is not None]
                result[method][pool][metric]=statistics.mean(values) if values else None
        values=[r['context_evidence_recall'] for r in chosen if r['context_evidence_recall'] is not None]
        result[method]['context_evidence_recall']=statistics.mean(values) if values else None
    return result


def clustered_interval(differences,seed=41,samples=2000):
    groups=list(differences.values())
    if not groups:return None
    rng=random.Random(seed);values=[]
    for _ in range(samples):
        # Equal family weight; paraphrases never become independent samples.
        values.append(statistics.mean(statistics.mean(rng.choice(groups)) for _ in groups))
    values.sort();return [values[int(samples*.025)],values[min(samples-1,int(samples*.975))]]


def promotion(data,rows):
    a=aggregate(rows);gaps=[];delta={};families=defaultdict(list)
    for pool in POOLS:
        baselines=[a[m][pool]['supplier_recall_at_8'] for m in ('B_bm25_common','B_window_lexical')]
        b=max((v for v in baselines if v is not None),default=None);h=a['D_hybrid'][pool]['supplier_recall_at_8']
        delta[pool]=h-b if h is not None and b is not None else None
        if delta[pool] is None:gaps.append('No judged eligible positive suppliers in '+pool+'; promotion for that pool is blocked')
    by_key={(r['query_id'],r['method']):r for r in rows}
    for r in rows:
        if r['method']!='D_hybrid':continue
        diffs=[]
        for pool in POOLS:
            h=r['pools'][pool]['supplier_recall_at_8'];base=[by_key[(r['query_id'],m)]['pools'][pool]['supplier_recall_at_8'] for m in ('B_bm25_common','B_window_lexical')]
            base=[v for v in base if v is not None]
            if h is not None and base:diffs.append(h-max(base))
        if diffs:families[r['family_id']].append(statistics.mean(diffs))
    interval=clustered_interval(families)
    if len(families)<30:gaps.append('Need at least 30 independently judged held-out request families')
    if len({q['family_id'] for q in data['queries'] if q['split']=='dev'})<20:gaps.append('Need 20 independent development families with grouped paraphrases')
    if not data.get('label_provenance',{}).get('blinded'):gaps.append('Labels were not blinded to retrieval method')
    if not data.get('label_provenance',{}).get('independent'):gaps.append('Labels are not independently reviewed')
    if any(r['pools'][p]['unjudged_suppliers'] for r in rows for p in POOLS):gaps.append('Unjudged suppliers remain; do not count them as irrelevant')
    if any(v is not None and v<0 for v in delta.values()):gaps.append('A pool has a recall regression')
    macro=statistics.mean([v for v in delta.values() if v is not None]) if any(v is not None for v in delta.values()) else None
    if macro is None or macro<.05 or not interval or interval[0]<=0:gaps.append('Recall improvement and clustered confidence gate not met')
    for pool in POOLS:
        for metric,loss in (('supplier_precision_at_8',.02),('ndcg_at_8',0)):
            base=max((a[m][pool][metric] for m in ('B_bm25_common','B_window_lexical') if a[m][pool][metric] is not None),default=None);h=a['D_hybrid'][pool][metric]
            if base is not None and (h is None or h<base-loss):gaps.append(pool+' '+metric+' gate not met')
    base=max((a[m]['context_evidence_recall'] for m in ('B_bm25_common','B_window_lexical') if a[m]['context_evidence_recall'] is not None),default=None);h=a['D_hybrid']['context_evidence_recall']
    if base is None or h is None or h<base:gaps.append('Independent context/evidence retention gate not met')
    gaps+=['Independent label provenance and complete held-out candidate judgments need human verification','Zero-bypass challenge suite, exact-name/identifier preservation, complete cost, full checkpoint p95 and target deployment require separate reviewed evidence','Final model evidence grounding is unmeasured while live model calls are disabled']
    return {'promoted':False,'per_pool_recall_delta':delta,'equal_pool_macro_delta':macro,'family_clustered_95_interval':interval,'remaining_gates':gaps}


def calibrate(data,manifest,*,encoder=None):
    validate(data);trials=[]
    if not any(q['split']=='dev' for q in data['queries']):raise ValueError('Development families are required for calibration')
    for floor in (.1,.2,.3,.4,.5,.6,.7,.8):
        r=evaluate(data,manifest,floor=floor,split='dev',encoder=encoder);scores=[r['aggregate']['D_hybrid'][p]['supplier_recall_at_8'] for p in POOLS];scores=[s for s in scores if s is not None]
        trials.append({'floor':floor,'macro_recall':statistics.mean(scores) if scores else -1})
    chosen=max(trials,key=lambda t:(t['macro_recall'],t['floor']))
    return {'schema_version':'supplier-hybrid-calibration-v1','corpus_sha256':digest(data),'manifest_digest':EmbeddingManifest.model_validate(manifest).digest,
        'development_families':sorted({q['family_id'] for q in data['queries'] if q['split']=='dev'}),'floor':chosen['floor'],'trials':trials,'frozen':True}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('input',type=Path);parser.add_argument('--manifest',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--calibrate',action='store_true');parser.add_argument('--calibration',type=Path)
    args=parser.parse_args();data=json.loads(args.input.read_text());manifest=json.loads(args.manifest.read_text());manifest=manifest.get('manifest',manifest)
    if args.calibrate:result=calibrate(data,manifest)
    else:
        if not args.calibration:parser.error('Freeze development calibration first; held-out runs cannot tune the floor')
        frozen=json.loads(args.calibration.read_text())
        if not frozen.get('frozen') or frozen['corpus_sha256']!=validate(data) or frozen['manifest_digest']!=EmbeddingManifest.model_validate(manifest).digest:raise ValueError('Calibration does not bind this corpus/encoder')
        result=evaluate(data,manifest,floor=frozen['floor'])
        result['calibration_sha256']=digest(frozen)
    args.output.write_text(json.dumps(result,indent=2)+'\n')
