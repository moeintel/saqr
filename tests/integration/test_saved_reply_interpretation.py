"""One native request, no hidden extra model pass and no action/fact promotion."""
import json
import pytest
from test_reply_offer_review import setup
from saqr.model_service.service import AccountedModelService,ReplayModelService

def install(client,kind='counteroffer',offer=None):
    observed=[];raw={'kind':kind,'basis':{'first':0,'last':0},'changed_terms':[{'category':'delivery','first':0,'last':0}],
        'buyer_requests':[],'prerequisites':[],'questions':[{'source':0,'dimension':'terms','question':'Please confirm the revised delivery date.'}],'offer':offer}
    class ReplyReplay(ReplayModelService):
        reply_source_selection=True
        def complete(self,request):
            observed.append(request)
            assert request.task=='clarification' and request.agent=='supplier_engagement' and request.capability=='outreach'
            inputs=json.loads(request.prompt.split('\n',1)[1])
            assert set(inputs)=={'source_pages','source_refs','buyer_requirements','open_buyer_questions'}
            repo=client.app.state.repository;view=repo.get_case_view(request.case_id)
            source=repo.database.fetch_one("SELECT body FROM messages WHERE case_id=? AND direction='inbound' ORDER BY rowid DESC LIMIT 1",(request.case_id,))
            assert inputs['source_pages']==[{'page':1,'text':source['body'],'rows':[]}]
            assert inputs['buyer_requirements']==view['requirements']['requirements']
            assert inputs['open_buyer_questions']==[q['question'] for q in view['questions'] if q['status']=='open' and not q['supplier_id']]
            return super().complete(request)
    client.app.state.flow.model=AccountedModelService(client.app.state.repository,ReplyReplay({'clarification':raw}))
    return observed,raw

@pytest.mark.parametrize('kind',['acknowledgement','decline','clarification','quotation','revised_offer','counteroffer','other'])
def test_saved_reply_returns_source_bound_interpretation_once_without_changing_case_facts(tmp_path,kind):
    client,base,sid,msg,url=setup(tmp_path);repo=client.app.state.repository;db=repo.database
    db.execute('UPDATE messages SET body=? WHERE id=?',('We can deliver in 20 days instead; please confirm the schedule.',msg['id']))
    before={t:db.fetch_all('SELECT * FROM '+t) for t in ['quotations','evidence','outbox','requirement_versions']}
    observed,_=install(client,kind);payload={'request_key':'interpret-'+kind,'method':'ai'}
    response=client.post(url,json=payload);assert response.status_code==201,response.text
    body=response.json()['body'];assert body['interpretation']['kind']==kind and body['offer'] is None
    assert body['interpretation']['changed_terms'][0]['text']=='We can deliver in 20 days instead; please confirm the schedule.'
    assert client.post(url,json=payload).json()['id']==response.json()['id'] and len(observed)==1
    assert db.fetch_one('SELECT status FROM messages WHERE id=?',(msg['id'],))['status']=='needs_review'
    assert all(db.fetch_all('SELECT * FROM '+t)==rows for t,rows in before.items())

def test_unknown_source_is_failed_accounted_and_not_retried(tmp_path):
    client,base,sid,msg,url=setup(tmp_path);observed,raw=install(client);raw['basis']['first']=999
    response=client.post(url,json={'request_key':'bad-source','method':'ai'});assert response.status_code==409,response.text
    assert client.app.state.database.fetch_one('SELECT status FROM reply_offer_reviews')['status']=='failed'
    assert client.app.state.database.fetch_one('SELECT status FROM model_calls')['status']=='failed'
    assert client.post(url,json={'request_key':'bad-source','method':'ai'}).status_code==409 and len(observed)==1

def test_late_revocation_withholds_interpretation_and_error_content(tmp_path,monkeypatch):
    client,base,sid,msg,url=setup(tmp_path);install(client);original=ReplayModelService.complete
    def revoke(model,request):
        response=original(model,request);client.app.state.access.revoke_case(client.app.state.access.ensure_development_principal().id,base.split('/')[-1]);return response
    monkeypatch.setattr(ReplayModelService,'complete',revoke)
    result=client.post(url,json={'request_key':'late-interpretation','method':'ai'});assert result.status_code==403,result.text
    assert 'counteroffer' not in result.text

def test_priced_revision_uses_one_engagement_call_and_only_buyer_can_record_it(tmp_path):
    client,base,sid,msg,url=setup(tmp_path);repo=client.app.state.repository
    text='Revised offer.\nChair: 2 units GBP 100 GBP 200\nSubtotal GBP 200\nGrand total GBP 200\nTax GBP 0.\nValid until 2099-12-31 UTC.'
    repo.database.execute('UPDATE messages SET body=? WHERE id=?',(text,msg['id']))
    packet={'lines':[dict(source=1,description_source=None,description_cell=None,parent_source=None,quantity=0,duration=None,rate=1,total=2)],
        'conditions':[],'subtotal_source':2,'total_source':3,'observations':[]}
    observed,_=install(client,'revised_offer',packet);before=repo.database.fetch_all('SELECT * FROM quotations')
    response=client.post(url,json={'request_key':'priced-revision','method':'ai'});assert response.status_code==201,response.text
    result=response.json()['body'];assert len(observed)==1 and result['offer']['quoted_grand_total']=='200'
    assert repo.database.fetch_all('SELECT * FROM quotations')==before
    saved=client.post(base+'/messages/'+msg['id']+'/review',json={'note':'Buyer checked revised source prices; qualification still requires current evidence.',
        'quotation':{'supplier_id':sid,'commercial':result['offer']}})
    assert saved.status_code==200,saved.text
    assert repo.database.fetch_one('SELECT MAX(revision) AS n FROM quotations WHERE case_id=? AND supplier_id=?',(base.split('/')[-1],sid))['n']==3
    assert repo.database.fetch_all('SELECT * FROM outbox')==[]
