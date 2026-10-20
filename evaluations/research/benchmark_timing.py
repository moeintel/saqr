"""Finite, isolated offline timing. Never a quality result or runtime activation."""
import argparse
import json
import math
import os
from pathlib import Path
import platform
import random
import subprocess
import sys
from time import monotonic, perf_counter
from unittest.mock import patch

from benchmark import load, private_path, save
from reranking import evaluate, METHODS, PassageTokenizer


def model_manifest(path):
    raw = load(path)
    return raw.get('manifest', raw.get('reranking', {}).get('manifest', raw))


def worker(args):
    from saqr.contracts.retrieval import RerankerManifest, EmbeddingManifest
    from saqr.model_service.reranking import local_reranker
    from saqr.model_service.embeddings import LocalEncoder
    labels = load(args.labels)
    if labels['split'] != 'dev': raise ValueError('Timing uses development requests only; do not open held-out labels for tuning')
    manifest = model_manifest(args.manifest); em = model_manifest(args.embedding_manifest) if args.embedding_manifest else None
    start = perf_counter(); scorer = encoder = tokenizer = None
    with patch('socket.socket.connect', side_effect=AssertionError('Offline timing cannot connect')):
        if args.method in {'C_bm25_reranked', 'E_hybrid_reranked'}:
            scorer = local_reranker(RerankerManifest.model_validate(manifest), deadline=monotonic()+5)
        if args.method != 'A_current_bm25' and args.method != 'W_window_lexical':
            tokenizer = scorer or PassageTokenizer(RerankerManifest.model_validate(manifest))
        if args.method in {'D_hybrid_common', 'E_hybrid_reranked', 'W_window_lexical'}:
            if not em: raise ValueError('This method requires a reviewed encoder and existing native cache')
            encoder = LocalEncoder(EmbeddingManifest.model_validate(em))
        setup_ms = (perf_counter()-start)*1000
        samples = []; fallbacks = []; unavailable = []; first = []; wall_ms = []
        count = sum(q['split']=='dev' for q in labels['queries'])
        if not count: raise ValueError('Development requests are required')
        # First pass is retained separately. Warm samples never silently include it.
        passes = 1 + math.ceil(args.executions/count) if args.executions else 1
        begin = perf_counter()
        report = evaluate(args.snapshot, labels, manifest, case_id=args.case_id, actor=args.actor,
            scorer=scorer, passage_tokenizer=tokenizer, embedding_manifest=em, encoder=encoder,
            floor=args.floor, only_method=args.method, timing_repeats=passes)
        wall_ms.append((perf_counter()-begin)*1000)
        first = [r for r in report['isolated_query_timings'] if r['pass_index']==0]
        samples = [r for r in report['isolated_query_timings'] if r['pass_index']>0]
        fallbacks = [r for r in report['receipts'] if r['receipt']['actual_stage']=='fallback']
        if report['unavailable']: unavailable.append({'queries':report['unavailable']})
        state = 'unavailable' if unavailable or not first else ('degraded' if fallbacks or report['preparation_fallbacks'] else 'completed')
        return {'method':args.method, 'model_setup_ms':setup_ms, 'first_pass':first,
                'warm_samples':samples, 'harness_pass_wall_ms':wall_ms, 'same_native_copy_and_cache_across_warm_passes':True,
                'fallbacks':fallbacks, 'preparation_fallbacks':report['preparation_fallbacks'], 'unavailable':unavailable, 'status':state,
                'snapshot_hash':report['snapshot_hash'], 'scoring_protocol':report['scoring_protocol'],
                'network_calls':0, 'language_model_calls':0, 'promoted':False}


