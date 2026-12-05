"""A current advisory draft keeps HOLD and every native source/currentness guard."""
from copy import deepcopy
from datetime import datetime,UTC
from io import BytesIO
from pathlib import Path
import pytest
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject,NameObject,DecodedStreamObject
from conftest import create_case
from saqr.controls.operations import acting_as
from saqr.storage.database import read_json,json_text
from security.test_identity_access import secure_client,sign_in


def authored_pdf():
    writer=PdfWriter();page=writer.add_blank_page(width=400,height=400)
    font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
    page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):writer._add_object(font)})})
    cells=[(20,370,'GBP'),(20,345,'Qty'),(80,345,'Description'),(220,345,'Price'),(290,345,'Extended Price'),
           (20,320,'2'),(80,320,'Authored service'),(220,320,'GBP 10'),(290,320,'GBP 20'),
           (20,290,'Tax GBP 0.'),(20,265,'Grand total GBP 20 including tax.'),
           (20,240,'Valid until 2030-01-01T00:00:00+00:00.')]
    stream=DecodedStreamObject();stream.set_data(' '.join(f'BT /F1 9 Tf 1 0 0 1 {x} {y} Tm ({text}) Tj ET' for x,y,text in cells).encode())
    page[NameObject('/Contents')]=writer._add_object(stream);output=BytesIO();writer.write(output);return output.getvalue()


def upload_and_analyse(client,cid,supplier,method='deterministic'):
    base='/api/cases/'+cid
    upload=client.post(base+'/documents',params={'agent':'comparison','supplier_id':supplier},files={'file':('authored-positioned.pdf',authored_pdf(),'application/pdf')})
    assert upload.status_code==201,upload.text
    response=client.post(base+'/agents/commercial_intelligence/analyses',json={'capability':'comparison','method':method,'document_id':upload.json()['id'],'supplier_id':supplier,'request_key':'authored-advisory-review'})
    assert response.status_code==201,response.text
    return base,upload.json()['id'],response.json()


def draft(client,method='deterministic'):
    repo=client.app.state.repository;actor=client.app.state.access.ensure_development_principal().id
    cid=create_case(repo);client.app.state.access.grant_case(actor,cid,'owner',granted_by=actor)
    supplier=repo.add_supplier(cid,name='Fictional advisory supplier',website=None)
    base,doc,analysis=upload_and_analyse(client,cid,supplier,method)
    return repo,actor,cid,base,doc,analysis


def saved_rows(repo,cid):
    return repo.database.fetch_all('SELECT * FROM agent_analyses WHERE case_id=? ORDER BY id',(cid,))


def test_native_current_advisory_draft_never_promotes_financial_applicability(client):
    repo,actor,cid,base,doc,analysis=draft(client)
    assert analysis['is_stale'] is False
    assert analysis['body']['assessment']['commercial_action']=='HOLD'
    assert any(f['code']=='price_applicability_unresolved' for f in analysis['body']['assessment']['flags'])
    before=saved_rows(repo,cid)
    current=client.get(base+'/agent-analyses/'+analysis['id'])
    assert current.status_code==200 and current.json()['is_stale'] is False
    assert current.json()['body']==analysis['body'] and saved_rows(repo,cid)==before
    with acting_as(actor):
        assert repo.verified_document_pages(cid,doc)
        assert repo.financial_source_contexts(cid)=={}
    assert not repo.quotations(cid)
    assert not repo.database.fetch_all("SELECT * FROM model_calls WHERE provider!='deterministic_table_extraction'")


