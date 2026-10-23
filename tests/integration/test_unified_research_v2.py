"""Approved v2 regression cases are authored engineering checks, not sourcing-quality labels."""
import json
import pytest
from saqr.storage.database import json_text,read_json
from saqr.storage.directory import InternalDirectory
from saqr.controls.access import AccessService
from saqr.workflows.saved_case_retrieval import inventory,lexical
from saqr.workflows.research_privacy import public_state,public_context
from saqr.workflows.focused_discovery import prioritized_links,sitemap_urls
from test_internal_directory import company,case,other,OWNER

@pytest.fixture
def directory(repository):
    AccessService(repository.database).ensure_development_principal()
    return InternalDirectory(repository.database,OWNER)


def test_unknown_area_is_a_lead_not_coverage_and_private_eligibility_precedes_limits(directory):
    target=case(directory)
    photo=company(directory,'PHOTO',**{'Areas Served':None,'Primary Category':'Events & Hospitality; Marketing & Media','City':'Dubai'})
    company(directory,'NOISE',**{'Areas Served':None,'Primary Category':None,'Supplier Name':'Unrelated Hardware','Products or Services':'Not provided in the ERP export.','City':'Dubai'})
    hits=directory.research_sources(target,'event photography Dubai',category='Marketing & Media',area='Dubai')
    assert [s['directory_record_id'] for s in hits]==[photo['id']]
    assert hits[0]['scope_status']=='possible_lead_coverage_unknown' and hits[0]['areas_served'] is None
    assert 'Office address city: Dubai' in hits[0]['text']
    assert not directory.research_sources(target,'Dubai',category='Marketing & Media',area='Dubai')
    outsider=other(directory.database)
    assert not outsider.search('photography')
    assert directory.get(photo['id'])['fields']['Areas Served'] is None


def test_private_projection_preserves_original_placeholder_and_number(directory):
    original=company(directory,**{'Products or Services':'Not provided in the ERP export.','Notes':json_text({'erp_supplier_number':'0042'})})
    text=directory._search_text('Suppliers',original['fields'])
    assert 'Not provided' not in text and '0042' in text
    assert directory.get(original['id'])['fields']['Products or Services']=='Not provided in the ERP export.'


def test_focused_links_preserve_domain_diversity_and_reject_social_and_login():
    links=['https://hub.example/privacy','https://a.example/photography','https://a.example/events','https://b.example/','https://instagram.com/photographer']
    result=prioritized_links('https://hub.example/',links,{'https://b.example/':'Event photographer'},['event photography'])
    assert result[:2]==['https://b.example/','https://a.example/photography']
    assert all('instagram' not in u and 'privacy' not in u for u in result)


def test_sitemap_is_host_bounded_and_rejects_entities():
    body=b'<urlset><url><loc>https://studio.example/event-photography</loc></url><url><loc>https://other.example/a</loc></url></urlset>'
    assert sitemap_urls(body,'https://studio.example/sitemap.xml')['urls']==['https://studio.example/event-photography']
    with pytest.raises(ValueError):sitemap_urls(b'<!DOCTYPE root><urlset/>','https://studio.example/sitemap.xml')


def test_private_derived_context_cannot_escape_and_empty_public_is_empty():
    private={'id':'private','text':'CANARY RAW','directory_record_id':'record','title':'CANARY TITLE'}
    public={'id':'public','text':'A public photography passage','source_profile_id':'reviewed','url':'https://public.example/'}
    state={'sources':[private,public],'candidates':[{'source_id':'private','name':'CANARY NAME'}],
        'findings':[{'source_id':'private','statement':'CANARY FINDING'}],'coverage':[], 'goal':'Event photography Dubai',
        'supplier_questions':['CANARY QUESTION'],'resolution_history':['CANARY HISTORY'],'gaps':['CANARY GAP']}
    safe=public_state(state)
    context=public_context({'sources':[private,public],'saved_suppliers':[{'name':'CANARY SAVED'}],
        'working_findings':state['findings'],'candidate_notes':[{'source_id':'private','summary':'CANARY NOTE'}],
        'buyer_answers':['CANARY ANSWER'],'open_points':['CANARY OPEN'],'review_issues':['CANARY REVIEW']},safe)
    assert 'CANARY' not in json.dumps(context)
    assert context['sources']==[public]
    state['sources']=[private]
    assert public_context({'sources':[private]},public_state(state))['sources']==[]


