"""Audit probe: constructed case-only marker, offline provider, private test database."""
import json
import pytest
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import ModelResponse

@pytest.mark.parametrize('path',['draft','conversation'])
def test_constructed_case_only_context_reaches_general_provider_boundary(client,monkeypatch,path):
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','1')
    monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','1')
    requests=[]
    class OfflineRecordedProvider(OpenAICompatibleProvider):
        def __init__(self):self.model_id='offline-context-audit'
        def complete(self,request):
            requests.append(request)
            content={'text':'Constructed audit wording.','source_ids':[]} if path=='draft' else {'reply':'Constructed audit reply.','source_ids':[]}
            return ModelResponse(content,'openai_compatible',self.model_id,'audit',1,100,50)
    case=client.post('/api/demo').json()
    repo=client.app.state.repository
    mandate={**repo.require_case(case['id'])['mandate'],'operating_budget':'1'}
    repo.database.execute("UPDATE cases SET data_label='recorded',mandate_json=? WHERE id=?",(json.dumps(mandate),case['id']))
    marker='CONSTRUCTED_CASE_ONLY_MARKER_NO_REAL_PRIVATE_DATA'
    repo.add_evidence(case['id'],dict(supplier_id=case['suppliers'][0]['id'],claim_key='audit_context',claim_type='supplier_fact',value='constructed',evidence_status='supported',source_label='Constructed audit only',passage=marker,scope='case',confidentiality='case'))
    client.app.state.flow.model=OfflineRecordedProvider()
    if path=='draft':
        response=client.post('/api/cases/'+case['id']+'/drafts',json={'surface':'rfq','supplier_id':case['suppliers'][0]['id'],'request_key':'audit-case-context'})
    else:
        response=client.post('/api/cases/'+case['id']+'/agents/outreach/conversation',json={'message':'Help me draft a question.','supplier_id':case['suppliers'][0]['id'],'request_key':'audit-conversation-context'})
    assert requests,response.text
    assert marker in requests[0].prompt
    assert repo.require_case(case['id'])['data_label']=='recorded'
    print('CONSTRUCTED_MARKER_REACHED_OFFLINE_PROVIDER',path,response.status_code)
