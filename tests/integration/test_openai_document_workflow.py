"""Native document preparation through OpenAI wire; authored data, no network."""
from io import BytesIO
import json

import pytest

from saqr.model_service.providers import openai_compatible as transport_module
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.providers.transport import ModelTransportTimeout
from saqr.model_service.service import AccountedModelService
from test_document_preparation_batches import large_case
from test_goal_first_intake import prepare


@pytest.mark.parametrize('model_id',['gpt-6-luna','gpt-6.1-sol'])
@pytest.mark.parametrize('outcome',['complete','interrupted','invalid_schema'])
def test_native_packet_application_and_uncertain_hold_use_same_openai_service(client,monkeypatch,outcome,model_id):
    interrupted=outcome=='interrupted'
    actor,case,text=large_case(client);repo=client.app.state.repository
    repo.database.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?",(case,))
    current=repo.require_case(case)
    repo.revise_authority(case,{**current['mandate'],'operating_budget':'3'},current['completion'],
                          'Constructed OpenAI workflow check',current['active_authority_version'])
    for key in ('SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(key,'1')
    sent=[]
    class Reply(BytesIO):
        status=200;headers={'x-request-id':'authored-openai-packet'}
    def exchange(request,**options):
        body=json.loads(request.data);sent.append(body)
        assert body['model']==model_id and body['max_completion_tokens']==32768
        assert body['store'] is False and body['stream'] is True
        assert body['response_format']['type']=='json_schema' and body['response_format']['json_schema']['strict']
        if interrupted:
            raise ModelTransportTimeout({'phase':'generating_answer','http_status':200,
                'partial_response':{'choices':[{'message':{},'finish_reason':'stop'}],
                                    'usage':{'prompt_tokens':31,'completion_tokens':47,'total_tokens':78}}})
        packet=json.loads(body['messages'][1]['content'].rsplit('\n',1)[1])
        source=next(s for s in packet['source_passages'] if s['target'])
        content={'facts':[{'start_ref':source['ref'],'end_ref':source['ref'],
            'label':'Constructed delivery','role':'mandatory_requirement'}],
            'reviewed_segments':[packet['segment_id']]}
        from saqr.workflows.document_preparation import PassageProposal
        content=PassageProposal.model_validate(content).model_dump(mode='json')
        from jsonschema import validate
        validate(content,body['response_format']['json_schema']['schema'])
        if outcome=='invalid_schema':
            # A provider can still violate its advertised strict contract.
            # Native rejection must keep known usage and a safe diagnosis.
            content['facts'][0].pop('role')
            content['facts'][0]['label']='private-source-sentinel'
        return Reply(json.dumps({'model':'authored-openai-version','choices':[{'index':0,'message':{'content':json.dumps(content)},
            'finish_reason':'stop'}],'usage':{'prompt_tokens':31,'completion_tokens':47,'total_tokens':78}}).encode())
    monkeypatch.setattr(transport_module,'urlopen',exchange)
    client.app.state.flow.model=AccountedModelService(repo,OpenAIProvider(base_url='https://api.openai.com',api_key='offline',model_id=model_id))
    result=prepare(client,case).json()
    assert result['status']==('succeeded' if outcome=='complete' else 'fallback')
    assert sent and not repo.database.fetch_all('SELECT * FROM outbox')
    view=client.get(f'/api/cases/{case}').json()
    assert view['goal_first']['confirmed_requirement_version'] is None
    assert not view['goal_first'].get('coordination')
    calls=repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(case,))
    assert all(c['model_id']==model_id and c['input_units']==31 and c['output_units']==47 for c in calls)
    if interrupted:
        assert len(sent)==1 and not view['goal_first']['facts']
        operation=repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model' AND case_id=?",(case,))
        assert operation['state']=='uncertain' and operation['actual_units'] is None
        assert repo.database.fetch_one('SELECT status FROM budget_reservations WHERE case_id=?',(case,))['status']=='uncertain'
    elif outcome=='invalid_schema':
        assert len(sent)==1 and not view['goal_first']['facts']
        assert calls[0]['status']=='failed'
        batch=repo.database.fetch_one("SELECT error FROM sourcing_preparation_batches WHERE preparation_id=? AND status='failed'",(result['id'],))
        assert 'response_schema' in batch['error'] and 'anyOf' in batch['error']
        assert 'private-source-sentinel' not in batch['error']
        reservation=repo.database.fetch_one('SELECT status,charged_aed FROM budget_reservations WHERE case_id=?',(case,))
        assert reservation['status']=='settled' and reservation['charged_aed']=='0.000078'
    else:
        assert result['result']['text_traversal_complete'] and all(c['status']=='succeeded' for c in calls)
        rows=repo.database.fetch_all('SELECT context_json FROM sourcing_preparation_batches WHERE preparation_id=? ORDER BY ordinal',(result['id'],))
        packets=[json.loads(r['context_json']) for r in rows]
        assert ''.join(p['text'] for p in packets if p['sources'][-1]['kind']=='document')==text
        budgets=repo.database.fetch_all('SELECT * FROM budget_reservations WHERE case_id=?',(case,))
        from decimal import Decimal
        assert len(budgets)==len(calls) and all(r['status']=='settled' for r in budgets)
        assert sum(Decimal(r['charged_aed']) for r in budgets)==Decimal('0.000078')*len(calls)