def test_saved_case_search_scores_full_inventory_and_keeps_reusable_unbound_evidence(directory):
    from saqr.storage.repository import CaseRepository
    repo=CaseRepository(directory.database);target=case(directory);prior=case(directory,'Earlier scope')
    for i in range(30):
        repo.add_evidence(target,{'claim_key':'note'+str(i),'claim_type':'service','source_label':'Current note','passage':'Routine unrelated logistics '+str(i),'evidence_status':'supported','confidentiality':'case'})
    tail=repo.add_evidence(target,{'claim_key':'camera','claim_type':'service','source_label':'Tail note','passage':'Specialist shutter crew for live conference coverage','evidence_status':'supported','confidentiality':'case'})
    earlier=repo.add_evidence(prior,{'claim_key':'camera','claim_type':'service','source_label':'Earlier reusable note','passage':'Photography coverage includes a shutter crew','evidence_status':'supported','confidentiality':'reusable'})
    sources=inventory(directory.database,OWNER,target,category='Marketing & Media',area='Dubai')
    assert len(sources)==32
    assert {tail,earlier}<={s['id'] for s in lexical(directory.database,sources,'shutter crew')}
    only=inventory(directory.database,OWNER,target,category='Marketing & Media',area='Dubai',this_case_only=True)
    assert earlier not in {s['id'] for s in only}
    directory.database.execute('DELETE FROM case_access WHERE case_id=? AND principal_id=?',(prior,OWNER))
    assert earlier not in {s['id'] for s in inventory(directory.database,OWNER,target,category='Marketing & Media',area='Dubai')}
    repo.database.execute('DELETE FROM evidence WHERE id=?',(tail,))
    assert not repo.database.fetch_one('SELECT evidence_id FROM case_evidence_fts WHERE evidence_id=?',(tail,))


def test_opt_out_wording_requires_matching_native_mode():
    from saqr.workflows.unified_research import infer_mode
    assert infer_mode('Find photography using my suppliers only')=='private'
    assert infer_mode('Use public only, no private data')=='public'
    assert infer_mode('Use this case only')=='case'
    with pytest.raises(ValueError):infer_mode('Use public only and saved only')


from test_hybrid_retrieval import hybrid,build


def test_saved_case_native_fk_build_and_semantic_miss(hybrid,repository):
    from saqr.workflows.embedding_build import EmbeddingBuilds
    from saqr.workflows.hybrid_retrieval import HybridRetrieval
    db,control,encoder,config_id=hybrid
    target=repository.create_case(title='Authored saved evidence',description='Fixture only',category='Marketing & Media',jurisdiction='Dubai',language='en',mandate={'allowed_actions':[],'purchase_authority':False},completion={'minimum_comparable_quotes':1},requirements=[],unresolved=[],data_label='development_fixture')
    AccessService(db).grant_case(OWNER,target,'owner',granted_by='test')
    eid=repository.add_evidence(target,{'claim_key':'service','claim_type':'service','source_label':'Fixture exact evidence','passage':'Shutter crew covers live conferences with camera teams.','evidence_status':'supported','confidentiality':'case'})
    jobs=EmbeddingBuilds(db,encoder=encoder);job=jobs.start({'expected_config_id':config_id,'request_key':'saved-native-build','pool':'saved_case','case_id':target,'fixture':True},actor=OWNER)
    for _ in range(10):
        if jobs.step(job['id'])['status'] not in {'queued','running'}:break
    assert jobs.get(job['id'],actor=OWNER)['status']=='completed'
    sources=lambda:inventory(db,OWNER,target,category='Marketing & Media',area='Dubai')
    base=lexical(db,sources(),'photography')
    assert not base
    hits,receipt=HybridRetrieval(db,control,fixture=True,encoder=encoder).pool('saved_case','photography',base,sources)
    assert receipt['actual_method']=='hybrid' and hits[0]['case_evidence_id']==eid
    assert db.fetch_one('SELECT evidence_id FROM case_evidence_vectors WHERE evidence_id=?',(eid,))
    repository.database.execute('DELETE FROM evidence WHERE id=?',(eid,))
    assert not db.fetch_one('SELECT evidence_id FROM case_evidence_vectors WHERE evidence_id=?',(eid,))


