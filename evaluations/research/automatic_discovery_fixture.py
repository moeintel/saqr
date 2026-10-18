"""Offline engineering comparison; synthetic labels are not market acceptance.

Run from the repository root with:
uv run --directory backend python ../evaluations/research/automatic_discovery_fixture.py
Reuses the injected integration corpus so selection always goes through production code.
"""
import json,sys,tempfile,socket
from pathlib import Path
from datetime import UTC,datetime
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tests'),str(ROOT/'tests/integration')]
import pytest
from test_automatic_supplier_discovery import CatalogueFixture,automatic,drive
from test_supplier_index import profile
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows.supplier_collection import SupplierCollection
from saqr.contracts.supplier_index import IndexControl
from saqr.integrations.search.reader import parse_collection_page
HUB='https://venue.example.com/'
HUB_BODY=b'<html><body><main><h1>Dubai venue guide</h1><p>Our event photography guide lists Amber for corporate conferences. Confirm current service area and availability with the team.</p><a href="https://amber.ae/">Amber</a></main></body></html>'
POOL={'Amber','Acme','Bright'}

class HubReader:
    def __init__(self,fixture):self.fixture=fixture
    def execute(self,kind,*,url):
        result=self.fixture({'kind':'robots' if kind=='robots' else 'page','url':url})
        if kind=='robots':return {'sources':[{'text':result['body'].decode()}]}
        parsed=parse_collection_page(result['body'],url=url,headers=result['headers'])
        return {'sources':parsed['documents'],'links':parsed['links'],'response_bytes':len(result['body'])}

def run():
    results=[]
    for lane in ['hubs_only','archive_only','combined']:
        with tempfile.TemporaryDirectory(prefix='saqr-auto-comparison-') as folder,pytest.MonkeyPatch.context() as patch:
            def blocked(*args,**kwargs):raise AssertionError('Offline acquisition comparison cannot access live network')
            patch.setattr(socket.socket,'connect',blocked)
            db=Database(Path(folder)/'fixture.db');db.migrate();repo=CaseRepository(db);fixture=CatalogueFixture();fixture.pages[HUB]=HUB_BODY
            if lane=='hubs_only':
                flow=SupplierCollection(db,reader=HubReader(fixture));profile(flow.index,'hub',seed_urls=[HUB])
                cfg=IndexControl();patch.setattr(flow.index,'configuration',lambda *a:('',cfg))
                job=flow.start({'source_id':'hub','expected_config_id':'','request_key':'hubs-only','fixture':True,'max_requests':500,'max_bytes':134217728},actor='offline-evaluation')
            else:
                if lane=='combined':profile(SupplierIndex(db),'hub',seed_urls=[HUB])
                flow,fixture,job,cfg=automatic(repo,patch,fetch=fixture)
            done=drive(flow,job)
            # Hubs are discovery context; count only distinct current supplier pages.
            hits=flow.index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)
            current={h['supplier_name'] for h in hits if not h['archived'] and h['supplier_name'] in POOL and h.get('family')!='directory'}
            results.append({'lane':lane,'status':done['status'],'current_suppliers':sorted(current),'synthetic_pool_hits':len(current),'synthetic_pool_size':len(POOL),'currently_checked_non_hub_suppliers':len(current-{'Amber'}),'requests':done['usage']['requests'],'response_body_bytes':done['usage']['bytes'],'reserved_bytes':done['usage']['reserved_bytes'],'fixture_cost_aed':done['usage']['cost_aed'],'coverage':done.get('state',{}).get('coverage',{}),'limit':done['reason']})
    return {'recorded_at':datetime.now(UTC).isoformat(),'kind':'offline synthetic engineering comparison','network_requests':0,'resource_envelope':{'max_requests':500,'max_response_bytes':134217728},'synthetic_pool':sorted(POOL),'results':results,'claim_limit':'Fixture hits show independent archive and combined paths run without manual files. No independent real precision/recall, useful market novelty, affordable infrastructure cost or live format compatibility is established. Prices are zero only because every input is injected offline.','live_acceptance':{'status':'pending separate permission and release','required':['Real bounded catalogue/content acquisition proof and endpoint compatibility','Independent supplier pool and reviewed labels across the 8–12-case development slice','Equal-budget real hubs/archive/combined comparison; precision, recall, current non-hub novelty, failures and full operating cost','Target runtime/model, backup/restore, roles, monitoring and supervised pilot review']}}

if __name__=='__main__':
    report=run();target=ROOT/'docs/governance/implementation/automatic-wider-web-discovery-2026-10-18/EVALUATION.json';target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'report':str(target),'results':[{k:r[k] for k in ['lane','status','current_suppliers','requests','response_body_bytes']} for r in report['results']]}))
