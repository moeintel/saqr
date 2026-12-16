"""Commercial proposals and buyer recording obey current native authority."""
from saqr.storage.database import utc_now
import pytest

from conftest import create_case
from test_identity_access import secure_client, sign_in
from integration.test_integrity_remediation import structured_offer
from saqr.model_service.service import ReplayModelService


@pytest.mark.parametrize('change', ['grant', 'role', 'identity'])
def test_revocation_after_model_before_analysis_publication(tmp_path, monkeypatch, change):
    import saqr.workflows.agent_documents as documents
    with secure_client(tmp_path) as client:
        repo = client.app.state.repository
        cid = create_case(repo)
        sid = repo.add_supplier(cid, name='Protected offer supplier', website=None)
        _, csrf = sign_in(client, subject='commercial-buyer', role='buyer', case_id=cid, access_level='owner')
        principal = repo.database.fetch_one("SELECT id FROM principals WHERE subject='commercial-buyer'")['id']
        raw, text = structured_offer()
        client.app.state.flow.model = ReplayModelService({'commercial_extraction':raw})
        base = '/api/cases/' + cid
        headers = {'X-CSRF-Token':csrf}
        upload = client.post(base+'/documents', params={'agent':'comparison','supplier_id':sid},
            files={'file':('offer.txt',text.encode(),'text/plain')}, headers=headers)
        assert upload.status_code == 201, upload.text
        original = documents.analyse_offer
        def revoke(*args, **kwargs):
            result = original(*args, **kwargs)
            if change == 'grant': client.app.state.access.revoke_case(principal, cid)
            elif change == 'role': client.app.state.access.remove_role(principal, 'buyer')
            else: repo.database.execute("UPDATE principals SET status='disabled' WHERE id=?", (principal,))
            return result
        monkeypatch.setattr(documents, 'analyse_offer', revoke)
        response = client.post(base+'/agents/comparison/analyses', headers=headers,
            json={'document_id':upload.json()['id'],'supplier_id':sid,'request_key':'late-publication'})
        assert response.status_code == 403, response.text
        assert not repo.database.fetch_all('SELECT * FROM agent_analyses WHERE case_id=?', (cid,))
        assert repo.database.fetch_one('SELECT status FROM agent_analysis_requests WHERE case_id=?', (cid,))['status'] == 'failed'
        assert repo.database.fetch_one('SELECT count(*) AS n FROM model_calls')['n'] == 1


@pytest.mark.parametrize('change', ['grant', 'role', 'identity'])
def test_direct_quotation_record_rechecks_authority_at_writer(tmp_path, monkeypatch, change):
    with secure_client(tmp_path) as client:
        repo = client.app.state.repository; cid = create_case(repo)
        sid = repo.add_supplier(cid, name='Protected offer supplier', website=None)
        raw, text = structured_offer()
        evidence = repo.add_evidence(cid, dict(supplier_id=sid,claim_key='quotation',claim_type='commercial_terms',
            value={},evidence_status='supplier_stated',source_label='Authored offer',passage=text,scope='quotation'))
        _, csrf = sign_in(client, subject='record-buyer',role='buyer',case_id=cid,access_level='owner')
        principal = repo.database.fetch_one("SELECT id FROM principals WHERE subject='record-buyer'")['id']
        original = type(repo).require_supplier
        def revoke(self, *args):
            supplier = original(self, *args)
            if change == 'grant': client.app.state.access.revoke_case(principal,cid)
            elif change == 'role': client.app.state.access.remove_role(principal,'buyer')
            else: repo.database.execute("UPDATE principals SET status='disabled' WHERE id=?",(principal,))
            return supplier
        monkeypatch.setattr(type(repo),'require_supplier',revoke)
        response=client.post('/api/cases/'+cid+'/quotations',headers={'X-CSRF-Token':csrf},
            json={'supplier_id':sid,'currency':'AED','commercial':raw,'source_evidence_id':evidence})
        assert response.status_code == 403, response.text
        assert not repo.quotations(cid)


def test_analysis_revocation_after_commit_withholds_content(tmp_path, monkeypatch):
    import saqr.workflows.agent_documents as documents
    with secure_client(tmp_path) as client:
        repo=client.app.state.repository; cid=create_case(repo)
        sid=repo.add_supplier(cid,name='Protected offer supplier',website=None)
        _,csrf=sign_in(client,subject='after-commit',role='buyer',case_id=cid,access_level='owner')
        principal=repo.database.fetch_one("SELECT id FROM principals WHERE subject='after-commit'")['id']
        raw,text=structured_offer();client.app.state.flow.model=ReplayModelService({'commercial_extraction':raw})
        base='/api/cases/'+cid; headers={'X-CSRF-Token':csrf}
        upload=client.post(base+'/documents',headers=headers,params={'agent':'comparison','supplier_id':sid},
            files={'file':('offer.txt',text.encode(),'text/plain')})
        assert upload.status_code == 201
        original=documents.get_analysis
        def revoke(*args):
            client.app.state.access.revoke_case(principal,cid)
            return original(*args)
        monkeypatch.setattr(documents,'get_analysis',revoke)
        response=client.post(base+'/agents/comparison/analyses',headers=headers,
            json={'document_id':upload.json()['id'],'supplier_id':sid,'request_key':'commit-then-revoke'})
        assert response.status_code == 403, response.text
        assert 'conditional_total' not in response.text
        assert len(repo.database.fetch_all('SELECT * FROM agent_analyses WHERE case_id=?',(cid,))) == 1