def test_three_pool_reranking_admission_never_exceeds_eighty_pairs(hybrid,monkeypatch):
    from saqr.workflows.hybrid_retrieval import HybridRetrieval
    from saqr.workflows import reranking
    db,control,encoder,_=hybrid
    c=control.model_copy(deep=True);c.reranking.mode='shadow'
    engine=HybridRetrieval(db,c,fixture=True,encoder=encoder)
    for pool in ('saved_case','internal_directory','public_index'):engine.reranking_candidates[pool]=[{'id':pool+str(i)} for i in range(30)]
    admitted={}
    class Stage:
        def __init__(self,*args,**kwargs):pass
        def run(self,query,candidates,original,**kwargs):
            admitted[candidates[0]['id'].rstrip('0123456789')]=len(candidates)
            return original,{'actual_stage':'shadow'}
    monkeypatch.setattr(reranking,'RerankingSession',Stage)
    engine.rerank_pools('photography',[(p,[],{'fallback_reason':'','coverage':{}}) for p in engine.reranking_candidates])
    assert admitted=={'saved_case':10,'internal_directory':15,'public_index':15}
    assert sum(admitted.values())*2==80


def test_public_only_never_calls_private_or_saved_inventory(hybrid,repository,monkeypatch):
    from saqr.workflows.unified_retrieval import search
    from saqr.workflows import unified_retrieval
    from saqr.workflows.market_research import ResearchFlow
    from saqr.integrations.search.owned_index import SupplierIndexAdapter
    from saqr.model_service.service import UnavailableModelService
    db,_,encoder,_=hybrid;build(hybrid)
    target=repository.create_case(title='Public only fixture',description='Photography fixture',category='Marketing & Media',jurisdiction='Dubai',language='en',mandate={'allowed_actions':[],'purchase_authority':False},completion={'minimum_comparable_quotes':1},requirements=[],unresolved=[],data_label='development_fixture')
    AccessService(db).grant_case(OWNER,target,'owner',granted_by='test')
    flow=ResearchFlow(repository,UnavailableModelService(),SupplierIndexAdapter(db,fixture=True),embedding_encoder=encoder)
    def forbidden(*args,**kwargs):raise AssertionError('Excluded lane was read')
    monkeypatch.setattr(unified_retrieval,'inventory',forbidden)
    monkeypatch.setattr(InternalDirectory,'research_sources',forbidden)
    state={'goal':'event photography','mode':'suppliers','source_mode':'public','directory_actor_id':OWNER,'category_group':'Marketing & Media','location':'Dubai','specific_purchase':'event photography','language':'en','unified':{'authorization':{}},'order':{'confirmed_scope_hash':'fixture'}}
    result=search(flow,target,state,'photography')
    assert result['retrieval']['pools']['saved_case']['status']=='disabled'
    assert result['retrieval']['pools']['internal_directory']['status']=='disabled'
    assert all(not s.get('directory_record_id') and not s.get('source_case_id') for s in result['sources'])


def unified_fixture_flow(hybrid,repository,mode='private'):
    from saqr.workflows.market_research import ResearchFlow
    from saqr.integrations.search.owned_index import SupplierIndexAdapter
    from saqr.model_service.service import UnavailableModelService
    db,_,encoder,_=hybrid
    target=repository.create_case(title='Unified authored fixture',description='Authored engineering check',category='Marketing & Media',jurisdiction='Dubai',language='en',mandate={'allowed_actions':[],'purchase_authority':False},completion={'minimum_comparable_quotes':1},requirements=[],unresolved=[],data_label='development_fixture')
    AccessService(db).grant_case(OWNER,target,'owner',granted_by='test')
    flow=ResearchFlow(repository,UnavailableModelService(),SupplierIndexAdapter(db,fixture=True),embedding_encoder=encoder)
    flow.start(target,{'goal':'Find event photography suppliers serving Dubai','location':'Dubai','mode':'suppliers','category_group':'Marketing & Media','specific_purchase':'event photography','target_supplier_count':5,'depth':'standard','source_mode':mode,'automatic_public':False,'request_key':'unified-authored-confirm','max_requests':16,'minutes':5},principal_id=OWNER)
    return target,flow


def test_one_start_local_run_builds_requeries_and_reports_without_model_or_http(hybrid,repository):
    target,flow=unified_fixture_flow(hybrid,repository)
    before=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(target,))['state_json'])
    view=flow.drive(target)
    assert view['status']=='diminishing_returns'
    assert view['state']['unified']['stage']=='complete'
    assert view['state']['deadline']==before['deadline']
    assert view['usage']['requests']==2 and view['usage']['model_units']==0
    assert not flow.database.fetch_all('SELECT * FROM index_jobs')
    assert {a['kind'] for a in view['actions']}=={'search'}
    assert view['report']['version']==3 and set(view['report'])>={'request','suppliers','requirements','coverage','recommendation'}
    assert not view['report']['recommendation']['supplier_messages'] and not view['report']['recommendation']['purchases']


