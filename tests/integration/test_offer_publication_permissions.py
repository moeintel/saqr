"""Final native publication pins the actual permit; every transport is offline."""
from copy import deepcopy
from decimal import Decimal
import pytest
from saqr.controls.access import AccessService
from saqr.controls.local_workspace import ACTOR
from saqr.controls.operations import acting_as
from saqr.controls.provider_data import ProviderDataPermissions
from saqr.model_service.local_workspace import BuyerModel
from saqr.model_service.service import ModelResponse
from saqr.storage.database import utc_now
from saqr.workflows import agent_documents,reply_offer
from test_commercial_source_journeys import financial_offer
from test_goal_first_intake import enable,create
from test_shared_budget import PaidFixture,mandate

TEXT='We cannot meet the requested delivery date.\nWe can deliver in 20 days instead.'
PACKET=dict(kind='counteroffer',basis=dict(first=0,last=1),changed_terms=[dict(category='delivery',first=1,last=1)],buyer_requests=[],prerequisites=[],questions=[],offer=None)


class OfflinePaid(PaidFixture):
    reply_source_selection=True
    def complete(self,request):
        self.calls+=1
        content=PACKET if request.task=='clarification' else {'observations':[]} if request.task=='commercial_review' else financial_offer('100')[0]
        # A provider cannot attest its own native publication permission.
        return ModelResponse(content,'openai_compatible',self.model_id,'1',1,*self.units,finish_reason='stop',
            publication_permission={'id':'forged-provider-permit','source_digest':'forged','provider_binding':'forged','task':'forged'})


def table_pdf():
    from io import BytesIO
    from pypdf import PdfWriter
    from pypdf.generic import DictionaryObject,NameObject,DecodedStreamObject
    writer=PdfWriter();page=writer.add_blank_page(width=612,height=792)
    font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
    page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):writer._add_object(font)})})
    cells=[(40,750,'AED'),(40,700,'Qty'),(140,700,'Description'),(450,700,'Price'),
           (40,680,'1'),(140,680,'Goods'),(450,680,'AED 100'),
           (40,640,'Grand total'),(450,640,'AED 100'),(40,600,'Valid until 2099-12-31 UTC.')]
    stream=DecodedStreamObject();stream.set_data('\n'.join(f'BT /F1 10 Tf 1 0 0 1 {x} {y} Tm ({text}) Tj ET' for x,y,text in cells).encode())
    page[NameObject('/Contents')]=writer._add_object(stream)
    output=BytesIO();writer.write(output);return output.getvalue()


def setup(client,route,monkeypatch):
    for key in ['SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION']:monkeypatch.setenv(key,'1')
    enable(client);case=create(client)['id'];repo=client.app.state.repository;base='/api/cases/'+case
    sid=client.post(base+'/suppliers',json={'name':'Authored offline supplier'}).json()['id']
    mandate(repo,case,'1');provider=OfflinePaid();model=BuyerModel(repo,provider);client.app.state.flow.model=model
    if route=='reply':
        mid='message_1234567890abcdef'
        repo.database.execute("INSERT INTO messages(id,case_id,supplier_id,direction,subject,body,status,dedupe_key,created_at) VALUES(?,?,?,'inbound','Fictional saved reply',?,'needs_review','final-permission',?)",(mid,case,sid,TEXT,utc_now()))
        endpoint=base+'/messages/'+mid+'/offer-review';payload=dict(request_key='final-permission',method='ai');task='clarification';module=reply_offer
    else:
        body=table_pdf() if route=='table' else financial_offer('100')[1].encode()
        uploaded=client.post(base+'/documents',params={'agent':'comparison','supplier_id':sid},files={'file':('fictional.pdf' if route=='table' else 'fictional.txt',body,'application/pdf' if route=='table' else 'text/plain')})
        assert uploaded.status_code==201,uploaded.text
        state=client.get(base+'/working-brief').json()
        settled=client.post(base+'/working-brief/inputs/finalize',json=dict(request_key='settle-permission-fixture',
            expected_draft_version=state['draft_version'],expected_input_version=state['input_version'],document_ids=[uploaded.json()['id']]))
        assert settled.status_code==200,settled.text
        endpoint=base+'/agents/commercial_intelligence/analyses';payload=dict(document_id=uploaded.json()['id'],supplier_id=sid,request_key='final-permission')
        task='commercial_review' if route=='table' else 'commercial_extraction';module=agent_documents
    with acting_as(ACTOR):
        permit=ProviderDataPermissions(repo).approve(case_id=case,provider_binding=model.binding_id,tasks=[task],approved_by=ACTOR,terms_confirmed=True,hours=1,reason='Authored offline fixture and reviewed synthetic purpose; no external network or real buyer source processing.')
    return repo,case,model,provider,endpoint,payload,task,module,permit


