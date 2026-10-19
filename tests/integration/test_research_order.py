"""Order/control proofs with injected offline sources; no live-quality claims."""
import json
from copy import deepcopy
import pytest
from saqr.contracts.research import ResearchDecision,ResearchCollectionRequest
from saqr.integrations.search.replay import DisabledSearchAdapter
from saqr.storage.database import read_json,json_text,utc_now
from saqr.storage.supplier_index import SupplierIndex
from saqr.controls.access import AccessService
from saqr.workflows import research_order as rules
from saqr.workflows.market_research import ResearchFlow,research_view
from test_market_research_loop import start,Planner,Tools,fixture_assessment
from test_supplier_index import profile,document
from test_owned_research_flow import DubaiPlanner
from saqr.integrations.search.owned_index import SupplierIndexAdapter


def set_state(repo,case,state,**changes):
    repo.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),case))
    for key,value in changes.items():
        assert key in {'status','request_key'}
        repo.database.execute(f'UPDATE market_research SET {key}=? WHERE case_id=?',(value,case))


def test_first_action_is_local_without_a_planning_request(repository):
    case,flow,tools,model,_=start(repository)
    view=flow.step(case)
    assert not model.calls and [k for k,_ in tools.calls]==['search']
    action=view['actions'][0];r=action['result']['retrieval']
    assert action['kind']=='search' and r['pools']['public_index']['status']=='results'
    assert r['pools']['internal_directory']['status']=='denied'
    assert action['charged_units']==0 and action['charged_credits']==0
    assert rules.receipt(repository.database,case,view['state'])==r


@pytest.mark.parametrize('action',['read','map','review'])
def test_injected_first_action_cannot_bypass_receipt(repository,action):
    case,flow,tools,model,_=start(repository)
    state=research_view(repository,case)['state'];state['pending']={'action':action,'url':'https://example.com/services','batch':0}
    set_state(repository,case,state)
    result=flow.step(case)
    assert result['status'] in {'needs_review','failed'}
    assert not tools.calls and not model.calls
    assert not repository.database.fetch_all('SELECT id FROM research_actions WHERE case_id=?',(case,))


def test_forged_or_legacy_receipt_has_no_authority(repository):
    case,flow,tools,model,_=start(repository);state=research_view(repository,case)['state']
    state['order']['retrieval_action_id']='forged';state['pending']=None;set_state(repository,case,state)
    assert flow.step(case)['status']=='needs_review'
    assert not tools.calls and not model.calls
    state.pop('order');set_state(repository,case,state,status='queued')
    assert flow.step(case)['status']=='needs_review'
    assert not repository.database.fetch_all('SELECT id FROM research_actions WHERE case_id=?',(case,))


def test_disabled_and_failed_searches_are_not_zero_results(repository):
    case,flow,_,model,_=start(repository);flow.search=DisabledSearchAdapter()
    result=flow.step(case)
    assert result['actions'][0]['result']['retrieval']['pools']['public_index']['status']=='disabled'
    assert not result['state']['order']['public_search_completed']
    # A failing offline adapter must retain a failed pool, never zero matches.
    case,flow,tool,_,_=start(repository)
    def fail(*a,**kw):raise ValueError('Synthetic index failure')
    tool.execute=fail;result=flow.step(case)
    assert result['actions'][0]['result']['retrieval']['pools']['public_index']['status']=='failed'


def test_new_corpus_after_zero_or_results_requires_fresh_search(repository):
    case,flow,tool,model,_=start(repository);flow.step(case)
    index=SupplierIndex(repository.database);profile(index)
    assert rules.receipt(repository.database,case,research_view(repository,case)['state']) is None
    assert flow.step(case)['status']=='needs_review'
    assert not model.calls
    before=research_view(repository,case)['usage']['requests']
    flow.control(case,{'action':'resume'});result=flow.step(case)
    assert result['usage']['requests']==before+1 and len(tool.calls)==2
    assert rules.receipt(repository.database,case,result['state'])


def test_fts_rebuild_does_not_invalidate_its_own_corpus(repository):
    index=SupplierIndex(repository.database);profile(index);index.publish('photo-hub',document())
    before=rules.binding(repository.database,{})['revisions'];index.rebuild()
    assert rules.binding(repository.database,{})['revisions']==before


