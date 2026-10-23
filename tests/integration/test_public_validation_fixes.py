"""Offline regression checks for the four approved public-validation findings."""
from copy import deepcopy
from datetime import datetime,UTC
import json
import pytest
from saqr.storage.database import read_json,json_text
from saqr.workflows.research_methods import refresh_answers
from saqr.workflows.research_report import assemble
from saqr.workflows.focused_discovery import prioritized_links,robots_redirect
from saqr.contracts.supplier_index import AutomaticDiscovery
from test_hybrid_retrieval import hybrid,build
from test_unified_research_v2 import unified_fixture_flow
from test_automatic_supplier_discovery import automatic,CatalogueFixture
from test_supplier_index import profile


@pytest.mark.parametrize('invalid',['none','hash','profile','text','family','permission','date','admission','superseded'])
def test_exact_native_revalidation_recovers_only_current_public_sources(hybrid,repository,invalid):
    build(hybrid);case,flow=unified_fixture_flow(hybrid,repository,'public');flow.step(case)
    state=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
    source=state['sources'][0];state['sources']=[source];source['expired']=True;source['retrieved_at']=None
    db=flow.database;row=db.fetch_one('SELECT * FROM index_documents WHERE id=?',(source['index_document_id'],))
    if invalid=='hash':source['index_content_hash']='0'*64
    if invalid=='profile':source['source_profile_id']='different-profile'
    if invalid=='text':source['text']+=' Changed outside its native evidence'
    if invalid=='family':source['source_family']='register'
    if invalid=='admission':source['discovery']={**source.get('discovery',{}),'admission_version':'retired'}
    if invalid=='superseded':db.execute('UPDATE index_documents SET current=0 WHERE id=?',(row['id'],))
    if invalid=='date':
        doc=read_json(row['document_json']);doc['checked_at']='2000-01-01T00:00:00+00:00';db.execute('UPDATE index_documents SET document_json=? WHERE id=?',(json_text(doc),row['id']))
    if invalid=='permission':
        p=db.fetch_one('SELECT profile_json FROM index_sources WHERE id=? AND version=?',(row['source_id'],row['source_version']));data=read_json(p['profile_json']);data['permission']='withdrawn';db.execute('UPDATE index_sources SET profile_json=? WHERE id=? AND version=?',(json_text(data),row['source_id'],row['source_version']))
    refresh_answers(repository,case,state)
    assert source['expired'] is (invalid!='none')
    assert source['retrieved_at'] is None  # native validation never manufactures an observation date


def report_fixture():
    text='\n'.join(name+' is listed in this photography directory.' for name in ['Amber Studio','Bright Studio','Copper Studio','Delta Studio'])
    source={'id':'listing','title':'Public photography directory','url':'https://directory.example.org/photography','type':'page','source_family':'directory','text':text,'expired':False,'retrieved_at':None}
    candidates=[{'name':name,'website':source['url'],'source_id':source['id'],'passage':name+' is listed in this photography directory.','summary':'A directory starting clue','claims':[]} for name in ['Amber Studio','Bright Studio','Copper Studio','Delta Studio']]
    state={'sources':[source],'candidates':candidates,'goal':'Find five event photography suppliers','specific_purchase':'event photography','location':'Dubai','source_mode':'public','unified':{'authorization':{},'outcomes':[]},'research_conditions':[],'target_supplier_count':5}
    return {'state':state,'case_id':'fixture-case','requirement_version':1,'status':'diminishing_returns','reason':'Evidence is incomplete'}


def test_shared_listing_retains_four_distinct_names_with_unknown_company_websites():
    result=assemble(report_fixture());assert len(result['suppliers'])==4
    assert len({row['reference'] for row in result['suppliers']})==4
    assert all(row['website']=='' and row['status'].startswith('Directory lead') for row in result['suppliers'])
    assert all(row['evidence_sources'][0]['url']=='https://directory.example.org/photography' for row in result['suppliers'])
    assert result['status']=='Partial' and not result['recommendation']['handover_available']


def test_repeated_company_keeps_multiple_sources_without_inflating_supplier_count():
    row=report_fixture();state=row['state'];source=deepcopy(state['sources'][0]);source.update(id='second-listing',url='https://second.example.org/photography');state['sources'].append(source)
    candidate=deepcopy(state['candidates'][0]);candidate['source_id']=source['id'];state['candidates'].append(candidate)
    result=assemble(row);assert len(result['suppliers'])==4
    assert len(result['suppliers'][0]['evidence_sources'])==2


def test_directory_category_does_not_support_company_service_area_or_requirements():
    from saqr.workflows.research_order import condition_source_check
    source=report_fixture()['state']['sources'][0];source['retrieved_at']=datetime.now(UTC).isoformat()
    for key in ['area','purchase','req:capacity','detail:date']:
        assert condition_source_check({'unified':{'version':2}},{'key':key,'text':'Company service condition'},source)['status']=='lead_only'


