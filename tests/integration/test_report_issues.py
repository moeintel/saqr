"""Deterministic report controls; authored cases do not establish sourcing quality."""
from copy import deepcopy
from datetime import UTC,datetime,timedelta
from types import SimpleNamespace
import json
import pytest
from pydantic import ValidationError
from saqr.contracts.research import ResearchCandidate,MAX_RESEARCH_CONDITIONS
from saqr.controls.access import AccessService
from saqr.integrations.search.owned_index import SupplierIndexAdapter
from saqr.model_service.service import ReplayModelService,ModelResponse
from saqr.storage.database import read_json,json_text
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows.market_research import ResearchFlow
from saqr.workflows.research_order import aggregate_goal,complete_supplier_questions,ready
from saqr.workflows.research_report import public_collection,assemble
from saqr.workflows.research_methods import source_finding,final_review_items,review_fingerprint,review_is_current
from test_hybrid_retrieval import hybrid,build,OWNER
from test_supplier_index import profile,document


def condition(key,status='needs_supplier',owner='supplier'):
    return {'request_key':key,'area':'Evidence','status':status,'source_refs':[],'gap_owner':owner,'reason':'Unconfirmed'}


@pytest.mark.parametrize('status',['missing','stale','conflict','outside_scope','needs_supplier'])
def test_overall_goal_is_derived_from_every_tracked_condition(status):
    state={'research_conditions':[{'key':k} for k in ['goal','purchase','area']]}
    values=[condition('goal','supported','none'),condition('purchase','supported','none'),condition('area',status)]
    goal=aggregate_goal(state,values)
    assert goal['status']==status and goal['source_refs']==[]
    assert '1 of 2' in goal['reason']
    assert aggregate_goal(state,values[:2])['status']=='missing'


def test_empty_or_unknown_conditions_cannot_produce_a_supported_goal():
    state={'research_conditions':[{'key':'goal'},{'key':'area'}]}
    assert aggregate_goal(state,[])['status']=='missing'
    assert aggregate_goal(state,[condition('area','unknown')])['status']=='missing'
    assert aggregate_goal({'research_conditions':[{'key':'goal'}]},[])['status']=='missing'
    assert aggregate_goal(state,[condition('area','supported','none')])['status']=='supported'


def question_state(count=7):
    return {'research_conditions':[{'key':f'req:r{i}','text':f'Requirement {i}','expected':'2026-11-25' if i==0 else i} for i in range(count)],
        'candidates':[{'questions':[]}], 'unified':{'version':2}}


