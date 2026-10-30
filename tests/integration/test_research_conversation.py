from test_market_research_loop import fixture_assessment
"""Hypothetical media research through the real API/store/worker boundaries."""
import json
import httpx
import pytest
from saqr.integrations.search.reader import ControlledPageReader
from saqr.model_service.service import ModelResponse, UnavailableModelService, ReplayModelService
from saqr.storage.database import json_text
from saqr.workflows.market_research import ResearchFlow, research_view
from saqr.workflows.research_retrieval import select_passages

URL = 'https://studio.example.com/services'
PASSAGE = 'Harbour Studio provides university event photography across Abu Dhabi. Two photographers can be requested for five-hour assignments. Availability and edited-image delivery must be confirmed.'


from saqr.integrations.search.replay import ReplaySearchAdapter

class HypotheticalSearch(ReplaySearchAdapter):
    provider = 'replay'
    def __init__(self):
        self.calls = []
        self.reader = ControlledPageReader(transport=httpx.MockTransport(self.respond),
            resolver=lambda *a, **k: [(2,1,6,'',('93.184.216.34',443))])
    def respond(self, request):
        self.calls.append(('read', str(request.url)))
        assert request.headers['host'] == 'studio.example.com'
        return httpx.Response(200, headers={'content-type':'text/html'}, text=f'<html><head><title>Harbour Studio — hypothetical</title></head><body><main><h1>Event photography</h1><p>{PASSAGE}</p></main></body></html>')
    def execute(self, kind, **kwargs):
        if kind in {'read','map'}: return self.reader.execute(kind, **kwargs)
        self.calls.append(('search',kwargs['query']))
        return {'sources':[{'url':URL,'title':'Harbour Studio — hypothetical','text':'University event photography in Abu Dhabi. Inspect the page for details.','type':'search_excerpt'}], 'links':[], 'credits':1}


class HypotheticalModel(ReplayModelService):
    model_id = 'hypothetical-replay'
    def __init__(self): self.calls=[]
    def complete(self, request):
        self.calls.append(request)
        context=json.loads(request.prompt.split('\n',1)[1])
        if request.task == 'research_review':
            return ModelResponse({'items':[{'item_id':item['item_id'],'text_support':'supported','evidence_refs':item['evidence_refs'],'reason':'Hypothetical support verdict; no live quality claimed.'} for item in context['items']]},'development_replay','hypothetical-replay','1',1,120,80)
        if request.task == 'research_intake':
            messages=' '.join(item['text'] for item in context['messages'] if item['role']=='buyer')
            clarified='university event' in messages
            body={'goal':'Find two photographers for five hours each' + (' for a university event in Abu Dhabi' if clarified else ''),
                  'category_group':'Marketing & Media','specific_purchase':'Event photography',
                  'location':'Abu Dhabi' if clarified else '',
                  'known_details':[{'label':'Crew','value':'two photographers','passage':'two photographers','role':'supplier_requirement'},
                                   {'label':'Duration','value':'five hours each','passage':'five hours each','role':'supplier_requirement'}],
                  'questions':[] if clarified else ['What are they photographing?', 'Which city is the event in?'],
                  'unknowns':['Event date','Budget','Edited-image deliverables']}
        else:
            base={'plan':['Supplier types and relevant work','Service area and crew scope'],'rationale':'Inspect sources relevant to this university photography request.'}
            if not context['sources']: body={**base,'action':'search','query':'university event photography studio agency Abu Dhabi'}
            elif not any(source['type']=='page' for source in context['sources']):
                body={**base,'action':'read','url':URL}
            else:
                source=next(source for source in context['sources'] if source['type']=='page')
                body={**base,'action':'finish','outcome':'ready_for_qualification',
                      'plan':['Relevant university photography','Service area and crew scope'],
                      'revision_reason':'The inspected portfolio makes university-event experience the relevant supplier distinction.',
                      'coverage':[{'area':area,'status':'investigated','source_ids':[source['id']]} for area in ['Relevant university photography','Service area and crew scope']],
                      'findings':[{'statement':'A studio is a plausible delivery route; its page states university event coverage in Abu Dhabi.','source_id':source['id'],'passage':PASSAGE}],
                      'open_points':[{'question':'What is the event date?','owner':'buyer','next_action':'Add the date before asking about availability.'},
                                     {'question':'Can you supply two photographers for five hours each?','owner':'supplier','next_action':'Request dated availability and clarify deliverables.'}],
                      'candidates':[{'name':'Harbour Studio','website':URL,'source_id':source['id'],'passage':PASSAGE,
                                     'summary':'Supplier-stated university event coverage; crew, date and deliverables require confirmation.',
                                     'questions':[{'question':'Can you provide two photographers for five hours each on the confirmed event date?', 'reason':'Current capacity and availability cannot be established from a public service page.'}]}],
                      'gaps':['Date, current availability, edited-image deliverables and price remain unknown.']}
        return ModelResponse(fixture_assessment(body,context if 'context' in locals() else state),'development_replay','hypothetical-replay','1',1,120,80)