@pytest.mark.parametrize('change',['original','representation','cross_case_document','malformed_offer','stop','requirements'])
def test_changed_or_unverified_advisory_sources_stay_stale(client,change):
    repo,actor,cid,base,doc,analysis=draft(client);assert analysis['is_stale'] is False
    if change=='original':
        source=repo.database.fetch_one('SELECT storage_path FROM documents WHERE id=?',(doc,))
        path=Path(source['storage_path']);path.write_bytes(path.read_bytes()+b'changed')
    elif change=='representation':
        source=repo.database.fetch_one('SELECT pages_json FROM documents WHERE id=?',(doc,));pages=read_json(source['pages_json']);pages[0]['text']+='\nUnretained wording'
        repo.database.execute('UPDATE documents SET pages_json=? WHERE id=?',(json_text(pages),doc))
    elif change=='cross_case_document':
        other=create_case(repo,title='Different source case');client.app.state.access.grant_case(actor,other,'owner',granted_by=actor)
        sid=repo.add_supplier(other,name='Other fictional source',website=None);_,otherdoc,_=upload_and_analyse(client,other,sid)
        repo.database.execute('UPDATE agent_analyses SET document_id=? WHERE id=?',(otherdoc,analysis['id']))
    elif change=='malformed_offer':
        body=deepcopy(analysis['body']);body['offer']['lines'][0]['quoted_total']='999'
        repo.database.execute('UPDATE agent_analyses SET body_json=? WHERE id=?',(json_text(body),analysis['id']))
    elif change=='stop':repo.stop_case(cid,'Buyer stopped this fictional currentness fixture')
    else:repo.revise_requirements(cid,[],None,'Buyer changed this fictional scope',1)
    response=client.get(base+'/agent-analyses/'+analysis['id'])
    assert response.status_code==200 and response.json()['is_stale'] is True


def test_currentness_compares_assessment_without_rewriting_history(client,monkeypatch):
    import saqr.workflows.agent_documents as documents
    repo,actor,cid,base,doc,analysis=draft(client);before=saved_rows(repo,cid);original=documents.analyse_offer
    def changed(*args,**kwargs):
        value=original(*args,**kwargs);value['unknowns']=[*value['unknowns'],'New material applicability issue'];return value
    monkeypatch.setattr(documents,'analyse_offer',changed)
    value=client.get(base+'/agent-analyses/'+analysis['id']).json()
    assert value['is_stale'] is True and value['body']==analysis['body']
    assert saved_rows(repo,cid)==before


def test_late_stop_after_source_io_is_stale(client,monkeypatch):
    import saqr.workflows.agent_documents as documents
    repo,actor,cid,base,doc,analysis=draft(client);original=documents.analyse_offer
    def stopped(*args,**kwargs):
        value=original(*args,**kwargs);repo.stop_case(cid,'Late buyer Stop during this isolated read');return value
    monkeypatch.setattr(documents,'analyse_offer',stopped)
    assert client.get(base+'/agent-analyses/'+analysis['id']).json()['is_stale'] is True


def test_time_only_expiry_rechecks_the_explicit_full_moment(client,monkeypatch):
    import saqr.agents.commercial_analysis as commercial
    repo,actor,cid,base,doc,analysis=draft(client)
    assert analysis['body']['assessment']['validity']['status']=='valid'
    original_datetime=datetime
    class Later(datetime):
        @classmethod
        def now(cls,tz=None):return original_datetime(2031,1,1,tzinfo=UTC)
    monkeypatch.setattr(commercial,'datetime',Later)
    assert client.get(base+'/agent-analyses/'+analysis['id']).json()['is_stale'] is True


def test_wrong_case_analysis_route_never_returns_the_draft(client):
    repo,actor,cid,base,doc,analysis=draft(client)
    other=create_case(repo,title='Different reader case');client.app.state.access.grant_case(actor,other,'owner',granted_by=actor)
    response=client.get('/api/cases/'+other+'/agent-analyses/'+analysis['id'])
    assert response.status_code==404 and 'Authored service' not in response.text


def test_late_native_access_revocation_withholds_advisory_body(tmp_path,monkeypatch):
    with secure_client(tmp_path) as client:
        repo=client.app.state.repository;cid=create_case(repo);sid=repo.add_supplier(cid,name='Protected fictional source',website=None)
        _,csrf=sign_in(client,subject='advisory-buyer',role='buyer',case_id=cid,access_level='owner');client.headers['X-CSRF-Token']=csrf
        principal=repo.database.fetch_one("SELECT id FROM principals WHERE subject='advisory-buyer'")['id']
        base,doc,analysis=upload_and_analyse(client,cid,sid);assert analysis['is_stale'] is False
        original=type(repo).verified_document_pages
        def revoked(self,*args,**kwargs):
            pages=original(self,*args,**kwargs);client.app.state.access.revoke_case(principal,cid);return pages
        monkeypatch.setattr(type(repo),'verified_document_pages',revoked)
        response=client.get(base+'/agent-analyses/'+analysis['id'])
        assert response.status_code==403 and 'Authored service' not in response.text


