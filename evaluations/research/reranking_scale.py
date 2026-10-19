"""Actual local reranker on the existing native public scale checkpoint.

Document vectors remain substituted fixtures as declared by hybrid_scale; every
reranking pair uses actual CPU inference. Real private topology/deployment are not
established. No network, runtime database, language model or live operation.
"""
import argparse,json
from pathlib import Path
from hybrid_scale import run

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--embedding-manifest',type=Path,required=True);p.add_argument('--reranking-manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--sizes',type=int,nargs='+',default=[10000,50000,100000]);p.add_argument('--repeats',type=int,default=20);a=p.parse_args()
    if not 1<=a.repeats<=20 or any(x not in (10000,50000,100000) for x in a.sizes):p.error('Use finite declared sizes and 1..20 samples')
    em=json.loads(a.embedding_manifest.read_text());rm=json.loads(a.reranking_manifest.read_text());manifest=rm.get('reranking',{}).get('manifest',rm.get('manifest',rm))
    result=run(em.get('manifest',em),a.sizes,a.repeats,reranking_manifest=manifest)
    result['limitations']=['Public native checkpoint only; private/mixed-pool data graphs and target deployment remain unverified.','Real tokenizer/query encoder and actual reranking; synthetic repeated document vectors are not quality labels or neural build-cost proof.','Cooperative deadlines discard late scores but cannot kill a synchronous batch; report fallback and actual elapsed time.']
    a.output.write_text(json.dumps(result,indent=2)+'\n')
