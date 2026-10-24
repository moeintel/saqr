"""Frozen, supplier-level BM25 baseline using the actual owned-index implementation.

No model, network, embeddings or reranker. Labels are supplied, never inferred.
Run: uv run --directory backend python ../evaluations/research/index_first_baseline.py INPUT.json --output REPORT.json
"""
import argparse
import hashlib
import json
import inspect
from itertools import count
from unittest.mock import patch
from pathlib import Path
import statistics
import tempfile
from time import perf_counter
from urllib.parse import urlsplit
from saqr.storage.database import Database
from saqr.storage.supplier_index import SupplierIndex


def evaluate(dataset,k=8):
    if not 1<=k<=20:raise ValueError('Use a supplier cutoff between 1 and 20')
    if dataset.get('schema_version')!='supplier-bm25-v1':raise ValueError('Use supplier-bm25-v1 frozen inputs')
    documents=dataset['documents'];queries=dataset['queries']
    if not documents or not queries or len(documents)>10000 or len(queries)>500:raise ValueError('Frozen dataset exceeds its bounded evaluation size')
    if len({d['id'] for d in documents})!=len(documents) or len({q['id'] for q in queries})!=len(queries):raise ValueError('Document/query IDs must be unique')
    timings=[];results=[];identities={};mapping={}
    corpus_hash=hashlib.sha256(json.dumps(dataset,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    sequence=count()
    def frozen_id(prefix):return prefix+'_'+hashlib.sha256((corpus_hash+':'+str(next(sequence))).encode()).hexdigest()[:24]
    document_limit=inspect.signature(SupplierIndex.search).parameters['limit'].default
    # The standalone offline runner owns this disposable database. Stable IDs retain the
    # actual index tie-break rule without making repeat runs choose random boundary hits.
    with tempfile.TemporaryDirectory(prefix='saqr-bm25-') as folder, patch('saqr.storage.supplier_index.new_id',side_effect=frozen_id):
        db=Database(Path(folder)/'frozen.db');db.migrate();index=SupplierIndex(db)
        for offset,d in enumerate(documents):
            # A disposable fixture-class copy prevents runtime/live activation. Original dates are retained.
            identity=(d['supplier_name'],d['supplier_website'])
            if d['supplier_id'] in identities and identities[d['supplier_id']]!=identity:raise ValueError('A labelled supplier ID cannot name different companies')
            identities[d['supplier_id']]=identity
            profile='frozen_'+str(offset)
            index.save_profile({'id':profile,'label':'Frozen permitted evaluation material','kind':'trusted_hub','permission':'permitted',
                'permission_basis':dataset['reuse_basis'],'fixture':True,'category':d['category'],'area':d['area'],
                'language':d.get('language','en'),'allowed_hosts':[urlsplit(d['url']).hostname],'seed_urls':[d['url']]},actor='offline_evaluation')
            document_id=index.publish(profile,{key:d[key] for key in ('url','title','text','supplier_name','supplier_website','captured_at','checked_at','archived') if key in d})
            mapping[document_id]=d['supplier_id']
        for q in queries:
            relevant=set(q['relevant_supplier_ids'])
            eligible={d['supplier_id'] for d in documents if (d['category'],d['area'],d.get('language','en'))==(q['category'],q['area'],q.get('language','en'))}
            began=perf_counter()
            hits=index.search(q['text'],category=q['category'],area=q['area'],language=q.get('language','en'),fixture=True)
            timings.append((perf_counter()-began)*1000)
            ranked=list(dict.fromkeys(mapping[h['id']] for h in hits))[:k]
            found=set(ranked)&relevant;in_collection=relevant&eligible
            results.append({'query_id':q['id'],'ranked_supplier_ids':ranked,'document_hits':len(hits),
                'document_limit':document_limit,'document_limit_reached':len(hits)==document_limit,
                'collection_misses':sorted(relevant-eligible),'bm25_misses':sorted(in_collection-set(ranked)),
                'precision_at_k':len(found)/k,'recall_within_labelled_collection_at_k':len(found)/len(in_collection) if in_collection else None,
                'recall_within_declared_relevant_pool_at_k':len(found)/len(relevant) if relevant else None,
                'request_coverage_and_evidence_quality':'Not inferred from retrieval; requires independent evidence labels/review.'})
    return {'schema_version':'supplier-bm25-report-v1','method':'existing SQLite FTS5/BM25; supplier grouping after bounded document retrieval',
        'corpus_sha256':corpus_hash,'deterministic_offline_ids':True,'runtime_document_limit':document_limit,
        'label_provenance':dataset.get('label_provenance',{}),'independent_labels_verified':False,
        'k':k,'documents':len(documents),'queries':len(queries),'results':results,
        'latency_ms':{'median':statistics.median(timings),'maximum':max(timings)},
        'model_calls':0,'model_tokens':0,'network_calls':0,'runtime_database_modified':False,
        'total_acquisition_and_operating_cost_aed':dataset.get('reported_total_cost_aed'),
        'limits':['Recall describes only the declared labelled pool, never the whole market.','Top-k supplier retrieval does not establish current suitability or source authority.','Context-selection losses and final evidence quality require the research-run receipts and independent labels.','No hybrid retrieval or reranking was executed.']}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('input',type=Path);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--k',type=int,default=8)
    args=parser.parse_args();result=evaluate(json.loads(args.input.read_text()),args.k)
    args.output.write_text(json.dumps(result,indent=2)+'\n')
