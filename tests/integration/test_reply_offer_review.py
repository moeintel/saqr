"""Saved-reply assistance uses the existing native buyer recording boundary."""
from copy import deepcopy
import pytest
from test_commercial_intelligence import make_client,offer,TEXT
from saqr.model_service.service import ReplayModelService


def setup(tmp_path):
    client=make_client(tmp_path);case=client.post('/api/demo').json();base='/api/cases/'+case['id'];sid=case['suppliers'][0]['id']
    event=client.post(base+'/events',json={'event_id':'reply-review-authored','event_type':'supplier_reply','payload':{'supplier_id':sid,'subject':'Authored offer','body':TEXT}})
    assert event.status_code==200,event.text
    message=client.get(base+'/engage/'+sid).json()['messages'][-1]
    url=base+'/messages/'+message['id']+'/offer-review'
    return client,base,sid,message,url


def test_ai_proposes_once_buyer_records_source_bound_offer_then_history_is_withheld(tmp_path):
    client,base,sid,message,url=setup(tmp_path);db=client.app.state.database
    prior=len(client.app.state.repository.latest_quotations(base.split('/')[-1]))
    payload={'request_key':'reply-review-test','method':'ai'}
    result=client.post(url,json=payload);assert result.status_code==201,result.text
    review=result.json();assert review['current'] and review['body']['assessment']['commercial_action']=='HOLD'
    assert len(client.app.state.repository.latest_quotations(base.split('/')[-1]))==prior
    count=len(db.fetch_all('SELECT * FROM model_calls'))
    assert client.post(url,json=payload).json()['id']==review['id']
    assert len(db.fetch_all('SELECT * FROM model_calls'))==count
    assert client.post(url,json={**payload,'method':'deterministic'}).status_code==409
    saved=client.post(base+'/messages/'+message['id']+'/review',json={'note':'Buyer checked all exact source rows and remaining unknowns.',
        'quotation':{'supplier_id':sid,'commercial':review['body']['offer']}})
    assert saved.status_code==200,saved.text
    quotes=client.app.state.repository.latest_quotations(base.split('/')[-1]);assert len(quotes)==prior
    assert quotes[0]['source_evidence_id']
    historical=client.get(url+'/'+payload['request_key']);assert historical.status_code==200
    assert historical.headers['cache-control']=='no-store'
    assert historical.json()['current'] is False and historical.json()['body'] is None
    assert db.fetch_all('SELECT * FROM outbox')==[]


def test_explicit_fallback_makes_no_provider_call(tmp_path,monkeypatch):
    client,base,sid,message,url=setup(tmp_path)
    monkeypatch.setattr(ReplayModelService,'complete',lambda *_:pytest.fail('No model is permitted'))
    result=client.post(url,json={'request_key':'fallback-review','method':'deterministic'})
    assert result.status_code==201,result.text
    assert result.json()['model']['not_sent'] is True
    assert result.json()['body']['assessment']['commercial_action']=='HOLD'


@pytest.mark.parametrize('mutation',['body','stopped','access'])
def test_late_change_withholds_output_and_blocks_replay(tmp_path,monkeypatch,mutation):
    client,base,sid,message,url=setup(tmp_path);db=client.app.state.database;original=ReplayModelService.complete
    def change(self,request):
        result=original(self,request)
        if mutation=='body':db.execute('UPDATE messages SET body=? WHERE id=?',('Replaced source',message['id']))
        elif mutation=='stopped':db.execute("UPDATE cases SET status='stopped' WHERE id=?",(base.split('/')[-1],))
        else:client.app.state.access.revoke_case(client.app.state.access.ensure_development_principal().id,base.split('/')[-1])
        return result
    monkeypatch.setattr(ReplayModelService,'complete',change)
    response=client.post(url,json={'request_key':'late-review','method':'ai'})
    assert response.status_code in {403,409},response.text
    row=db.fetch_one('SELECT * FROM reply_offer_reviews');assert row['status']=='failed' and row['body_json'] is None
    assert db.fetch_all("SELECT * FROM model_calls WHERE status='failed'")


def test_failed_native_validation_is_accounted_and_not_retried(tmp_path):
    client,base,sid,message,url=setup(tmp_path)
    raw=offer();raw['lines'][0]['unit_rate']='999'
    client.app.state.flow.model._provider=ReplayModelService({'commercial_extraction':raw})
    # Use the same reviewed Model Service facade, with an authored failing return.
    result=client.post(url,json={'request_key':'bad-review','method':'ai'})
    assert result.status_code==409,result.text
    calls=client.app.state.database.fetch_all('SELECT * FROM model_calls')
    assert calls[-1]['status']=='failed'
    assert client.post(url,json={'request_key':'bad-review','method':'ai'}).status_code==409
    assert len(client.app.state.database.fetch_all('SELECT * FROM model_calls'))==len(calls)


