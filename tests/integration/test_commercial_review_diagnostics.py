"""Fictional review data; no live provider and no real supplier records."""
from copy import deepcopy
import json

import pytest
from test_commercial_intelligence import make_client, prepare, offer


def diagnostic(client, base, payload):
    return client.get(base+'/agent-analysis-requests/'+payload['request_key'])


def test_selected_fallback_never_calls_configured_model_and_keeps_source_binding(tmp_path):
    client = make_client(tmp_path)
    base, payload = prepare(client)
    def forbidden(*args, **kwargs):
        raise AssertionError('Explicit fallback must not call any model')
    client.app.state.flow.model.complete = forbidden
    result = client.post(base+'/agents/comparison/analyses', json={**payload, 'method':'deterministic'})
    assert result.status_code == 201, result.text
    assert result.json()['document_id'] == payload['document_id']
    assert result.json()['model']['provider'] == 'deterministic_table_extraction'
    assert result.json()['body']['assessment']['commercial_action'] == 'HOLD'
    assert diagnostic(client, base, payload).json()['diagnostic'] is None
    assert client.post(base+'/agents/comparison/analyses', json=payload).status_code == 409


def test_rejected_return_is_private_diagnostic_never_an_offer_or_receipt_body(tmp_path):
    raw = offer(); raw['lines'][0]['unit_rate'] = '999'
    client = make_client(tmp_path, raw)
    base, payload = prepare(client)
    result = client.post(base+'/agents/comparison/analyses', json={**payload, 'retain_diagnostics':True})
    assert result.status_code == 409
    saved = diagnostic(client, base, payload)
    assert saved.status_code == 200
    assert saved.headers['cache-control']=='no-store'
    assert saved.headers['x-content-type-options']=='nosniff'
    record = saved.json()['diagnostic']
    assert record['state'] == 'rejected'
    assert record['content'] == raw
    assert 'not present' in record['error']
    repo = client.app.state.repository
    assert repo.database.fetch_all('SELECT * FROM agent_analyses') == []
    assert '999' not in json.dumps(repo.database.fetch_all('SELECT error FROM model_calls'))
    assert client.post(base+'/agents/comparison/analyses', json={**payload,'retain_diagnostics':True}).status_code == 409


def test_default_rejection_does_not_retain_response(tmp_path):
    raw = offer(); raw['lines'][0]['unit_rate'] = '999'
    client = make_client(tmp_path, raw)
    base, payload = prepare(client)
    assert client.post(base+'/agents/comparison/analyses',json=payload).status_code == 409
    assert diagnostic(client,base,payload).json()['diagnostic'] is None


def test_opt_in_changes_request_identity_and_cannot_replay_completed_work(tmp_path):
    client = make_client(tmp_path)
    base, payload = prepare(client)
    assert client.post(base+'/agents/comparison/analyses',json=payload).status_code == 201
    assert client.post(base+'/agents/comparison/analyses',json={**payload,'retain_diagnostics':True}).status_code == 409


def test_changed_case_or_source_withholds_private_draft(tmp_path):
    raw = offer(); raw['lines'][0]['unit_rate'] = '999'
    client = make_client(tmp_path,raw)
    base,payload = prepare(client)
    client.post(base+'/agents/comparison/analyses',json={**payload,'retain_diagnostics':True})
    assert diagnostic(client,base,payload).json()['diagnostic']
    repo=client.app.state.repository
    repo.database.execute('UPDATE documents SET pages_json=? WHERE id=?', (json.dumps([{'page':1,'text':'Changed retained source'}]),payload['document_id']))
    result=diagnostic(client,base,payload).json()
    assert result['diagnostic'] is None
    assert 'withheld' in result['notice']


def test_other_case_cannot_read_private_request(tmp_path):
    client=make_client(tmp_path)
    base,payload=prepare(client)
    client.post(base+'/agents/comparison/analyses',json={**payload,'retain_diagnostics':True})
    other=client.post('/api/demo').json()['id']
    assert client.get('/api/cases/'+other+'/agent-analysis-requests/'+payload['request_key']).status_code==404


@pytest.mark.parametrize('fields',[{'method':'unknown'},{'retain_diagnostics':'false'},{'retain_diagnostics':1}])
def test_bad_method_or_coerced_opt_in_never_dispatches(tmp_path,fields):
    client=make_client(tmp_path)
    base,payload=prepare(client)
    assert client.post(base+'/agents/comparison/analyses',json={**payload,**fields}).status_code==422
    assert client.app.state.repository.database.fetch_all('SELECT * FROM agent_analysis_requests')==[]