@pytest.mark.parametrize('barrier',['add_quotation','get_case_view'])
def test_quotation_revocation_after_commit_withholds_content(tmp_path,monkeypatch,barrier):
    with secure_client(tmp_path) as client:
        repo=client.app.state.repository;cid=create_case(repo)
        sid=repo.add_supplier(cid,name='Protected offer supplier',website=None)
        raw,text=structured_offer()
        evidence=repo.add_evidence(cid,dict(supplier_id=sid,claim_key='quotation',claim_type='commercial_terms',
            value={},evidence_status='supplier_stated',source_label='Authored offer',passage=text,scope='quotation'))
        _,csrf=sign_in(client,subject='record-after-commit',role='buyer',case_id=cid,access_level='owner')
        principal=repo.database.fetch_one("SELECT id FROM principals WHERE subject='record-after-commit'")['id']
        original=getattr(type(repo),barrier)
        def revoke(self,*args,**kwargs):
            result=original(self,*args,**kwargs)
            client.app.state.access.revoke_case(principal,cid)
            return result
        monkeypatch.setattr(type(repo),barrier,revoke)
        response=client.post('/api/cases/'+cid+'/quotations',headers={'X-CSRF-Token':csrf},
            json={'supplier_id':sid,'currency':'AED','commercial':raw,'source_evidence_id':evidence})
        assert response.status_code == 403, response.text
        assert 'Protected offer supplier' not in response.text
        assert len(repo.quotations(cid)) == 1


@pytest.mark.parametrize('change',['grant','role','identity'])
def test_verified_financial_source_cannot_publish_after_native_rights_revocation(tmp_path,monkeypatch,change):
    from integration.test_commercial_source_journeys import financial_offer,retained_document,cost_record
    with secure_client(tmp_path) as client:
        repo=client.app.state.repository;cid=create_case(repo);base='/api/cases/'+cid
        repo.revise_requirements(cid,[{'key':'available','label':'Available','value':True,'mandatory':True,'operator':'true'}],None,
            'Authored availability requirement for the source control',1)
        case=repo.require_case(cid)
        completion={**case['completion'],'minimum_qualified_suppliers':1,'tco':{'years':3,'components':[{'key':'maintenance','label':'Maintenance','period':'annual'}]}}
        repo.revise_authority(cid,{**case['mandate'],'allowed_actions':['compare_offers']},completion,'Authored source-authority control',1)
        sid=repo.add_supplier(cid,name='Protected financial source supplier',website=None)
        repo.add_evidence(cid,dict(supplier_id=sid,claim_key='available',claim_type='availability',value=True,
            evidence_status='supported',source_label='Authored availability',passage='Available.',observed_at=utc_now()))
        _,csrf=sign_in(client,subject='financial-source-buyer',role='buyer',case_id=cid,access_level='owner')
        client.headers['X-CSRF-Token']=csrf
        principal=repo.database.fetch_one("SELECT id FROM principals WHERE subject='financial-source-buyer'")['id']
        raw,text=financial_offer('100');doc=retained_document(client,base,sid,text)
        eid=repo.add_evidence(cid,dict(supplier_id=sid,document_id=doc,claim_key='quotation',claim_type='commercial_terms',value={},
            evidence_status='supported',source_label='Native protected quote',passage=text))
        quote=client.post(base+'/quotations',json={'supplier_id':sid,'commercial':raw,'source_evidence_id':eid})
        assert quote.status_code==201,quote.text
        cost_record(client,base,sid,'20')
        positive=client.post(base+'/compare');assert positive.status_code==200 and positive.json()['status']=='decision_ready',positive.text
        prior=repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?',(cid,))
        original=repo.financial_source_contexts
        def revoke(*args,**kwargs):
            context=original(*args,**kwargs)
            if change=='grant':client.app.state.access.revoke_case(principal,cid)
            elif change=='role':client.app.state.access.remove_role(principal,'buyer')
            else:repo.database.execute("UPDATE principals SET status='disabled' WHERE id=?",(principal,))
            return context
        monkeypatch.setattr(repo,'financial_source_contexts',revoke)
        rejected=client.post(base+'/compare')
        assert rejected.status_code==403,rejected.text
        assert 'comparison' not in rejected.json() and 'Protected financial' not in rejected.text
        assert repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?',(cid,))==prior