def exploratory_case(client):
    response=client.post('/api/cases',json={'title':'Hypothetical university photography','description':'I need two photographers for five hours each',
        'category':'Unclassified purchasing need','jurisdiction':'Unconfirmed','requirements':[],
        'mandate':{'allowed_actions':['compare_offers','draft_rfq'],'allowed_recipients':[],'max_follow_ups':0,'max_negotiation_rounds':0,'purchase_authority':False},
        'completion':{'minimum_qualified_suppliers':1,'minimum_comparable_quotes':1}})
    assert response.status_code==201, response.text
    case_id=response.json()['id']
    # This entire source pool is synthetic replay; keep its case explicitly isolated.
    client.app.state.database.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?",(case_id,))
    return case_id


def test_hypothetical_photographers_end_to_end(client):
    model, search=HypotheticalModel(),HypotheticalSearch()
    client.app.state.flow.model=model; client.app.state.flow.search=search
    case=exploratory_case(client); base=f'/api/cases/{case}/agents/research'
    first={'message':'I need two photographers for five hours each','request_key':'conversation-one','region_suggestion':'Dubai'}
    result=client.post(base+'/prepare',json=first)
    assert result.status_code==200, result.text
    prepared=result.json()
    assert prepared['status']=='needs_detail'
    assert prepared['state']['intake_proposal']['location']=='' # map suggestion is not buyer consent
    assert len(prepared['state']['intake']['questions'])==2
    assert prepared['usage']['requests']==1 and not search.calls
    remaining=prepared['state']['remaining_seconds']
    client.post(base+'/prepare',json=first) # lost response is idempotent
    assert len(model.calls)==1
    reply=client.post(base+'/prepare',json={'message':'A university event in Abu Dhabi, date undecided','request_key':'conversation-two'}).json()
    assert reply['status']=='prepared' and reply['usage']['requests']==2
    assert reply['state']['remaining_seconds'] <= remaining
    state=reply['state']['intake_proposal']
    response=client.post(base+'/start',json={'goal':state['goal'],'location':state['location'],'category_group':state['category_group'],'specific_purchase':state['specific_purchase'],'request_key':'search-three'})
    assert response.status_code==200, response.text
    saved=client.get(f'/api/cases/{case}').json()
    research=saved['research']
    assert research['status']=='ready_for_qualification', research
    assert research['usage']['requests']==8 # 2 interpretations, local search, 2 plans, owned read and 2 complete review batches
    assert research['usage']['cost_aed'] is None
    assert research['state']['plan_history'][0]['reason']
    source=next(source for source in research['state']['sources'] if source['type']=='page')
    assert PASSAGE in source['text'] and source['original_hash'] and source['extractor'].startswith('trafilatura-')
    assert research['state']['findings'][0]['source_id']==source['id']
    assert 'two photographers for five hours each' in research['state']['goal']
    assert saved['requirements']['requirements']==[] and saved['jurisdiction']=='Unconfirmed'
    assert not saved['suppliers'] and saved['active_requirement_version']==1
    assert len(search.calls)==2
    candidate=research['state']['candidates'][0]
    kept=client.post(base+'/candidates',json={**{key:candidate[key] for key in ('name','website','source_id','passage','summary')}, 'handoff_to':'qualification'})
    assert kept.status_code==201, kept.text
    final=client.get(f'/api/cases/{case}').json()
    assert final['agent_entries']['qualification']['first']['kind']=='workflow_handoff'
    assert final['agent_entries']['qualification']['first']['source_agent']=='supplier_intelligence'
    assert final['conversation_activity']['research']['turn_count']==2
    assert 'qualification' not in final['conversation_activity']
    assert final['agent_jobs'][0]['agent']=='research'
    assert final['research']['state']['supplier_questions'][0]['status']=='open'
    assert all(item['evidence_status']!='supported' for item in final['evidence'])
    assert final['research']['usage']==research['usage']
    assert not final.get('outbound_messages')


def test_overview_can_start_without_area_but_supplier_discovery_cannot(client):
    case=exploratory_case(client); path=f'/api/cases/{case}/agents/research/start'
    assert client.post(path,json={'goal':'Understand photography supplier types','request_key':'no-area'}).status_code==409
    result=client.post(path,json={'goal':'Understand photography supplier types','mode':'overview','request_key':'overview-no-area'})
    assert result.status_code==200 and result.json()['state']['location']==''


def test_unconfigured_interpretation_saves_conversation_without_paid_call(client):
    client.app.state.flow.model=UnavailableModelService()
    case=exploratory_case(client)
    result=client.post(f'/api/cases/{case}/agents/research/prepare',json={'message':'two photographers for five hours each','request_key':'no-model'}).json()
    assert result['status']=='needs_detail' and result['usage']['requests']==0
    assert result['state']['conversation'][0]['text']=='two photographers for five hours each'