def test_service_priorities_keep_exact_event_services_before_generic_galleries():
    origin='https://studio.example/';links=[origin+'gallery/photography-beauty',origin+'blog/photography',origin+'event-photography',origin+'ecommerce-photography']
    assert prioritized_links(origin,links,{},['event photography','photography'])[0]==origin+'event-photography'
    # A different configured service remains valid; no event-only hidden category rule.
    assert prioritized_links(origin,links,{},['ecommerce photography','photography'])[0]==origin+'ecommerce-photography'


@pytest.mark.parametrize('location',['http://safe.example/robots.txt','https://127.0.0.1/robots.txt','file:///robots.txt','https://safe.example/robots.txt',''])
def test_robots_redirect_rejects_downgrade_private_protocol_loops_and_missing_targets(location):
    with pytest.raises(ValueError):robots_redirect('https://safe.example/robots.txt',location)


class RedirectFixture(CatalogueFixture):
    def __init__(self,mode='allow'):
        super().__init__();self.mode=mode
    def __call__(self,payload):
        url=payload['url']
        if payload['kind']=='robots':
            self.calls.append(dict(payload))
            if self.mode=='loop':return {'body':b'','headers':{'location':url},'status':301}
            if self.mode=='private':return {'body':b'','headers':{'location':'https://127.0.0.1/robots.txt'},'status':301}
            if self.mode=='downgrade':return {'body':b'','headers':{'location':'http://amber.ae/robots-final.txt'},'status':301}
            if self.mode=='html':return {'body':b'<html>Not a robots policy</html>','headers':{'content-type':'text/html'},'status':200}
            if self.mode=='long':return {'body':b'','headers':{'location':url+'x'},'status':301}
            if url.endswith('/robots.txt') and not url.startswith('https://policy.example.org/'):
                target='https://policy.example.org/shared.txt' if self.mode=='shared' else 'https://acme.com/robots-final.txt' if self.mode=='hub' else '/robots-final.txt'
                return {'body':b'','headers':{'location':target},'status':301}
            return {'body':b'User-agent: *\nDisallow: /' if self.mode=='deny' else b'User-agent: *\nAllow: /','headers':{'content-type':'text/plain'},'status':200}
        return super().__call__(payload)


def redirect_job(repository,monkeypatch,mode='allow',**limits):
    fixture=RedirectFixture(mode);flow,_,job,_=automatic(repository,monkeypatch,fetch=fixture,recipe=AutomaticDiscovery(strategy='focused_hubs_v2',public_site_rule='public_sites_with_exceptions',public_site_basis='Offline authored source permission'),**limits)
    if mode=='hub':profile(flow.index,'reviewed-hub',kind='trusted_hub',allowed_hosts=['amber.ae'],seed_urls=['https://amber.ae/'])
    with flow.database.transaction() as c:
        state=read_json(c.execute('SELECT state_json FROM index_jobs WHERE id=?',(job['id'],)).fetchone()[0]);data={}
        if mode=='hub':
            data={'hub_profile':'reviewed-hub','hub_version':1}
        flow._auto_enqueue(c,job['id'],state,'page','https://amber.ae/',data,110)
        if mode=='shared':flow._auto_enqueue(c,job['id'],state,'page','https://acme.com/',{},110)
        c.execute('UPDATE index_jobs SET state_json=? WHERE id=?',(json_text(state),job['id']))
    return flow,fixture,job


def settle_pages(flow,job):
    for _ in range(30):
        result=flow.step(job['id'])
        pages=flow.database.fetch_all("SELECT status FROM index_urls WHERE job_id=? AND work_kind='page'",(job['id'],))
        if result['status'] not in {'queued','running'} or pages and all(p['status'] in {'inspected','failed','discarded'} for p in pages):return result,pages
    pytest.fail('Redirect chain did not settle its pages')


def test_each_robots_hop_is_charged_and_policy_applies_to_original_origin(repository,monkeypatch):
    flow,fixture,job=redirect_job(repository,monkeypatch);done,pages=settle_pages(flow,job)
    assert [x['status'] for x in pages]==['inspected']
    assert [x['kind'] for x in fixture.calls]==['robots','robots','page']
    assert done['usage']['requests']==3 and done['usage']['reserved_bytes']==0
    policy=read_json(flow.database.fetch_one("SELECT robots_json FROM index_origins WHERE origin='fixture:https://amber.ae'")['robots_json'])
    assert policy['source_url']=='https://amber.ae/robots-final.txt' and len(policy['redirect_chain'])==2