def test_parent_pause_stop_and_deadline_fence_native_build(hybrid,repository):
    from saqr.workflows.embedding_build import EmbeddingBuilds
    target,flow=unified_fixture_flow(hybrid,repository)
    row=flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(target,));state=read_json(row['state_json']);u=state['unified']
    builds=EmbeddingBuilds(flow.database,encoder=hybrid[2])
    job=builds.start({'expected_config_id':hybrid[3],'request_key':'child-paused','pool':'internal_directory','case_id':target,'fixture':True,'parent_authorization':u['authorization_hash']},actor=OWNER)
    u['build_jobs']=[job['id']]
    flow.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),target))
    flow.control(target,{'action':'pause'})
    assert builds.step(job['id'])['status']=='paused'
    flow.control(target,{'action':'resume'})
    current=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(target,))['state_json'])
    assert current['deadline']==state['deadline']
    flow.control(target,{'action':'stop'})
    assert builds.step(job['id'])['status']=='stopped'
    assert builds.get(job['id'],actor=OWNER)['usage']['encoded_windows']==0


def test_actual_model_request_omits_private_native_names_and_derived_notes(hybrid,repository):
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
    target,flow=unified_fixture_flow(hybrid,repository,mode='public')
    repository.add_supplier(target,name='PRIVATE-CANARY-NATIVE-NAME',website='https://secret.example/')
    flow.step(target)
    state=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(target,))['state_json'])
    state['sources'].append({'id':'secret','directory_record_id':'private','title':'PRIVATE-CANARY-TITLE','text':'PRIVATE-CANARY-TEXT','type':'historical_record'})
    state['candidates'].append({'name':'PRIVATE-CANARY-CANDIDATE','source_id':'secret','website':'','summary':'PRIVATE-CANARY-SUMMARY','claims':[]})
    state['supplier_questions']=[{'question':'PRIVATE-CANARY-QUESTION'}]
    flow.model=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
    request=flow._model_request(target,state)
    assert 'PRIVATE-CANARY' not in request.prompt
    context=json.loads(request.prompt.split('\n',1)[1])
    assert 'saved_suppliers' not in context and len(context['sources'])<=5
    assert all(not s.get('directory_record_id') and not s.get('source_case_id') for s in context['sources'])


def test_migration_rebuild_is_atomic_and_does_not_rewrite_native_records(tmp_path,monkeypatch):
    import shutil
    from pathlib import Path
    from saqr.storage.database import Database
    migrations=Path(__file__).parents[2]/'backend/migrations';old=tmp_path/'old';old.mkdir()
    for source in migrations.glob('*.sql'):
        if source.name<'029':shutil.copy2(source,old/source.name)
    db=Database(tmp_path/'upgrade.db',migrations_path=old);db.migrate();AccessService(db).ensure_development_principal()
    directory=InternalDirectory(db,OWNER)
    record=company(directory,**{'Products or Services':'Not provided in the ERP export.','Notes':json_text({'erp_supplier_number':'0042'})})
    before=db.fetch_one('SELECT * FROM directory_records WHERE id=?',(record['id'],))
    db.execute('DELETE FROM directory_passages')
    db.execute('INSERT INTO directory_passages VALUES (?,?,?)',(record['id'],'0','Not provided in the ERP export.'))
    current=Database(db.path)
    projector=InternalDirectory._search_text
    def fail(*args):raise ValueError('Authored interrupted projection rebuild')
    monkeypatch.setattr(InternalDirectory,'_search_text',staticmethod(fail))
    with pytest.raises(ValueError,match='interrupted'):current.migrate()
    assert not current.fetch_one("SELECT name FROM sqlite_master WHERE name='case_evidence_vectors'")
    assert current.fetch_one('SELECT * FROM directory_records WHERE id=?',(record['id'],))==before
    monkeypatch.setattr(InternalDirectory,'_search_text',staticmethod(projector));current.migrate();current.migrate()
    assert current.fetch_one('SELECT * FROM directory_records WHERE id=?',(record['id'],))==before
    passages=current.fetch_all('SELECT passage FROM directory_passages WHERE record_id=?',(record['id'],))
    assert any('0042' in p['passage'] for p in passages)
    assert all('Not provided in the ERP export.' not in p['passage'] for p in passages)