def test_fts_selects_relevant_passage_and_removes_revoked_sources(repository):
    from conftest import create_case
    case=create_case(repository)
    sources=[{'id':'older-relevant','type':'page','text':'General material. '*2000 + 'University photography permits reuse of edited images only with written consent.'},
             *[{'id':f'noise-{i}','type':'page','text':'Coffee machine technical maintenance and filter servicing.'} for i in range(8)]]
    selected=select_passages(repository.database,case,sources,'photography images written consent',limit=2)
    assert any('written consent' in item['text'] for item in selected)
    select_passages(repository.database,case,sources[1:],'photography images written consent',limit=2)
    assert not repository.database.fetch_all('SELECT * FROM research_passages WHERE source_id=?',('older-relevant',))


def test_invalid_interpretation_retains_usage_and_does_not_start_search(client):
    model, search=HypotheticalModel(), HypotheticalSearch()
    original=model.complete
    def invented(request):
        response=original(request)
        response.content['known_details'][0]['passage']='not said by the buyer'
        return response
    model.complete=invented
    client.app.state.flow.model=model;client.app.state.flow.search=search
    case=exploratory_case(client)
    result=client.post(f'/api/cases/{case}/agents/research/prepare',json={'message':'two photographers for five hours each','request_key':'invalid-interpretation'}).json()
    assert result['status']=='failed' and result['usage']['requests']==1 and not search.calls


def test_research_area_conflict_requires_review_and_does_not_amend_case(client):
    case=exploratory_case(client)
    client.app.state.flow.repository.database.execute('UPDATE cases SET jurisdiction=? WHERE id=?',('Dubai',case))
    payload={'goal':'Find university event photography suppliers','location':'Abu Dhabi','request_key':'different-area'}
    path=f'/api/cases/{case}/agents/research/start'
    assert client.post(path,json=payload).status_code==409
    assert client.post(path,json={**payload,'area_override_confirmed':True}).status_code==200
    assert client.get(f'/api/cases/{case}').json()['jurisdiction']=='Dubai'


def test_map_suggestion_cannot_be_invented_as_confirmed_location(client):
    model=HypotheticalModel(); original=model.complete
    def invent_area(request):
        response=original(request);response.content['location']='Dubai';return response
    model.complete=invent_area;client.app.state.flow.model=model
    case=exploratory_case(client)
    result=client.post(f'/api/cases/{case}/agents/research/prepare',json={'message':'two photographers for five hours each','region_suggestion':'Dubai','request_key':'invented-area'}).json()
    assert result['status']=='failed' and result['usage']['requests']==1
    assert result['state']['location']==''


def test_revising_goal_preserves_findings_but_blocks_handoff_until_research(client):
    client.app.state.flow.model=HypotheticalModel();client.app.state.flow.search=HypotheticalSearch()
    case=exploratory_case(client);base=f'/api/cases/{case}/agents/research'
    payload={'goal':'Find two photographers for five hours each for a university event','location':'Abu Dhabi','request_key':'original-search'}
    assert client.post(base+'/start',json=payload).status_code==200
    before=client.get(f'/api/cases/{case}').json()['research']
    assert before['status']=='ready_for_qualification'
    candidate=before['state']['candidates'][0]
    result=client.post(base+'/prepare',json={'message':'two photographers for five hours each at a university event in Abu Dhabi, a revised brief','request_key':'revised-goal'}).json()
    assert result['state']['draft_changed'] and result['state']['candidates']
    assert client.post(base+'/candidates',json={key:candidate[key] for key in ('name','website','source_id','passage','summary')}).status_code==409
    assert client.post(base+'/start',json={**payload,'request_key':'fresh-search'}).status_code==200
    fresh=client.get(f'/api/cases/{case}').json()['research']
    assert fresh['usage']['requests'] > before['usage']['requests']
    assert any(item['reason']=='Buyer started a fresh investigation.' for item in fresh['state']['plan_history'])


def test_supported_overview_finishes_as_an_answer_without_qualification_or_suppliers(client):
    model=HypotheticalModel();original=model.complete
    def overview(request):
        response=original(request)
        if response.content.get('action')=='finish':
            response.content['outcome']='answer_ready';response.content['candidates']=[]
        return response
    model.complete=overview;client.app.state.flow.model=model;client.app.state.flow.search=HypotheticalSearch()
    case=exploratory_case(client)
    result=client.post(f'/api/cases/{case}/agents/research/start',json={'goal':'Understand photography supplier types with sourced examples','mode':'overview','request_key':'overview-answer'})
    assert result.status_code==200
    saved=client.get(f'/api/cases/{case}').json()
    assert saved['research']['status']=='answer_ready'
    assert saved['research']['state']['findings'] and not saved['research']['state']['candidates']
    assert not saved['suppliers'] and not saved['research']['is_stale']
