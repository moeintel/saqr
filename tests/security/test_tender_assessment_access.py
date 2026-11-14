"""Buyer identity/CSRF/case rights remain outside tender scoring."""
import pytest
from security.test_identity_access import secure_client, sign_in
from integration.test_tender_matrix import prepare, payload


@pytest.mark.parametrize('role,level',[('operator','owner'),('buyer','view')])
def test_case_operation_or_view_access_cannot_author_tender_scores(tmp_path,role,level):
    with secure_client(tmp_path) as client:
        repo,cid,base,suppliers=prepare(client)
        _,csrf=sign_in(client,subject='tender-user',role=role,case_id=cid,access_level=level)
        body=payload(client,base,suppliers[0])
        assert client.post(base+'/tender-assessments',headers={'X-CSRF-Token':csrf},json=body).status_code==403
        assert not repo.database.fetch_all('SELECT * FROM tender_assessments')


def test_buyer_review_requires_csrf_and_current_case_control(tmp_path):
    with secure_client(tmp_path) as client:
        repo,cid,base,suppliers=prepare(client)
        _,csrf=sign_in(client,subject='tender-owner',role='buyer',case_id=cid,access_level='owner')
        body=payload(client,base,suppliers[0])
        assert client.post(base+'/tender-assessments',json=body).status_code==403
        principal=repo.database.fetch_one("SELECT id FROM principals WHERE subject='tender-owner'")['id']
        client.app.state.access.revoke_case(principal,cid)
        assert client.post(base+'/tender-assessments',headers={'X-CSRF-Token':csrf},json=body).status_code==403
        assert not repo.database.fetch_all('SELECT * FROM tender_assessments')


def test_revocation_after_commit_withholds_assessment_content(tmp_path,monkeypatch):
    with secure_client(tmp_path) as client:
        repo,cid,base,suppliers=prepare(client)
        _,csrf=sign_in(client,subject='tender-late',role='buyer',case_id=cid,access_level='owner')
        principal=repo.database.fetch_one("SELECT id FROM principals WHERE subject='tender-late'")['id']
        body=payload(client,base,suppliers[0]);original=type(repo).get_case_view
        def revoke(self,*args,**kwargs):
            result=original(self,*args,**kwargs)
            client.app.state.access.revoke_case(principal,cid)
            return result
        monkeypatch.setattr(type(repo),'get_case_view',revoke)
        response=client.post(base+'/tender-assessments',headers={'X-CSRF-Token':csrf},json=body)
        assert response.status_code==403,response.text
        assert 'Buyer reviewed the authored criterion evidence' not in response.text
        assert repo.database.fetch_one('SELECT count(*) AS n FROM tender_assessments')['n']==1
