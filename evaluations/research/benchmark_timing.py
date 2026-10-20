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

from benchmark import load, private_path, save, replace_saved
from benchmark_compare import scorer_manifests, snapshot_hash
from reranking import evaluate, METHODS, PassageTokenizer, validate, implementation_digest


def model_manifest(path):
    raw = load(path)
    return raw.get('manifest', raw.get('reranking', {}).get('manifest', raw))


def coverage(labels, executions):
    queries=[q['id'] for q in labels['queries'] if q['split']=='dev']
    if not queries: raise ValueError('Development requests are required')
    return [(queries[i%len(queries)],i//len(queries)) for i in range(len(queries)+executions)]


def worker(args):
    from saqr.contracts.retrieval import RerankerManifest, EmbeddingManifest
    from saqr.model_service.reranking import local_reranker
    from saqr.model_service.embeddings import LocalEncoder
    labels = load(args.labels)
    validate(labels)
    if labels['split'] != 'dev': raise ValueError('Timing uses development requests only; do not open held-out labels for tuning')
    original_deadline=getattr(args,'deadline',None)
    deadline=min(monotonic()+getattr(args,'seconds',600),original_deadline if original_deadline is not None else float('inf'))
    def check_time():
        if monotonic()>=deadline:raise TimeoutError('Original timing worker allowance exhausted')
    manifest = model_manifest(args.manifest); em = model_manifest(args.embedding_manifest) if args.embedding_manifest else None
    start = perf_counter(); scorer = encoder = tokenizer = None
    with patch('socket.socket.connect', side_effect=AssertionError('Offline timing cannot connect')):
        if args.method in {'C_bm25_reranked', 'E_hybrid_reranked'}:
            check_time();scorer = local_reranker(RerankerManifest.model_validate(manifest), deadline=min(deadline,monotonic()+5));check_time()
        if args.method != 'A_current_bm25' and args.method != 'W_window_lexical':
            tokenizer = scorer or PassageTokenizer(RerankerManifest.model_validate(manifest))
        if args.method in {'D_hybrid_common', 'E_hybrid_reranked', 'W_window_lexical'}:
            if not em: raise ValueError('This method requires a reviewed encoder and existing native cache')
            check_time();encoder = LocalEncoder(EmbeddingManifest.model_validate(em));check_time()
        setup_ms = (perf_counter()-start)*1000
        samples = []; fallbacks = []; unavailable = []; first = []; wall_ms = []
        count = sum(q['split']=='dev' for q in labels['queries'])
        if not count: raise ValueError('Development requests are required')
        # First pass is retained separately. Warm samples never silently include it.
        begin = perf_counter()
        report = evaluate(args.snapshot, labels, manifest, case_id=args.case_id, actor=args.actor,
            scorer=scorer, passage_tokenizer=tokenizer, embedding_manifest=em, encoder=encoder,
            floor=args.floor, only_method=args.method, warm_executions=args.executions,timing_deadline=deadline)
        wall_ms.append((perf_counter()-begin)*1000)
        first = [r for r in report['isolated_query_timings'] if r['pass_index']==0]
        samples = [r for r in report['isolated_query_timings'] if r['pass_index']>0]
        fallbacks = [r for r in report['receipts'] if r['receipt']['actual_stage']=='fallback']
        if report['unavailable']: unavailable.append({'queries':report['unavailable']})
        complete = [(r['query_id'],r['pass_index']) for r in first+samples]==coverage(labels,args.executions)
        state = 'unavailable' if unavailable or not first else ('partial' if not complete else ('degraded' if fallbacks or report['preparation_fallbacks'] else 'completed'))
        return {'method':args.method, 'model_setup_ms':setup_ms, 'first_pass':first,
                'warm_samples':samples, 'harness_pass_wall_ms':wall_ms, 'same_native_copy_and_cache_across_warm_passes':True,
                'fallbacks':fallbacks, 'preparation_fallbacks':report['preparation_fallbacks'], 'unavailable':unavailable, 'status':state,
                'failed_query_timings':report['failed_query_timings'],
                'scoring_usage':{'known_pairs':sum(r['receipt']['known_pairs'] for r in report['receipts']),
                    'uncertain_pairs':sum(r['receipt']['uncertain_pairs'] for r in report['receipts'])},
                'snapshot_hash':report['snapshot_hash'], 'label_snapshot_hash':report['label_snapshot_hash'], 'scoring_protocol':report['scoring_protocol'],
                'requested_warm_executions':args.executions, 'complete_pass_coverage':complete,
                'network_calls':0, 'language_model_calls':0, 'promoted':False}


def summarize(results):
    out = {}
    for method in sorted({r.get('arm',r['method']) for r in results}):
        runs = [r for r in results if r.get('arm',r['method'])==method]
        values = sorted(s['search_delivery_ms'] for r in runs if r['status']=='completed' and not r.get('fallbacks') and not r.get('unavailable') and not r.get('preparation_fallbacks') for s in r.get('warm_samples', []))
        out[method] = {'warm_samples':len(values), 'raw_warm_samples':sum(len(r.get('warm_samples', [])) for r in runs), 'p95_search_delivery_ms': values[math.ceil(.95*len(values))-1] if values else None,
                       'max_search_delivery_ms':max(values) if values else None,
                       'failed_or_timed_out_processes':sum(r['status'] in {'failed','timeout','interrupted','not_started_inputs_changed','not_started_total_deadline'} for r in runs),
                       'degraded_or_unavailable_processes':sum(r['status'] in {'degraded','unavailable','partial'} for r in runs),
                       'fallback_collections':sum(len(r.get('fallbacks', [])) for r in runs),
                       'unavailable_passes':sum(len(r.get('unavailable', [])) for r in runs)}
    return out


def timing_arms(args):
    if getattr(args,'minilm_manifest',None):
        if args.method: raise ValueError('Use the declared four arms; --method is single-scorer mode only')
        scorer_manifests(load(args.manifest),load(args.minilm_manifest))
        if not args.embedding_manifest: raise ValueError('Four-way timing requires the common encoder')
        if type(getattr(args,'floor',None)) not in (int,float) or not math.isfinite(args.floor) or not -1<=args.floor<=1:
            raise ValueError('Four-way timing requires the finite development-reviewed similarity floor')
        return [('bm25','B_bm25_common',args.manifest), ('hybrid','D_hybrid_common',args.manifest),
                ('hybrid_tinybert','E_hybrid_reranked',args.manifest), ('hybrid_minilm','E_hybrid_reranked',args.minilm_manifest)]
    methods = [args.method] if args.method else ['A_current_bm25','B_bm25_common','D_hybrid_common','E_hybrid_reranked']
    return [(method,method,args.manifest) for method in methods]


def input_hashes(args):
    paths = {key:getattr(args,key,None) for key in ('labels','manifest','minilm_manifest','embedding_manifest')}
    return {'snapshot':snapshot_hash(args.snapshot),
            **{key:snapshot_hash(path) for key,path in paths.items() if path}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ('snapshot','labels','manifest','case-id','actor'): p.add_argument('--'+arg, required=True)
    p.add_argument('--embedding-manifest'); p.add_argument('--minilm-manifest'); p.add_argument('--floor', type=float)
    p.add_argument('--output'); p.add_argument('--executions', type=int, default=200)
    p.add_argument('--fresh-processes', type=int, default=10); p.add_argument('--seconds', type=int, default=600)
    p.add_argument('--method', choices=METHODS); p.add_argument('--worker', action='store_true')
    p.add_argument('--deadline',type=float,help=argparse.SUPPRESS)
    p.add_argument('--os-cache-state', default='uncontrolled; fresh process is not a cold machine')
    a = p.parse_args()
    if not 0<=a.executions<=2000 or not 0<=a.fresh_processes<=20 or not 1<=a.seconds<=3600: p.error('Use bounded executions, starts and total seconds')
    if a.deadline is not None and not math.isfinite(a.deadline):p.error('Use a finite original deadline')
    if a.worker:
        if not a.method:p.error('A worker runs exactly one method')
        print(json.dumps(worker(a))); return
    if not a.output:p.error('--output is required')
    target = private_path(a.output)
    arms = timing_arms(a); frozen_inputs = input_hashes(a)
    labels=load(a.labels);label_hash = validate(labels); code_hash = implementation_digest()
    if labels['split']!='dev':p.error('Timing uses development requests only')
    result = {'schema_version':'supplier-benchmark-timing-v1', 'status':'running',
        'hardware':{'platform':platform.platform(), 'python':platform.python_version(), 'cpu_count':os.cpu_count()},
        'os_cache_state':a.os_cache_state, 'expected_concurrency':1, 'results':[], 'promoted':False,
        'input_hashes':frozen_inputs, 'implementation_digest':code_hash, 'arms':{arm:method for arm,method,_ in arms},
        'limitations':['Isolated native search/delivery timing excludes snapshot-copy, metrics/report and process launch.',
            'Model setup, first pass and complete harness wall time are retained separately.',
            'Not the application saved-action p95, concurrency proof, full acquisition cost or supplier quality.',
            'Timeouts retain unknown work; they are never retried or counted as successful hybrid runs.']}
    save(target,result)
    jobs = [(arm,method,path,a.executions,'warm') for arm,method,path in arms] + [(arm,method,path,0,'fresh-process') for arm,method,path in arms for _ in range(a.fresh_processes)]
    random.Random(41).shuffle(jobs); deadline = monotonic()+a.seconds
    inputs_changed=False
    for arm, method, model_path, executions, kind in jobs:
        remaining = deadline-monotonic()
        if remaining<=0:
            result['results'].append({'arm':arm,'method':method,'kind':kind,'status':'not_started_total_deadline'});continue
        if inputs_changed or input_hashes(a)!=frozen_inputs or implementation_digest()!=code_hash:
            inputs_changed=True
            result['results'].append({'arm':arm,'method':method,'kind':kind,'status':'not_started_inputs_changed','error':'Frozen input files changed; no dispatch'})
            replace_saved(target,result);continue
        cmd = [sys.executable,str(Path(__file__).resolve()),'--worker','--method',method,'--executions',str(executions),
            '--snapshot',a.snapshot,'--labels',a.labels,'--manifest',model_path,'--case-id',a.case_id,'--actor',a.actor,
            '--seconds',str(a.seconds),'--deadline',str(deadline)]
        if a.embedding_manifest: cmd.extend(['--embedding-manifest',a.embedding_manifest])
        if a.floor is not None: cmd.extend(['--floor',str(a.floor)])
        begin = perf_counter()
        result['results'].append({'arm':arm,'method':method,'kind':kind,'status':'running','work_usage':'uncertain while dispatched; no automatic replay'})
        replace_saved(target,result)
        try:
            remaining=deadline-monotonic()
            if remaining<=0: raise subprocess.TimeoutExpired(cmd,0)
            run = subprocess.run(cmd, capture_output=True, text=True, timeout=remaining, check=True)
            item = json.loads(run.stdout)
            expected_model=model_manifest(model_path)
            from saqr.contracts.retrieval import RerankerManifest
            if item['method']!=method or item['snapshot_hash']!=frozen_inputs['snapshot'] or item['label_snapshot_hash']!=label_hash or item['scoring_protocol']['manifest_digest']!=RerankerManifest.model_validate(expected_model).digest or item['scoring_protocol']['implementation_digest']!=code_hash:
                raise ValueError('Worker reported a different method, snapshot or scorer')
            if item['scoring_protocol']['floor']!=a.floor:
                raise ValueError('Worker reported a different similarity floor')
            if item['status']=='completed':
                times=item['first_pass']+item['warm_samples']
                if not item['complete_pass_coverage'] or [(r['query_id'],r['pass_index']) for r in times]!=coverage(labels,executions) or any(r['method']!=method or type(r['search_delivery_ms']) not in (int,float) or not math.isfinite(r['search_delivery_ms']) or r['search_delivery_ms']<0 for r in times):
                    raise ValueError('Worker timing samples do not cover the declared request plan')
            if input_hashes(a)!=frozen_inputs or implementation_digest()!=code_hash: raise ValueError('Frozen input files changed during worker execution')
            if monotonic()>deadline:
                item.update(status='timeout',error='Worker finished after the original total deadline; retained samples are not clean latency evidence')
        except subprocess.TimeoutExpired:
            item = {'method':method,'status':'timeout','work_usage':'unknown; process stopped; no retry'}
        except subprocess.CalledProcessError as exc:
            item = {'method':method,'status':'failed','error':exc.stderr[-4000:],'work_usage':'unknown; no retry'}
        except (ValueError,KeyError,TypeError) as exc:
            item = {'method':method,'status':'failed','error':str(exc),'work_usage':'unknown; no retry'}
        except KeyboardInterrupt:
            result['results'][-1].update(status='interrupted',work_usage='unknown; interrupted process is never automatically replayed')
            result.update(status='partial',summary=summarize(result['results']))
            replace_saved(target,result);raise
        item.update(arm=arm, kind=kind, process_wall_ms=(perf_counter()-begin)*1000)
        result['results'][-1]=item
        replace_saved(target,result)
    result.update(status='completed' if all(r['status']=='completed' for r in result['results']) else 'partial', summary=summarize(result['results']))
    replace_saved(target,result); print(json.dumps({'output':str(target),'status':result['status'],'promoted':False}))


if __name__=='__main__':main()
