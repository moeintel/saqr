"""Native workflow controls; authored responses are not sourcing-quality proof."""
from copy import deepcopy
from datetime import datetime,UTC,timedelta
from concurrent.futures import ThreadPoolExecutor
import json
import pytest
from saqr.storage.database import read_json,json_text
from saqr.storage.supplier_index import SupplierIndex
from saqr.controls.access import AccessService
from saqr.model_service.service import ReplayModelService,ModelResponse,ModelUnavailable
from saqr.integrations.search.owned_index import SupplierIndexAdapter
from saqr.workflows.market_research import ResearchFlow,research_view
from saqr.workflows import research_correction as correction
from saqr.workflows.research_order import condition_evidence,digest,scope_hash
from saqr.workflows.unified_research import advance
from saqr.workflows.research_privacy import public_state,public_context
from test_hybrid_retrieval import hybrid,build,OWNER
from test_supplier_index import profile,document


class Planner(ReplayModelService):
    def __init__(self,behaviour='correct'):
        super().__init__({});self.calls=[];self.behaviour=behaviour;self.hook=None
    def complete(self,request):
        if request.task=='research_review':
            context=json.loads(request.prompt.split('\n',1)[1])
            return ModelResponse({'items':[{'item_id':i['item_id'],'text_support':'supported','evidence_refs':i['evidence_refs'],
                'reason':'Authored fixture verdict, not measured quality.'} for i in context['items']]},'development_replay','fixture','1',0,100,50)
        context=json.loads(request.prompt.split('\n',1)[1]);self.calls.append(context)
        if self.hook:self.hook(len(self.calls),context)
        if len(self.calls)==2 and self.behaviour=='timeout':raise ModelUnavailable('timed out')
        if len(self.calls)==2 and self.behaviour=='crash':raise SystemExit('simulated process exit')
        metadata={s['id']:s for s in context.get('source_metadata',[])}
        sources=[{**metadata.get(s['id'],{}),**s} for s in context['sources']]
        directory=next(s for s in sources if s['source_family']=='directory')
        supplier=next(s for s in sources if s['source_family']=='supplier')
        bad=len(self.calls)==1 or self.behaviour=='always_bad'
        conditions=[]
        for c in context['research_conditions']:
            conditions.append({'request_key':c['key'],'area':'Evidence review','status':'supported' if c['key']=='purchase' else 'missing',
                'source_refs':([supplier['id'],directory['id']] if bad else [supplier['id']]) if c['key']=='purchase' else [],
                'reason':'Exact service evidence' if c['key']=='purchase' else 'Coverage remains incomplete',
                'gap_owner':'none' if c['key']=='purchase' else 'public_source'})
        body={'action':'finish','rationale':'There is not a verified five-supplier shortlist.','plan':['Evidence review'],
            'outcome':'diminishing_returns','retrieval_assessment':{'retrieval_action_id':context['retrieval_receipt']['action_id'],
                'conditions':conditions,'next_step':'partial','reason':'Keep all unresolved requirements visible'}}
        if len(self.calls)==2 and self.behaviour=='tool':body.update(action='search',query='extra search')
        return ModelResponse(body,'development_replay','fixture','1',1,100,50)


def setup_flow(hybrid,repository,behaviour='correct',max_requests=16):
    db,_,encoder,_=hybrid;index=SupplierIndex(db)
    profile(index,'directory-hub',family='directory')
    index.publish('directory-hub',document(url='https://directory.example.com/events',title='Photography directory',
        family='directory',supplier_name='',supplier_website='',text='Directory: Example Studio and Shutter Studio offer photography. This is only a third-party listing.'))
    build(hybrid)
    case=repository.create_case(title='Authored evidence-correction check',description='Authored offline test only',
        category='Marketing & Media',jurisdiction='Dubai',language='en',mandate={'allowed_actions':[],'purchase_authority':False},
        completion={'minimum_comparable_quotes':1},requirements=[],unresolved=[],data_label='development_fixture')
    AccessService(db).grant_case(OWNER,case,'owner',granted_by='test')
    planner=Planner(behaviour);flow=ResearchFlow(repository,planner,SupplierIndexAdapter(db,fixture=True),embedding_encoder=encoder)
    flow.start(case,{'goal':'Find event photography suppliers serving Dubai','location':'Dubai','mode':'suppliers',
        'category_group':'Marketing & Media','specific_purchase':'event photography','target_supplier_count':5,'depth':'standard',
        'source_mode':'public','automatic_public':False,'request_key':'correction-native-test','max_requests':max_requests,'minutes':5},principal_id=OWNER)
    return case,flow,planner


def pending(flow,case):
    for _ in range(100):
        advance(flow,case)
        row=research_view(flow.repository,case)
        if (row['state'].get('evidence_correction') or {}).get('status')=='pending':return row
        assert row['status'] in {'queued','running'},row['reason']
    pytest.fail('Native workflow did not queue its correction')


