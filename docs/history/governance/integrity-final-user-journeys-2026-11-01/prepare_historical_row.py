from pathlib import Path
import urllib.request,json
out=Path(__file__).parent;base='http://127.0.0.1:4369';manifest=json.loads((out/'manifest.json').read_text());cid=manifest['cases']['comparison']
def call(path,payload=None):
 request=urllib.request.Request(base+path,data=json.dumps(payload).encode() if payload is not None else None,headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(request) as r:return json.loads(r.read())
view=call('/api/cases/'+cid);sid=next(s['id'] for s in view['suppliers'] if s['name']=='Fixture Supplier B')
source=call('/api/cases/'+cid+'/evidence',{'supplier_id':sid,'claim_key':'revised_quotation','claim_type':'commercial','value':None,'source_label':'Authored current revision, not the historical package','passage':'2 units at AED 100 each. Delivery 5 days. Delivery cost and validity are not stated.','evidence_status':'supplier_stated','scope':'case','confidentiality':'case'})
quote=call('/api/cases/'+cid+'/quotations',{'supplier_id':sid,'currency':'AED','unit_price':'100','quantity':2,'lead_time_days':5,'source_evidence_id':source['id']})
(out/'historical-api-precondition.json').write_text(json.dumps({'case_id':cid,'new_revision':quote['revision'],'method':'Native HTTP API authored fixture precondition only; user operated earlier reply journey separately'},indent=2)+'\n')
print(json.dumps({'case_id':cid,'new_revision':quote['revision']}))
