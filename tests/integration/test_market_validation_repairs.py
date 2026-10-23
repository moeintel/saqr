"""Real-run defect regressions; authored fixtures do not establish sourcing quality."""
from copy import deepcopy
from datetime import datetime,UTC,timedelta
import json
import pytest
from saqr.storage.database import read_json,json_text
from saqr.model_service.service import ModelResponse,accounted_model
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.workflows.research_intake import apply_intake
from saqr.contracts.research import ResearchIntake
from test_research_review import drafted,save_state
from test_research_conversation import exploratory_case,HypotheticalModel,HypotheticalSearch


def test_clarification_defers_record_loading_and_operational_scope_until_confirmation(client,monkeypatch):
    case=exploratory_case(client);model=HypotheticalModel();search=HypotheticalSearch()
    client.app.state.flow.model=model;client.app.state.flow.search=search
    def forbidden(*a,**kw):raise AssertionError('Unconfirmed intake must not load supplier evidence')
    monkeypatch.setattr('saqr.workflows.market_research.prepare_records',forbidden)
    result=client.post(f'/api/cases/{case}/agents/research/prepare',json={
        'message':'two photographers for five hours each for a university event in Abu Dhabi, saved only',
        'request_key':'source-free-draft'}).json()
    assert result['status']=='prepared',result
    state=result['state'];assert state['sources']==[] and not search.calls
    assert state['mode']=='overview' and state['category_group']=='Unclassified purchasing need'
    assert state['location']=='' and state['source_mode']=='all'
    assert state['intake_proposal']['category_group']=='Marketing & Media'
    assert state['intake_proposal']['location']=='Abu Dhabi' and state['intake_proposal']['source_mode']=='saved'
    assert not state['directory_invalidated'] and result['usage']['requests']==1
    assert not client.app.state.database.fetch_all('SELECT * FROM index_requests')


def test_changed_interpretation_preserves_existing_evidence_scope():
    state={'goal':'Original confirmed goal','location':'Dubai','mode':'suppliers','category_group':'Marketing & Media',
        'specific_purchase':'event photography','source_mode':'saved','confirmed_case_area':'Dubai',
        'conversation':[{'role':'buyer','text':'Two photographers for a corporate event in Dubai'}],
        'sources':[{'id':'existing-native-source','directory_scope':{'category':'Marketing & Media','area':'Dubai'}}]}
    before=deepcopy(state)
    apply_intake(state,ResearchIntake(goal='Find two photographers for a corporate event',location='Dubai',
        category_group='Events & Hospitality',specific_purchase='Event coverage'),categories=['Marketing & Media','Events & Hospitality'])
    for key in ('goal','location','mode','category_group','specific_purchase','source_mode','sources'):
        assert state[key]==before[key],key
    assert state['intake_proposal']['category_group']=='Events & Hospitality'
    assert state['intake']['goal']=='Find two photographers for a corporate event'