@pytest.mark.parametrize('mode',['deny','loop','private','downgrade','html','long','hub'])
def test_failed_or_denied_robots_chain_never_dispatches_a_page(repository,monkeypatch,mode):
    flow,fixture,job=redirect_job(repository,monkeypatch,mode);done,pages=settle_pages(flow,job)
    assert pages[0]['status']=='failed'
    assert all(x['kind']=='robots' for x in fixture.calls)
    assert done['usage']['requests']==len(fixture.calls)
    assert len(fixture.calls)==(4 if mode=='long' else 2 if mode=='deny' else 1)
    assert flow.database.fetch_one('SELECT COUNT(*) n FROM index_documents')['n']==0


def test_shared_redirect_target_does_not_strand_a_second_origin(repository,monkeypatch):
    flow,fixture,job=redirect_job(repository,monkeypatch,'shared');done,pages=settle_pages(flow,job)
    assert all(p['status']=='inspected' for p in pages) and len(pages)==2
    for host in ['amber.ae','acme.com']:
        policy=flow.database.fetch_one('SELECT robots_checked_at FROM index_origins WHERE origin=?',('fixture:https://'+host,));assert policy['robots_checked_at']
    assert done['usage']['requests']==len(fixture.calls)==6  # both origins retain their own accounted policy read


def test_request_exhaustion_never_publishes_a_redirect_policy_or_replays_it(repository,monkeypatch):
    flow,fixture,job=redirect_job(repository,monkeypatch,max_requests=1);done,_=settle_pages(flow,job)
    assert done['status']=='partial' and done['usage']['requests']==len(fixture.calls)==1
    assert not flow.database.fetch_one("SELECT robots_checked_at FROM index_origins WHERE origin='fixture:https://amber.ae'")['robots_checked_at']
    again=flow.step(job['id']);assert again['usage']==done['usage'] and len(fixture.calls)==1


def test_model_directory_interpretation_cannot_invent_a_company_website_or_supplier_statement(repository):
    from test_market_research_loop import start
    from saqr.workflows.market_research import research_view
    from saqr.contracts.research import ResearchDecision
    from saqr.workflows.research_policy import candidate_checks
    case,flow,_,_,_=start(repository);flow.step(case);state=research_view(repository,case)['state']
    row=report_fixture();state.update(sources=row['state']['sources'],candidates=[],mode='overview',plan=[])
    candidate=deepcopy(row['state']['candidates'][0]);candidate['claims']=[{'claim_key':'service','statement':'The directory lists this studio.','source_id':'listing','passage':candidate['passage']}]
    decision=ResearchDecision.model_validate({'action':'clarify','rationale':'Own website and service facts are unknown','plan':['Review directory leads'],'candidates':[candidate]})
    flow._apply_decision(case,state,decision);saved=state['candidates'][0]
    assert saved['website']=='' and saved['evidence_state']=='directory_lead'
    assert saved['claims'][0]['evidence_state']=='directory_lead' and saved['claims'][0]['source_relationship']=='third_party_or_record'
    assert candidate_checks(state,saved)[0]['status']=='needs_refresh'  # unknown date is not repaired by a label


def test_supported_area_cannot_be_saved_from_a_directory_category(repository):
    from saqr.contracts.research import ResearchDecision
    from saqr.workflows.research_order import apply_assessment
    source=report_fixture()['state']['sources'][0];source['retrieved_at']=datetime.now(UTC).isoformat()
    state={'mode':'suppliers','discovery_mode':'supplier_index','unified':{'version':2},'sources':[source],'research_conditions':[{'key':'area','text':'Service area Dubai'}],'plan':['Review leads'],'order':{'retrieval_action_id':'search-fixture'}}
    decision=ResearchDecision.model_validate({'action':'finish','rationale':'A directory category exists','retrieval_assessment':{'retrieval_action_id':'search-fixture','next_step':'partial','reason':'Only directory clues','conditions':[{'request_key':'area','area':'Review leads','status':'supported','gap_owner':'none','source_refs':['listing'],'reason':'Dubai category'}]}})
    with pytest.raises(ValueError,match='Supported coverage'):apply_assessment(repository,'fixture',state,decision)


def test_original_deadline_stops_a_redirect_chain_without_a_second_dispatch(repository,monkeypatch):
    flow,fixture,job=redirect_job(repository,monkeypatch)
    for _ in range(3):
        current=flow.step(job['id'])
        if current['state']['coverage'].get('robots_redirects'):break
    assert len(fixture.calls)==1
    flow.database.execute('UPDATE index_jobs SET deadline=? WHERE id=?',('2000-01-01T00:00:00+00:00',job['id']))
    done=flow.step(job['id']);assert done['status']=='partial' and len(fixture.calls)==1
    assert not flow.database.fetch_one("SELECT robots_checked_at FROM index_origins WHERE origin='fixture:https://amber.ae'")['robots_checked_at']