def test_scope_and_coverage_keys_cannot_be_changed_or_dropped(repository):
    case,flow,tool,model,_=start(repository);flow.step(case)
    state=research_view(repository,case)['state'];context=json.loads(flow._model_request(case,state).prompt.split('\n',1)[1])
    body=fixture_assessment({'plan':['Supplier capabilities'],'action':'read','url':state['sources'][-1]['url'],'rationale':'Inspect current scope'},context)
    body['retrieval_assessment']['conditions'].pop()
    with pytest.raises(ValueError,match='every confirmed'):flow._apply_decision(case,deepcopy(state),ResearchDecision.model_validate(body))
    state['goal']='A different unconfirmed supplier request';set_state(repository,case,state)
    assert flow.step(case)['status']=='needs_review'
    assert not model.calls


def test_shared_pages_count_as_one_structured_supplier(repository):
    from saqr.integrations.search.replay import ReplaySearchAdapter
    class Many(Tools):
        def execute(self,*a,**k):
            return {'sources':[{'id':str(i),'url':f'https://example.com/{i}','supplier_name':'One Company','supplier_website':'https://example.com/','text':'Event photography services','type':'search_excerpt'} for i in range(8)],'links':[]}
    case,flow,_,_,_=start(repository);flow.search=Many();view=flow.step(case)
    r=view['actions'][0]['result']['retrieval']
    assert r['known_suppliers']==1 and r['pools']['public_index']['records_returned']==8
    assert r['pools']['public_index']['cutoff'] and len(r['context_selection'])==6


def gap_flow(repository):
    from saqr.integrations.search.owned_index import SupplierIndexAdapter
    access=AccessService(repository.database);owner=access.ensure_development_principal().id
    case=repository.create_case(title='Private fixture need',description='No private text may enter collection',category='Marketing & Media',jurisdiction='Dubai',language='en',mandate={'allowed_actions':[],'purchase_authority':False},completion={'minimum_comparable_quotes':1},requirements=[],unresolved=[],data_label='development_fixture')
    access.grant_case(owner,case,'owner',granted_by='test')
    index=SupplierIndex(repository.database);profile(index)
    flow=ResearchFlow(repository,Planner(),SupplierIndexAdapter(repository.database,fixture=True))
    flow.start(case,{'goal':'Find event photography companies serving Dubai','location':'Dubai','specific_purchase':'event photography','depth':'standard','request_key':'gap-run','max_requests':12,'minutes':5},principal_id=owner)
    flow.step(case);state=research_view(repository,case)['state'];state['plan']=['Supplier capabilities']
    a={'retrieval_action_id':state['order']['retrieval_action_id'],'conditions':[{'request_key':c['key'],'area':'Supplier capabilities','status':'missing','gap_owner':'public_source','source_refs':[],'reason':'No relevant permitted public material was collected.'} for c in state['research_conditions']], 'next_step':'collection_gap','reason':'Missing indexed public coverage after an executed search.'}
    decision=ResearchDecision.model_validate({'action':'finish','outcome':'no_candidates','plan':state['plan'],'rationale':'Public coverage missing','retrieval_assessment':a})
    flow._apply_decision(case,state,decision);set_state(repository,case,state,status='no_candidates')
    return case,flow,index,owner,state


def collection_payload(index,state,**changes):
    return ResearchCollectionRequest.model_validate({'gap_key':state['collection_gaps'][0]['id'],'expected_coverage_hash':state['order']['coverage_hash'], 'job':{'source_id':'photo-hub','expected_config_id':index.configuration()[0],'request_key':'authorized-fixture-job','fixture':True,**changes}})


def test_collection_is_separate_private_idempotent_and_needs_requery(repository):
    case,flow,index,owner,state=gap_flow(repository)
    payload=collection_payload(index,state)
    one=rules.authorize_collection(flow,case,payload,owner);two=rules.authorize_collection(flow,case,payload,owner)
    assert one==two
    assert len(repository.database.fetch_all('SELECT * FROM index_jobs'))==1
    job=repository.database.fetch_one('SELECT * FROM index_jobs')
    assert case not in job['input_json'] and 'Private fixture need' not in job['input_json']
    assert len(repository.database.fetch_all('SELECT * FROM research_collection_links'))==1
    index.publish('photo-hub',document())
    assert not rules.receipt(repository.database,case,state)
    flow.control(case,{'action':'resume'});done=flow.step(case)
    assert done['actions'][-1]['kind']=='search' and done['state']['order']['receipt_current']
    assert done['state'].get('retrieval_assessment') is None
    assert done['usage']['requests']==2