def test_original_review_state_change_invalidates_prior_advisory_without_promotion(client):
    from test_document_coverage import prepared_case,payload
    actor,cid,doc,_=prepared_case(client,'Quantity 2 units.\nGBP\nFictional source context only; no agreed quotation.')
    repo=client.app.state.repository;base='/api/cases/'+cid
    sid=client.post(base+'/suppliers',json={'name':'Fictional source owner'}).json()['id']
    response=client.post(base+'/agents/commercial_intelligence/analyses',json={'document_id':doc,'supplier_id':sid,'method':'deterministic','request_key':'before-original-review'})
    assert response.status_code==201 and response.json()['is_stale'] is False,response.text
    analysis=response.json();before=saved_rows(repo,cid)
    path=base+'/working-brief/document-coverage';coverage=client.get(path).json();assert not coverage['complete']
    checked=client.post(path,json=payload(coverage));assert checked.status_code==200,checked.text
    assert client.get(path).json()['complete']
    assert client.get(base+'/agent-analyses/'+analysis['id']).json()['is_stale'] is True
    assert saved_rows(repo,cid)==before
    with acting_as(actor):assert repo.financial_source_contexts(cid)=={}
    assert not repo.quotations(cid)


def test_ai_table_review_version_requires_a_fresh_key_without_rerunning_history(client):
    from saqr.language.extraction.commercial import REVIEW_VERSION
    from saqr.model_service.service import ReplayModelService
    client.app.state.flow.model=ReplayModelService({'commercial_review':{'observations':[]}})
    repo,actor,cid,base,doc,analysis=draft(client,method='ai')
    assert analysis['is_stale'] is False and analysis['model']['prompt_version']==REVIEW_VERSION
    assert analysis['model']['fact_method']=='explicit_table'
    prior=saved_rows(repo,cid)[0];older=read_json(prior['model_json']);older['prompt_version']='commercial-review-v3-complete-source'
    repo.database.execute('UPDATE agent_analyses SET model_json=? WHERE id=?',(json_text(older),analysis['id']))
    historical=saved_rows(repo,cid);calls=repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(cid,))
    assert client.get(base+'/agent-analyses/'+analysis['id']).json()['is_stale'] is True
    payload={'capability':'comparison','method':'ai','document_id':doc,'supplier_id':analysis['supplier_id'],'request_key':'authored-advisory-review'}
    repeated=client.post(base+'/agents/commercial_intelligence/analyses',json=payload)
    assert repeated.status_code==201 and repeated.json()['is_stale'] is True
    assert repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(cid,))==calls
    assert saved_rows(repo,cid)==historical
    fresh=client.post(base+'/agents/commercial_intelligence/analyses',json={**payload,'request_key':'fresh-version-review'})
    assert fresh.status_code==201 and fresh.json()['is_stale'] is False
    assert fresh.json()['model']['prompt_version']==REVIEW_VERSION
    assert repo.database.fetch_one('SELECT body_json,model_json FROM agent_analyses WHERE id=?',(analysis['id'],))=={k:historical[0][k] for k in ['body_json','model_json']}


@pytest.mark.parametrize('provider,fact_method,prompt_version',[
    ('deterministic_table_extraction','explicit_table','commercial-review-v3-complete-source'),
    ('openai_compatible','model_extraction','commercial-extraction-v3-shared-pages'),
    ('openai_compatible','explicit_table','commercial-source-selection-v1'),
])
def test_review_version_does_not_reclassify_fallback_or_other_financial_methods(client,provider,fact_method,prompt_version):
    repo,actor,cid,base,doc,analysis=draft(client)
    model={**analysis['model'],'provider':provider,'fact_method':fact_method,'prompt_version':prompt_version}
    repo.database.execute('UPDATE agent_analyses SET model_json=? WHERE id=?',(json_text(model),analysis['id']))
    value=client.get(base+'/agent-analyses/'+analysis['id']).json()
    assert value['is_stale'] is False and value['body']['assessment']['commercial_action']=='HOLD'