def accounting(repo):
    result={table:deepcopy(repo.database.fetch_all('SELECT * FROM '+table)) for table in ['model_calls','budget_reservations','runtime_operations']}
    result['receipts']={path.name:path.read_bytes() for path in (repo.database.path.parent/'model-usage-receipts').glob('model_*.json')}
    return result


@pytest.mark.parametrize('route',['document','table','reply'])
@pytest.mark.parametrize('change',['none','expiry','revoked','replacement','owner_role_lost'])
def test_original_permission_is_rechecked_after_model_completion_under_final_writer(client,monkeypatch,route,change):
    repo,case,model,provider,endpoint,payload,task,module,permit=setup(client,route,monkeypatch)
    original=module._record_model_call;observed={};proofs=[]
    def after(repository,cid,attribution,status,*args,**kwargs):
        result=original(repository,cid,attribution,status,*args,**kwargs)
        if status=='succeeded':
            observed['accounting']=accounting(repo);proofs.append(deepcopy(attribution['publication_permission']))
            if change in {'expiry','replacement'}:repo.database.execute("UPDATE provider_data_approvals SET expires_at='2000-01-01T00:00:00+00:00' WHERE id=?",(permit['id'],))
            elif change=='revoked':repo.database.execute('UPDATE provider_data_approvals SET revoked_at=? WHERE id=?',(utc_now(),permit['id']))
            elif change=='owner_role_lost':AccessService(repo.database).remove_role(ACTOR,'data_owner')
            if change=='replacement':
                ProviderDataPermissions(repo).approve(case_id=case,provider_binding=model.binding_id,tasks=[task],approved_by=ACTOR,terms_confirmed=True,hours=1,reason='Explicit successor synthetic fixture approval; it cannot replace the original dispatch permit identity.')
        return result
    monkeypatch.setattr(module,'_record_model_call',after)
    check=ProviderDataPermissions.require_publication;locks=[]
    def locked(self,*args,**kwargs):
        con=self.database._read_connection.get();locks.append(con is not None and con.in_transaction)
        return check(self,*args,**kwargs)
    monkeypatch.setattr(ProviderDataPermissions,'require_publication',locked)
    quotes=repo.quotations(case)
    with acting_as(ACTOR):response=client.post(endpoint,json=payload)
    assert response.status_code==(201 if change=='none' else 403),response.text
    assert provider.calls==1 and locks==[True]
    assert proofs[0]['id']==permit['id'] and proofs[0]['provider_binding']==model.binding_id and proofs[0]['task']==task
    assert 'forged' not in str(proofs)
    assert accounting(repo)==observed['accounting']
    assert observed['accounting']['model_calls'][0]['status']=='succeeded'
    assert observed['accounting']['model_calls'][0]['input_units']==100
    assert observed['accounting']['model_calls'][0]['output_units']==50
    reservation=observed['accounting']['budget_reservations'][0]
    assert reservation['status']=='settled' and Decimal(reservation['charged_aed'])>0
    assert repo.quotations(case)==quotes and not repo.database.fetch_all('SELECT * FROM outbox')
    if route=='reply':
        row=repo.database.fetch_one('SELECT * FROM reply_offer_reviews WHERE case_id=?',(case,))
        assert row['status']==('proposed' if change=='none' else 'failed')
        assert bool(row['body_json']) is (change=='none')
    else:
        assert len(repo.database.fetch_all('SELECT * FROM agent_analyses WHERE case_id=?',(case,)))==(1 if change=='none' else 0)
        assert repo.database.fetch_one('SELECT status FROM agent_analysis_requests WHERE case_id=?',(case,))['status']==('completed' if change=='none' else 'failed')
    if change!='none':
        with acting_as(ACTOR):again=client.post(endpoint,json=payload)
        assert again.status_code==409 and provider.calls==1 and accounting(repo)==observed['accounting']