def test_collection_rejects_stale_bindings_wrong_class_and_manual_archives(repository):
    case,flow,index,owner,state=gap_flow(repository)
    payload=collection_payload(index,state);payload.expected_coverage_hash='0'*64
    with pytest.raises(ValueError,match='Coverage changed'):rules.authorize_collection(flow,case,payload,owner)
    with pytest.raises(ValueError,match='data class'):rules.authorize_collection(flow,case,collection_payload(index,state,fixture=False),owner)
    with pytest.raises(ValueError,match='manually'):rules.authorize_collection(flow,case,collection_payload(index,state,archive_manifest=[{'url':'https://data.commoncrawl.org/crawl-data/CC-MAIN-2026-01/segments/1/warc/example.warc.gz'}]),owner)
    assert not repository.database.fetch_all('SELECT * FROM index_jobs')


def test_failed_private_link_rolls_back_job_and_events(repository,monkeypatch):
    case,flow,index,owner,state=gap_flow(repository)
    repository.database.execute("CREATE TRIGGER fail_research_link BEFORE INSERT ON research_collection_links BEGIN SELECT RAISE(ABORT,'injected failure'); END")
    with pytest.raises(Exception,match='injected failure'):rules.authorize_collection(flow,case,collection_payload(index,state),owner)
    assert not repository.database.fetch_all('SELECT * FROM index_jobs')
    assert not repository.database.fetch_all("SELECT * FROM index_events WHERE event_type='collection_requested'")


def test_handoff_candidate_copy_does_not_invalidate_its_own_search(repository):
    case,flow,_,_,_=start(repository);before=flow.drive(case)
    candidate=before['state']['candidates'][0]
    original_binding=rules.binding(repository.database,before['state'])
    flow.save_candidate(case,**{k:candidate[k] for k in ('name','website','source_id','passage')},handoff_to='qualification')
    after=research_view(repository,case)
    assert rules.binding(repository.database,after['state'])==original_binding
    assert after['state']['review_current'],{k:(before['state'].get(k),after['state'].get(k)) for k in ('order','sources','mandatory_keys','retrieval_assessment','assessment_source_hash') if before['state'].get(k)!=after['state'].get(k)}


def test_unconfirmed_manual_search_never_authorizes_later_discovery(repository):
    from conftest import create_case
    case=create_case(repository);tool=Tools();model=Planner();flow=ResearchFlow(repository,model,tool)
    result=flow.manual_search(case,'photography Abu Dhabi')
    assert result['candidates'] and not model.calls
    before=research_view(repository,case);key=before['request_key']
    assert before['actions'][0]['result']['retrieval']['exploratory']
    assert not rules.receipt(repository.database,case,before['state'])
    with pytest.raises(ValueError,match='exploratory'):
        flow.start(case,{'goal':before['state']['goal'],'location':before['state']['location'],'depth':'quick','request_key':key,'max_requests':12,'minutes':5})
    flow.start(case,{'goal':'Find photography suppliers for a corporate event','location':'Abu Dhabi','depth':'quick','request_key':'confirmed-later','max_requests':12,'minutes':5})
    done=flow.step(case)
    assert done['usage']['requests']==2 and not model.calls
    assert rules.receipt(repository.database,case,done['state'])


def test_confirmed_supplier_target_cannot_be_replaced_with_page_count(repository):
    case,flow,_,_,_=start(repository,target_supplier_count=2)
    result=flow.drive(case)
    assert result['status']=='failed' and not repository.suppliers(case)
    assert not result['state']['review_current']
    case,flow,_,_,_=start(repository,target_supplier_count=1)
    assert flow.drive(case)['status']=='ready_for_qualification'


def test_routine_principal_refresh_does_not_invalidate_but_revocation_does(repository):
    case,flow,index,owner,state=gap_flow(repository)
    AccessService(repository.database).ensure_development_principal()
    assert rules.receipt(repository.database,case,state)
    repository.database.execute("UPDATE principals SET status='disabled' WHERE id=?",(owner,))
    assert not rules.receipt(repository.database,case,state)


def test_collection_operator_needs_both_responsibility_and_case_grant(repository):
    from test_internal_directory import other
    case,flow,index,owner,state=gap_flow(repository)
    actor=other(repository.database,'buyer-only')
    AccessService(repository.database).grant_case(actor.principal_id,case,'owner',granted_by=owner)
    with pytest.raises(PermissionError,match='Operator'):rules.authorize_collection(flow,case,collection_payload(index,state),actor.principal_id)
    actor=other(repository.database,'operator-no-case')
    AccessService(repository.database).assign_role(actor.principal_id,'operator',assigned_by=owner)
    with pytest.raises(PermissionError,match='case access'):rules.authorize_collection(flow,case,collection_payload(index,state),actor.principal_id)
    assert not repository.database.fetch_all('SELECT * FROM index_jobs')


