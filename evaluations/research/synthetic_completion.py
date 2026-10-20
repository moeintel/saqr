"""Prepare an authored, private offline exercise. Never reads the ERP/runtime DB.

This is engineering evidence, not actual buying requests or independent labels.
Use existing benchmark_compare.py and benchmark_timing.py on the frozen output.
"""
import argparse
from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path
from time import monotonic
from unittest.mock import patch

from benchmark import backup, private_path, save
from saqr.contracts.retrieval import EmbeddingManifest
from saqr.controls.access import AccessService
from saqr.controls.local_accounts import LocalAccounts, local_operator, owner_database
from saqr.controls.settings import SettingsService
from saqr.model_service.embeddings import LocalEncoder
from saqr.storage.database import Database, json_text, read_json
from saqr.storage.directory import InternalDirectory
from saqr.storage.repository import CaseRepository
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows.embedding_build import EmbeddingBuilds

ROOT=Path(__file__).resolve().parents[2]
# Deliberately authored categories, not a sampled market or independent families.
SCENARIOS=(
    ('conference','conference keynote and panel coverage',6,'200 edited photographs','two working days'),
    ('awards','evening awards and stage photography',4,'150 edited photographs','next morning'),
    ('launch','product launch and press photocall coverage',3,'100 edited photographs','two working days'),
    ('exhibition','trade exhibition stands and visitor interactions',8,'250 edited photographs','three working days'),
    ('charity','charity dinner and group portraits',5,'180 edited photographs','two working days'),
    ('graduation','graduation ceremony and individual portraits',5,'220 edited photographs','four working days'),
    ('sports','outdoor sports and fast action coverage',6,'300 edited photographs','next morning'),
    ('festival','community festival and multiple activity areas',8,'300 edited photographs','three working days'),
    ('workshop','workshop speakers and participant activities',4,'120 edited photographs','two working days'),
    ('reception','business reception and guest networking',3,'100 edited photographs','next morning'),
)


def authored_requests():
    return [{'id':f'authored-{i+1:02d}','family_id':key,'near_duplicate_group':key,
        'split':'dev' if i<5 else 'test','provenance':'author_created_synthetic; not an actual or reconstructed purchase',
        'event_type':key,'location':'Dubai','event_date':None,'hours':hours,'deliverables':deliverables,
        'turnaround':turnaround,'budget_aed':None,
        'text':f'Find event photography in Dubai for {service}; {hours} hours, {deliverables}, delivery in {turnaround}.',
        'must_haves':[service,'Dubai service area','written confirmation of date availability and quote'],
        'exclusions':['video-only providers','unconfirmed availability or unsupported service claims']}
        for i,(key,service,hours,deliverables,turnaround) in enumerate(SCENARIOS)]


