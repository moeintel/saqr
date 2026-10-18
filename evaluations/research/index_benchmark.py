"""Offline retrieval comparison. Weights must be supplied locally, never downloaded here.

Synthetic fixture scores establish harness behavior, not independent sourcing quality.
Run with the same corpus for BM25, dense retrieval, rank fusion and optional reranking.
"""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import sqlite3
import statistics
import time


def fusion(*lists,k=60):
    scores={}
    for items in lists:
        for rank,item in enumerate(items,1):scores[item]=scores.get(item,0)+1/(k+rank)
    return sorted(scores,key=lambda item:(-scores[item],item))


def metrics(ranked,relevant,k=3):
    selected=ranked[:k];found=len(set(selected)&set(relevant))
    return {'precision_at_3':found/k,'recall_at_3':found/len(relevant) if relevant else 0,'ranked':selected}


def benchmark(corpus,*,embedding_path=None,reranker_path=None,scale=10000):
    docs=corpus['documents'];queries=corpus['queries']
    db=sqlite3.connect(':memory:');db.execute('CREATE VIRTUAL TABLE passages USING fts5(id UNINDEXED,text)')
    db.executemany('INSERT INTO passages VALUES (?,?)',[(d['id'],d['text']) for d in docs])
    def lexical(query):
        import re
        terms=list(dict.fromkeys(re.findall(r'[^\W_]{3,}',query.casefold())))[:32]
        if not terms:return []
        sql=' OR '.join('"'+term+'"' for term in terms)
        return [row[0] for row in db.execute('SELECT id FROM passages WHERE passages MATCH ? ORDER BY bm25(passages),id LIMIT 20',(sql,))]
    results={};latencies={};vectors=None;embedder=None;reranker=None
    versions={'python':platform.python_version(),'sqlite':sqlite3.sqlite_version}
    model_load=0;peak=None
    if embedding_path:
        import numpy as np
        from fastembed import TextEmbedding
        versions['fastembed']=importlib.metadata.version('fastembed')
        start=time.perf_counter()
        embedder=TextEmbedding('sentence-transformers/all-MiniLM-L6-v2',specific_model_path=embedding_path,threads=2)
        vectors=np.array(list(embedder.embed([d['text'] for d in docs],batch_size=16)))
        vectors=vectors/np.maximum(np.linalg.norm(vectors,axis=1,keepdims=True),1e-12)
        model_load=time.perf_counter()-start
    if reranker_path:
        from fastembed.rerank.cross_encoder import TextCrossEncoder
        reranker=TextCrossEncoder('Xenova/ms-marco-MiniLM-L-6-v2',specific_model_path=reranker_path,threads=2)
    for q in queries:
        started=time.perf_counter();bm=lexical(q['text']);latencies.setdefault('bm25',[]).append((time.perf_counter()-started)*1000)
        runs={'bm25':bm}
        if embedder:
            started=time.perf_counter();v=list(embedder.query_embed([q['text']]))[0];v=v/max(float(np.linalg.norm(v)),1e-12)
            dense=[docs[int(i)]['id'] for i in np.argsort(-(vectors@v))[:20]]
            hybrid=fusion(bm,dense)
            latencies.setdefault('hybrid',[]).append((time.perf_counter()-started)*1000)
            runs.update(dense=dense,hybrid=hybrid)
            if reranker:
                started=time.perf_counter();selected=hybrid[:10];by_id={d['id']:d for d in docs}
                scores=list(reranker.rerank(q['text'],[by_id[i]['text'] for i in selected]))
                runs['reranked']=[i for _,i in sorted(zip(scores,selected),reverse=True)]
                latencies.setdefault('reranker_additional',[]).append((time.perf_counter()-started)*1000)
        results[q['id']]={name:metrics(rank,q['relevant']) for name,rank in runs.items()}
    summaries={}
    for method in next(iter(results.values())):
        summaries[method]={key:statistics.mean(row[method][key] for row in results.values()) for key in ['precision_at_3','recall_at_3']}
    # Separate scale workload: it does not stand in for an equal-corpus model comparison.
    db.executemany('INSERT INTO passages VALUES (?,?)',[(f'noise-{i}','Unrelated laboratory fixture: microscope calibration sensors and bench equipment.') for i in range(max(0,scale-len(docs)))])
    timings=[]
    for i in range(100):
        start=time.perf_counter();lexical(queries[i%len(queries)]['text']);timings.append((time.perf_counter()-start)*1000)
    import resource
    return {'data_class':corpus['data_class'],'independent_labels':corpus['independent_labels'],
        'limitation':'Synthetic development corpus; no real supplier coverage, independent quality or production model promotion established.',
        'corpus_sha256':hashlib.sha256(json.dumps(corpus,sort_keys=True).encode()).hexdigest(),
        'hardware':platform.platform(),'versions':versions,'documents':len(docs),'queries':len(queries),
        'results':results,'summary':summaries,'latency_ms':{key:{'mean':statistics.mean(v),'p95':sorted(v)[int(.95*(len(v)-1))]} for key,v in latencies.items()},
        'embedding_load_and_index_seconds':model_load,'peak_rss_platform_units':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        'scale_workload':{'passages':scale,'queries':100,'bm25_p95_ms':sorted(timings)[94]},
        'production_promotion':False}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--input',required=True);parser.add_argument('--output',required=True)
    parser.add_argument('--embedding-path');parser.add_argument('--reranker-path');args=parser.parse_args()
    report=benchmark(json.loads(Path(args.input).read_text()),embedding_path=args.embedding_path,reranker_path=args.reranker_path)
    Path(args.output).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'summary':report['summary'],'scale_workload':report['scale_workload'],'production_promotion':False}))
