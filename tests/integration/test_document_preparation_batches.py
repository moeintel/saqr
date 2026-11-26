"""Constructed whole-document traversal and atomic source-bound application."""
import json

import pytest

from test_goal_first_intake import enable, create, prepare
from saqr.model_service.service import ModelResponse, ReplayModelService, accounted_model
from saqr.storage.database import read_json


class PacketModel(ReplayModelService):
    def __init__(self, hook=None):
        super().__init__({})
        self.requests = []
        self.hook = hook

    def complete(self, request):
        self.requests.append(request)
        data = json.loads(request.prompt.rsplit('\n', 1)[1])
        source = data['sources'][-1]
        word = data['text'].split()[0]
        key = 'item_' + data['segment_id'][:12]
        result = {'facts': [{'key': key, 'label': 'Constructed delivery', 'role': 'supplier_requirement',
            'value': word, 'origin': 'document_extraction' if source['kind'] == 'document' else 'buyer_statement',
            'sources': [{**source, 'passage': word}],
            'requirement': {'key': key, 'label': 'Constructed delivery', 'value': word, 'mandatory': True, 'operator': 'contains'}}],
            'questions': [], 'reviewed_segments': [data['segment_id']]}
        if self.hook:
            self.hook(self, result, request)
        return ModelResponse(result, 'replay', 'packet-replay', request.prompt_version, 1, 10, 10)


@pytest.mark.parametrize('value,text,supported',[(2,'Provide 250 units.',False),(50,'Provide 250 units.',False),
    (2,'Provide -2 units.',False),(-2,'Adjust by -2 units.',True),(2,'Provide 2 units.',True),
    (1000,'Plan 1,000 audience seats.',True),(1,'Plan 1,000 audience seats.',False),
    (2,'Allow 2.5 hours.',False),(2.5,'Allow 2.5 hours.',True),(2,'{"value":2,"unit":"item"}',True),
    (2,'Quantity: 2.',True),(2,'Adjust by −2 units.',False),(-2,'Adjust by −2 units.',True)])
def test_source_numbers_match_complete_numerals(value,text,supported):
    from saqr.storage.working_brief import quoted_number
    assert quoted_number(value,text) is supported


def large_case(client):
    actor = enable(client)
    case = create(client, attachments=1)['id']
    text = '\n'.join('Supply constructed component %s with all named dependencies.' % i for i in range(280))
    doc = client.post(f'/api/cases/{case}/documents', params={'agent':'lead','capability':'brief'},
                      files={'file':('scope.txt', text.encode(), 'text/plain')}).json()
    state = client.get(f'/api/cases/{case}/working-brief').json()
    response = client.post(f'/api/cases/{case}/working-brief/inputs/finalize', json={
        'request_key':'settle-large','expected_draft_version':state['draft_version'],
        'expected_input_version':state['input_version'],'document_ids':[doc['id']]})
    assert response.status_code == 200, response.text
    return actor, case, text


def test_every_text_character_is_planned_and_applied_once_with_accounted_attempts(client):
    actor, case, text = large_case(client)
    repo = client.app.state.repository
    model = PacketModel()
    client.app.state.flow.model = accounted_model(model, repo)
    result = prepare(client, case).json()
    assert result['status'] == 'succeeded', result
    assert result['result']['text_traversal_complete'] and not result['result']['document_review_complete']
    rows = repo.database.fetch_all('SELECT * FROM sourcing_preparation_batches WHERE preparation_id=? ORDER BY ordinal', (result['id'],))
    assert len(rows) > 2 and all(r['status']=='accepted' for r in rows)
    contexts = [read_json(r['context_json']) for r in rows]
    assert ''.join(c['text'] for c in contexts if c['sources'][-1]['kind']=='document') == text
    view = client.get(f'/api/cases/{case}').json()
    assert view['goal_first']['confirmed_requirement_version'] is None
    assert not view['requirements']['requirements'] and not view['goal_first']['document_coverage']['complete']
    calls = repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (case,))
    assert len(calls) == len(rows) and all(c['status']=='succeeded' for c in calls)
    repeated = client.post(f'/api/cases/{case}/working-brief/prepare', json={
        'request_key':'prepare-one','expected_draft_version':2,'expected_input_version':2})
    # Same key with changed payload is rejected, never replays packets.
    assert repeated.status_code in {200,409} and len(model.requests) == len(rows)
    assert all(r.prompt_version=='document-brief-packet-v12-exact-money' and r.reasoning_effort=='low'
               and r.max_output_tokens==4096 and 0<r.timeout_seconds<=120 for r in model.requests)
    first=json.loads(model.requests[0].prompt.rsplit('\n',1)[1])
    assert {s['kind'] for s in first['source_inventory']}=={'goal','document'}
    assert first['source_inventory'][1]['characters']==len(text)
    assert 'Absence from this packet never establishes a missing global fact' in model.requests[0].prompt


