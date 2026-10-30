"""The agent desk reads real saved work without starting work or guessing its origin."""
from conftest import create_case
from saqr.model_service.service import ReplayModelService
from saqr.workflows.agent_conversation import converse


def test_new_agent_request_keeps_explicit_origin_and_existing_case_entry(client):
    payload = {'title': 'Media production request', 'description': 'Find a media production company for our event.',
               'category': 'Marketing & Media', 'jurisdiction': 'Unconfirmed', 'requirements': [],
               'mandate': {'allowed_actions': [], 'purchase_authority': False}, 'completion': {'minimum_comparable_quotes': 1}}
    client.app.state.flow.model = ReplayModelService({'agent_conversation': {'reply': 'Which city?', 'source_ids': []}})
    for stage in ['brief', 'research', 'qualification', 'outreach', 'comparison']:
        response = client.post('/api/cases', json={**payload, 'entry_agent': stage})
        assert response.status_code == 201, response.text
        case = response.json()
        assert case['agent_entries'][stage]['first']['kind'] == 'user_direct_new'
        assert case['conversation_activity'] == {}  # Intent alone is not a conversation.
        assert case['agent_jobs'] == []
    case_id = case['id']
    client.post(f'/api/cases/{case_id}/agents/brief/conversation', json={'message': 'Help explain this brief', 'request_key': 'existing-case-turn'})
    saved = client.get(f'/api/cases/{case_id}').json()
    assert saved['agent_entries']['brief']['first']['kind'] == 'user_direct_existing'
    assert saved['conversation_activity']['brief']['turn_count'] == 1
    assert saved['agent_jobs'] == []  # A reply is not an executed sourcing job.
    assert client.post('/api/cases', json={**payload, 'entry_agent': 'invented'}).status_code == 422


def test_saved_jobs_are_separate_and_current_context_is_checked(repository):
    case_id = create_case(repository)
    model = ReplayModelService({'agent_conversation': {'reply': 'Review the saved request.', 'source_ids': []},
                                'narrative_brief': {'body': 'A clearer draft.', 'source_ids': []}})
    converse(repository, model, case_id, 'brief', {'message': 'Explain my request', 'request_key': 'one-turn'})
    fingerprint = repository.context_fingerprint(case_id)
    repository.database.execute('INSERT INTO generation_drafts(id,case_id,surface,request_key,context_fingerprint,requirement_version,input_text,status,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?,?,?)',
        ('draft-test', case_id, 'brief', 'draft-key', fingerprint, 1, 'Saved request', 'proposed', '2026-10-11T10:00:00+00:00', '2026-10-11T10:00:00+00:00'))
    before = repository.database.fetch_one('SELECT COUNT(*) AS n FROM model_calls')['n']
    indexed = next(case for case in repository.list_cases() if case['id'] == case_id)
    assert indexed['conversation_activity']['brief']['turn_count'] == 1
    assert indexed['agent_jobs'][0]['title'] == 'Brief draft'
    assert indexed['agent_jobs'][0]['is_current'] is True
    repository.database.execute("UPDATE generation_drafts SET updated_at=? WHERE id='draft-test'", ('2026-10-11T11:00:00+00:00',))
    assert repository.get_case_view(case_id)['agent_jobs'][0]['updated_at'] == '2026-10-11T11:00:00+00:00'
    repository.add_supplier(case_id, name='A new supplier', website='https://supplier.example')
    indexed = next(case for case in repository.list_cases() if case['id'] == case_id)
    assert indexed['agent_jobs'][0]['is_current'] is False
    assert indexed['conversation_activity']['brief']['is_current'] is False
    assert repository.get_case_view(case_id)['agent_jobs'] == indexed['agent_jobs']
    assert repository.database.fetch_one('SELECT COUNT(*) AS n FROM model_calls')['n'] == before
    assert repository.scoped(set()).list_cases() == []
    other = create_case(repository, title='Another case')
    assert [case['id'] for case in repository.scoped({other}).list_cases()] == [other]


def test_handover_is_deduplicated_and_does_not_rewrite_legacy_origin(legacy_repository):
    repository = legacy_repository
    case_id = create_case(repository)
    repository.database.execute('INSERT INTO agent_conversations(id,case_id,agent,request_key,message,context_fingerprint,status,created_at) VALUES (?,?,?,?,?,?,?,?)',
        ('legacy-turn', case_id, 'qualification', 'legacy-key', 'Earlier chat', 'old-context', 'succeeded', '2020-01-01T00:00:00+00:00'))
    repository.database.migrate()
    assert repository.agent_entries(case_id) == {}
    for _ in range(2):
        with repository.database.transaction() as connection:
            repository.record_agent_entry(connection, case_id, 'qualification', 'workflow_handoff', source_agent='research', reference='supplier-one', requirement_version=1)
    entries = repository.agent_entries(case_id)['qualification']
    assert entries['first']['kind'] == 'unknown'
    assert len(entries['handovers']) == 1
    assert entries['handovers'][0]['source_agent'] == 'supplier_intelligence'
    assert entries['handovers'][0]['source_capability'] == 'research'
    assert repository.conversation_activity(case_id)['qualification']['turn_count'] == 1