@pytest.mark.parametrize('model_id',['gpt-6-luna','gpt-6.1-sol'])
def test_openai_research_declares_native_json_and_preserves_every_condition(repository,model_id):
    from test_market_research_loop import start,Tools
    from saqr.workflows.market_research import ResearchFlow,research_view
    from saqr.workflows.research_order import conditions
    case,_,_,_,_=start(repository);state=research_view(repository,case)['state']
    rules=[{'key':f'delivery_{i}','label':f'Constructed clause {i}','value':f'Exact constructed clause {i}. '+('Keep all dependencies. '*15),
            'mandatory':True,'operator':'contains'} for i in range(91)]
    repository.revise_requirements(case,rules,[],'Constructed complete OpenAI scope')
    state['unified']={'authorization':{'requirement_screening':'requirement-screen-v1'}}
    state['research_conditions']=conditions(repository,case,state)
    provider=OpenAIProvider(base_url='https://api.openai.com',api_key='offline',model_id=model_id)
    flow=ResearchFlow(repository,provider,Tools());request=flow._model_request(case,state)
    body=provider.request_body(request)
    assert all(r['value'] in body['messages'][1]['content'] for r in rules)
    assert body['response_format']=={'type':'json_object'} and 'tools' not in body
    assert not {'x-saqr-review-wire','x-saqr-draft-wire'} & request.response_schema.keys()
    assert len(request.prompt.encode())<=128000

@pytest.mark.parametrize('defect',[None,'expired','changed_packet','unsettled','corrupt_fact','chained'])
def test_deliberate_continuation_revalidates_saved_packets_without_renewal(client,monkeypatch,defect):
    actor,case,_=large_case(client);repo=client.app.state.repository
    repo.database.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?",(case,))
    current=repo.require_case(case)
    repo.revise_authority(case,{**current['mandate'],'operating_budget':'3'},current['completion'],
                          'Authored explicit packet continuation',current['active_authority_version'])
    for key in ('SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION'):monkeypatch.setenv(key,'1')
    sent=[]
    class Reply(BytesIO):
        status=200;headers={'x-request-id':'authored-continuation'}
    def exchange(request,**options):
        body=json.loads(request.data);packet=json.loads(body['messages'][1]['content'].rsplit('\n',1)[1]);sent.append(packet['segment_id'])
        content={'facts':[],'reviewed_segments':[packet['segment_id']]}
        if len(sent)==2 or defect=='chained' and len(sent)==4:content['reviewed_segments']=['invented']
        return Reply(json.dumps({'model':'authored','choices':[{'message':{'content':json.dumps(content)},'finish_reason':'stop'}],
            'usage':{'prompt_tokens':31,'completion_tokens':47,'total_tokens':78}}).encode())
    monkeypatch.setattr(transport_module,'urlopen',exchange)
    client.app.state.flow.model=AccountedModelService(repo,OpenAIProvider(base_url='https://api.openai.com',api_key='offline'))
    parent=prepare(client,case).json();assert parent['status']=='fallback' and parent['result']['accepted_packets']==1
    original=repo.database.fetch_one('SELECT * FROM sourcing_preparations WHERE id=?',(parent['id'],))
    accepted=repo.database.fetch_one("SELECT * FROM sourcing_preparation_batches WHERE preparation_id=? AND status='accepted'",(parent['id'],))
    if defect=='expired':
        detail=json.loads(original['result_json']);detail['deadline']='2020-01-01T00:00:00+00:00'
        repo.database.execute('UPDATE sourcing_preparations SET result_json=? WHERE id=?',(json.dumps(detail),parent['id']))
    if defect=='changed_packet':
        detail=json.loads(accepted['context_json']);detail['text']='Tampered source'
        repo.database.execute('UPDATE sourcing_preparation_batches SET context_json=? WHERE id=?',(json.dumps(detail),accepted['id']))
    if defect=='unsettled':
        repo.database.execute("UPDATE budget_reservations SET status='uncertain' WHERE operation_key=?",(accepted['id'],))
    if defect=='corrupt_fact':
        detail=json.loads(accepted['result_json']);detail['reviewed_segments']=['invented']
        repo.database.execute('UPDATE sourcing_preparation_batches SET result_json=? WHERE id=?',(json.dumps(detail),accepted['id']))
    g=client.get(f'/api/cases/{case}/working-brief').json()
    response=client.post(f'/api/cases/{case}/working-brief/prepare',json={'request_key':'deliberate-continue',
        'expected_draft_version':g['draft_version'],'expected_input_version':g['input_version'],'continue_from':parent['id']})
    if defect=='chained':
        midway=response.json();assert midway['status']=='fallback' and midway['result']['accepted_packets']==2
        assert len(sent)==4
        response=client.post(f'/api/cases/{case}/working-brief/prepare',json={'request_key':'deliberate-second-continue',
            'expected_draft_version':g['draft_version'],'expected_input_version':g['input_version'],'continue_from':midway['id']})
    if defect and defect!='chained':
        assert response.status_code!=200 or response.json()['status'] in {'fallback','stale'}
        assert len(sent)==2
    else:
        result=response.json();assert response.status_code==200 and result['status']=='succeeded',response.text
        assert result['result']['deadline']==parent['result']['deadline']
        assert result['result']['reused_packet_ids'][0]==accepted['id']
        assert len(result['result']['reused_packet_ids'])==(2 if defect=='chained' else 1)
        assert len(sent)==parent['result']['packet_count']+(2 if defect=='chained' else 1)
        assert repo.database.fetch_one('SELECT * FROM sourcing_preparations WHERE id=?',(parent['id'],))==original