@pytest.mark.parametrize('failure', ['missing_segment','unknown_source','conflicting_key','duplicate_key','pause','changed_input','exception'])
def test_failed_or_changed_packet_never_applies_any_staged_facts(client, failure):
    actor, case, _ = large_case(client)
    repo = client.app.state.repository
    before = client.get(f'/api/cases/{case}/working-brief').json()
    def hook(model, result, request):
        if len(model.requests) != 2:
            return
        if failure == 'missing_segment': result['reviewed_segments'] = ['invented']
        if failure == 'unknown_source': result['facts'][0]['sources'][0]['id'] = 'document_other'
        if failure == 'duplicate_key': result['facts'].append(result['facts'][0].copy())
        if failure == 'conflicting_key': result['facts'][0]['key'] = 'item_' + json.loads(model.requests[0].prompt.rsplit('\n',1)[1])['segment_id'][:12];result['facts'][0]['requirement']['key']=result['facts'][0]['key']
        if failure == 'pause': repo.database.execute("UPDATE working_briefs SET control_state='paused' WHERE case_id=?", (case,))
        if failure == 'changed_input': repo.database.execute("UPDATE working_briefs SET original_goal='Changed buyer goal' WHERE case_id=?", (case,))
        if failure == 'exception': raise ValueError('Constructed provider failure')
    model = PacketModel(hook)
    client.app.state.flow.model = accounted_model(model, repo)
    response = prepare(client, case)
    assert response.status_code == 200, response.text
    assert response.json()['status'] in {'fallback','stale'}
    after = client.get(f'/api/cases/{case}/working-brief').json()
    assert after['draft_version'] == before['draft_version'] and after['facts'] == before['facts']
    assert len(model.requests) == 2
    assert not repo.database.fetch_all("SELECT 1 FROM model_calls WHERE case_id=? AND status IN ('succeeded','running','returned')", (case,))


def test_packet_envelope_never_drops_over_limit_sources():
    from saqr.workflows.document_preparation import packets
    source = {'kind':'goal','id':'constructed','page':None,'passage':'x'*256001}
    with pytest.raises(ValueError,match='no text was omitted'):
        packets({'sources':[source]})