def test_wrong_case_invalid_method_and_unknown_fields_never_run(tmp_path):
    client,base,sid,message,url=setup(tmp_path)
    other=client.post('/api/demo').json()['id']
    assert client.post(url.replace(base,'/api/cases/'+other),json={'request_key':'wrong-case','method':'ai'}).status_code==404
    for payload in [{'request_key':'bad-method','method':'automatic'},{'request_key':'extra-field','method':'ai','retry_of':'old'}]:
        assert client.post(url,json=payload).status_code==422
    assert client.app.state.database.fetch_all('SELECT * FROM reply_offer_reviews')==[]


def test_source_selection_receives_complete_saved_reply_and_geometry_without_labels(tmp_path,monkeypatch):
    from saqr.language.extraction.offer_selection import catalogue,VERSION
    from saqr.model_service.service import ModelResponse
    import json
    client,base,sid,message,url=setup(tmp_path);repo=client.app.state.repository
    body='AED\nFurniture: 2 units AED 100 AED 200\nDelivery fee AED 20\nSubtotal AED 200\nGrand total AED 220\nVAT 0% on subtotal\nValid until 2099-12-31 UTC.\nInstallation excluded.'
    repo.database.execute('UPDATE messages SET body=? WHERE id=?',(body,message['id']))
    from saqr.model_service.service import AccountedModelService
    class SelectionReplay(ReplayModelService):
        commercial_source_selection=True
        def complete(self,request):
            assert request.prompt_version==VERSION
            inputs=json.loads(request.prompt.split('\n',1)[1]);assert inputs['source_pages']==[{'page':1,'text':body,'rows':[]}]
            assert set(inputs)=={'source_pages','source_refs','buyer_requirements','open_buyer_questions','buyer_instruction'}
            return super().complete(request)
    raw={'lines':[dict(source=1,description_source=None,description_cell=None,parent_source=None,quantity=0,duration=None,rate=1,total=2)],
         'conditions':[],'subtotal_source':3,'total_source':4,'observations':[]}
    client.app.state.flow.model=AccountedModelService(repo,SelectionReplay({'commercial_extraction':raw}))
    result=client.post(url,json={'request_key':'selection-reply','method':'ai'})
    assert result.status_code==201,result.text
    assert result.json()['model']['fact_method']=='source_selection'
    assert result.json()['body']['offer']['lines'][0]['quoted_total']=='200'


@pytest.mark.parametrize('change',['supplier','subject','stopped'])
def test_retained_review_withholds_changed_source_identity_or_stopped_case(tmp_path,change):
    client,base,sid,message,url=setup(tmp_path);db=client.app.state.database
    response=client.post(url,json={'request_key':'bound-identity','method':'ai'});assert response.status_code==201,response.text
    if change=='supplier':
        other=next(s['id'] for s in client.get(base).json()['suppliers'] if s['id']!=sid)
        db.execute('UPDATE messages SET supplier_id=? WHERE id=?',(other,message['id']))
    elif change=='subject':db.execute('UPDATE messages SET subject=? WHERE id=?',('A different source identity',message['id']))
    else:db.execute("UPDATE cases SET status='stopped' WHERE id=?",(base.split('/')[-1],))
    result=client.get(url+'/bound-identity');assert result.status_code==200,result.text
    assert result.json()['current'] is False and result.json()['body'] is None


def test_requirement_change_withholds_old_review_and_old_key_never_reprocesses(tmp_path):
    client,base,sid,message,url=setup(tmp_path)
    payload={'request_key':'version-bound-review','method':'ai'}
    assert client.post(url,json=payload).status_code==201
    count=len(client.app.state.database.fetch_all('SELECT * FROM model_calls'))
    revised=client.put(base+'/requirements',json={'requirements':[],'correction_note':'Buyer deliberately removed the old requirements for software QA.'})
    assert revised.status_code==200,revised.text
    result=client.get(url+'/'+payload['request_key']).json()
    assert result['current'] is False and result['body'] is None
    repeated=client.post(url,json=payload);assert repeated.status_code==201 and repeated.json()['current'] is False
    assert len(client.app.state.database.fetch_all('SELECT * FROM model_calls'))==count