def test_new_explicit_intake_does_not_inherit_failed_other_task_retry(client):
    case=exploratory_case(client);model=HypotheticalModel();client.app.state.flow.model=model
    base=f'/api/cases/{case}/agents/research';payload={'message':'two photographers for five hours each','request_key':'original-intake'}
    assert client.post(base+'/prepare',json=payload).status_code==200
    db=client.app.state.database;state=read_json(db.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
    state['_retry_model']='failed-review-attempt';db.execute("UPDATE market_research SET status='failed',state_json=? WHERE case_id=?",(json_text(state),case))
    original=model.complete
    def inspect(request):
        assert request.task=='research_intake' and request.retry_of is None
        return original(request)
    model.complete=inspect
    result=client.post(base+'/prepare',json={'message':'two photographers for five hours each at a university event in Abu Dhabi',
        'request_key':'new-user-message'}).json()
    assert result['status']=='prepared',result
    assert result['usage']['requests']==2 and len(model.calls)==2
    assert '_retry_model' not in result['state']


@pytest.mark.parametrize('bad',[None,'missing','extra','embedded_id','foreign_citation'])
def test_real_protocol_v4_keyed_review_reaches_native_exact_item_validation(repository,monkeypatch,bad):
    for key in ('SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION'):monkeypatch.setenv(key,'0')
    case,flow,_,_,state=drafted(repository)
    class Keyed(OpenAICompatibleProvider):
        def complete(self,request):
            assert request.prompt_version=='market-research-review-structured-v4'
            ctx=json.loads(request.prompt.split('\n',1)[1]);body={'items':{i['item_id']:{'text_support':'supported',
                'evidence_refs':i['evidence_refs'],'reason':'Offline response-shape regression; no measured model quality.'} for i in ctx['items']}}
            first=next(iter(body['items']))
            if bad=='missing':body['items'].pop(first)
            if bad=='extra':body['items']['review_not_requested']=deepcopy(body['items'][first])
            if bad=='embedded_id':body['items'][first]['item_id']=first
            if bad=='foreign_citation':body['items'][first]['evidence_refs']=['e_foreign']
            return ModelResponse(body,'openai_compatible',self.model_id,self.model_id,1,100,50)
    model=Keyed(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
    flow.model=accounted_model(model,repository);state['runtime_model']={'provider':'openai_compatible','model_id':model.model_id,'model_version':model.model_id};state['model_binding']=flow._model_binding();flow._begin_review(case,state)
    # Exercise exact v4 decoding, with the newly explicit IFM review reserve.
    state['deadline']=(datetime.now(UTC)+timedelta(seconds=900)).isoformat();state['remaining_seconds']=900
    state['limits']['max_model_units']=state['limits']['max_requests']*flow.model_units_per_request
    save_state(repository,case,state)
    result=flow.drive(case)
    if bad is None:
        assert result['status']=='ready_for_qualification' and result['state']['review_current'],result['reason']
    else:
        assert result['status']=='failed' and not result['state']['review_current']
    assert not repository.database.fetch_all('SELECT * FROM outbox')


def test_directory_claim_label_is_stable_before_review_fingerprint_is_frozen(repository):
    from saqr.contracts.research import ResearchDecision
    from saqr.workflows.research_methods import refresh_answers,review_fingerprint
    from test_market_research_loop import fixture_assessment
    case,flow,_,_,state=drafted(repository)
    source=next(s for s in state['sources'] if s['type']=='page');source['source_family']='directory'
    state['candidates']=[];state['findings']=[];state['coverage']=[]
    context={'sources':state['sources'],'research_conditions':state['research_conditions'],'retrieval_receipt':{'action_id':state['order']['retrieval_action_id']}}
    body=fixture_assessment({'action':'finish','outcome':'diminishing_returns','plan':state['plan'],
        'rationale':'Directory listing remains a lead, not supplier capability.',
        'candidates':[{'name':'Example Studio','website':source['url'],'source_id':source['id'],'passage':source['text'],
            'summary':'A directory mention only; capability and coverage remain unconfirmed.',
            'claims':[{'claim_key':'directory_listing','statement':'A directory mentions this business.',
                'source_id':source['id'],'passage':source['text']}]}]},context)
    for c in body['retrieval_assessment']['conditions']:
        c.update(status='missing',source_refs=[],gap_owner='public_source',reason='Directory evidence does not establish supplier capability.')
    decision=ResearchDecision.model_validate(body);flow._apply_decision(case,state,decision)
    assert state['candidates'][0]['claims'][0]['evidence_state']=='directory_lead'
    state['completion_proposal']={'outcome':'diminishing_returns','rationale':decision.rationale};flow._begin_review(case,state)
    before=review_fingerprint(state);refresh_answers(repository,case,state)
    assert review_fingerprint(state)==before==state['review']['fingerprint']
    assert flow._model_request(case,state).task=='research_review'