def test_diagnostic_bound_rejects_without_partial_payload(tmp_path,monkeypatch):
    from saqr.workflows import agent_documents
    monkeypatch.setattr(agent_documents,'DIAGNOSTIC_BYTES',100)
    client=make_client(tmp_path)
    base,payload=prepare(client)
    result=client.post(base+'/agents/comparison/analyses',json={**payload,'retain_diagnostics':True})
    assert result.status_code==409
    assert 'bound' in result.json()['detail']
    assert diagnostic(client,base,payload).json()['diagnostic'] is None
    assert client.app.state.repository.database.fetch_all('SELECT * FROM agent_analyses')==[]


def test_ai_receives_the_same_complete_page_text_and_cell_geometry(tmp_path):
    from saqr.model_service.service import ReplayModelService
    from saqr.language.extraction.commercial import extract_offer
    from test_commercial_intelligence import TEXT
    client=make_client(tmp_path)
    base,_=prepare(client)
    captured=[]
    class ObservedReplay(ReplayModelService):
        def complete(self,request):
            captured.append(request)
            return super().complete(request)
    # Fictional geometry tests transport parity, not a real recovered PDF.
    pages=[{'page':1,'label':'Fictional page','text':TEXT,
            'rows':[{'text':TEXT,'y':20.0,'cells':[{'x':10.0,'y':20.0,'text':TEXT}]}]}]
    extract_offer(ObservedReplay({'commercial_extraction':offer()}),pages,base.split('/')[-1],
        repository=client.app.state.repository,operation_key='shared-page-test')
    assert len(captured)==1
    request=captured[0]
    assert request.prompt_version=='commercial-extraction-v4-verified-questions'
    assert json.loads(request.prompt.split('\n',1)[1])['source_pages']==pages


def test_failed_fallback_is_not_misattributed_as_an_ai_attempt(tmp_path):
    from test_commercial_intelligence import TEXT
    client=make_client(tmp_path)
    base,payload=prepare(client)
    doc=client.post(base+'/documents',params={'agent':'comparison','supplier_id':payload['supplier_id']},
        files={'file':('conflicting-currency.txt',(TEXT+'\nCurrency: USD').encode(),'text/plain')}).json()['id']
    response=client.post(base+'/agents/comparison/analyses',json={**payload,'document_id':doc,'method':'deterministic'})
    assert response.status_code==409
    rows=client.app.state.database.fetch_all('SELECT * FROM model_calls')
    assert len(rows)==1
    assert rows[0]['provider']=='deterministic_table_extraction'
    assert rows[0]['prompt_version']=='commercial-deterministic-v1'
    assert rows[0]['dispatch_state']=='not_sent'
    assert client.app.state.database.fetch_all('SELECT * FROM budget_reservations')==[]


def test_legacy_unbound_review_cannot_satisfy_a_new_method_choice(tmp_path):
    client=make_client(tmp_path)
    base,payload=prepare(client)
    assert client.post(base+'/agents/comparison/analyses',json=payload).status_code==201
    client.app.state.database.execute('DELETE FROM agent_analysis_requests')
    response=client.post(base+'/agents/comparison/analyses',json={**payload,'method':'deterministic'})
    assert response.status_code==409
    assert 'historical review' in response.json()['detail']


def test_late_revocation_also_withholds_private_validation_errors(tmp_path,monkeypatch):
    from saqr.model_service.service import ReplayModelService
    raw=offer();raw['lines'][0]['unit_rate']='999'
    client=make_client(tmp_path,raw)
    base,payload=prepare(client)
    actor=client.app.state.access.ensure_development_principal().id
    original=ReplayModelService.complete
    def revoke(model,request):
        result=original(model,request)
        client.app.state.access.revoke_case(actor,base.split('/')[-1])
        return result
    monkeypatch.setattr(ReplayModelService,'complete',revoke)
    response=client.post(base+'/agents/comparison/analyses',json=payload)
    assert response.status_code==403,response.text
    assert '999' not in response.text


def test_model_tax_canonicalization_does_not_remove_a_governing_expiry(tmp_path):
    from saqr.model_service.service import ReplayModelService
    from saqr.language.extraction.commercial import extract_offer
    client=make_client(tmp_path)
    base,_=prepare(client)
    clause='VAT 5% on subtotal; valid until 2099-12-31 UTC.'
    source={'page':1,'excerpt':clause}
    raw={'charges':[{'description':'VAT','kind':'tax','percent':'5','source':source}],
         'conditions':[{'kind':'validity','text':clause,'percent':'5','source':source}]}
    result,_=extract_offer(ReplayModelService({'commercial_extraction':raw}),
        [{'page':1,'text':clause,'rows':[]}],base.split('/')[-1],
        repository=client.app.state.repository,operation_key='compound-tax-expiry')
    assert result.conditions[0].text==clause
    assert result.conditions[0].kind=='validity'


