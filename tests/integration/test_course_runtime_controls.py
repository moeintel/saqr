"""Real SQLite guards; every model transport is an injected offline fixture."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

import pytest

from conftest import create_case
from saqr.controls.access import AccessService
from saqr.controls.operations import RuntimeControl,AdmissionDenied,acting_as,actor_for
from saqr.controls.provider_data import ProviderDataPermissions
from saqr.model_service.service import AccountedModelService,ModelUnavailable
from saqr.storage.database import json_text
from saqr.storage.case_measurements import case_measurements,measured_seconds
from saqr.workflows.case_flow import CaseFlow
from saqr.workflows.source_summary import source_summary
from test_shared_budget import PaidFixture,request,mandate
from test_hybrid_retrieval import hybrid


@pytest.fixture
def priced(monkeypatch):
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','1')
    monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','1')


def owner(repository,case):
    access=AccessService(repository.database)
    principal=access.ensure_development_principal()
    access.grant_case(principal.id,case,'owner',granted_by='test')
    return principal.id


def test_atomic_account_capacity_and_case_budget(repository,priced):
    cases=[create_case(repository) for _ in range(2)]
    actor=owner(repository,cases[0]);owner(repository,cases[1])
    for case in cases:mandate(repository,case,'1')
    runtime=RuntimeControl(repository.database)
    held=runtime.acquire(repository,kind='model',key='held',case_id=cases[0],actor=actor,units=100)
    model=PaidFixture()
    with pytest.raises(ModelUnavailable,match='capacity'):
        AccountedModelService(repository,model).complete(replace(request(cases[1]),requested_by=actor),operation_key='same')
    assert model.calls==0
    assert not repository.database.fetch_all('SELECT * FROM budget_reservations')
    runtime.finish(held,units=100)
    AccountedModelService(repository,model).complete(replace(request(cases[1]),requested_by=actor),operation_key='same')
    assert model.calls==1


def test_concurrent_admission_is_serialized_and_case_keys_are_distinct(repository):
    case=create_case(repository);actor=owner(repository,case);runtime=RuntimeControl(repository.database)
    def claim(key):
        try:return runtime.acquire(repository,kind='model',key=key,case_id=case,actor=actor,units=100)
        except AdmissionDenied:return None
    with ThreadPoolExecutor(4) as pool:results=list(pool.map(claim,['a','b','c','d']))
    assert sum(v is not None for v in results)==1
    runtime.finish(next(v for v in results if v),units=100)
    other=create_case(repository);owner(repository,other)
    runtime.acquire(repository,kind='model',key='a',case_id=other,actor=actor)


def test_unknown_complete_reply_retains_units_but_releases_execution(repository,priced):
    case=create_case(repository);mandate(repository,case,'1');model=AccountedModelService(repository,PaidFixture(units=(None,None)))
    model.complete(request(case),operation_key='unknown')
    row=repository.database.fetch_one('SELECT * FROM runtime_operations')
    assert row['state']=='completed' and row['actual_units'] is None and row['reserved_units']>0
    assert RuntimeControl(repository.database).snapshot()['active_operations']==0
    assert repository.database.fetch_one('SELECT status FROM budget_reservations')['status']=='uncertain'


def test_failed_transport_keeps_capacity_across_reopen(repository,priced):
    case=create_case(repository);mandate(repository,case,'1')
    with pytest.raises(ModelUnavailable):AccountedModelService(repository,PaidFixture(fails=True)).complete(request(case),operation_key='lost')
    runtime=RuntimeControl(repository.database);runtime.recover()
    assert runtime.snapshot()['active_operations']==1
    row=repository.database.fetch_one('SELECT * FROM runtime_operations')
    with pytest.raises(AdmissionDenied):runtime.reconcile(row['id'],reason='No false release while the original process still exists')


def test_drain_fences_new_work_but_allows_unchanged_publication(repository):
    case=create_case(repository);actor=owner(repository,case);runtime=RuntimeControl(repository.database)
    ident=runtime.acquire(repository,kind='model',key='a',case_id=case,actor=actor)
    snapshot=runtime.snapshot();runtime.set_draining(actor=actor,reason='Controlled test shutdown',expected_version=snapshot['version'])
    with pytest.raises(AdmissionDenied):runtime.guard(repository,ident)
    runtime.guard(repository,ident,publication=True)
    with pytest.raises(ValueError):runtime.resume(actor=actor,reason='Cannot use a stale state version',expected_version=snapshot['version'])
    snapshot=runtime.snapshot()
    with pytest.raises(AdmissionDenied):runtime.resume(actor=actor,reason='Cannot erase in-flight work',expected_version=snapshot['version'])
    runtime.finish(ident,units=0)
    assert runtime.wait_drained(0)['in_flight']==0
    runtime.resume(actor=actor,reason='Receipts settled; reopening',expected_version=snapshot['version'])


def test_policy_change_and_revoked_actor_stop_publication(repository):
    case=create_case(repository);actor=owner(repository,case);runtime=RuntimeControl(repository.database)
    ident=runtime.acquire(repository,kind='model',key='a',case_id=case,actor=actor)
    state=runtime.snapshot();runtime.configure(state['policy'],actor=actor,expected_version=state['version'],reason='Reviewed replacement policy')
    with pytest.raises(AdmissionDenied,match='configuration'):runtime.guard(repository,ident,publication=True)
    runtime.finish(ident,units=0)
    ident=runtime.acquire(repository,kind='model',key='b',case_id=case,actor=actor)
    repository.database.execute('DELETE FROM case_access WHERE principal_id=?',(actor,))
    with pytest.raises(AdmissionDenied):runtime.guard(repository,ident,publication=True)


def test_fixture_identity_cannot_operate_stopped_or_recorded_case(repository):
    case=create_case(repository)
    repository.database.execute("UPDATE cases SET status='stopped' WHERE id=?",(case,))
    with pytest.raises(AdmissionDenied):actor_for(repository,case,'fixture:'+case)
    repository.database.execute("UPDATE cases SET status='active',data_label='recorded' WHERE id=?",(case,))
    with pytest.raises(KeyError):actor_for(repository,case,'fixture:'+case)


def test_provider_approval_is_exact_task_source_service_and_owner(repository,priced):
    case=create_case(repository);actor=owner(repository,case);mandate(repository,case,'1')
    repository.database.execute("UPDATE cases SET data_label='recorded' WHERE id=?",(case,))
    provider=PaidFixture();model=AccountedModelService(repository,provider);req=replace(request(case),requested_by=actor)
    permissions=ProviderDataPermissions(repository)
    with pytest.raises(ModelUnavailable,match='permission'):model.complete(req,operation_key='denied')
    assert provider.calls==0 and not repository.database.fetch_all('SELECT * FROM budget_reservations')
    approval=permissions.approve(case_id=case,provider_binding=model.binding_id,tasks=['agent_conversation'],approved_by=actor,
        reason='Constructed test records only; receiving terms and purpose checked in this isolated fixture.',terms_confirmed=True)
    model.complete(req,operation_key='permitted')
    assert provider.calls==1
    with pytest.raises(PermissionError):permissions.require(replace(req,task='research_plan',agent='supplier_intelligence',capability='research'),model.binding_id)
    repository.database.execute("UPDATE cases SET description='Changed source text' WHERE id=?",(case,))
    with pytest.raises(PermissionError):permissions.require(req,model.binding_id)
    permissions.revoke(approval['id'],actor)


def test_access_revoked_while_provider_runs_withholds_output_and_counts_cost(repository,priced):
    case=create_case(repository);actor=owner(repository,case);mandate(repository,case,'1')
    class Revoking(PaidFixture):
        def complete(self,req):
            result=super().complete(req)
            repository.database.execute('DELETE FROM case_access WHERE principal_id=?',(actor,))
            return result
    model=AccountedModelService(repository,Revoking())
    with pytest.raises(ModelUnavailable,match='permission'):model.complete(replace(request(case),requested_by=actor),operation_key='raced')
    row=repository.database.fetch_one('SELECT * FROM budget_reservations')
    assert row['status']=='settled' and row['charged_aed']=='0.00015'
    assert repository.database.fetch_one('SELECT state FROM runtime_operations')['state']=='failed'


def test_queue_is_owned_bounded_idempotent_and_drainable(repository):
    case=create_case(repository);actor=owner(repository,case);runtime=RuntimeControl(repository.database)
    state=runtime.snapshot();runtime.configure({**state['policy'],'buyer_pending':1},actor=actor,expected_version=state['version'],reason='One pending item for race test')
    flow=CaseFlow(repository)
    with acting_as(actor):
        flow.enqueue(case);flow.enqueue(case)
        other=create_case(repository);owner(repository,other)
        with pytest.raises(AdmissionDenied,match='pending'):flow.enqueue(other)
        flow.advance(case)
        flow.enqueue(other)
    assert repository.database.fetch_one('SELECT requested_by FROM case_runs WHERE case_id=?',(case,))['requested_by']==actor
    assert case_measurements(repository,case)['timing']['queue']['observations']==1


def test_stage_intervals_union_and_unmeasured_costs_remain_unknown(repository):
    case=create_case(repository)
    rows=[{'started_at':'2026-10-24T00:00:00+00:00','finished_at':'2026-10-24T00:00:03+00:00'},
          {'started_at':'2026-10-24T00:00:02+00:00','finished_at':'2026-10-24T00:00:05+00:00'}]
    assert measured_seconds(rows)==5
    report=case_measurements(repository,case)
    assert report['full_cost_aed'] is None and report['timing']['source']['measured_seconds'] is None


def test_summary_preserves_unknown_terms_sources_and_revisions(repository):
    case=CaseFlow(repository).create_development_scenario()
    first=source_summary(repository,case)
    assert first['status']=='complete' and first['sources'] and first['offers']
    manual={q['id'] for q in repository.quotations(case) if not q.get('commercial')}
    assert all(any('Field-level source references' in issue for issue in q['issues']) for q in first['offers'] if q['id'] in manual)
    assert all(not any('Field-level source references' in issue for issue in q['issues']) for q in first['offers'] if q['id'] not in manual)
    q=repository.quotations(case)[0]
    repository.add_quotation(case,{**q,'unit_price':'123.456','delivery_charge':None})
    second=source_summary(repository,case)
    assert second['digest']!=first['digest']
    offer=next(v for v in second['offers'] if v['supplier_id']==q['supplier_id'])
    assert offer['fields']['unit_price']=='123.456' and 'delivery_charge' in offer['unknown_fields']
    assert offer['revision']>q['revision']
    actor=owner(repository,case)
    repository.database.execute('DELETE FROM case_access WHERE principal_id=?',(actor,))
    with acting_as(actor),pytest.raises(PermissionError):source_summary(repository,case)


def test_collection_and_cache_batches_share_the_accounts_model_limit(repository,hybrid):
    from saqr.workflows.supplier_collection import SupplierCollection
    from saqr.workflows.embedding_build import EmbeddingBuilds
    from test_supplier_index import Reader
    db,_control,encoder,config_id=hybrid
    case=create_case(repository);actor=owner(repository,case);runtime=RuntimeControl(db)
    held=runtime.acquire(repository,kind='model',key='competing',case_id=case,actor=actor)
    reader=Reader();collection=SupplierCollection(db,reader=reader)
    job=collection.start({'source_id':'photo-hub','expected_config_id':config_id,'request_key':'capacity-source','fixture':True},actor=actor)
    builds=EmbeddingBuilds(db,encoder=encoder)
    build=builds.start({'expected_config_id':config_id,'request_key':'capacity-cache','pool':'public_index','fixture':True},actor=actor)
    assert collection.step(job['id'])['busy'] and builds.step(build['id'])['busy']
    assert reader.calls==encoder.calls==[]
    runtime.finish(held,units=0)
    assert not builds.step(build['id']).get('busy')
    assert not collection.step(job['id']).get('busy')
    assert reader.calls and encoder.calls
    assert runtime.snapshot()['active_operations']==0


def test_summary_revalidates_modern_offer_citations_against_current_source(repository):
    case=CaseFlow(repository).create_development_scenario()
    modern=next(q for q in repository.quotations(case) if q.get('commercial'))
    # This reader control specifically exercises an existing legacy passage
    # without a document. Current demo positives now retain a native original.
    repository.database.execute('UPDATE evidence SET document_id=NULL WHERE id=?',(modern['source_evidence_id'],))
    source=repository.database.fetch_one('SELECT * FROM evidence WHERE id=?',(modern['source_evidence_id'],))
    assert source['document_id'] is None
    assert CaseFlow(repository).compare_case(case)['recommendation']['supplier_id'] is None
    first=next(q for q in source_summary(repository,case)['offers'] if q['id']==modern['id'])
    assert not any('no longer match' in issue for issue in first['issues'])
    repository.database.execute('UPDATE evidence SET passage=?,version=version+1 WHERE id=?',('Different current source; old quoted terms are absent.',source['id']))
    changed=next(q for q in source_summary(repository,case)['offers'] if q['id']==modern['id'])
    assert any('no longer match' in issue for issue in changed['issues'])
    assert changed['fields']==first['fields'] and changed['source_evidence_id']==first['source_evidence_id']


def test_scoped_recovery_cannot_mutate_other_case_reservations(repository,monkeypatch):
    from saqr.model_service import lifecycle
    first=create_case(repository);other=create_case(repository);runtime=RuntimeControl(repository.database)
    visible=runtime.acquire(repository,kind='model',key='visible-recovery',case_id=first)
    hidden=runtime.acquire(repository,kind='model',key='hidden-recovery',case_id=other)
    monkeypatch.setattr(lifecycle,'owner_has_exited',lambda *args:True)
    runtime.recover(repository.scoped({first}))
    assert repository.database.fetch_one('SELECT state FROM runtime_operations WHERE id=?',(visible,))['state']=='uncertain'
    assert repository.database.fetch_one('SELECT state FROM runtime_operations WHERE id=?',(hidden,))['state']=='running'


def test_native_source_and_cache_queues_share_the_pending_limit(repository,hybrid):
    from saqr.workflows.supplier_collection import SupplierCollection
    from saqr.workflows.embedding_build import EmbeddingBuilds
    db,_control,encoder,config_id=hybrid;actor=AccessService(db).ensure_development_principal().id
    runtime=RuntimeControl(db);state=runtime.snapshot()
    runtime.configure({**state['policy'],'buyer_pending':1},actor=actor,expected_version=state['version'],reason='One pending native job in this test')
    collection=SupplierCollection(db)
    collection.start({'source_id':'photo-hub','expected_config_id':config_id,'request_key':'pending-source','fixture':True},actor=actor)
    with pytest.raises(AdmissionDenied,match='pending'):
        EmbeddingBuilds(db,encoder=encoder).start({'expected_config_id':config_id,'request_key':'pending-cache','pool':'public_index','fixture':True},actor=actor)


@pytest.mark.parametrize('expiry',['2000-01-01','not-a-date'])
def test_summary_and_controller_share_native_date_only_and_invalid_validity_rules(repository,expiry):
    from saqr.context.assessment import assess_context
    from saqr.context.builder import build_current_context
    case=create_case(repository)
    repository.add_evidence(case,{'claim_key':'availability','claim_type':'supplier_statement','value':'unknown','evidence_status':'supported',
        'source_label':'Constructed date case','passage':'Availability requires a current check.','scope':'fixture','version':1,'confidentiality':'case','valid_until':expiry})
    summary=source_summary(repository,case)
    assert summary['sources'][0]['valid_until']==expiry and summary['sources'][0]['expired']
    assert 'stale_evidence' in {f['type'] for f in assess_context(build_current_context(repository,case))['flags']}