@pytest.mark.parametrize('change',['missing','extra','task','binding','digest'])
def test_live_result_without_exact_native_publication_proof_is_withheld(client,monkeypatch,change):
    repo,case,model,provider,endpoint,payload,task,module,permit=setup(client,'reply',monkeypatch)
    original=module._record_model_call
    def corrupt(repository,cid,attribution,status,*args,**kwargs):
        result=original(repository,cid,attribution,status,*args,**kwargs)
        if status=='succeeded':
            if change=='missing':attribution.pop('publication_permission')
            elif change=='extra':attribution['publication_permission']['prompt']='not permitted metadata'
            elif change=='task':attribution['publication_permission']['task']='commercial_review'
            elif change=='binding':attribution['publication_permission']['provider_binding']='wrong-binding'
            else:attribution['publication_permission']['source_digest']='wrong-digest'
        return result
    monkeypatch.setattr(module,'_record_model_call',corrupt)
    with acting_as(ACTOR):response=client.post(endpoint,json=payload)
    assert response.status_code==403,response.text
    assert provider.calls==1 and repo.database.fetch_one('SELECT body_json FROM reply_offer_reviews WHERE case_id=?',(case,))['body_json'] is None


@pytest.mark.parametrize('route',['document','reply'])
def test_late_permission_failure_keeps_unknown_usage_and_full_original_reservation(client,monkeypatch,route):
    repo,case,model,provider,endpoint,payload,task,module,permit=setup(client,route,monkeypatch)
    provider.units=(None,None);original=module._record_model_call;observed={}
    def expire(repository,cid,attribution,status,*args,**kwargs):
        result=original(repository,cid,attribution,status,*args,**kwargs)
        if status=='succeeded':
            observed['accounting']=accounting(repo)
            repo.database.execute("UPDATE provider_data_approvals SET expires_at='2000-01-01T00:00:00+00:00' WHERE id=?",(permit['id'],))
        return result
    monkeypatch.setattr(module,'_record_model_call',expire)
    with acting_as(ACTOR):response=client.post(endpoint,json=payload)
    assert response.status_code==403,response.text
    assert provider.calls==1 and accounting(repo)==observed['accounting']
    call=observed['accounting']['model_calls'][0]
    assert call['usage_state']=='unknown' and call['input_units'] is None and call['output_units'] is None
    reservation=observed['accounting']['budget_reservations'][0]
    assert reservation['status']=='uncertain' and reservation['charged_aed']==reservation['reserved_aed']
    assert Decimal(reservation['reserved_aed'])>0


@pytest.mark.parametrize('route',['document','reply'])
def test_permission_expiring_during_final_context_read_is_checked_after_that_read(client,monkeypatch,route):
    import inspect
    from datetime import datetime,timedelta
    from saqr.controls import provider_data
    from saqr.storage.repository import CaseRepository
    repo,case,model,provider,endpoint,payload,task,module,permit=setup(client,route,monkeypatch)
    outcome=module._record_model_call;fingerprint=CaseRepository.context_fingerprint;observed={}
    class ExpiredClock(datetime):
        @classmethod
        def now(cls,tz=None):return datetime.now(tz)+timedelta(hours=2)
    def completed(repository,cid,attribution,status,*args,**kwargs):
        result=outcome(repository,cid,attribution,status,*args,**kwargs)
        if status=='succeeded':observed['accounting']=accounting(repo)
        return result
    def final_read(self,*args,**kwargs):
        result=fingerprint(self,*args,**kwargs)
        caller=inspect.currentframe().f_back.f_code.co_name
        con=self.database._read_connection.get()
        if (observed.get('accounting') and not observed.get('expired') and con is not None and con.in_transaction
                and self.database.path==repo.database.path and caller in {'analyse_document','prepare'}):
            monkeypatch.setattr(provider_data,'datetime',ExpiredClock)
            observed['expired']=True
        return result
    monkeypatch.setattr(module,'_record_model_call',completed)
    monkeypatch.setattr(CaseRepository,'context_fingerprint',final_read)
    with acting_as(ACTOR):response=client.post(endpoint,json=payload)
    assert observed.get('expired') and response.status_code==403,response.text
    assert provider.calls==1 and accounting(repo)==observed['accounting']
    if route=='reply':assert repo.database.fetch_one('SELECT body_json FROM reply_offer_reviews WHERE case_id=?',(case,))['body_json'] is None
    else:assert not repo.database.fetch_all('SELECT * FROM agent_analyses WHERE case_id=?',(case,))
