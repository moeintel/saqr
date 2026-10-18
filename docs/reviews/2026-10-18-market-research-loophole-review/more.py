from pathlib import Path
from tempfile import TemporaryDirectory
import json
from datetime import UTC,datetime
from saqr.workflows.research_policy import source_check,policy_snapshot
from test_settings_center import client_for,sign_in,active_config
from saqr.storage.repository import CaseRepository
from saqr.storage.database import Database
from conftest import create_case
results=json.loads(Path('/tmp/saqr-loophole-review/results.json').read_text())
source={'type':'page','source_family':'supplier','retrieved_at':datetime.now(UTC).isoformat(),'text':'Example Studio states that it holds business licence ABC123.'}
checks={key:source_check(source,key,entity='Example Studio')['status'] for key in ['trade_license','business_license','license_number','trade_licence']}
assert checks['trade_license']=='wrong_source' and checks['business_license']=='usable' and checks['license_number']=='usable'
results['F9_source_authority_bypassed_by_key_alias']={'reproduced':True,'observed':checks}
with TemporaryDirectory(prefix='saqr-role-review-') as d:
 client=client_for(Path(d));_,csrf=sign_in(client,'researcher','researcher')
 researcher={'read_index':client.get('/api/settings/research-index').status_code,'write_unknown_job':client.post('/api/settings/research-index/jobs/no-job/control',json={'action':'pause'},headers={'X-CSRF-Token':csrf}).status_code}
 _,csrf=sign_in(client,'operator','operator')
 operator={'read_index':client.get('/api/settings/research-index').status_code,'write_unknown_job':client.post('/api/settings/research-index/jobs/no-job/control',json={'action':'pause'},headers={'X-CSRF-Token':csrf}).status_code}
 assert researcher['read_index']==403 and researcher['write_unknown_job']==404
 assert operator['read_index']==200 and operator['write_unknown_job']==403
 results['F10_collection_roles_cannot_complete_workflow']={'reproduced':True,'observed':{'researcher':researcher,'operator':operator,'note':'404 means the researcher reached the authorized handler; operator write is denied before the handler.'}}
with TemporaryDirectory(prefix='saqr-identity-review-') as d:
 db=Database(Path(d)/'test.db');db.migrate();repo=CaseRepository(db);case=create_case(repo)
 a=repo.add_supplier(case,name='Example Studio',website='https://example.com/services/events')
 b=repo.add_supplier(case,name='Example Studio',website='https://example.com/services/conferences')
 assert a!=b
 results['N1_preexisting_supplier_path_identity_split']={'reproduced':True,'observed':{'same_name_and_host':True,'distinct_case_suppliers':2,'introduced_by_refactor':False,'note':'Preexisting boundary; the owned canonical supplier ID is not carried into the research handoff.'}}
Path('/tmp/saqr-loophole-review/results.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps({k:v for k,v in results.items() if k.startswith(('F9','F10','N1'))},indent=2))
