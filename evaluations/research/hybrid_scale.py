"""Bounded full-checkpoint scale probe, not an encoder-quality/build benchmark.

Document vectors are deliberately repeated normalized fixture values. The real local
encoder tokenizes documents and embeds queries. Actual native permission resolution,
SQLite loading, cache validation, exact scoring/fusion and tool allocation execute.
This substitution makes large scans affordable; it cannot prove sourcing quality or
real large-corpus encoding cost. Output records timeouts/fallbacks instead of hiding them.
"""
import argparse
import hashlib
from datetime import UTC,datetime
import json
import math
from pathlib import Path
import platform
import resource
import statistics
import tempfile
from time import perf_counter
from types import SimpleNamespace
from unittest.mock import patch
from saqr.contracts.retrieval import EmbeddingManifest
from saqr.controls.access import AccessService
from saqr.controls.settings import SettingsService
from saqr.integrations.search.owned_index import SupplierIndexAdapter
from saqr.model_service.embeddings import LocalEncoder,vector_bytes
from saqr.storage.database import Database,json_text,read_json
from saqr.storage.repository import CaseRepository
from saqr.storage.supplier_index import SupplierIndex
from saqr.storage.vector_index import generation,digest,VectorIndex
from saqr.workflows.embedding_build import EmbeddingBuilds
from saqr.workflows.research_order import local_search
OWNER='principal_development_owner'


