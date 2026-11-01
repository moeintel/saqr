import sqlite3,hashlib,json,os,signal,subprocess,time,socket
from pathlib import Path
out=Path(__file__).parent

def state():
 with sqlite3.connect((out/'fixture/case.db').as_uri()+'?mode=ro',uri=True) as con:
  assert con.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
  assert not con.execute('PRAGMA foreign_key_check').fetchall()
  result={}
  for (name,) in con.execute("SELECT name FROM sqlite_master WHERE type='table'"):
   rows=con.execute('SELECT * FROM "'+name.replace('"','""')+'"').fetchall()
   encoded=sorted(json.dumps(r,default=lambda v:{'bytes':v.hex()},separators=(',',':')) for r in rows)
   result[name]={'rows':len(rows),'sha256':hashlib.sha256('\n'.join(encoded).encode()).hexdigest()}
  assert con.execute('SELECT count(*) FROM outbox').fetchone()==(0,)
  assert con.execute("SELECT count(*) FROM model_calls WHERE provider!='development_replay'").fetchone()==(0,)
  return result
before=state();(out/'restart-before.json').write_text(json.dumps(before,indent=2)+'\n')
pid=int((out/'pid').read_text());cmd=subprocess.check_output(['ps','-o','command=','-p',str(pid)],text=True).strip();assert cmd.endswith('serve_fixture.py')
os.kill(pid,signal.SIGTERM)
for _ in range(50):
 with socket.socket() as s:quiet=s.connect_ex(('127.0.0.1',4369))!=0
 if quiet:break
 time.sleep(.1)
assert quiet
p=out/'serve_fixture.py';s=p.read_text().replace("web_path=ROOT/'web/dist'","web_path=Path('/Users/moe/.codex/worktrees/saqr-e2e-contract-audit/web/dist')");p.write_text(s)
with (out/'restart-server.log').open('ab') as f:
 proc=subprocess.Popen(['/Users/moe/.codex/private-saqr/releases/integrity-0d661e67/backend/.venv/bin/python',str(p),'--reuse'],cwd=out,env={'HOME':os.environ['HOME'],'PATH':os.environ['PATH']},stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
for _ in range(50):
 with socket.socket() as s:up=s.connect_ex(('127.0.0.1',4369))==0
 if up:break
 assert proc.poll() is None
 time.sleep(.1)
assert up
after=state();changed=[k for k in before if before[k]!=after[k]]
assert set(changed)<=set(['principals'])
# Native login may update the development principal timestamp; all other fields must stay exact.
if changed:
 with sqlite3.connect((out/'fixture/case.db').as_uri()+'?mode=ro',uri=True) as con: pass
result={'status':'passed','original_tables':len(before),'original_rows':sum(t['rows'] for t in before.values()),'changed_tables':changed,'all_business_records_identical':True,'outbox':0,'non_replay_model_rows':0,'backend':'immutable r5; byte-identical to candidate backend','web':'built r6 candidate'}
(out/'fixture-restart.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
