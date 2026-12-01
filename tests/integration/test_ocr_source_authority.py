import shutil
import pytest
from saqr.controls.operations import acting_as
from saqr.storage.working_brief import WorkingBrief
from test_document_coverage import prepared_case,payload
from ocr_fixtures import scan_bytes


def test_uploaded_ocr_requires_current_full_original_review_before_financial_use(client,monkeypatch):
    if not shutil.which('tesseract'):pytest.skip('Optional local OCR engine unavailable')
    pytest.importorskip('pypdfium2')
    actor,case,doc,_=prepared_case(client,constructed=True);repo=client.app.state.repository;base=f'/api/cases/{case}'
    with acting_as(actor):supplier=repo.add_supplier(case,name='Authored OCR supplier',website=None,data_label='development_fixture')
    uploaded=client.post(base+f'/documents?agent=commercial_intelligence&capability=comparison&supplier_id={supplier}',files={'file':('authored.pdf',scan_bytes(),'application/pdf')})
    assert uploaded.status_code==201,uploaded.text
    scanned=uploaded.json()['id'];read=client.get(base+'/documents/'+scanned).json();assert read['pages'][0]['reading']['original_review_required']
    state=client.get(base+'/working-brief').json()
    settled=client.post(base+'/working-brief/inputs/finalize',json={'request_key':'include-ocr','expected_draft_version':state['draft_version'],'expected_input_version':state['input_version'],'document_ids':[doc,scanned]});assert settled.status_code==200,settled.text
    assert scanned not in repo.financial_source_contexts(case,document_id=scanned)
    path=base+'/working-brief/document-coverage';projected=client.get(path).json();body=payload(projected)
    assert client.post(path,json={**body,'original_documents_reviewed':False}).status_code==422
    confirmed=client.post(path,json=body);assert confirmed.status_code==200,confirmed.text
    assert scanned in repo.financial_source_contexts(case,document_id=scanned)
    from saqr.integrations.documents import ocr
    identity=ocr.engine_identity
    with monkeypatch.context() as patch:
        def upgraded(**kwargs):
            command,meta=identity(**kwargs)
            return command,{**meta,'data_sha256':'0'*64}
        patch.setattr(ocr,'engine_identity',upgraded)
        assert scanned not in repo.financial_source_contexts(case,document_id=scanned)
    state=WorkingBrief(repo).projection(case)
    WorkingBrief(repo).statement(case,{'request_key':'change-after-ocr','expected_draft_version':state['draft_version'],'message':'The source context changed; re-review every original.'},actor)
    assert scanned not in repo.financial_source_contexts(case,document_id=scanned)
    assert not repo.database.fetch_all('SELECT * FROM model_calls')
    assert not repo.database.fetch_all('SELECT * FROM outbox')


def test_upload_holds_source_capacity_and_stopped_case_withholds_late_text(client,monkeypatch):
    import importlib
    from saqr.controls.operations import RuntimeControl
    actor,case,_,_=prepared_case(client,constructed=True)
    repo=client.app.state.repository;runtime=RuntimeControl(repo.database)
    original=importlib.import_module('saqr.api.app').extract_pages
    before=repo.database.fetch_one('SELECT COUNT(*) n FROM documents WHERE case_id=?',(case,))['n']
    def stop_during_read(path,media):
        assert runtime.snapshot()['active_operations']==1
        repo.stop_case(case,'Buyer stopped this authored upload while its reader was active')
        return original(path,media)
    monkeypatch.setattr(importlib.import_module('saqr.api.app'),'extract_pages',stop_during_read)
    result=client.post(f'/api/cases/{case}/documents',files={'file':('late.txt',b'GBP 250.00','text/plain')})
    assert result.status_code==503,result.text
    assert 'stopped' in result.text
    assert not list((client.app.state.documents/case).glob('*late.txt'))
    assert runtime.snapshot()['active_operations']==0
    assert repo.database.fetch_one('SELECT COUNT(*) n FROM documents WHERE case_id=?',(case,))['n']==before
    assert repo.database.fetch_one("SELECT COUNT(*) n FROM runtime_operations WHERE kind='source' AND state='failed'")['n']==1


def test_draining_runtime_refuses_upload_before_opening_a_source(client,monkeypatch):
    import importlib
    from saqr.controls.operations import RuntimeControl
    actor,case,_,_=prepared_case(client,constructed=True)
    repo=client.app.state.repository;runtime=RuntimeControl(repo.database)
    runtime.set_draining(actor=actor,reason='Close new work for the authored upload admission check',expected_version=runtime.snapshot()['version'])
    monkeypatch.setattr(importlib.import_module('saqr.api.app'),'extract_pages',lambda *a:pytest.fail('Closed admission must not read the file'))
    result=client.post(f'/api/cases/{case}/documents',files={'file':('not-opened.txt',b'GBP 250.00','text/plain')})
    assert result.status_code==503,result.text
    assert runtime.snapshot()['active_operations']==0