def run(manifest,sizes=(10000,50000,100000),repeats=3,*,fresh_query_encoder=False,reranking_manifest=None):
    base=EmbeddingManifest.model_validate(manifest)
    with patch('socket.socket.connect',side_effect=AssertionError('Offline scale probe cannot connect')):
        real=LocalEncoder(base)
        class ProbeEncoder:
            manifest=base if fresh_query_encoder else base.model_copy(update={'id':'fixture-scale-encoder','fixture':True})
            def windows(self,*a,**k):return real.windows(*a,**k)
            def embed(self,*a,**k):return real.embed(*a,**k)
        encoder=ProbeEncoder();results=[]
        for target in sizes:
            with tempfile.TemporaryDirectory(prefix='saqr-hybrid-scale-') as folder:
                db=Database(Path(folder)/'scale.db');db.migrate();repo=CaseRepository(db)
                AccessService(db).ensure_development_principal();SettingsService(db,{'category':'Marketing & Media','jurisdiction':'Dubai','primary_language':'en'}).ensure_initial_config(OWNER)
                row=db.fetch_one("SELECT * FROM operating_config_versions WHERE status='active'");config=read_json(row['config_json'])
                config['retrieval']={'mode':'hybrid','manifest':encoder.manifest.model_dump(),'min_similarity':.1,'context_policy':'retrieval_windows'}
                if reranking_manifest:config['retrieval']['reranking']={'mode':'experiment','manifest':reranking_manifest}
                db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json_text(config),row['id']))
                case=repo.create_case(title='Bounded scale probe',description='Synthetic numeric-vector scan, no quality claim',category='Marketing & Media',jurisdiction='Dubai',language='en',mandate={'allowed_actions':[],'purchase_authority':False},completion={'minimum_comparable_quotes':1},requirements=[],unresolved=[],data_label='development_fixture')
                AccessService(db).grant_case(OWNER,case,'owner',granted_by='offline_probe')
                index=SupplierIndex(db);index.save_profile({'id':'scale-source','label':'Synthetic source','permission':'permitted','permission_basis':'Synthetic finite local scale test only','kind':'trusted_hub','fixture':True,'seed_urls':['https://scale.example.com/']},actor=OWNER)
                count=0;documents=[];begin=perf_counter()
                while count<target:
                    desired=min(500,target-count);name=f'Fixture Scale Studio {len(documents)}'
                    # One-character tokens keep the permitted text inventory within 64 MiB.
                    text=name+' camera crew photography Dubai. '+'a '*(188*(desired-1)+1)
                    windows=encoder.windows(text)
                    # Trim whole token groups until this source fits the requested finite total.
                    while len(windows)>desired:
                        text=text[:-376];windows=encoder.windows(text)
                    stamp=datetime.now(UTC).isoformat()
                    ident=index.publish('scale-source',{'url':f'https://scale.example.com/{len(documents)}','title':name,'text':text,'supplier_name':name,'supplier_website':'https://scale.example.com/','captured_at':stamp,'checked_at':stamp})
                    documents.append((ident,text,windows));count+=len(windows)
                job=EmbeddingBuilds(db,encoder=encoder).start({'expected_config_id':row['id'],'request_key':'explicit-scale-probe','pool':'public_index','fixture':True,'max_windows':100000,'seconds':1800},actor=OWNER)
                blob=vector_bytes(real.embed(real.windows('camera crew photography'))[0])
                with db.transaction() as c:
                    for ident,text,windows in documents:
                        source={'text':text};gen=generation(encoder.manifest,source);source_hash=digest(text)
                        c.executemany('INSERT INTO public_passage_vectors(manifest_id,document_id,generation,source_hash,window_key,char_start,char_end,token_count,chunk_count,vector,build_id,published,vector_digest) VALUES (?,?,?,?,?,?,?,?,?,?,?,0,?)',
                            ((encoder.manifest.id,ident,gen,source_hash,w['hash'],w['start'],w['end'],w['tokens'],len(windows),blob,job['id'],hashlib.sha256(blob).hexdigest()) for w in windows))
                        VectorIndex(db).publish(c,'public_index',{'index_document_id':ident,'text':text},encoder.manifest,windows)
                    c.execute("UPDATE embedding_builds SET status='completed',reason='Probe-only substituted document vectors, not real encoding' WHERE id=?",(job['id'],))
                setup_seconds=perf_counter()-begin
                source_count=len(documents)
                del documents
                flow=SimpleNamespace(database=db,repository=repo,search=SupplierIndexAdapter(db,fixture=True),embedding_encoder=None if fresh_query_encoder else encoder)
                state={'directory_actor_id':OWNER,'goal':'Find camera crew photography serving Dubai','location':'Dubai','category_group':'Marketing & Media','specific_purchase':'event photography','language':'en'}
                samples=[];methods=[];cold=None;vector_stage=[]
                for i in range(repeats+1):
                    t=perf_counter();r=local_search(flow,case,state,'camera crew photography',reranking_work=__import__('reranking').FrozenWork(db,OWNER,case) if reranking_manifest else None);elapsed=(perf_counter()-t)*1000
                    channel=r['retrieval']['pools']['public_index']['retrieval'];vector_stage.append(channel['coverage'].get('scoring_ms'));methods.append({'method':channel['actual_method'],'fallback':channel['fallback_reason'],**({'reranking':channel['reranking']} if reranking_manifest else {})})
                    if i==0:cold=elapsed
                    else:samples.append(elapsed)
                ordered=sorted(samples);p95=ordered[min(len(ordered)-1,math.ceil(.95*len(ordered))-1)]
                results.append({'vector_windows':count,'sources':source_count,'setup_seconds_with_substituted_document_vectors':setup_seconds,'cold_checkpoint_ms':cold,'warm_checkpoint_ms':samples,'warm_vector_stage_ms':vector_stage[1:],'warm_checkpoint_p95_ms':p95,'methods':methods,'database_and_wal_bytes':sum(p.stat().st_size for p in Path(folder).glob('scale.db*')),'full_checkpoint_1_second_gate_met':p95<=1000 and all(m['method']=='hybrid' and (not reranking_manifest or m['reranking']['actual_stage']=='applied') for m in methods)})
                del flow,repo,index,db
    return {'status':'probe_completed','hardware':platform.platform(),'manifest_digest':base.digest,'fresh_query_encoder_per_checkpoint':fresh_query_encoder,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'network_calls':0,'language_model_calls':0,'runtime_database_modified':False,'quality_claim':False,'reranking_model_actual':bool(reranking_manifest),'substitution':'Real tokenizer/query encoder; repeated normalized fixture document vectors, bulk fixture cache publication instead of neural document build. Public scale only; private permission topology remains separately tested.','results':results,'promotion':False}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--manifest',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--sizes',nargs='+',type=int,default=[10000,50000,100000]);parser.add_argument('--repeats',type=int,default=3)
    parser.add_argument('--fresh-query-encoder',action='store_true',help='Include a fresh local artifact verification and encoder initialization at every checkpoint')
    args=parser.parse_args()
    if not 1<=args.repeats<=20 or any(s not in (10000,50000,100000) for s in args.sizes):parser.error('Use declared finite sizes and 1..20 repeats')
    m=json.loads(args.manifest.read_text());result=run(m.get('manifest',m),args.sizes,args.repeats,fresh_query_encoder=args.fresh_query_encoder);args.output.write_text(json.dumps(result,indent=2)+'\n')