def test_one_known_response_correction_is_counted_and_produces_honest_partial(hybrid,repository):
    case,flow,planner=setup_flow(hybrid,repository);before=research_view(repository,case)
    result=flow.drive(case)
    assert len(planner.calls)==2 and result['status']=='diminishing_returns',result['reason']
    assert result['report']['status']=='Partial' and not result['report']['recommendation']['handover_available']
    assert result['state']['deadline']==before['state']['deadline']
    assert result['state']['evidence_correction']['status']=='corrected'
    reviews=[a for a in result['actions'] if a['kind']=='model' and a['input'].get('task')=='research_review']
    assert reviews and all(a['status']=='completed' for a in reviews)
    assert result['state']['review_current'] and result['report']['status']=='Partial'
    assert result['usage']['requests']==4+len(reviews) and result['usage']['model_units']==300+150*len(reviews)
    actions=result['actions'];models=[a for a in actions if a['kind']=='model' and a['input'].get('task')!='research_review']
    assert [a['status'] for a in models]==['failed','completed']
    assert models[1]['input']['evidence_correction_of']==models[0]['id']
    assert 'rejected_proposal' not in json.dumps(result)
    native=read_json(flow.database.fetch_one('SELECT result_json FROM research_actions WHERE id=?',(models[0]['id'],))['result_json'])
    assert native['received_evidence_error'] and native['rejected_proposal']['action']=='finish'
    assert flow.database.fetch_one('SELECT status FROM model_calls WHERE id=?',(models[0]['model_call_id'],))['status']=='failed'
    assert not flow.database.fetch_all('SELECT * FROM index_jobs') and not flow.database.fetch_all('SELECT * FROM outbox')
    assert not planner.calls[0].get('evidence_correction_feedback')
    feedback=planner.calls[1]['evidence_correction_feedback'];assert feedback['issues'][0]['request_key']=='purchase'
    for group in planner.calls[1]['condition_evidence']:
        if 'purchase' in group['request_keys']:
            assert group['eligible_source_ids'] and group['lead_only_source_ids']
            assert not set(group['eligible_source_ids'])&set(group['lead_only_source_ids'])


def test_second_bad_response_stops_and_explicit_resume_cannot_reset_it(hybrid,repository):
    case,flow,planner=setup_flow(hybrid,repository,'always_bad');result=flow.drive(case)
    assert len(planner.calls)==2 and result['status']=='failed'
    assert result['state']['evidence_correction']['status']=='blocked'
    assert result['report']['status']=='Blocked'
    assert 'single evidence correction' in result['reason']
    flow.control(case,{'action':'resume'});flow.drive(case)
    assert len(planner.calls)==2 and research_view(repository,case)['usage']==result['usage']


@pytest.mark.parametrize('behaviour',['timeout','tool'])
def test_failed_correction_never_retries_or_opens_tools(hybrid,repository,behaviour):
    case,flow,planner=setup_flow(hybrid,repository,behaviour);result=flow.drive(case)
    assert len(planner.calls)==2 and result['status']=='failed'
    assert result['state']['evidence_correction']['status']=='blocked'
    assert len([a for a in result['actions'] if a['kind']=='search'])==2
    assert not flow.database.fetch_all('SELECT * FROM index_requests')


def test_allowance_keeps_final_review_reserve_and_sends_no_correction(hybrid,repository):
    case,flow,planner=setup_flow(hybrid,repository,max_requests=4);result=flow.drive(case)
    assert len(planner.calls)==1 and result['status']=='limit'
    assert 'No evidence correction ran' in result['reason']
    assert result['usage']['requests']==3 and result['report']['status']=='Blocked'


