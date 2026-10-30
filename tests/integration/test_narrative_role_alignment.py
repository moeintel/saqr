"""Narrative role and attribution agree; drafting never dispatches messages."""
import pytest
from saqr.model_service.service import ReplayModelService
from saqr.contracts.roles import OWNERS, ROLE_GUIDANCE_LABELS

@pytest.mark.parametrize('surface,role,agent,prompt_version',[
    ('rfq','Outreach & Negotiation Agent','outreach','sourcing-narrative-v3-rfq-role'),
    ('brief','Sourcing Brief Agent','brief','sourcing-narrative-v2-bounded'),
    ('clarification','Outreach & Negotiation Agent','outreach','sourcing-narrative-v2-bounded'),
])
def test_narrative_role_matches_attribution_without_changing_case_or_sending(client,surface,role,agent,prompt_version):
    requests=[]
    class RecordingReplay(ReplayModelService):
        def complete(self,request):
            requests.append(request)
            return super().complete(request)
    case=client.post('/api/demo').json()
    url='/api/cases/'+case['id']
    before=client.get(url).json()
    before_outbox=client.app.state.repository.database.fetch_one('SELECT count(*) n FROM outbox')['n']
    client.app.state.flow.model=RecordingReplay({surface:{'text':'Review the confirmed terms.','source_ids':[]}})
    payload={'surface':surface,'request_key':'role-contract-'+surface}
    if surface!='brief':payload['supplier_id']=case['suppliers'][0]['id']
    response=client.post(url+'/drafts',json=payload)
    assert response.status_code==201,response.text
    assert response.json()['status']=='proposed'
    assert len(requests)==1
    assert requests[0].agent==OWNERS[agent]
    assert requests[0].capability==agent
    assert requests[0].prompt.startswith('You are the '+ROLE_GUIDANCE_LABELS[agent]+' in Saqr.')
    assert requests[0].prompt_version==prompt_version
    after=client.get(url).json()
    for key in ['requirements','evidence','quotations','messages']:
        assert after[key]==before[key],key
    assert client.app.state.repository.database.fetch_one('SELECT count(*) n FROM outbox')['n']==before_outbox