def test_finite_build_reuses_verified_encoder_without_reloading_each_source(hybrid,monkeypatch):
    from saqr.workflows import embedding_build
    db,_,encoder,config_id=hybrid;loads=[]
    def load(manifest):loads.append(manifest.digest);return encoder
    monkeypatch.setattr(embedding_build,'LocalEncoder',load)
    jobs=embedding_build.EmbeddingBuilds(db)
    job=jobs.start({'expected_config_id':config_id,'request_key':'single-encoder','pool':'public_index','fixture':True},actor=OWNER)
    for _ in range(10):
        if jobs.step(job['id'])['status'] not in {'queued','running'}:break
    assert jobs.get(job['id'],actor=OWNER)['status']=='completed'
    assert len(loads)==1 and len(encoder.calls)==2


def test_saved_only_searches_cached_public_but_cannot_offer_current_reads(hybrid,repository):
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
    target,flow=unified_fixture_flow(hybrid,repository,mode='saved')
    flow.step(target)
    state=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(target,))['state_json'])
    assert not state['unified']['authorization']['automatic_public']
    assert state['report_retrieval']['pools']['public_index']['status']=='results'
    flow.model=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
    request=flow._model_request(target,state)
    actions=request.response_schema['properties']['action']['anyOf']
    assert all('read' not in branch['properties']['kind'].get('enum',[]) for branch in actions)
    assert not json.loads(request.prompt.split('\n',1)[1])['public_current_read_allowed']


def test_api_and_recovery_coordinators_cannot_drive_the_same_parent(hybrid,repository):
    from saqr.workflows.unified_research import _coordinate
    target,flow=unified_fixture_flow(hybrid,repository)
    first=_coordinate(flow,target)
    assert first and _coordinate(flow,target) is None
    assert _coordinate(flow,target,'wrong-token') is None
    assert _coordinate(flow,target,first)==first
    original=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(target,))['state_json'])['deadline']
    _coordinate(flow,target,first,release=True)
    successor=_coordinate(flow,target)
    assert successor and successor!=first
    assert read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(target,))['state_json'])['deadline']==original
    _coordinate(flow,target,successor,release=True)


def test_blank_import_shells_cannot_become_photography_leads_from_control_words(directory):
    from saqr.controls.settings import SettingsService
    SettingsService(directory.database,{'category':'Marketing & Media','jurisdiction':'Dubai','primary_language':'en'}).ensure_initial_config(OWNER)
    target=case(directory)
    shell=company(directory,'SHELL',**{'Supplier Name':'General software library vendor','Primary Category':None,'Products or Services':'Not provided in the ERP export.','Areas Served':None,'City':'Dubai'})
    photo=company(directory,'PHOTO-STRONG',**{'Supplier Name':'Commercial Photographs Production','Primary Category':None,'Products or Services':'Not provided in the ERP export.','Areas Served':None,'City':'Dubai'})
    semantic=company(directory,'SHUTTER',**{'Supplier Name':'Camera craft','Products or Services':'A shutter crew documents conferences and people.','Areas Served':None})
    sources=directory.research_inventory(case_id=target,category='Marketing & Media',area='Dubai',meaningful_leads=True)
    assert {s['directory_record_id'] for s in sources}=={photo['id'],semantic['id']}
    assert shell['id'] not in {s['directory_record_id'] for s in directory.research_sources(target,'coverage unknown',category='Marketing & Media',area='Dubai',meaningful_leads=True)}
    assert directory.get(shell['id'])['fields']['Products or Services']=='Not provided in the ERP export.'
    assert directory.search('General software library vendor')  # identity browsing remains available


def test_unified_model_cannot_bypass_http_ledger_with_a_direct_read(hybrid,repository):
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
    target,flow=unified_fixture_flow(hybrid,repository,mode='public');flow.step(target)
    state=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(target,))['state_json'])
    flow.model=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
    request=flow._model_request(target,state)
    assert all('read' not in branch['properties']['kind'].get('enum',[]) for branch in request.response_schema['properties']['action']['anyOf'])
    assert not json.loads(request.prompt.split('\n',1)[1])['public_current_read_allowed']