@pytest.mark.parametrize('admitted',[True,False])
def test_known_private_website_requires_current_public_admission(repository,admitted):
    from test_market_research_loop import install_read_assessment
    from saqr.storage.directory import InternalDirectory
    case,flow,index,owner,state=gap_flow(repository)
    directory=InternalDirectory(repository.database,owner)
    record=directory.save({'kind':'Suppliers','data_label':'development_fixture','fields':{'Supplier ID':'F1','Supplier Name':'Example Studio',
        'Website':'https://example.com/','Products or Services':'Event photography','Primary Category':'Marketing & Media','Areas Served':'Dubai','Access Scope':'Restricted'}})
    if admitted:profile(index,ident='explicit-site',kind='supplier_site',family='supplier',seed_urls=['https://example.com/'],allowed_hosts=['example.com'])
    flow.control(case,{'action':'resume'});flow.step(case)
    install_read_assessment(flow,case,'https://example.com/')
    calls=[]
    class Reader:
        def execute(self,kind,**kw):
            calls.append(kw['url']);return {'sources':[{'url':kw['url'],'title':'Example Studio','text':'Example Studio provides event photography in Dubai.','type':'page'}],'links':[],'credits':0}
    flow.reader=Reader();result=flow.step(case)
    if admitted:
        assert calls==['https://example.com/']
        page=result['state']['sources'][-1]
        assert page['source_profile_id']=='explicit-site' and page['source_profile_version']==1
        assert page['type']=='page' and not page.get('directory_record_id')
    else:
        assert not calls and result['status']=='needs_review'
        assert result['actions'][-1]['result']['operational_block']=='source_access'


def test_case_api_authorizes_only_separate_public_recipe(client):
    repo=client.app.state.repository
    case,flow,index,owner,state=gap_flow(repo)
    response=client.post(f'/api/cases/{case}/agents/research/collection-jobs',json=collection_payload(index,state).model_dump())
    assert response.status_code==201,response.text
    job=repo.database.fetch_one('SELECT * FROM index_jobs WHERE id=?',(response.json()['job_id'],))
    assert 'gap_key' not in job['input_json'] and 'Private fixture' not in job['input_json']
    bad=collection_payload(index,state);bad.expected_coverage_hash='f'*64
    assert client.post(f'/api/cases/{case}/agents/research/collection-jobs',json=bad.model_dump()).status_code==409


def test_additive_migration_and_restore_preserve_previous_rows(tmp_path):
    import hashlib,shutil,sqlite3
    from pathlib import Path
    from saqr.storage.database import Database
    from saqr.storage.repository import CaseRepository
    from conftest import create_case
    current=Path(__file__).parents[2]/'backend/migrations'
    old=tmp_path/'old-migrations';old.mkdir()
    for path in current.glob('*.sql'):
        if path.name<'025':shutil.copyfile(path,old/path.name)
    db=Database(tmp_path/'before.db',migrations_path=old);db.migrate()
    repo=CaseRepository(db);ident=create_case(repo);repo.add_supplier(ident,name='Preserved fixture',website='https://preserved.example.com')
    tables=[r['name'] for r in db.fetch_all("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name!='schema_migrations'")]
    def hashes():
        return {name:hashlib.sha256(repr(db.fetch_all('SELECT * FROM "'+name+'"')).encode()).hexdigest() for name in tables}
    before=hashes()
    with db.connect() as c,sqlite3.connect(tmp_path/'restore.db') as target:c.backup(target)
    db.migrations_path=current;db.migrate()
    assert hashes()==before
    assert db.fetch_one('PRAGMA integrity_check')['integrity_check']=='ok' and not db.fetch_all('PRAGMA foreign_key_check')
    restored=Database(tmp_path/'restore.db');restored.migrate()
    assert restored.fetch_one('SELECT name FROM suppliers')['name']=='Preserved fixture'
    assert restored.fetch_one('SELECT count(*) AS n FROM research_collection_links')['n']==0


def test_changed_query_scope_and_language_are_not_reported_as_zero(repository):
    case,flow,index,owner,state=gap_flow(repository)
    flow.start(case,{'goal':'Find laptop suppliers in Dubai','location':'Dubai','category_group':'End-User IT','depth':'quick','request_key':'other-category','max_requests':12,'minutes':5},principal_id=owner)
    result=flow.step(case)
    assert result['actions'][-1]['result']['retrieval']['pools']['public_index']['status']=='out_of_scope'
    assert not result['state']['order']['public_search_completed']


def test_supplier_counts_ignore_page_paths_and_hold_shared_name_ambiguity():
    sources=[{'supplier_name':'Example Studio','supplier_website':'https://example.com/services'},
             {'supplier_name':'Example Studio','supplier_website':'https://www.example.com/portfolio'}]
    assert len(rules.company_keys(sources))==1
    assert rules.pool_result(sources,'photography',0)['known_suppliers']==1
    sources.append({'supplier_name':'Different or alias company','supplier_website':'https://example.com/brands'})
    assert not rules.company_keys(sources)
    assert rules.pool_result(sources,'photography',0)['unknown_identity_records']==3