def test_local_owner_can_withdraw_processing_permission_without_an_operator_bypass(tmp_path):
    from saqr.api.local_workspace import LocalBuyerPolicy
    from saqr.controls.local_workspace import buyer_write
    from test_goal_first_intake import enable,create
    from fastapi.testclient import TestClient
    client=make_client(tmp_path)
    enable(client);case=create(client)['id'];base='/api/cases/'+case
    client.app.state.local_workspace_policy=LocalBuyerPolicy(client.app.state.database,
        operator_token='unused-private-test-token',fixture_case=case,review_message='none')
    with TestClient(client.app,base_url='http://127.0.0.1:4310') as browser:
        headers={'Origin':'http://127.0.0.1:4310','X-Saqr-Money-Contract':'decimal-v1'}
        approved=browser.post(base+'/provider-data',headers=headers,json={
            'tasks':['commercial_extraction'],'terms_confirmed':True,'hours':1,
            'reason':'Fictional isolated source permission; software test only and no external provider work.'})
        assert approved.status_code==200,approved.text
        path=base+'/provider-data/'+approved.json()['id']+'/revoke'
        assert buyer_write(client.app.state.database,'POST',path)
        assert browser.post(path,headers=headers,json={}).status_code==200
        assert not buyer_write(client.app.state.database,'POST',base+'/provider-data/not-native/revoke')


def test_private_review_verifies_both_pdf_representations_without_financial_promotion(tmp_path):
    from pypdf import PdfWriter
    from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
    from pathlib import Path
    writer=PdfWriter();page=writer.add_blank_page(width=400,height=800)
    font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),
        NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
    page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):
        DictionaryObject({NameObject('/F1'):writer._add_object(font)})})
    stream=DecodedStreamObject()
    stream.set_data(b'BT /F1 10 Tf 1 0 0 1 20 100 Tm (Tax USD 0.00) Tj ET '
        b'BT /F1 10 Tf 1 0 0 1 20 700 Tm (Different reading order) Tj ET')
    page[NameObject('/Contents')]=writer._add_object(stream)
    original=tmp_path/'fictional.pdf';writer.write(original)
    client=make_client(tmp_path,{'unresolved':['Fictional unvalidated review']})
    base,payload=prepare(client);repo=client.app.state.repository;cid=base.split('/')[-1]
    uploaded=client.post(base+'/documents',params={'agent':'comparison','supplier_id':payload['supplier_id']},
        files={'file':('fictional.pdf',original.read_bytes(),'application/pdf')})
    assert uploaded.status_code==201,uploaded.text
    payload={**payload,'document_id':uploaded.json()['id'],'retain_diagnostics':True}
    doc=repo.database.fetch_one('SELECT * FROM documents WHERE id=?',(payload['document_id'],))
    pages=json.loads(doc['pages_json'])
    assert doc['extracted_text'].split()!=pages[0]['text'].split()
    assert repo.financial_source_contexts(cid,document_id=doc['id'])=={}
    quotes=repo.quotations(cid)
    response=client.post(base+'/agents/comparison/analyses',json=payload)
    assert response.status_code==409,response.text
    saved=diagnostic(client,base,payload).json()['diagnostic']
    assert saved and saved['state']=='rejected'
    assert repo.financial_source_contexts(cid,document_id=doc['id'])=={}
    assert repo.quotations(cid)==quotes
    Path(doc['storage_path']).write_bytes(b'changed original')
    withheld=diagnostic(client,base,payload).json()
    assert withheld['diagnostic'] is None and 'withheld' in withheld['notice']


@pytest.mark.parametrize('retain',[False,True])
def test_schema_rejected_json_is_opt_in_and_never_labelled_a_valid_ai_proposal(tmp_path,retain):
    from saqr.model_service.service import ModelUnavailable
    client=make_client(tmp_path);base,payload=prepare(client)
    doc=client.post(base+'/documents',params={'agent':'comparison','supplier_id':payload['supplier_id']},
        files={'file':('fictional.txt',b'Fictional unpriced source material.','text/plain')})
    payload={**payload,'document_id':doc.json()['id'],'retain_diagnostics':retain}
    raw={'conditions':[{'kind':'unsupported-kind','text':'PRIVATE-SCHEMA-DRAFT'}]}
    def rejected(request):
        failure=ModelUnavailable('Complete schema rejected the response',attribution={
            'response_schema_failed':True,'not_sent':True,'input_units':0,'output_units':0})
        failure.rejected_content=raw
        raise failure
    client.app.state.flow.model._provider.complete=rejected
    response=client.post(base+'/agents/comparison/analyses',json=payload)
    assert response.status_code==201,response.text
    assert response.json()['model']['provider']=='deterministic_table_extraction'
    assert response.json()['body']['assessment']['commercial_action']=='HOLD'
    saved=diagnostic(client,base,payload).json()['diagnostic']
    if retain:
        assert saved['state']=='rejected' and saved['content']==raw
        assert saved['fallback_analysis_id']==response.json()['id']
    else:
        assert saved is None
    assert 'PRIVATE-SCHEMA-DRAFT' not in response.text
    repo=client.app.state.repository
    assert 'PRIVATE-SCHEMA-DRAFT' not in json.dumps(repo.database.fetch_all('SELECT * FROM model_calls'))