@pytest.mark.parametrize('change',['source','brief','config','deadline','model','approval','case_access'])
def test_changed_native_context_blocks_pending_correction(hybrid,repository,change):
    case,flow,planner=setup_flow(hybrid,repository);view=pending(flow,case);db=flow.database
    if change=='source':SupplierIndex(db).publish('photo-hub',document(text='Example Studio changed its photography services.'))
    elif change=='brief':db.execute('UPDATE cases SET active_requirement_version=2 WHERE id=?',(case,))
    elif change=='config':
        row=db.fetch_one("SELECT id,config_json FROM operating_config_versions WHERE status='active'");c=read_json(row['config_json']);c['retrieval']['min_similarity']=.6;db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json_text(c),row['id']))
    elif change=='deadline':
        s=read_json(db.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json']);s['deadline']=(datetime.now(UTC)-timedelta(seconds=1)).isoformat();db.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(s),case))
    elif change=='model':
        class OtherPlanner(Planner):pass
        flow.model=OtherPlanner()
    elif change=='approval':
        s=read_json(db.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json']);s['unified']['authorization'].pop('evidence_correction');db.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(s),case))
    else:db.execute('DELETE FROM case_access WHERE case_id=? AND principal_id=?',(case,OWNER))
    flow.drive(case)
    assert len(planner.calls)==1
    assert flow.database.fetch_one('SELECT COUNT(*) n FROM research_actions WHERE case_id=?',(case,))['n']==view['usage']['requests']


def test_restart_after_reserved_correction_never_replays_uncertain_work(hybrid,repository):
    case,flow,planner=setup_flow(hybrid,repository,'crash')
    with pytest.raises(SystemExit):flow.drive(case)
    db=flow.database;assert len(planner.calls)==2
    saved=read_json(db.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json']);assert saved['evidence_correction']['status']=='dispatched'
    db.execute('UPDATE market_research SET lease_until=? WHERE case_id=?',((datetime.now(UTC)-timedelta(seconds=1)).isoformat(),case))
    flow.step(case);flow.control(case,{'action':'resume'});flow.step(case)
    assert len(planner.calls)==2
    assert db.fetch_one("SELECT COUNT(*) n FROM research_actions WHERE case_id=? AND json_extract(input_json,'$.evidence_correction_of') IS NOT NULL",(case,))['n']==1


def test_concurrent_workers_admit_only_one_correction(hybrid,repository):
    case,flow,planner=setup_flow(hybrid,repository);pending(flow,case)
    with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(lambda _:flow.step(case),range(2)))
    assert len(planner.calls)==2
    assert flow.database.fetch_one("SELECT COUNT(*) n FROM research_actions WHERE case_id=? AND json_extract(input_json,'$.evidence_correction_of') IS NOT NULL",(case,))['n']==1


def test_private_correction_bindings_and_rejected_text_never_enter_model_context():
    public={'id':'pub','source_profile_id':'reviewed','url':'https://supplier.example/','text':'Public text'}
    secret={'id':'private','directory_record_id':'PRIVATE-ID','text':'PRIVATE-CANARY'}
    state={'sources':[public,secret],'candidates':[],'findings':[],'coverage':[],'goal':'Photography','evidence_correction':{
        'status':'pending','issues':[{'request_key':'purchase','rejected_source_ids':['pub']}],
        'context_binding':{'PRIVATE-BINDING':'CANARY'},'rejected_proposal':'PRIVATE-CANARY'}}
    safe=public_state(state);context=public_context({'sources':[public,secret],'source_checks':[]},safe)
    assert 'evidence_correction' not in safe
    assert context['evidence_correction_feedback']['issues'][0]['rejected_source_ids']==['pub']
    assert 'PRIVATE' not in json.dumps(context)
    state['evidence_correction']['issues'][0]['rejected_source_ids']=['private']
    assert not public_state(state)['evidence_correction_feedback']


@pytest.mark.parametrize('change',['deadline_extension','authorization','rejected_proposal','rejected_action','native_request_key'])
def test_pending_correction_cannot_gain_new_authority_or_lose_its_provenance(hybrid,repository,change):
    case,flow,planner=setup_flow(hybrid,repository);view=pending(flow,case);db=flow.database
    s=read_json(db.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
    parent=s['evidence_correction']['rejected_action_id']
    if change=='deadline_extension':s['deadline']=(datetime.fromisoformat(s['deadline'])+timedelta(minutes=1)).isoformat()
    elif change=='authorization':s['unified']['authorization_hash']='changed'
    elif change=='native_request_key':db.execute("UPDATE market_research SET request_key='different' WHERE case_id=?",(case,))
    else:
        result=read_json(db.fetch_one('SELECT result_json FROM research_actions WHERE id=?',(parent,))['result_json'])
        if change=='rejected_proposal':result['rejected_proposal']['rationale']='Changed after rejection'
        else:result['received_evidence_error']=False
        db.execute('UPDATE research_actions SET result_json=? WHERE id=?',(json_text(result),parent))
    db.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(s),case));flow.drive(case)
    assert len(planner.calls)==1
    assert db.fetch_one('SELECT COUNT(*) n FROM research_actions WHERE case_id=?',(case,))['n']==view['usage']['requests']


@pytest.mark.parametrize('change',['source','pause','brief'])
def test_correction_result_is_not_published_after_native_state_changes(hybrid,repository,change):
    case,flow,planner=setup_flow(hybrid,repository)
    def changed(number,context):
        if number!=2:return
        if change=='source':SupplierIndex(flow.database).publish('photo-hub',document(text='Example Studio changed its photography services.'))
        elif change=='pause':flow.control(case,{'action':'pause'})
        else:flow.database.execute('UPDATE cases SET active_requirement_version=2 WHERE id=?',(case,))
    planner.hook=changed
    result=flow.drive(case)
    assert len(planner.calls)==2 and result['status'] in {'needs_review','paused','changed'}
    assert not result.get('report',{}).get('recommendation',{}).get('handover_available')
    assert result['state'].get('evidence_correction',{}).get('status')!='corrected'


def test_prior_investigation_without_new_correction_approval_is_not_retroactively_retried(hybrid,repository):
    case,flow,planner=setup_flow(hybrid,repository);db=flow.database
    s=read_json(db.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json']);s['unified']['authorization'].pop('evidence_correction')
    s['unified']['authorization_hash']=digest(s['unified']['authorization'])
    s['order']['confirmed_scope_hash']=scope_hash(repository,case,s)
    db.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(s),case))
    result=flow.drive(case)
    assert len(planner.calls)==1 and result['status']=='failed',result['reason']
    assert not result['state'].get('evidence_correction')
    assert 'ineligible sources' in result['reason'] and 'Review the connection' not in result['reason']
