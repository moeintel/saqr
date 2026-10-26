"""No unbounded adapter call may escape through a non-Research language tool."""
import pytest

from conftest import create_case
from saqr.model_service.service import ModelResponse
from saqr.model_service.readiness import AssistanceBlocked
from saqr.storage.database import json_text
from saqr.workflows.agent_conversation import converse


class CostedModel:
    model_id = 'costed-fixture'

    def __init__(self):
        self.calls = 0

    def complete(self, request):
        self.calls += 1
        # Claiming replay in a response must not bypass the pre-call guard.
        return ModelResponse({'reply': 'This must not be called.', 'source_ids': []},
                             'development_replay', self.model_id, '1', 1, 1, 1, '1.00')


@pytest.mark.parametrize('budget', ['0', '100'])
def test_conversation_blocks_unbounded_adapter_before_call_and_retry(repository, budget):
    case = create_case(repository)
    mandate = repository.require_case(case)['mandate']
    repository.database.execute('UPDATE cases SET mandate_json=? WHERE id=?',
                                (json_text({**mandate, 'operating_budget': budget}), case))
    model = CostedModel()
    payload = {'message': 'Review the current brief.', 'request_key': 'budget-guard'}
    for _ in range(2):
        with pytest.raises(AssistanceBlocked) as error:
            converse(repository, model, case, 'brief', payload)
        assert 'model_setup' in {block['code'] for block in error.value.status['blockers']}
    assert model.calls == 0
    assert repository.database.fetch_all('SELECT id FROM model_calls WHERE case_id=?', (case,)) == []
    assert repository.database.fetch_all('SELECT id FROM agent_conversations WHERE case_id=?', (case,)) == []



def test_intake_draft_and_offer_extraction_do_not_call_unbounded_model(client):
    case = client.post('/api/demo').json()
    flow = client.app.state.flow
    model = CostedModel()
    flow.model = model

    intake = flow.interpret_request({'description': 'Need 200 chairs within 10 days.', 'language': 'en'})
    assert intake['interpretation_mode'] == 'deterministic_fallback'
    draft = flow.generate_draft(case['id'], {'surface': 'brief', 'request_key': 'budget-draft'})
    assert draft['status'] == 'failed' and 'operating budget' in draft['error']

    base = '/api/cases/' + case['id']
    supplier = case['suppliers'][0]['id']
    upload = client.post(base + '/documents', data={'supplier_id': supplier},
                         files={'file': ('offer.txt', b'AED 100. Tax and payment are not stated.', 'text/plain')})
    assert upload.status_code == 201
    analysis = client.post(base + '/agents/comparison/analyses', json={
        'supplier_id': supplier, 'document_id': upload.json()['id'], 'request_key': 'budget-offer',
    })
    assert analysis.status_code == 201, analysis.text
    assert analysis.json()['model']['provider'] == 'deterministic_table_extraction'
    assert analysis.json()['body']['assessment']['commercial_action'] == 'HOLD'
    assert 'operating budget' in analysis.json()['model']['model_unavailable']
    assert model.calls == 0
