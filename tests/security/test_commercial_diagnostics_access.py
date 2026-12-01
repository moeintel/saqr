"""Private rejected drafts obey the same native case and late-access boundary."""
from conftest import create_case
from test_settings_center import client_for, sign_in
from test_commercial_intelligence import TEXT, offer
from saqr.model_service.service import ReplayModelService


def retained(client):
    repo=client.app.state.repository
    case=create_case(repo)
    actor,csrf=sign_in(client,'review-owner','buyer',case_id=case,access_level='owner')
    headers={'X-CSRF-Token':csrf,'X-Saqr-Money-Contract':'decimal-v1'}
    base='/api/cases/'+case
    supplier=client.post(base+'/suppliers',json={'name':'Fictional diagnostic supplier'},headers=headers).json()['id']
    doc=client.post(base+'/documents',params={'agent':'comparison','supplier_id':supplier},headers=headers,
        files={'file':('fixture.txt',TEXT.encode(),'text/plain')}).json()['id']
    raw=offer();raw['lines'][0]['unit_rate']='999'
    client.app.state.flow.model=ReplayModelService({'commercial_extraction':raw})
    response=client.post(base+'/agents/comparison/analyses',headers=headers,
        json={'document_id':doc,'supplier_id':supplier,'request_key':'private-review','retain_diagnostics':True})
    assert response.status_code==409,response.text
    path=base+'/agent-analysis-requests/private-review'
    assert client.get(path).json()['diagnostic']['content']==raw
    return repo,case,actor,path


def test_unassigned_buyer_and_admin_do_not_receive_rejected_drafts(tmp_path):
    client=client_for(tmp_path)
    repo,case,actor,path=retained(client)
    for who,role in [('unassigned-reviewer','buyer'),('review-admin','workspace_admin')]:
        sign_in(client,who,role)
        denied=client.get(path)
        assert denied.status_code==403
        assert '999' not in denied.text


def test_late_revocation_withholds_the_entire_draft(tmp_path,monkeypatch):
    from saqr.storage.repository import CaseRepository
    client=client_for(tmp_path)
    repo,case,actor,path=retained(client)
    source=CaseRepository.verified_document_pages
    def revoke(scoped,*args,**kwargs):
        result=source(scoped,*args,**kwargs)
        client.app.state.access.revoke_case(actor,case)
        return result
    monkeypatch.setattr(CaseRepository,'verified_document_pages',revoke)
    response=client.get(path)
    assert response.status_code==403
    assert '999' not in response.text
