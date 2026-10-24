"""Prepare and prove the separately disclosed RFQ-role correction offline."""
from pathlib import Path
import difflib
import hashlib
import json
import os
import shutil
import subprocess
import tempfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
BASE=Path(json.loads((OUT/'rehearsal.json').read_text())['path'])
FIX=OUT/'rfq-role-correction'
P=FIX/'proposed-files'
TARGET=Path(tempfile.mkdtemp(prefix='saqr-rfq-role-rehearsal-'))
os.chmod(TARGET,0o700)
for name in ['backend','tests','config','evaluations']:
    subprocess.run(['cp','-cR',str(BASE/name),str(TARGET/name)],check=True)
subprocess.run(['git','init','-q',str(TARGET)],check=True)
source='backend/src/saqr/workflows/case_flow.py'
old=(ROOT/source).read_text()
new=old.replace('"rfq": "Sourcing Brief Agent",','"rfq": "Outreach & Negotiation Agent",')
new=new.replace('prompt_version="sourcing-narrative-v2-bounded",','prompt_version="sourcing-narrative-v3-rfq-role" if surface == "rfq" else "sourcing-narrative-v2-bounded",',1)
assert new!=old and new.count('sourcing-narrative-v3-rfq-role')==1
p=P/source;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(new)
test='tests/integration/test_narrative_role_alignment.py'
test_source='''"""Narrative role and attribution agree; drafting never dispatches messages."""
import pytest
from saqr.model_service.service import ReplayModelService

@pytest.mark.parametrize('surface,role,agent,prompt_version',[
    ('rfq','Outreach & Negotiation Agent','outreach','sourcing-narrative-v3-rfq-role'),
    ('brief','Sourcing Brief Agent','brief','sourcing-narrative-v2-bounded'),
    ('clarification','Outreach & Negotiation Agent','outreach','sourcing-narrative-v2-bounded'),
])
def test_narrative_role_matches_attribution_without_changing_case_or_sending(client,surface,role,agent,prompt_version):
    requests=[]
    class RecordingReplay(ReplayModelService):
        def complete(self,request):
            requests.append(request)
            return super().complete(request)
    case=client.post('/api/demo').json()
    url='/api/cases/'+case['id']
    before=client.get(url).json()
    before_outbox=client.app.state.repository.database.fetch_one('SELECT count(*) n FROM outbox')['n']
    client.app.state.flow.model=RecordingReplay({surface:{'text':'Review the confirmed terms.','source_ids':[]}})
    payload={'surface':surface,'request_key':'role-contract-'+surface}
    if surface!='brief':payload['supplier_id']=case['suppliers'][0]['id']
    response=client.post(url+'/drafts',json=payload)
    assert response.status_code==201,response.text
    assert response.json()['status']=='proposed'
    assert len(requests)==1
    assert requests[0].agent==agent
    assert requests[0].prompt.startswith('You are the '+role+' in Saqr.')
    assert requests[0].prompt_version==prompt_version
    after=client.get(url).json()
    for key in ['requirements','evidence','quotations','messages']:
        assert after[key]==before[key],key
    assert client.app.state.repository.database.fetch_one('SELECT count(*) n FROM outbox')['n']==before_outbox
'''
p=P/test;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(test_source)
p=TARGET/test;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(test_source)
env=dict(os.environ,PYTHONPATH=os.pathsep.join([str(TARGET/'backend/src'),str(TARGET/'tests/integration')]))
command=[str(ROOT/'backend/.venv/bin/python'),'-m','pytest','-c',str(TARGET/'backend/pyproject.toml'),str(TARGET/test)]
FIX.mkdir(exist_ok=True)
with (FIX/'before.log').open('w') as log:before=subprocess.run(command,cwd=TARGET/'backend',env=env,stdout=log,stderr=subprocess.STDOUT)
shutil.copy2(P/source,TARGET/source)
with (FIX/'after.log').open('w') as log:after=subprocess.run(command,cwd=TARGET/'backend',env=env,stdout=log,stderr=subprocess.STDOUT)
patch=[]
for path in [source,test]:
    a=(ROOT/path).read_text() if (ROOT/path).exists() else ''
    b=(P/path).read_text()
    patch.extend(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='a/'+path if a else '/dev/null',tofile='b/'+path))
(FIX/'correction.diff').write_text(''.join(patch))
facts=dict(status='prepared_not_applied',before='RFQ prompt uses Brief identity while request attribution and RFQ module use Outreach',after='New RFQ prose requests use Outreach identity and a new RFQ-only prompt version; Brief/clarification keep their existing versions',changedFiles=[source,test],beforeExit=before.returncode,afterExit=after.returncode,beforeLogSha256=hashlib.sha256((FIX/'before.log').read_bytes()).hexdigest(),afterLogSha256=hashlib.sha256((FIX/'after.log').read_bytes()).hexdigest(),activeWrites=0,externalModelCalls=0,exclusions=['No message dispatch or changed authority','No historical draft/receipt rewrite','No model/provider/configuration/budget change','No Master or course question revision'],requiredAfterApprovedAdoption='Run focused draft checks and the full repository checks on the combined adopted source; the cleanup-only full-suite rehearsal does not include this separate correction.')
(FIX/'scope.json').write_text(json.dumps(facts,indent=2)+'\n')
print(json.dumps(facts,indent=2))
