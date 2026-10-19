from datetime import UTC,datetime
import json
import pytest
from conftest import create_case
from saqr.integrations.search.owned_index import SupplierIndexAdapter,configured_discovery
from saqr.integrations.search.replay import DisabledSearchAdapter
from saqr.storage.database import json_text
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows.market_research import ResearchFlow,research_view
from saqr.model_service.service import ModelResponse
from test_market_research_loop import Planner
from test_supplier_index import profile,document


class DubaiPlanner(Planner):
    def complete(self,request):
        response=super().complete(request)
        body=json.loads(json.dumps(response.content).replace('Abu Dhabi','Dubai'))
        return ModelResponse(body,'development_replay','fixture','1',1,100,50)


class Reader:
    def execute(self,kind,*,url,**kwargs):
        return {'sources':[{'url':url,'title':'Example Studio','text':'Example Studio provides photography in Dubai.','type':'page'}], 'links':[],'credits':0}


def owned(repository):
    index=SupplierIndex(repository.database);profile(index)
    index.publish('photo-hub',document(text='Example Studio provides photography in Dubai.'))
    case=create_case(repository)
    flow=ResearchFlow(repository,DubaiPlanner(),SupplierIndexAdapter(repository.database,fixture=True),reader=Reader())
    flow.start(case,{'goal':'Find event photography suppliers serving Dubai','location':'Dubai','category_group':'Marketing & Media','depth':'standard','request_key':'owned-pilot','max_requests':12,'minutes':5})
    return case,flow,index


def test_owned_discovery_read_review_and_atomic_handoff(repository,monkeypatch):
    monkeypatch.delenv('SAQR_SEARCH_CREDIT_AED',raising=False)
    case,flow,index=owned(repository)
    done=flow.drive(case)
    assert done['status']=='ready_for_qualification',done
    assert done['usage']['tool_credits']==0
    assert done['state']['discovery_mode']=='supplier_index'
    assert done['state']['index_coverage']['area']=='Dubai'
    candidate=done['state']['candidates'][0]
    payload={k:candidate[k] for k in ['source_id','name','website','passage']}
    with pytest.raises(ValueError,match='reviewed snapshot'):flow.save_candidate(case,**payload)
    saved=flow.save_candidate(case,**payload,expected_review_fingerprint=done['state']['review_fingerprint'],handoff_to='qualification')
    assert repository.require_supplier(case,saved['id'])['qualification_status']=='unknown'
    assert repository.require_supplier(case,saved['id'])['data_label']=='development_fixture'
    assert all(e['evidence_status']=='unresolved' for e in repository.evidence(case))


def test_withdrawn_index_source_revokes_research_readiness(repository):
    case,flow,index=owned(repository)
    done=flow.drive(case);p=index.profile('photo-hub').model_dump()
    index.save_profile({**p,'version':2,'permission':'withdrawn'},actor='test')
    assert research_view(repository,case)['status']=='needs_review'
    candidate=done['state']['candidates'][0]
    with pytest.raises(ValueError,match='final evidence review'):
        flow.save_candidate(case,**{k:candidate[k] for k in ['source_id','name','website','passage']},expected_review_fingerprint=done['state']['review_fingerprint'])


def test_legacy_provider_keys_cannot_activate_discovery(repository,monkeypatch):
    monkeypatch.setenv('SAQR_SEARCH_PROVIDER','tavily');monkeypatch.setenv('SAQR_SEARCH_API_KEY','hypothetical-fixture-key');monkeypatch.setenv('SAQR_SEARCH_PILOT_APPROVED','true')
    assert isinstance(configured_discovery(repository.database),DisabledSearchAdapter)


def test_unsupported_area_has_explicit_index_limitation(repository):
    case,flow,_=owned(repository)
    row=repository.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))
    state=json.loads(row['state_json']);state['location']='Abu Dhabi'
    repository.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),case))
    result=flow.search.execute('search',query='photography',case_id=case)
    assert result['sources']==[] and 'no validated coverage' in result['notice']


def test_old_provider_pending_work_is_preserved_and_not_rerouted(repository):
    case,flow,_=owned(repository)
    row=repository.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))
    state=json.loads(row['state_json']);state['discovery_mode']='tavily';state['pending']={'action':'search','query':'photography'}
    repository.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),case))
    flow.search.execute=lambda *a,**k:pytest.fail('Old pending action was rerouted')
    assert flow.step(case)['status']=='changed'
    saved=json.loads(repository.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
    assert saved['pending']==state['pending']
    assert not repository.database.fetch_all('SELECT id FROM research_actions WHERE case_id=?',(case,))


def test_operating_configuration_change_blocks_prior_review_handoff(repository,monkeypatch):
    from saqr.contracts.supplier_index import IndexControl
    case,flow,_=owned(repository);done=flow.drive(case)
    candidate=done['state']['candidates'][0]
    monkeypatch.setattr(SupplierIndex,'configuration',lambda *a,**k:('new-config',IndexControl()))
    assert research_view(repository,case)['status']=='needs_review'
    with pytest.raises(ValueError,match='current complete final evidence review'):
        flow.save_candidate(case,**{k:candidate[k] for k in ['source_id','name','website','passage']},expected_review_fingerprint=done['state']['review_fingerprint'])
    assert not repository.suppliers(case)