@pytest.mark.parametrize('purpose',['overview','company'])
def test_real_alternative_research_purposes_cannot_upload_private_directory_or_case_data(directory,purpose):
    from saqr.workflows.market_research import ResearchFlow
    from saqr.integrations.search.owned_index import SupplierIndexAdapter
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
    from saqr.storage.repository import CaseRepository
    target=case(directory);repo=CaseRepository(directory.database)
    company(directory,'CANARY',**{'Supplier Name':'PRIVATE-CANARY photography name','Areas Served':None})
    repo.add_supplier(target,name='PRIVATE-CANARY saved native company',website='https://private.example/')
    model=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
    flow=ResearchFlow(repo,model,SupplierIndexAdapter(directory.database))
    flow.start(target,{'goal':'Understand event photography in Dubai','location':'Dubai','mode':purpose,'depth':'standard','request_key':'privacy-'+purpose,'max_requests':16,'minutes':5},principal_id=OWNER)
    state=read_json(directory.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(target,))['state_json'])
    assert state['private_processing']=='local-only-v2'
    request=flow._model_request(target,state)
    assert 'PRIVATE-CANARY' not in request.prompt
    state.pop('private_processing')
    with pytest.raises(ValueError,match='privacy-protected'):flow._model_request(target,state)


@pytest.mark.parametrize('pending',[None,{'action':'read','url':'https://example.com/'}])
def test_old_real_company_investigation_stops_before_any_dispatch_reservation(directory,pending):
    from saqr.workflows.market_research import ResearchFlow
    from saqr.integrations.search.owned_index import SupplierIndexAdapter
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
    from saqr.storage.repository import CaseRepository
    target=case(directory)
    flow=ResearchFlow(CaseRepository(directory.database),OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B'),SupplierIndexAdapter(directory.database))
    flow.start(target,{'goal':'Understand photography companies in Dubai','location':'Dubai','mode':'company','depth':'standard','request_key':'old-real-mode','max_requests':16,'minutes':5},principal_id=OWNER)
    state=read_json(directory.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(target,))['state_json']);state.pop('private_processing');state['pending']=pending
    directory.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),target))
    view=flow.step(target)
    assert view['status']=='needs_review'
    assert 'privacy-protected' in directory.database.fetch_one('SELECT reason FROM market_research WHERE case_id=?',(target,))['reason']
    assert not directory.database.fetch_all('SELECT * FROM research_actions WHERE case_id=?',(target,))
    assert not directory.database.fetch_all('SELECT * FROM model_calls')


@pytest.mark.parametrize('purpose',['overview','company'])
@pytest.mark.parametrize('source_mode',['public','private','case'])
def test_alternative_purposes_enforce_source_mode_before_inventory_or_http(directory,monkeypatch,purpose,source_mode):
    from saqr.workflows.market_research import ResearchFlow
    from saqr.integrations.search.owned_index import SupplierIndexAdapter
    from saqr.model_service.service import UnavailableModelService
    from saqr.storage.repository import CaseRepository
    target=case(directory);repo=CaseRepository(directory.database)
    repo.add_evidence(target,{'claim_key':'photo','claim_type':'service','source_label':'Private saved note','passage':'Private photography note','evidence_status':'supported','confidentiality':'case'})
    company(directory,'PHOTO',**{'Supplier Name':'Private photograph studio','Areas Served':None})
    flow=ResearchFlow(repo,UnavailableModelService(),SupplierIndexAdapter(directory.database))
    def forbidden(*args,**kwargs):raise AssertionError('Excluded source was read')
    if source_mode=='public':
        monkeypatch.setattr(InternalDirectory,'research_sources',forbidden);monkeypatch.setattr(repo,'evidence',forbidden)
        monkeypatch.setattr(flow.search,'execute',lambda *args,**kwargs:{'sources':[],'links':[],'credits':0})
    elif source_mode=='private':monkeypatch.setattr(repo,'evidence',forbidden);monkeypatch.setattr(flow.search,'execute',forbidden)
    else:monkeypatch.setattr(InternalDirectory,'research_sources',forbidden);monkeypatch.setattr(flow.search,'execute',forbidden)
    flow.start(target,{'goal':'Understand event photography in Dubai','location':'Dubai','mode':purpose,'source_mode':source_mode,'depth':'standard','request_key':purpose+'-'+source_mode,'max_requests':16,'minutes':5},principal_id=OWNER)
    state=read_json(directory.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(target,))['state_json'])
    if source_mode=='public':assert not state['sources']
    elif source_mode=='private':assert all(s.get('directory_record_id') for s in state['sources']) and not state['links']
    else:assert all(s.get('source_case_id')==target for s in state['sources']) and not state['links']
    flow._tool('search',{'query':'photography'},target)
    with pytest.raises(ValueError,match='finite supplier collection'):flow._tool('read',{'url':'https://example.com/'},target)