def prepare(workspace, *, encoder=None):
    workspace=private_path(workspace)
    workspace.mkdir(parents=True,exist_ok=False);workspace.chmod(0o700)
    requests=authored_requests();save(workspace/'authored-requests.json',requests)
    from benchmark import load
    retrieval=load(ROOT/'config/retrieval.example.json')
    manifest=EmbeddingManifest.model_validate(retrieval['manifest'])
    started=monotonic();deadline=started+120
    def check_time():
        if monotonic()>=deadline:raise TimeoutError('Original 120-second synthetic preparation allowance exhausted')
    with patch('socket.socket.connect',side_effect=AssertionError('Synthetic preparation cannot access a network')):
        encoder=encoder or LocalEncoder(manifest)
        check_time()
        if encoder.manifest.digest!=manifest.digest:raise ValueError('Use the reviewed encoder manifest')
        db=Database(workspace/'exercise.db');db.migrate();owner_database(db.path)
        accounts=LocalAccounts(db)
        # Fictional, isolated identity; not a real password and never an app account.
        owner=accounts.create('synthetic_owner','fictional offline exercise orchard')
        local_operator(db,'synthetic_owner',enabled=True)
        settings=SettingsService(db,{'category':'Marketing & Media','jurisdiction':'Dubai','primary_language':'en'})
        settings.ensure_initial_config(owner)
        row=db.fetch_one("SELECT * FROM operating_config_versions WHERE status='active'")
        cfg=read_json(row['config_json']);cfg['retrieval']=retrieval
        db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json_text(cfg),row['id']))
        repo=CaseRepository(db)
        case=repo.create_case(title='Authored Dubai photography exercise',description='Synthetic offline exercise only; no real purchase or market claim.',
            category='Marketing & Media',jurisdiction='Dubai',language='en',mandate={'allowed_actions':[],'purchase_authority':False},
            completion={'minimum_comparable_quotes':1},requirements=[],unresolved=[],data_label='development_fixture')
        AccessService(db).grant_case(owner,case,'owner',granted_by='synthetic-exercise')
        index=SupplierIndex(db);directory=InternalDirectory(db,owner);mapping={};exact={}
        at=datetime.now(UTC).isoformat()
        for pool in ('internal_directory','public_index'):
            for i,(key,service,hours,deliverables,turnaround) in enumerate(SCENARIOS):
                supplier=f'{pool}-{i+1:02d}';name=f'Fictional {pool} studio {i+1:02d}'
                text=(f'{name} provides event photography serving Dubai. Specialism: {service}. '
                    f'Example authored package: {hours} hours, {deliverables}, delivery in {turnaround}. '
                    'Availability, equipment, permissions, pricing, insurance and rights require written confirmation. '
                    'This is an authored fictional passage, not a supplier statement or checked website.')
                if pool=='internal_directory':
                    native=directory.save({'kind':'Suppliers','data_label':'development_fixture','fields':{
                        'Supplier ID':supplier,'Supplier Name':name,'Products or Services':text,
                        'Primary Category':'Marketing & Media','Areas Served':'Dubai','Access Scope':'Restricted'}})['id']
                else:
                    source=f'synthetic-{i+1:02d}';url=f'https://studio-{i+1:02d}.example/services'
                    index.save_profile({'id':source,'label':'Authored offline source','kind':'trusted_hub','fixture':True,
                        'permission':'permitted','permission_basis':'Author-created test material; no live website permission or source truth claimed',
                        'seed_urls':[url],'allowed_hosts':[f'studio-{i+1:02d}.example']},actor=owner)
                    native=index.publish(source,{'url':url,'title':name,'text':text,'supplier_name':name,
                        'supplier_website':f'https://studio-{i+1:02d}.example/','captured_at':at,'checked_at':at})
                mapping[native]={'supplier_id':supplier,'pool':pool};exact[(pool,key)]=(native,service)
        labels={'schema_version':'native-reranking-v1','reuse_basis':'Author-created synthetic exercise only; no ERP or external text.',
            'primary_base':'hybrid','split':'dev','label_provenance':{'synthetic':True,'independent':False,'blinded':False,
                'reviewer':'scenario author; not an independent domain judgment','custody':'Author knows both splits; test is procedural only'},
            'sources':mapping,'queries':[]}
        for req in requests:
            query={k:deepcopy(req[k]) for k in ('id','family_id','near_duplicate_group','split','text')}
            query['judgments']={pool:{value['supplier_id']:3 if value['supplier_id'].endswith(req['id'][-2:]) else 0
                for value in mapping.values() if value['pool']==pool} for pool in ('internal_directory','public_index')}
            query['evidence']=[{'source_id':exact[(pool,req['family_id'])][0],'passage':exact[(pool,req['family_id'])][1],
                'condition':'service','critical':True} for pool in ('internal_directory','public_index')]
            labels['queries'].append(query)
        builds=[]
        for pool in ('internal_directory','public_index'):
            remaining=int(deadline-monotonic())
            if remaining<1:raise TimeoutError('Original 120-second synthetic preparation allowance exhausted')
            flow=EmbeddingBuilds(db,encoder=encoder)
            job=flow.start({'pool':pool,'fixture':True,'case_id':case,'expected_config_id':row['id'],
                'request_key':'synthetic-'+pool,'seconds':remaining,'max_sources':20,'max_windows':200},actor=owner)
            for _ in range(200):
                if monotonic()>=deadline:raise TimeoutError('Original synthetic build allowance exhausted')
                current=flow.step(job['id'])
                if current['status'] not in {'queued','running'}:break
            saved=flow.get(job['id'],actor=owner);builds.append(saved)
            if saved['status']!='completed':raise ValueError('Synthetic cache build incomplete: '+saved['reason'])
        check_time()
        receipt=backup(db.path,workspace/'snapshot.db',deadline=deadline)
        check_time()
        save(workspace/'labels-dev.json',labels)
        check_time()
        labels['split']='test';save(workspace/'labels-test.json',labels)
        check_time()
        pack={'schema_version':'saqr-synthetic-completion-v1','data_class':'development_fixture','independent':False,
            'workspace':str(workspace),'snapshot':receipt,'case_id':case,'actor':owner,'floor':.35,
            'requests':len(requests),'dev_families':5,'test_families':5,'distinct_fictional_suppliers':20,
            'builds':builds,'elapsed_seconds':monotonic()-started,'network_calls':0,'ERP_records_used':0,
            'runtime_defaults_changed':False,'promoted':False,'original_allowance_seconds':120,
            'limits':['Authored relevance, not independently judged quality.','Authored test split is not independent blinded held-out evidence.',
                'Small desktop exercise is not the 100-supplier / 50-family real benchmark or the Master study.']}
        target=workspace/'execution-pack.json'
        check_time();save(target,pack)
        try:check_time()
        except TimeoutError:
            target.unlink()  # Retain partial inputs/build receipts, never a late success manifest.
            raise
        return pack


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--workspace',required=True)
    result=prepare(p.parse_args().workspace)
    print(__import__('json').dumps({k:result[k] for k in ('workspace','requests','distinct_fictional_suppliers','elapsed_seconds','network_calls','promoted')}))