def test_interrupted_packet_keeps_native_holds_even_after_interim_usage(client,monkeypatch):
    from saqr.model_service.providers import openai_compatible as provider_module
    from saqr.model_service.providers.transport import ModelTransportTimeout
    from saqr.model_service.service import AccountedModelService
    actor,case,_=large_case(client);repo=client.app.state.repository
    repo.database.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?",(case,))
    current=repo.require_case(case)
    repo.revise_authority(case,{**current['mandate'],'operating_budget':'3'},current['completion'],
                          'Constructed interrupted packet accounting',current['active_authority_version'])
    for name in ('SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(name,'1')
    sent=[]
    def interrupted(request,**options):
        sent.append(json.loads(request.data))
        raise ModelTransportTimeout({'phase':'generating_answer','http_status':200,'provider_request_id':'authored-packet',
            'partial_response':{'choices':[{'message':{},'finish_reason':'stop'}],
                                'usage':{'prompt_tokens':31,'completion_tokens':47,'total_tokens':78}}})
    monkeypatch.setattr(provider_module,'bounded_urlopen',interrupted)
    client.app.state.flow.model=AccountedModelService(repo,provider_module.OpenAICompatibleProvider(
        base_url='https://offline.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B'))
    result=prepare(client,case).json()
    assert result['status']=='fallback' and result['result']['accepted_packets']==0
    assert len(sent)==1 and sent[0]['stream'] is True and sent[0]['chat_template_kwargs']=={'reasoning_effort':'high'}
    call=repo.database.fetch_one('SELECT * FROM model_calls WHERE case_id=?',(case,))
    operation=repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model' AND case_id=?",(case,))
    budget=repo.database.fetch_one('SELECT * FROM budget_reservations WHERE case_id=?',(case,))
    assert call['input_units']==31 and call['output_units']==47 and call['usage_state']=='reported'
    assert operation['state']=='uncertain' and operation['actual_units'] is None
    assert budget['status']=='uncertain' and budget['charged_aed']==budget['reserved_aed']
    repeat=prepare(client,case).json()
    assert repeat['id']==result['id'] and len(sent)==1


def test_packet_boundaries_keep_governing_heading_and_every_target_character():
    from saqr.workflows.document_preparation import packets
    text='Scope\nOptional items\n'+('A separately priced service.\n'*200)+'\nFixed items\nFinal delivery.'
    source={'kind':'document','id':'constructed-document','page':'1','passage':text}
    plan=packets({'sources':[source]})
    assert ''.join(p['text'] for p in plan)==text
    assert plan[1]['governing_heading']=='Optional items'
    assert all(p['text'] in p['sources'][0]['passage'] for p in plan)


def test_ifm_draft_context_is_finite_declared_and_generic_profile_stays_bounded():
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
    ifm=OpenAICompatibleProvider(base_url='https://offline.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    generic=OpenAICompatibleProvider(base_url='https://offline.invalid',api_key='offline',model_id='generic-offline')
    assert ifm.research_protocol['draft_prompt_bytes']==128000
    assert generic.research_protocol.get('draft_prompt_bytes',25000)==25000
    assert ifm.narrative_input_bytes==128000 and generic.narrative_input_bytes==48000


@pytest.mark.parametrize('count,repetitions',[(91,16),(300,3)])
def test_full_scope_reaches_unsent_supplier_writing_without_slicing_requirements(repository,monkeypatch,count,repetitions):
    from conftest import create_case
    from saqr.workflows.case_flow import CaseFlow
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','1')
    monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','1')
    case=create_case(repository)
    rules=[{'key':f'item_{i}','label':f'Constructed clause {i}', 'value':f'Provide clause {i}. '+('Keep every specified dependency. '*repetitions),
            'mandatory':True,'operator':'contains'} for i in range(count)]
    repository.revise_requirements(case,rules,[],'Constructed full-scope writing input')
    v=repository.require_case(case)
    repository.revise_authority(case,{**v['mandate'],'operating_budget':'1','allowed_actions':['draft_rfq']},v['completion'],
        'Constructed unsent writing check only',v['active_authority_version'])
    supplier=repository.add_supplier(case,name='Constructed vendor',website=None,data_label='development_fixture')
    requests=[]
    class OfflineProvider(OpenAICompatibleProvider):
        def complete(self,request):
            requests.append(request)
            assert 48000 < len(request.prompt.encode()) <= 128000
            assert all(r['value'] in request.prompt for r in rules)
            return ModelResponse({'text':'Please quote the full attached confirmed scope and identify all exclusions.','source_ids':[]},
                'offline','IFM/K2-Horizon-375B-A23B',None,1,20,10)
    provider=OfflineProvider(base_url='https://offline.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    result=CaseFlow(repository,model=provider).generate_draft(case,{'surface':'rfq','supplier_id':supplier,'request_key':'full-scope-writing'})
    assert result['status']=='proposed' and len(requests)==1
    assert not repository.database.fetch_all('SELECT * FROM outbox')


@pytest.mark.parametrize('count,repetitions',[(91,16),(300,2)])
def test_long_confirmed_scope_fits_declared_ifm_context_without_omitting_rules(repository,count,repetitions):
    from test_market_research_loop import start,Tools
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
    from saqr.workflows.market_research import ResearchFlow,research_view
    from saqr.workflows.research_order import conditions
    case,_,_,_,state=start(repository)
    state=research_view(repository,case)['state']
    rules=[{'key':f'delivery_{i}','label':f'Constructed delivery {i}',
            'value':f'Provide constructed delivery {i}: '+('explicit dependency; '*repetitions),
            'mandatory':True,'operator':'contains'} for i in range(count)]
    repository.revise_requirements(case,rules,[],'Constructed long source clauses')
    state['unified']={'authorization':{'requirement_screening':'requirement-screen-v1'}}
    state['research_conditions']=conditions(repository,case,state)
    provider=OpenAICompatibleProvider(base_url='https://offline.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    flow=ResearchFlow(repository,provider,Tools())
    request=flow._model_request(case,state)
    assert 25000 < len(request.prompt.encode()) <= 128000
    context=json.loads(request.prompt.rsplit('\n',1)[1])
    assert {c['key'] for c in context['research_conditions'] if c['key'].startswith('req:')}=={'req:'+r['key'] for r in rules}
    assert all(r['value'] in request.prompt for r in rules)
    assert not repository.database.fetch_all('SELECT * FROM model_calls')


def test_large_confirmed_scope_reaches_research_without_dropping_any_condition(repository):
    from conftest import create_case
    from saqr.workflows.research_order import conditions
    from saqr.contracts.research import RetrievalAssessment, ScreenedSource
    case = create_case(repository)
    rules = [{'key':f'item_{i}', 'label':f'Component {i}', 'value':i, 'mandatory':True,'operator':'gte'} for i in range(116)]
    repository.revise_requirements(case, rules, [], 'Constructed complete 116-item request')
    items = conditions(repository,case,{'goal':'Find constructed supplier','specific_purchase':'components','location':'Abu Dhabi','unified':{}})
    assert len(items)==119 and {c['key'] for c in items if c['key'].startswith('req:')} == {'req:'+r['key'] for r in rules}
    assessment=RetrievalAssessment.model_validate({'retrieval_action_id':'constructed-action', 'next_step':'partial',
        'reason':'Every condition remains unresolved in this constructed packet.',
        'conditions':[{'request_key':c['key'],'area':'Constructed area','status':'missing','reason':'No supplied evidence','gap_owner':'public_source'} for c in items]})
    assert len(assessment.conditions)==119


def test_large_supplier_question_pack_keeps_every_full_condition_without_slicing():
    from saqr.workflows.research_order import complete_supplier_questions
    from saqr.contracts.research import ResearchQuestion,ResearchCandidate
    clauses=[{'key':f'req:delivery_{i}','text':f'Delivery clause {i}','expected':'Complete clause '+('with a dependency; '*80), 'operator':'contains'} for i in range(91)]
    state={'research_conditions':clauses,'candidates':[{'questions':[]}]}
    complete_supplier_questions(state,[{'request_key':c['key'],'status':'needs_supplier'} for c in clauses])
    questions=state['candidates'][0]['questions']
    assert {q['requirement_key'] for q in questions}=={c['key'] for c in clauses}
    assert all('full condition' in q['question'] and len(q['question'])<=600 for q in questions)
    assert all(ResearchQuestion.model_validate(q) for q in questions)
    assert all(c['expected'].endswith('with a dependency; '*80) for c in state['research_conditions'])
    assert ResearchCandidate.model_json_schema()['properties']['questions']['maxItems']>=91

@pytest.mark.parametrize('value,text,supported',[
    (4,'Provide four staff members.',True),(4,'Provide FOUR staff members.',True),
    (10,'Provide ten assistants.',True),(4,'Provide four hundred staff.',False),
    (4,'Provide twenty four staff.',False),(4,'Provide forty-four staff.',False),
    (4,'minus four staff',False),(4,'four point five staff',False),
    (4,'one hundred and four staff',False),(1,'one and a half staff',False),(4,'fourteen staff',False),(4,'four thousand staff',False),
])
def test_only_unambiguous_standalone_number_words_support_numeric_facts(value,text,supported):
    from saqr.storage.working_brief import quoted_number
    assert quoted_number(value,text) is supported