def summarize(results):
    out = {}
    for method in sorted({r['method'] for r in results}):
        runs = [r for r in results if r['method']==method]
        values = sorted(s['search_delivery_ms'] for r in runs if r['status']=='completed' and not r.get('fallbacks') and not r.get('unavailable') and not r.get('preparation_fallbacks') for s in r.get('warm_samples', []))
        out[method] = {'warm_samples':len(values), 'raw_warm_samples':sum(len(r.get('warm_samples', [])) for r in runs), 'p95_search_delivery_ms': values[math.ceil(.95*len(values))-1] if values else None,
                       'max_search_delivery_ms':max(values) if values else None,
                       'failed_or_timed_out_processes':sum(r['status'] in {'failed','timeout','not_started_total_deadline'} for r in runs),
                       'degraded_or_unavailable_processes':sum(r['status'] in {'degraded','unavailable'} for r in runs),
                       'fallback_collections':sum(len(r.get('fallbacks', [])) for r in runs),
                       'unavailable_passes':sum(len(r.get('unavailable', [])) for r in runs)}
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ('snapshot','labels','manifest','case-id','actor'): p.add_argument('--'+arg, required=True)
    p.add_argument('--embedding-manifest'); p.add_argument('--floor', type=float)
    p.add_argument('--output'); p.add_argument('--executions', type=int, default=200)
    p.add_argument('--fresh-processes', type=int, default=10); p.add_argument('--seconds', type=int, default=600)
    p.add_argument('--method', choices=METHODS); p.add_argument('--worker', action='store_true')
    p.add_argument('--os-cache-state', default='uncontrolled; fresh process is not a cold machine')
    a = p.parse_args()
    if not 0<=a.executions<=2000 or not 0<=a.fresh_processes<=20 or not 1<=a.seconds<=3600: p.error('Use bounded executions, starts and total seconds')
    if a.worker:
        if not a.method:p.error('A worker runs exactly one method')
        print(json.dumps(worker(a))); return
    if not a.output:p.error('--output is required')
    target = private_path(a.output)
    result = {'schema_version':'supplier-benchmark-timing-v1', 'status':'running',
        'hardware':{'platform':platform.platform(), 'python':platform.python_version(), 'cpu_count':os.cpu_count()},
        'os_cache_state':a.os_cache_state, 'expected_concurrency':1, 'results':[], 'promoted':False,
        'limitations':['Isolated native search/delivery timing excludes snapshot-copy, metrics/report and process launch.',
            'Model setup, first pass and complete harness wall time are retained separately.',
            'Not the application saved-action p95, concurrency proof, full acquisition cost or supplier quality.',
            'Timeouts retain unknown work; they are never retried or counted as successful hybrid runs.']}
    save(target,result)
    methods = [a.method] if a.method else ['A_current_bm25','B_bm25_common','D_hybrid_common','E_hybrid_reranked']
    jobs = [(method,a.executions,'warm') for method in methods] + [(method,0,'fresh-process') for method in methods for _ in range(a.fresh_processes)]
    random.Random(41).shuffle(jobs); deadline = monotonic()+a.seconds
    for method, executions, kind in jobs:
        remaining = deadline-monotonic()
        if remaining<=0:
            result['results'].append({'method':method,'kind':kind,'status':'not_started_total_deadline'});continue
        cmd = [sys.executable,str(Path(__file__).resolve()),'--worker','--method',method,'--executions',str(executions),
            '--snapshot',a.snapshot,'--labels',a.labels,'--manifest',a.manifest,'--case-id',a.case_id,'--actor',a.actor]
        if a.embedding_manifest: cmd.extend(['--embedding-manifest',a.embedding_manifest])
        if a.floor is not None: cmd.extend(['--floor',str(a.floor)])
        begin = perf_counter()
        try:
            run = subprocess.run(cmd, capture_output=True, text=True, timeout=remaining, check=True)
            item = json.loads(run.stdout)
        except subprocess.TimeoutExpired:
            item = {'method':method,'status':'timeout','work_usage':'unknown; process stopped; no retry'}
        except subprocess.CalledProcessError as exc:
            item = {'method':method,'status':'failed','error':exc.stderr[-4000:],'work_usage':'unknown; no retry'}
        item.update(kind=kind, process_wall_ms=(perf_counter()-begin)*1000)
        result['results'].append(item)
        target.write_text(json.dumps(result,indent=2)+'\n')
    result.update(status='completed' if all(r['status']=='completed' for r in result['results']) else 'partial', summary=summarize(result['results']))
    target.write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps({'output':str(target),'status':result['status'],'promoted':False}))


if __name__=='__main__':main()