def test_more_than_five_questions_retain_exact_keys_values_and_are_idempotent():
    state=question_state();assessed=[condition(c['key']) for c in state['research_conditions']]
    complete_supplier_questions(state,assessed);first=deepcopy(state['candidates'][0]['questions'])
    assert len(first)==7 and len({q['requirement_key'] for q in first})==7
    assert '2026-11-25' in first[0]['question']
    complete_supplier_questions(state,assessed);assert state['candidates'][0]['questions']==first
    candidate={'name':'Example Studio','website':'','source_id':'source','passage':'Exact source text','summary':'A lead', 'questions':first}
    assert len(ResearchCandidate.model_validate(candidate).questions)==7
    with pytest.raises(ValidationError):ResearchCandidate.model_validate({**candidate,'questions':first*(MAX_RESEARCH_CONDITIONS//len(first)+1)})


def test_question_overflow_is_reported_without_silent_truncation():
    state=question_state(MAX_RESEARCH_CONDITIONS);state['candidates'][0]['questions']=[{'question':'An existing additional question?','reason':'Saved draft','requirement_key':'extra'}]
    with pytest.raises(ValueError,match='complete supplier question pack exceeds'):
        complete_supplier_questions(state,[condition(c['key']) for c in state['research_conditions']])
    assert len(state['candidates'][0]['questions'])==MAX_RESEARCH_CONDITIONS+1


@pytest.mark.parametrize('mode,automatic',[('saved',True),('private',True),('case',True),('public',False),('all',False)])
def test_disabled_source_lane_never_displays_a_historical_ceiling_as_available(mode,automatic):
    row={'state':{'source_mode':mode,'unified':{'authorization':{'automatic_public':automatic,'http_attempts':140}}}}
    result=public_collection(row)
    assert result['status']=='disabled' and result['attempts_remaining']==result['bytes_remaining']==0


def allowance_fixture(monkeypatch,window,current):
    now=datetime.now(UTC);auth={'automatic_public':True,'http_attempts':140,'http_bytes':1000,'config_id':'config',
        'scope':['Marketing & Media','event photography','Dubai','en'],'fixture':False}
    row={'case_id':'case','status':'running','state':{'source_mode':'all','deadline':(now+timedelta(minutes=5)).isoformat(),
        'unified':{'authorization':auth,'authorization_hash':'hash'}}}
    config=SimpleNamespace(automatic_discovery=SimpleNamespace(enabled=True),category=auth['scope'][0],purchase=auth['scope'][1],
        area='Dubai',language='en',budget_window='window',window_requests=370,window_bytes=2000,enabled=True,collection=True,live_approved=True,
        sources=[SimpleNamespace(kind='automatic_wider_web',permission='permitted',fixture=False,category=auth['scope'][0],area='Dubai',language='en')])
    monkeypatch.setattr('saqr.workflows.research_authorization.guard',lambda *a:None)
    monkeypatch.setattr(SupplierIndex,'configuration',lambda *a:('config',config))
    class Data:
        def fetch_all(self,sql,args):return [{'usage_json':json_text(x)} for x in (window if 'budget_window' in sql else current)]
    return row,Data()


@pytest.mark.parametrize('used,reserved,expected',[(370,0,0),(369,0,1),(350,2000,0),(350,400,20)])
def test_remaining_collection_is_the_narrower_native_window_and_case_budget(monkeypatch,used,reserved,expected):
    row,db=allowance_fixture(monkeypatch,[{'requests':used,'bytes':0,'reserved_bytes':reserved}],[{'requests':10,'bytes':100,'reserved_bytes':100}])
    result=public_collection(row,db)
    assert result['attempts_remaining']==expected
    if expected:assert result['bytes_remaining']==800
    else:assert result['status']=='exhausted'


def test_inactive_expired_and_denied_collection_cannot_claim_dispatch_authority(monkeypatch):
    row,db=allowance_fixture(monkeypatch,[],[])
    row['status']='diminishing_returns';assert public_collection(row,db)['status']=='not_active'
    row['status']='running';row['state']['deadline']=(datetime.now(UTC)-timedelta(seconds=1)).isoformat()
    assert public_collection(row,db)['attempts_remaining']==0
    row['state']['deadline']=(datetime.now(UTC)+timedelta(minutes=1)).isoformat()
    def denied(*a):raise PermissionError('PRIVATE CANARY')
    monkeypatch.setattr('saqr.workflows.research_authorization.guard',denied)
    result=public_collection(row,db);assert result['status']=='unavailable' and 'CANARY' not in str(result)


def test_finding_preserves_its_exact_source_and_separately_reviews_model_interpretation():
    source={'id':'source_one','text':'Example directory lists event photography services.','type':'page','url':'https://directory.example/','title':'Directory'}
    narrative='Example directory and Other directory confirm the service.'
    state={'unified':{'version':2},'sources':[source]}
    finding=source_finding(state,source,source['text'],narrative)
    assert finding['statement']==finding['passage']==source['text'] and 'Other directory' not in finding['statement']
    assert finding['interpretation']==narrative
    state['findings']=[finding];items,_=final_review_items(state)
    assert {x['kind'] for x in items}=={'finding','finding_interpretation'}
    state['review']={'complete':True,'fingerprint':review_fingerprint(state),'results':{
        x['item_id']:{'text_support':'unsupported' if x['kind']=='finding_interpretation' else 'supported'} for x in items}}
    assert not review_is_current(state)
    state['review']['results']={x['item_id']:{'text_support':'supported'} for x in items if x['kind']=='finding'}
    assert not review_is_current(state)
    state['findings']=[{'statement':narrative,'source_id':source['id'],'passage':source['text']}]
    assert {x['kind'] for x in final_review_items(state)[0]}=={'finding','finding_interpretation'}
    with pytest.raises(ValueError):source_finding(state,source,'Invented source words',narrative)
    legacy=source_finding({},source,source['text'],narrative);assert legacy['statement']==narrative and 'interpretation' not in legacy


class ReportPlanner(ReplayModelService):
    def __init__(self):super().__init__({})
    def complete(self,request):
        if request.task=='research_review':
            context=json.loads(request.prompt.split('\n',1)[1])
            return ModelResponse({'items':[{'item_id':i['item_id'],'text_support':'unsupported' if i['kind']=='finding_interpretation' else 'supported',
                'evidence_refs':i['evidence_refs'],'reason':'Authored fixture: invented second directory is unsupported.'} for i in context['items']]},'development_replay','fixture','1',0,100,50)
        context=json.loads(request.prompt.split('\n',1)[1]);metadata={s['id']:s for s in context.get('source_metadata',[])}
        sources=[{**metadata.get(s['id'],{}),**s} for s in context['sources']]
        supplier=next(s for s in sources if s.get('source_family')=='supplier');directory=next(s for s in sources if s['source_family']=='directory')
        conditions=[{**condition(c['key']), 'area':'Evidence'} for c in context['research_conditions']]
        for c in conditions:
            if c['request_key'] in {'goal','purchase'}:c.update(status='supported',gap_owner='none',source_refs=[supplier['id']])
            if c['request_key']=='supplier_target':c.update(status='missing',gap_owner='public_source')
        questions=[{'question':'Can you confirm '+key+' for this event?','reason':'Unknown','requirement_key':key} for key in ['area','crew','hours','date','edited']]
        body={'action':'finish','outcome':'diminishing_returns','rationale':'Partial evidence, not five confirmed options.','plan':['Evidence'],
            'candidates':[{'name':'Example Studio','website':supplier['url'],'source_id':supplier['id'],'passage':supplier['text'][:1600],'summary':'Event photography lead','questions':questions}],
            'finding_updates':[{'statement':'Example directory and Other directory list services.','evidence_ref':directory['evidence_ref']}],
            'retrieval_assessment':{'retrieval_action_id':context['retrieval_receipt']['action_id'],'conditions':conditions,'next_step':'partial','reason':'Evidence incomplete'}}
        return ModelResponse(body,'development_replay','fixture','1',0,100,50)


def test_native_flow_fixes_all_four_without_network_or_record_writes(hybrid,repository):
    db,_,encoder,_=hybrid;index=SupplierIndex(db);profile(index,'directory-hub',family='directory')
    index.publish('directory-hub',document(url='https://directory.example.com/events',family='directory',supplier_name='',supplier_website='',text='Example directory lists event photography services.'))
    build(hybrid)
    keys=['crew','hours','date','highlights','edited','rights']
    case=repository.create_case(title='Authored report repair',description='Offline control proof only',category='Marketing & Media',jurisdiction='Dubai',language='en',
        mandate={'allowed_actions':[],'purchase_authority':False},completion={'minimum_comparable_quotes':1},
        requirements=[{'key':k,'label':k,'mandatory':True,'operator':'equals','value':'2026-11-25' if k=='date' else k+' expected'} for k in keys],unresolved=[],data_label='development_fixture')
    AccessService(db).grant_case(OWNER,case,'owner',granted_by='test')
    flow=ResearchFlow(repository,ReportPlanner(),SupplierIndexAdapter(db,fixture=True),embedding_encoder=encoder)
    flow.start(case,{'goal':'Find event photography suppliers serving Dubai','location':'Dubai','mode':'suppliers','category_group':'Marketing & Media','specific_purchase':'event photography',
        'target_supplier_count':5,'depth':'standard','source_mode':'saved','automatic_public':False,'request_key':'report-four-issues','max_requests':16,'minutes':5},principal_id=OWNER)
    result=flow.drive(case);assert result['status']=='diminishing_returns',result['reason']
    assert result['report']['status']=='Partial' and not result['report']['recommendation']['handover_available']
    goal=next(c for c in result['state']['retrieval_assessment']['conditions'] if c['request_key']=='goal');assert goal['status']=='missing' and not goal['source_refs']
    questions=result['state']['candidates'][0]['questions'];assert len(questions)==7
    assert {'req:highlights','req:rights'}<= {q['requirement_key'] for q in questions}
    assert len(result['report']['suppliers'][0]['questions'])==7 and not result['report']['suppliers'][0]['questions_sent']
    assert result['report']['request']['public_collection']['status']=='disabled'
    finding=result['state']['findings'][0];assert 'Other directory' not in finding['statement'] and 'Other directory' in finding['interpretation']
    assert result['report']['findings'][0]['interpretation_status']=='unreviewed'
    assert not db.fetch_all('SELECT * FROM index_requests') and not db.fetch_all('SELECT * FROM outbox')
    before=deepcopy(result['state']);assemble(result,db);assert result['state']==before,'Read projection cannot rewrite native drafts or evidence'


def test_aggregate_review_uses_child_evidence_and_keeps_component_gaps_visible():
    source={'id':'source','type':'page','title':'Supplier page','text':'Example Studio offers photography services.','url':'https://supplier.example/'}
    state={'unified':{'version':2},'sources':[source],'research_conditions':[{'key':'goal','text':'Full buying request'},{'key':'purchase','text':'Photography'},{'key':'area','text':'Dubai'}],
        'retrieval_assessment':{'retrieval_action_id':'action','conditions':[condition('goal','needs_supplier'),{**condition('purchase','supported','none'),'source_refs':['source']},condition('area')]}}
    item=next(x for x in final_review_items(state)[0] if x['kind']=='retrieval_condition' and x['conditions'].get('derived_conditions'))
    assert json.dumps('Full buying request') in item['statement'] and 'remains unconfirmed' in item['statement']
    assert item['evidence_refs']
    assert item['conditions']['derived_conditions']==[{'key':'purchase','status':'supported','owner':'none'},{'key':'area','status':'needs_supplier','owner':'supplier'}]


@pytest.mark.parametrize('changed',['collection','live_approved','profile_permission','profile_class'])
def test_disabled_collection_or_missing_reviewed_recipe_cannot_display_a_usable_cap(monkeypatch,changed):
    row,db=allowance_fixture(monkeypatch,[],[]);config=SupplierIndex(db).configuration()[1]
    if changed in {'collection','live_approved'}:setattr(config,changed,False)
    elif changed=='profile_permission':config.sources[0].permission='denied'
    else:config.sources[0].fixture=True
    result=public_collection(row,db)
    assert result['status']=='unavailable' and result['attempts_remaining']==0


def test_bare_key_cannot_close_two_different_native_conditions():
    state={'unified':{'version':2},'research_conditions':[{'key':'area','text':'Dubai'},{'key':'req:area','text':'Specific service area'}],
        'candidates':[{'questions':[{'question':'Can you serve Dubai?','reason':'Unknown','requirement_key':'area'}]}]}
    complete_supplier_questions(state,[condition('area'),condition('req:area')])
    assert {q['requirement_key'] for q in state['candidates'][0]['questions']}=={'area','req:area'}


def test_saved_question_identity_preserves_two_exact_links_with_identical_wording(repository):
    from conftest import create_case
    from saqr.workflows.research_methods import save_questions
    from test_market_research_loop import start
    case,flow,_,_,_=start(repository)
    state=read_json(repository.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
    state['unified']={'version':2};state['research_conditions']=[{'key':'req:a'},{'key':'req:b'}]
    repository.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),case))
    supplier=repository.add_supplier(case,name='Example Studio',website='https://supplier.example/')
    candidate={'questions':[{'question':'Can you confirm the requested delivery?','reason':'Unknown','requirement_key':k} for k in ['req:a','req:b']]}
    key=repository.database.fetch_one('SELECT request_key FROM market_research WHERE case_id=?',(case,))['request_key']
    first=save_questions(repository,case,supplier,candidate,1,key);second=save_questions(repository,case,supplier,candidate,1,key)
    assert len({q['id'] for q in first})==2 and first==second
    saved=read_json(repository.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])['supplier_questions']
    assert {q['requirement_key'] for q in saved}=={'req:a','req:b'}
    assert repository.database.fetch_one('SELECT count(*) n FROM unresolved_questions WHERE case_id=?',(case,))['n']==2
    assert not repository.database.fetch_all('SELECT * FROM outbox')