def test_supported_condition_is_rechecked_as_time_passes(repository,monkeypatch):
    from datetime import UTC,datetime,timedelta
    from saqr.workflows import research_policy
    case,flow,_,_,_=start(repository)
    state=flow.drive(case)['state']
    now=datetime.now(UTC)
    old={**state['sources'][-1],'id':'dated-condition','retrieved_at':(now-timedelta(days=29)).isoformat()}
    state['sources'].append(old)
    state['retrieval_assessment']['conditions'][0]['source_refs']=[old['id']]
    state['assessment_source_hash']=rules.source_fingerprint(state)
    assert rules.assessment_current(state)
    from test_research_methods import review_saved_state
    state=review_saved_state(repository,case,flow,state)
    assert research_view(repository,case)['status']=='ready_for_qualification'
    class Later(datetime):
        @classmethod
        def now(cls,tz=None):return now+timedelta(days=2)
    monkeypatch.setattr(research_policy,'datetime',Later)
    # Other current sources must not mask this material condition becoming stale.
    assert not rules.assessment_current(state)
    assert not rules.ready(state)
    assert research_view(repository,case)['status']=='needs_review'
    candidate=state['candidates'][0]
    with pytest.raises(ValueError,match='current complete final evidence review'):
        flow.save_candidate(case,**{k:candidate[k] for k in ('name','website','source_id','passage')})
    assert not repository.suppliers(case)


def test_supplier_only_condition_requires_a_saved_condition_linked_question(repository):
    case,flow,_,_,_=start(repository)
    state=flow.drive(case)['state']
    assessment=deepcopy(state['retrieval_assessment'])
    condition=assessment['conditions'][0]
    condition.update(status='needs_supplier',gap_owner='supplier',source_refs=[])
    assessment['next_step']='supplier_questions'
    decision=ResearchDecision.model_validate({'action':'finish','outcome':'ready_for_qualification',
        'plan':state['plan'],'rationale':'Retain the supplier-owned question.','retrieval_assessment':assessment})
    with pytest.raises(ValueError,match='condition-linked supplier question'):
        flow._apply_decision(case,deepcopy(state),decision)
    state['candidates'][0]['questions']=[{'question':'Can you meet this confirmed sourcing need?',
        'reason':'Supplier confirmation is still required.','requirement_key':condition['request_key']}]
    flow._apply_decision(case,state,decision)
    assert rules.assessment_current(state)
    state['candidates'].append({**state['candidates'][0],'name':'Another candidate','questions':[]})
    assert not rules.ready(state)


def test_retry_key_cannot_rebind_the_research_operator(repository):
    case,flow,_,_,payload=start(repository)
    access=AccessService(repository.database)
    actor=access.ensure_development_principal().id
    access.grant_case(actor,case,'owner',granted_by=actor)
    with pytest.raises(ValueError,match='different research scope'):
        flow.start(case,payload,principal_id=actor)


@pytest.mark.parametrize('changes',[{'specific_purchase':'event videography'},{'category_group':'End-User IT'}])
def test_retry_key_cannot_hide_changed_purchase_or_category(repository,changes):
    case,flow,_,_,payload=start(repository)
    with pytest.raises(ValueError,match='different research scope'):
        flow.start(case,{**payload,**changes})


def test_public_index_reports_another_purchase_as_out_of_scope(repository):
    case,flow,index,owner,_=gap_flow(repository)
    flow.start(case,{'goal':'Find event videography companies serving Dubai','location':'Dubai',
        'specific_purchase':'event videography','depth':'standard','request_key':'another-purchase',
        'max_requests':12,'minutes':5},principal_id=owner)
    result=flow.step(case)
    assert result['actions'][-1]['result']['retrieval']['pools']['public_index']['status']=='out_of_scope'
    assert not result['state']['order']['public_search_completed']


def test_public_purchase_comparison_ignores_case_and_spacing(repository):
    case,flow,index,owner,_=gap_flow(repository)
    flow.start(case,{'goal':'Find event photography companies serving Dubai','location':'Dubai',
        'specific_purchase':' EVENT   PHOTOGRAPHY ','depth':'standard','request_key':'same-purchase',
        'max_requests':12,'minutes':5},principal_id=owner)
    result=flow.step(case)
    assert result['actions'][-1]['result']['retrieval']['pools']['public_index']['status']=='zero'
