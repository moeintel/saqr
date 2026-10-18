from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import UTC,datetime,timedelta
import json
from saqr.storage.database import Database,json_text,read_json
from saqr.storage.repository import CaseRepository
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows.supplier_collection import SupplierCollection
from saqr.workflows.market_research import research_view
from saqr.workflows.research_policy import source_check
from test_supplier_index import profile,document,Reader
from test_owned_research_flow import owned
from test_research_methods import candidate_with_questions,evidence
from saqr.workflows.research_methods import record_answer

results={}
def run(key,fn):
 with TemporaryDirectory(prefix='saqr-final-probe-') as temp:
  db=Database(Path(temp)/'audit.db');db.migrate();repo=CaseRepository(db)
  results[key]=fn(repo)


def exact_limit(repo):
 index=SupplierIndex(repo.database);profile(index,seed_urls=['https://supplier.example.com/'])
 reader=Reader();flow=SupplierCollection(repo.database,reader=reader)
 job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'exact-limit','fixture':True,'max_requests':2},actor='audit')
 first=flow.step(job['id']);last=flow.step(job['id'])
 return {'first_status':first['status'],'requests':last['usage']['requests'],'final_status':last['status'],'reason':last['reason'],'urls':[dict(r) for r in repo.database.fetch_all('SELECT url,status FROM index_urls')]}
run('exact_request_limit',exact_limit)


def partial_queue(repo):
 index=SupplierIndex(repo.database);profile(index,seed_urls=['https://bad.example.com/','https://good.example.com/'])
 reader=Reader();original=reader.execute
 def execute(kind,**kwargs):
  if kind=='read' and 'bad.' in kwargs['url']:raise ValueError('Permanent source rejection')
  return original(kind,**kwargs)
 reader.execute=execute;flow=SupplierCollection(repo.database,reader=reader)
 job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'partial-queue','fixture':True},actor='audit')
 first=flow.step(job['id']);flow.control(job['id'],'resume',actor='audit');flow.step(job['id']);last=flow.step(job['id'])
 return {'first_status':first['status'],'last_status':last['status'],'failed_urls':repo.database.fetch_one("SELECT count(*) AS n FROM index_urls WHERE status='failed'")['n'],'reason':last['reason']}
run('failed_url_completion',partial_queue)


def freshness(repo):
 case,flow,index=owned(repo);before=flow.drive(case)
 original=index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)[0]
 index.publish('photo-hub',document(text='Example Studio provides photography in Dubai.',checked_at=None))
 return {'before':before['status'],'index_freshness':index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)[0]['freshness'],'after':research_view(repo,case)['status']}
run('current_check_removed',freshness)


def changed_identity(repo):
 case,flow,index=owned(repo);flow.step(case);flow.step(case)
 oldsource=research_view(repo,case)['state']['sources'][0]
 flow.reader.execute=lambda *a,**k:{'sources':[{'url':oldsource['url'],'title':'New Studio','text':'New Studio provides event photography serving Dubai.','type':'page','supplier_name':'New Studio','supplier_website':oldsource['url']}],'links':[],'credits':0}
 row=repo.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,));state=read_json(row['state_json']);state['pending']={'action':'read','url':oldsource['url']}
 repo.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),case));latest=flow.step(case)['state']['sources'][-1]
 return {'old_name':oldsource.get('supplier_name'),'new_name':latest.get('supplier_name'),'old_id':oldsource.get('index_supplier_id'),'new_id':latest.get('index_supplier_id')}
run('identity_inherited_after_current_read',changed_identity)


def undated_answer(repo):
 case,flow,model,candidate,supplier,question=candidate_with_questions(repo)
 answer=evidence(repo,case,supplier,observed_at=None);record_answer(repo,case,question,answer)
 q=research_view(repo,case)['state']['supplier_questions'][0]
 return {'status':q['status'],'answer_supported':q['answer_supported']}
run('undated_answer',undated_answer)


def policy(repo):
 source={'type':'page','text':'Other Example Studio Holdings is licensed.','source_family':'register','retrieved_at':(datetime.now(UTC)-timedelta(days=90)).isoformat()}
 return {'portfolio_license_90_days':source_check(source,'portfolio_business_license'),'compound_manufacturer_license':source_check({**source,'retrieved_at':datetime.now(UTC).isoformat(),'source_family':'manufacturer'},'manufacturer_authorization and business_license'),'substring_entity':source_check({**source,'retrieved_at':datetime.now(UTC).isoformat()},'business_license',entity='Example Studio')}
run('semantic_purpose',policy)

Path('/tmp/saqr-last-audit-probes.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
