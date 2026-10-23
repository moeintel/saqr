"""Authored screening acceptance cases; not independent sourcing-quality labels."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from time import monotonic
from types import SimpleNamespace
import json
import pytest

from saqr.controls.access import AccessService
from saqr.integrations.search.owned_index import SupplierIndexAdapter
from saqr.storage.database import json_text, read_json
from saqr.storage.repository import CaseRepository
from saqr.workflows import research_order as order
from saqr.workflows.research_requirements import (POLICY, RequirementScreen, compare, current,
    enabled, handover_allowed, selected_check)
from saqr.workflows.saved_case_retrieval import inventory
from saqr.workflows.unified_retrieval import search
from test_hybrid_retrieval import hybrid, OWNER


def rule(**changes):
    return {'key':'req:crew_count','text':'Minimum crew','mandatory':True,'expected':2,
        'operator':'gte','value_type':'number','unit':None,'tolerance':None,'valid_until':None,**changes}


def compare_value(value,actual_unit=None,**changes):
    return compare(rule(**changes),value,actual_unit,source_ref='source',fact_ref='fact')


@pytest.mark.parametrize('value,status',[(1,'fail'),(2,'pass'),(3,'pass'),('2.0','pass'),(True,'unknown'),('not known','unknown'),(float('inf'),'unknown')])
def test_existing_comparator_gets_only_supported_scalar_values(value,status):
    assert compare_value(value)['status']==status


def test_units_tolerance_and_preferences_are_preserved():
    assert compare_value(2,actual_unit='photographers')['status']=='unknown'
    assert compare_value('2.0',actual_unit='photographers',unit='photographers')['status']=='pass'


@pytest.mark.parametrize('operator,expected,value,status',[
    ('equals',False,False,'pass'),('true',True,'yes','unknown'),
    ('equals','80GB','40GB','fail'),('contains','Dubai','Dubai service area','pass')])
def test_boolean_and_literal_text_rules_are_not_inferred(operator,expected,value,status):
    kind='boolean' if isinstance(expected,bool) else 'text'
    assert compare_value(value,operator=operator,expected=expected,value_type=kind)['status']==status


def make_case(hybrid,requirements=None):
    db,_,encoder,_=hybrid;repo=CaseRepository(db)
    reqs=requirements if requirements is not None else [{'key':'crew_count','label':'Minimum crew','value':2,'mandatory':True,'operator':'gte','value_type':'number'}]
    cid=repo.create_case(title='Authored screening case',description='Synthetic acceptance case',category='Marketing & Media',jurisdiction='Dubai',language='en',
        mandate={'allowed_actions':[],'purchase_authority':False},completion={'minimum_comparable_quotes':1},requirements=reqs,unresolved=[],data_label='development_fixture')
    AccessService(db).grant_case(OWNER,cid,'owner',granted_by='test')
    state={'goal':'Find event photography in Dubai','mode':'suppliers','source_mode':'case','specific_purchase':'event photography','category_group':'Marketing & Media',
        'location':'Dubai','language':'en','requirement_version':1,'directory_actor_id':OWNER,
        'unified':{'version':2,'authorization':{'requirement_screening':POLICY}},'source_policy':{'rules':[]}}
    state['research_conditions']=order.conditions(repo,cid,state)
    state['order']={'version':order.ORDER_VERSION,'confirmed':True,'confirmed_scope_hash':order.scope_hash(repo,cid,state),'receipt_current':True}
    flow=SimpleNamespace(database=db,repository=repo,search=SupplierIndexAdapter(db,fixture=True),embedding_encoder=encoder,reranker=None)
    return flow,cid,state


def fact(flow,cid,value,*,supplier_id=None,key='crew_count',scope='company',**changes):
    repo=flow.repository
    n=repo.database.fetch_one('SELECT count(*) AS n FROM suppliers WHERE case_id=?',(cid,))['n']
    sid=supplier_id or repo.add_supplier(cid,name='Authored Photo Studio '+str(n),website='https://authored.example/'+str(n),data_label='development_fixture')
    eid=repo.add_evidence(cid,{'supplier_id':sid,'claim_key':key,'claim_type':'capacity','value':value,'scope':scope,
        'source_label':'Authored native fact','passage':'Authored Photo Studio event photography crew information '+str(value),
        'evidence_status':'supported','observed_at':datetime.now(UTC).isoformat(),**changes})
    return sid,eid


def run_screen(flow,cid,state):
    sources=inventory(flow.database,OWNER,cid,category='Marketing & Media',area='Dubai')
    screen=RequirementScreen(flow.database,state,cid,deadline=monotonic()+5)
    kept=screen.select({'saved_case':sources})
    return kept['saved_case'],screen.finish(kept)


def test_confirmed_condition_preserves_complete_native_semantics(hybrid):
    flow,cid,state=make_case(hybrid,[{'key':'crew_count','label':'Crew','value':2,'mandatory':True,'operator':'gte','value_type':'number','unit':'photographers','tolerance':.25}])
    c=next(r for r in state['research_conditions'] if r['key']=='req:crew_count')
    assert (c['operator'],c['value_type'],c['unit'],c['tolerance'])==('gte','number','photographers',.25)
    before=order.scope_hash(flow.repository,cid,state)
    c['operator']='lte'
    assert order.scope_hash(flow.repository,cid,state)!=before


def test_known_company_failure_is_excluded_but_unknown_and_preferences_survive(hybrid):
    flow,cid,state=make_case(hybrid)
    sid,eid=fact(flow,cid,1)
    unknown=flow.repository.add_evidence(cid,{'claim_key':'other','claim_type':'service','value':'unknown','source_label':'Unbound lead','passage':'Other event photography evidence','evidence_status':'unresolved'})
    kept,receipt=run_screen(flow,cid,state)
    assert eid not in {s['id'] for s in kept} and unknown in {s['id'] for s in kept}
    assert receipt['pools']['saved_case']['excluded_sources']==1
    assert receipt['pools']['saved_case']['excluded'][0]['checks'][0]['status']=='fail'
    state['research_conditions'][-1]['mandatory']=False
    kept,receipt=run_screen(flow,cid,state)
    assert eid in {s['id'] for s in kept} and not receipt['pools']['saved_case']['excluded_sources']


def test_conflicting_current_facts_are_unknown_not_latest_wins(hybrid):
    flow,cid,state=make_case(hybrid);sid,a=fact(flow,cid,1);_,b=fact(flow,cid,3,supplier_id=sid)
    kept,receipt=run_screen(flow,cid,state)
    assert {a,b}<={s['id'] for s in kept}
    assert all(s['checks'][0]['status']=='unknown' for s in receipt['pools']['saved_case']['selected'])


@pytest.mark.parametrize('change',[{'observed_at':None},{'observed_at':'2000-01-01T00:00:00+00:00'},{'evidence_status':'unresolved'},{'valid_until':'2000-01-01T00:00:00+00:00'}])
def test_undated_stale_unreviewed_and_expired_facts_cannot_exclude(hybrid,change):
    flow,cid,state=make_case(hybrid);_,eid=fact(flow,cid,1,**change)
    kept,receipt=run_screen(flow,cid,state)
    assert receipt['pools']['saved_case']['excluded_sources']==0
    assert all(c['status']=='unknown' for s in receipt['pools']['saved_case']['selected'] for c in s['checks'])


def test_item_failure_does_not_reject_other_items_or_entire_company(hybrid):
    flow,cid,state=make_case(hybrid);sid=flow.repository.add_supplier(cid,name='Authored Photo Studio',website='https://authored.example/',data_label='development_fixture')
    binding={'subject_kind':'item','subject_ref':'small-crew','case_id':cid,'requirement_version':1}
    _,bad=fact(flow,cid,{'value':1,**binding},supplier_id=sid,scope='item:small-crew')
    _,good=fact(flow,cid,{'value':3,**binding,'subject_ref':'large-crew'},supplier_id=sid,scope='item:large-crew')
    _,generic=fact(flow,cid,'Event photography',supplier_id=sid,key='service')
    kept,receipt=run_screen(flow,cid,state)
    assert bad not in {s['id'] for s in kept} and {good,generic}<={s['id'] for s in kept}
    assert receipt['pools']['saved_case']['excluded'][0]['checks'][0]['subject_kind']=='item'


def test_changed_context_and_unit_missing_never_create_a_failure(hybrid):
    flow,cid,state=make_case(hybrid)
    _,eid=fact(flow,cid,{'value':1,'unit':'photographers','subject_kind':'company','subject_ref':'wrong-native-identity'})
    kept,receipt=run_screen(flow,cid,state)
    assert eid in {s['id'] for s in kept} and receipt['pools']['saved_case']['excluded_sources']==0


def test_screening_timeout_discards_all_partial_exclusions(hybrid,monkeypatch):
    flow,cid,state=make_case(hybrid);_,eid=fact(flow,cid,1)
    sources=inventory(flow.database,OWNER,cid,category='Marketing & Media',area='Dubai')
    screen=RequirementScreen(flow.database,state,cid,deadline=monotonic()+5)
    screen.deadline=monotonic()-1
    kept=screen.select({'saved_case':sources})
    assert {s['id'] for s in kept['saved_case']}=={s['id'] for s in sources}
    receipt=screen.finish(kept)
    assert receipt['status']=='incomplete' and receipt['pools']['saved_case']['excluded_sources']==0
    assert not current(receipt)


def test_both_channels_receive_identical_screened_selection(hybrid,monkeypatch):
    flow,cid,state=make_case(hybrid);_,bad=fact(flow,cid,1);_,good=fact(flow,cid,3)
    seen={}
    from saqr.workflows.hybrid_retrieval import HybridRetrieval
    original=HybridRetrieval.pool
    def observe(self,pool,query,base,inv):
        seen[pool]=({s['id'] for s in base},{s['id'] for s in inv()})
        return original(self,pool,query,base,inv)
    monkeypatch.setattr(HybridRetrieval,'pool',observe)
    result=search(flow,cid,state,'photography')
    assert bad not in seen['saved_case'][0] | seen['saved_case'][1]
    assert good in seen['saved_case'][0] & seen['saved_case'][1]
    assert result['retrieval']['requirement_screening']['status']=='complete'


def test_native_revocation_stops_retrieval_instead_of_falling_back(hybrid):
    flow,cid,state=make_case(hybrid);fact(flow,cid,1)
    flow.database.execute('DELETE FROM case_access WHERE case_id=? AND principal_id=?',(cid,OWNER))
    with pytest.raises(PermissionError):search(flow,cid,state,'photography')


def test_fresh_selection_and_time_expiry_govern_handover(hybrid):
    flow,cid,state=make_case(hybrid);_,eid=fact(flow,cid,3)
    kept,receipt=run_screen(flow,cid,state);state['report_retrieval']={'requirement_screening':receipt}
    assert handover_allowed(state,kept[0])
    state['order']['receipt_current']=False
    assert not handover_allowed(state,kept[0])
    state['order']['receipt_current']=True
    receipt['valid_until']='2000-01-01T00:00:00+00:00'
    assert not handover_allowed(state,kept[0])
    assert not enabled({'unified':{'authorization':{}}})


def test_exact_units_and_case_version_bindings_are_used_without_conversion(hybrid):
    flow,cid,state=make_case(hybrid,[{'key':'crew_count','label':'Crew','value':2,'mandatory':True,'operator':'gte','value_type':'number','unit':'photographers'}])
    sid=flow.repository.add_supplier(cid,name='Bound Studio',website='https://bound.example/',data_label='development_fixture')
    binding={'subject_kind':'company','subject_ref':sid}
    _,good=fact(flow,cid,{'value':'2.00000000000000001','unit':'photographers',**binding},supplier_id=sid)
    kept,receipt=run_screen(flow,cid,state)
    assert receipt['pools']['saved_case']['selected'][0]['checks'][0]['status']=='pass'
    flow.database.execute('UPDATE evidence SET value_json=? WHERE id=?',(json_text({'value':1,'unit':'hours',**binding}),good))
    kept,receipt=run_screen(flow,cid,state)
    assert good in {s['id'] for s in kept} and receipt['pools']['saved_case']['selected'][0]['checks'][0]['status']=='unknown'
    binding.update(subject_kind='case',case_id=cid,requirement_version=0)
    flow.database.execute('UPDATE evidence SET value_json=?,scope=? WHERE id=?',(json_text({'value':1,'unit':'photographers',**binding}),'case',good))
    assert run_screen(flow,cid,state)[1]['pools']['saved_case']['excluded_sources']==0


def test_source_policy_expiry_uses_the_earliest_real_instant(hybrid):
    flow,cid,state=make_case(hybrid);_,eid=fact(flow,cid,3,valid_until=(datetime.now(UTC)+timedelta(hours=1)).astimezone(__import__('datetime').timezone(timedelta(hours=4))).isoformat())
    _,receipt=run_screen(flow,cid,state)
    expiry=datetime.fromisoformat(receipt['valid_until'])
    assert expiry.utcoffset()==timedelta(0)
    assert datetime.now(UTC)<expiry<datetime.now(UTC)+timedelta(hours=2)


def test_unconfirmed_company_or_offer_context_is_only_a_lead(hybrid):
    flow,cid,state=make_case(hybrid);_,eid=fact(flow,cid,1,scope='case')
    kept,receipt=run_screen(flow,cid,state)
    assert eid in {s['id'] for s in kept} and receipt['pools']['saved_case']['selected'][0]['checks'][0]['status']=='unknown'


def test_exclusions_happen_before_the_lexical_cutoff(hybrid):
    flow,cid,state=make_case(hybrid)
    bad=[]
    for i in range(24):bad.append(fact(flow,cid,1)[1])
    _,good=fact(flow,cid,3)
    result=search(flow,cid,state,'photography')
    ids={s['id'] for s in result['sources']}
    assert good in ids and not ids.intersection(bad)
    assert result['retrieval']['requirement_screening']['pools']['saved_case']['excluded_sources']==24


def test_private_directory_uses_exact_native_evidence_binding(hybrid):
    from saqr.storage.directory import InternalDirectory
    flow,cid,state=make_case(hybrid);sid,eid=fact(flow,cid,1)
    native=flow.database.fetch_one('SELECT * FROM suppliers WHERE id=?',(sid,))
    d=InternalDirectory(flow.database,OWNER)
    parent=d.save({'kind':'Suppliers','data_label':'development_fixture','fields':{'Supplier ID':'SCREEN1','Supplier Name':native['name'],'Website':native['website'],
        'Products or Services':'Event photography','Primary Category':'Marketing & Media','Areas Served':'Dubai','Access Scope':'Restricted'}})
    ev=flow.database.fetch_one('SELECT * FROM evidence WHERE id=?',(eid,))
    child=d.save({'kind':'Evidence','data_label':'development_fixture','source_evidence_id':eid,'fields':{'Evidence ID':'SCREEN_EV1','Supplier ID':'SCREEN1',
        'Source Type':'Buyer record','Source Title':'Native photography fact','Source Reference':'case:'+eid,'Exact Passage or Observation':ev['passage'],
        'Permission or Reuse Basis':'Synthetic owner-controlled native evidence for this case','Access Scope':'Restricted'}})
    state['source_mode']='private'
    result=search(flow,cid,state,'photography')
    receipt=result['retrieval']['requirement_screening']
    assert receipt['pools']['internal_directory']['excluded_sources']==2
    assert not result['sources']
    assert d.get(parent['id'])['fields']['Supplier Name']==native['name']
    assert d.get(child['id'])['version']==1


def test_public_unbound_fact_and_missing_units_never_reject_a_supplier(hybrid):
    from saqr.storage.supplier_index import SupplierIndex
    from test_supplier_index import document
    flow,cid,state=make_case(hybrid);state['source_mode']='public'
    SupplierIndex(flow.database).publish('photo-hub',document(text='Example Studio has 1 crew for event photography.',facts=[{'key':'crew_count','value':'1','passage':'Example Studio has 1 crew for event photography.'}]))
    result=search(flow,cid,state,'photography')
    screen=result['retrieval']['requirement_screening']
    assert screen['pools']['public_index']['excluded_sources']==0
    assert all(c['status']=='unknown' for s in screen['pools']['public_index']['selected'] for c in s['checks'])


def test_non_selected_facts_are_rechecked_before_publication(hybrid,monkeypatch):
    from saqr.workflows.hybrid_retrieval import HybridRetrieval
    flow,cid,state=make_case(hybrid);_,eid=fact(flow,cid,1)
    original=HybridRetrieval.rerank_pools
    def changed(self,*a,**kw):
        result=original(self,*a,**kw)
        flow.database.execute('UPDATE evidence SET value_json=? WHERE id=?',('3',eid))
        return result
    monkeypatch.setattr(HybridRetrieval,'rerank_pools',changed)
    with pytest.raises(PermissionError,match='dependencies changed'):search(flow,cid,state,'photography')


def test_private_deep_screening_receipt_is_removed_from_model_context():
    from saqr.workflows.research_privacy import public_state,public_context
    state={'goal':'Photography','sources':[],'candidates':[],'findings':[],'coverage':[],
        'report_retrieval':{'requirement_screening':{'private_actual':'CANARY'}}}
    assert 'CANARY' not in json.dumps(public_state(state))
    context={'requirement_screening':{'private_actual':'CANARY'},'report_retrieval':{'requirement_screening':{'private_actual':'CANARY'}},'sources':[]}
    assert 'CANARY' not in json.dumps(public_context(context,public_state(state)))


def test_screened_handover_allows_unknown_with_existing_gates_not_a_new_all_pass_gate(hybrid):
    flow,cid,state=make_case(hybrid);fact(flow,cid,1,scope='case')
    kept,receipt=run_screen(flow,cid,state);state['report_retrieval']={'requirement_screening':receipt}
    assert selected_check(state,kept[0])['checks'][0]['status']=='unknown'
    assert handover_allowed(state,kept[0])
    receipt['status']='incomplete'
    assert not handover_allowed(state,kept[0])


def test_old_authorization_cannot_dispatch_or_gain_new_screen_authority(hybrid):
    flow,cid,state=make_case(hybrid)
    state['unified']['authorization'].pop('requirement_screening')
    state['order']['confirmed_scope_hash']=order.scope_hash(flow.repository,cid,state)
    with pytest.raises(ValueError,match='fresh investigation'):order.execution_guard(flow.repository,cid,state,'search')


def test_questions_preserve_operator_and_tolerance():
    state={'research_conditions':[rule(unit='photographers',tolerance=.25)],'candidates':[{'questions':[]}]}
    order.complete_supplier_questions(state,[{'request_key':'req:crew_count','status':'needs_supplier'}])
    q=state['candidates'][0]['questions'][0]
    assert 'at least 2 photographers' in q['question'] and 'absolute tolerance 0.25 photographers' in q['question']


def test_requirement_expiry_binds_even_a_fully_unknown_screen(hybrid):
    flow,cid,state=make_case(hybrid)
    expiry=datetime.now(UTC)+timedelta(minutes=1)
    state['research_conditions'][-1]['valid_until']=expiry.isoformat()
    kept,receipt=run_screen(flow,cid,state)
    assert datetime.fromisoformat(receipt['valid_until'])==expiry
    state['research_conditions'][-1]['valid_until']='2000-01-01T00:00:00+00:00'
    kept,receipt=run_screen(flow,cid,state)
    assert receipt['status']=='incomplete' and 'buyer review' in receipt['reason']


def test_matching_source_cannot_grant_another_candidate_native_checks(hybrid):
    flow,cid,state=make_case(hybrid);sid,eid=fact(flow,cid,3)
    kept,receipt=run_screen(flow,cid,state);state['report_retrieval']={'requirement_screening':receipt}
    source=kept[0]
    assert handover_allowed(state,source,{'name':source['supplier_name'],'website':source['supplier_website']})
    assert not handover_allowed(state,source,{'name':'Different Company','website':source['supplier_website']})


def test_boolean_version_cannot_bind_a_case_specific_fact(hybrid):
    flow,cid,state=make_case(hybrid);sid=flow.repository.add_supplier(cid,name='Bound Studio',website='https://bound.example/',data_label='development_fixture')
    fact(flow,cid,{'value':1,'subject_kind':'case','subject_ref':sid,'case_id':cid,'requirement_version':True},supplier_id=sid,scope='case')
    assert run_screen(flow,cid,state)[1]['pools']['saved_case']['excluded_sources']==0


def test_company_wide_fact_conflicting_with_current_item_is_not_exclusion_authority(hybrid):
    flow,cid,state=make_case(hybrid);sid,a=fact(flow,cid,1)
    _,b=fact(flow,cid,{'value':3,'subject_kind':'item','subject_ref':'large','case_id':cid,'requirement_version':1},supplier_id=sid,scope='item:large')
    kept,receipt=run_screen(flow,cid,state)
    assert {a,b}<={s['id'] for s in kept}
    assert receipt['pools']['saved_case']['excluded_sources']==0


def test_failed_item_with_conflicting_company_fact_is_not_an_unknown_exclusion(hybrid):
    flow,cid,state=make_case(hybrid);sid,a=fact(flow,cid,3)
    _,b=fact(flow,cid,{'value':1,'subject_kind':'item','subject_ref':'small','case_id':cid,'requirement_version':1},supplier_id=sid,scope='item:small')
    kept,receipt=run_screen(flow,cid,state)
    assert {a,b}<={s['id'] for s in kept}
    assert receipt['pools']['saved_case']['excluded_sources']==0
    assert all(c['status']=='unknown' for item in receipt['pools']['saved_case']['selected'] for c in item['checks'])


def test_built_vectors_still_retrieve_semantic_only_survivor_after_screening(hybrid):
    from saqr.workflows.embedding_build import EmbeddingBuilds
    flow,cid,state=make_case(hybrid);_,bad=fact(flow,cid,1);_,good=fact(flow,cid,3)
    flow.database.execute('UPDATE evidence SET passage=? WHERE id=?',('Shutter crew supplies 3 camera operators for conferences.',good))
    jobs=EmbeddingBuilds(flow.database,encoder=hybrid[2])
    job=jobs.start({'expected_config_id':hybrid[3],'request_key':'screened-vector-build','pool':'saved_case','case_id':cid,'fixture':True,'this_case_only':True},actor=OWNER)
    for _ in range(20):
        if jobs.step(job['id'])['status'] not in {'queued','running'}:break
    assert jobs.get(job['id'],actor=OWNER)['status']=='completed'
    result=search(flow,cid,state,'photography')
    channel=result['retrieval']['pools']['saved_case']['retrieval']
    assert channel['actual_method']=='hybrid' and not channel['fallback_reason']
    assert good in {s['source_id'] for s in channel['vector']}
    assert bad not in {s['source_id'] for s in channel['vector']}
    assert good in {s['id'] for s in result['sources']}


def test_initial_and_publication_snapshots_have_bounded_lock_waits(hybrid,monkeypatch):
    from contextlib import contextmanager
    flow,cid,state=make_case(hybrid);fact(flow,cid,3)
    original=flow.database.read_snapshot;timeouts=[]
    @contextmanager
    def snapshot(**kwargs):
        if flow.database._read_connection.get() is None or kwargs.get('fresh'):
            timeouts.append(kwargs.get('timeout',10))
        with original(**kwargs) as value:yield value
    monkeypatch.setattr(flow.database,'read_snapshot',snapshot)
    search(flow,cid,state,'photography')
    assert timeouts and max(timeouts)<=.05


def test_inventory_failure_never_looks_like_a_successful_zero(hybrid,monkeypatch):
    from saqr.model_service.embeddings import EncoderUnavailable
    flow,cid,state=make_case(hybrid);fact(flow,cid,3)
    def unavailable(*a,**kw):raise EncoderUnavailable('Native inventory exceeded its reviewed bound')
    monkeypatch.setattr('saqr.workflows.unified_retrieval.inventory',unavailable)
    result=search(flow,cid,state,'photography')
    assert result['retrieval']['pools']['saved_case']['status']=='failed'
    assert result['retrieval']['requirement_screening']['status']=='incomplete'
    assert 'Native inventory exceeded' in result['retrieval']['pools']['saved_case']['reason']


@pytest.mark.parametrize('requirements,rules,must_haves',[
    ([],0,0),
    ([{'key':'crew_count','label':'Crew','value':2,'mandatory':False,'operator':'gte'}],1,0),
    ([{'key':'crew_count','label':'Crew','value':2,'mandatory':True,'operator':'gte'}],1,1)])
def test_report_distinguishes_confirmed_rules_from_free_text(hybrid,requirements,rules,must_haves):
    from saqr.workflows.research_report import assemble
    flow,cid,state=make_case(hybrid,requirements)
    state.update(location='Dubai',sources=[],candidates=[],findings=[],deadline='2100-01-01T00:00:00+00:00')
    report=assemble({'state':state,'case_id':cid,'requirement_version':1,'status':'running','reason':'Synthetic acceptance case'},flow.database)
    assert report['requirement_screening']['confirmed_rules']==rules
    assert report['requirement_screening']['confirmed_must_haves']==must_haves