@pytest.mark.parametrize('retain',[False,True])
def test_native_paid_accounting_wrapper_keeps_schema_evidence_out_of_receipts(tmp_path,monkeypatch,retain):
    from io import BytesIO
    from saqr.model_service.providers.openai import OpenAIProvider
    from saqr.model_service.providers import openai_compatible as transport
    from saqr.model_service.service import AccountedModelService
    client=make_client(tmp_path);base,payload=prepare(client);repo=client.app.state.repository
    cid=base.split('/')[-1];case=repo.require_case(cid)
    # Fictional native setup; the transport below is replaced before any call.
    repo.database.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?",(cid,))
    repo.revise_authority(cid,{**case['mandate'],'operating_budget':'1'},case['completion'],
        'Authored offline response-schema regression',case['active_authority_version'])
    doc=client.post(base+'/documents',params={'agent':'comparison','supplier_id':payload['supplier_id']},
        files={'file':('fictional.txt',b'Fictional unpriced source material.','text/plain')})
    payload={**payload,'document_id':doc.json()['id'],'retain_diagnostics':retain}
    for key in ['SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION']:
        monkeypatch.setenv(key,'1')
    raw={'conditions':[{'kind':'unsupported-kind','text':'PRIVATE-SCHEMA-DRAFT'}]}
    class Reply(BytesIO):
        status=200;headers={}
    def exchange(*args,**kwargs):
        return Reply(json.dumps({'model':'authored-offline-version','choices':[{'message':{'content':json.dumps(raw)},
            'finish_reason':'stop'}],'usage':{'prompt_tokens':13,'completion_tokens':7,'total_tokens':20}}).encode())
    monkeypatch.setattr(transport,'urlopen',exchange)
    client.app.state.flow.model=AccountedModelService(repo,OpenAIProvider(base_url='https://api.openai.com',api_key='offline'))
    response=client.post(base+'/agents/comparison/analyses',json=payload)
    assert response.status_code==201,response.text
    saved=diagnostic(client,base,payload).json()['diagnostic']
    assert (saved is not None)==retain
    if saved:
        # A rejected transport response has no attested original publication
        # permit. Opt-in does not invent one: retain only its safe hash/status.
        assert 'content' not in saved and saved['state']=='rejected'
        assert saved['stages'][0]['raw_retention']=='withheld'
        assert len(saved['stages'][0]['content_sha256'])==64
    calls=repo.database.fetch_all("SELECT * FROM model_calls WHERE case_id=? AND dispatch_state='attempted'",(cid,))
    assert len(calls)==1 and calls[0]['usage_state']=='reported'
    budget=repo.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?',(calls[0]['budget_reservation_id'],))
    assert budget['status']=='settled' and budget['charged_aed']=='0.00002'
    assert 'PRIVATE-SCHEMA-DRAFT' not in response.text+json.dumps(calls)
    from pathlib import Path
    receipts=list((Path(repo.database.path).parent/'model-usage-receipts').glob('model_*.json'))
    assert len(receipts)==1
    assert all('PRIVATE-SCHEMA-DRAFT' not in path.read_text() for path in receipts)


def test_unicode_failure_metadata_fits_the_reserved_diagnostic_bound(tmp_path,monkeypatch):
    from saqr.workflows import agent_documents
    client=make_client(tmp_path);base,payload=prepare(client)
    monkeypatch.setattr(agent_documents,'DIAGNOSTIC_BYTES',14000)
    def rejected(*args,**kwargs):
        raise ValueError('\U0001f4a5'*2000)
    monkeypatch.setattr(agent_documents,'analyse_offer',rejected)
    response=client.post(base+'/agents/comparison/analyses',json={**payload,'retain_diagnostics':True})
    assert response.status_code==409
    row=client.app.state.repository.database.fetch_one(
        'SELECT diagnostic_json FROM agent_analysis_requests WHERE request_key=?',(payload['request_key'],))
    assert row['diagnostic_json'] and len(row['diagnostic_json'].encode())<=14000
    saved=json.loads(row['diagnostic_json'])
    assert saved['state']=='rejected' and saved['error_truncated']
    assert saved['content']==offer()
