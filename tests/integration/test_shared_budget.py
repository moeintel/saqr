from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest

from conftest import create_case
from saqr.controls.budget import reserve, settle, budget_view
from saqr.integrations.mailbox.sandbox import SandboxMailbox
from saqr.integrations.search.replay import ReplaySearchAdapter
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import ModelRequest, ModelResponse, ModelUnavailable, ReplayModelService, complete_with_budget
from saqr.storage.database import Database, json_text
from saqr.storage.repository import CaseRepository
from saqr.workflows.market_research import ResearchFlow
from saqr.workflows.recovery import recover


class PaidFixture(OpenAICompatibleProvider):
    """Exercise the configured-provider boundary without networking or money."""
    def __init__(self, *, fails=False, units=(100,50)):
        self.model_id = 'paid-fixture'
        self.calls = 0
        self.fails, self.units = fails, units

    def complete(self, request):
        self.calls += 1
        if self.fails:
            raise ModelUnavailable('Connection lost after dispatch')
        content={'action':'finish','outcome':'diminishing_returns','plan':['Review sources'],'rationale':'Fixture source review remains incomplete.','gaps':['No current source.']} if request.task=='research_plan' else {'reply':'Fixture reply','source_ids':[]}
        return ModelResponse(content, 'openai_compatible', self.model_id, '1', 1, *self.units)


def mandate(repository, case, budget):
    data = repository.require_case(case)['mandate']
    repository.database.execute('UPDATE cases SET mandate_json=? WHERE id=?', (json_text({**data,'operating_budget':budget}),case))


def request(case):
    return ModelRequest(task='agent_conversation',agent='brief',prompt='Fixture only',response_schema={},case_id=case,max_output_tokens=100)


@pytest.fixture
def prices(monkeypatch):
    for key in ['SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION','SAQR_SEARCH_CREDIT_AED']:
        monkeypatch.setenv(key,'1')


def test_concurrent_reservations_cannot_overspend_and_survive_restart(repository):
    case=create_case(repository);mandate(repository,case,'1')
    def claim(key):
        try:
            with repository.database.transaction() as conn:
                return reserve(conn,case,key,'fixture','0.7')
        except ValueError:
            return None
    with ThreadPoolExecutor(2) as pool:
        results=list(pool.map(claim,['one','two']))
    assert sum(r is not None for r in results)==1
    reopened=CaseRepository(Database(repository.database.path))
    with reopened.database.read_snapshot() as conn:
        view=budget_view(conn,case)
    assert view['committed_aed']=='0.7' and view['remaining_aed']=='0.3'


def test_configured_model_reserves_settles_and_cannot_repeat_operation(repository,prices):
    case=create_case(repository);mandate(repository,case,'1');model=PaidFixture()
    response=complete_with_budget(model,request(case),repository=repository,operation_key='turn-1')
    assert response.cost_aed=='0.00015'
    row=repository.database.fetch_one('SELECT * FROM budget_reservations')
    assert row['status']=='settled' and row['charged_aed']=='0.00015'
    with pytest.raises(ModelUnavailable,match='already reserved'):
        complete_with_budget(model,request(case),repository=repository,operation_key='turn-1')
    assert model.calls==1


@pytest.mark.parametrize('budget',['0','0.0001'])
def test_configured_model_cannot_call_when_case_allowance_is_insufficient(repository,prices,budget):
    case=create_case(repository);mandate(repository,case,budget);model=PaidFixture()
    with pytest.raises(ModelUnavailable,match='operating budget'):
        complete_with_budget(model,request(case),repository=repository,operation_key='turn-1')
    assert model.calls==0
    assert repository.database.fetch_all('SELECT * FROM budget_reservations')==[]


def test_uncertain_provider_charge_blocks_further_paid_work(repository,prices):
    case=create_case(repository);mandate(repository,case,'1');model=PaidFixture(fails=True)
    with pytest.raises(ModelUnavailable,match='Connection lost'):
        complete_with_budget(model,request(case),repository=repository,operation_key='lost')
    row=repository.database.fetch_one('SELECT * FROM budget_reservations')
    assert row['status']=='uncertain' and row['charged_aed']==row['reserved_aed']
    with pytest.raises(ModelUnavailable,match='uncertain charges'):
        complete_with_budget(model,request(case),repository=repository,operation_key='new-attempt')
    assert model.calls==1


def test_usage_above_bound_is_retained_and_blocks_more_calls(repository,prices):
    case=create_case(repository);mandate(repository,case,'1');model=PaidFixture(units=(100000,100))
    with pytest.raises(ModelUnavailable,match='exceeded'):
        complete_with_budget(model,request(case),repository=repository,operation_key='overrun')
    row=repository.database.fetch_one('SELECT * FROM budget_reservations')
    assert row['status']=='overrun' and row['charged_aed']=='0.1001'


def test_research_and_case_tools_compete_for_the_same_budget(repository,prices):
    case=create_case(repository);mandate(repository,case,'1')
    with repository.database.transaction() as conn:
        reserve(conn,case,'draft-in-flight','draft','0.9999')
    model=PaidFixture();flow=ResearchFlow(repository,model,ReplaySearchAdapter([]))
    flow.start(case,{'goal':'Find current suppliers for a fixture request','location':'Abu Dhabi','depth':'standard','request_key':'shared','max_requests':12,'minutes':5})
    assert flow.step(case)['status']=='limit'
    assert model.calls==0


@pytest.mark.parametrize('invalid',[True,1.5,-1,'100'])
def test_research_invalid_model_usage_keeps_the_full_shared_reservation(repository,prices,invalid):
    case=create_case(repository);mandate(repository,case,'2');model=PaidFixture(units=(invalid,50))
    flow=ResearchFlow(repository,model,ReplaySearchAdapter([]))
    flow.start(case,{'goal':'Find current suppliers for a fixture request','location':'Abu Dhabi','depth':'standard','request_key':'invalid-model-usage','max_requests':12,'minutes':5})
    assert flow.step(case)['status']=='failed'
    row=repository.database.fetch_one("SELECT * FROM budget_reservations WHERE kind='research_model'")
    assert row['status']=='uncertain' and row['charged_aed']==row['reserved_aed']
    with pytest.raises(ModelUnavailable,match='uncertain charges'):
        complete_with_budget(model,request(case),repository=repository,operation_key='after-invalid-usage')
    assert model.calls==1


def test_research_valid_reported_model_usage_settles_actual_shared_charge(repository,prices):
    case=create_case(repository);mandate(repository,case,'2');model=PaidFixture()
    flow=ResearchFlow(repository,model,ReplaySearchAdapter([]))
    flow.start(case,{'goal':'Find current suppliers for a fixture request','location':'Abu Dhabi','depth':'standard','request_key':'valid-model-usage','max_requests':12,'minutes':5})
    assert flow.step(case)['status']=='diminishing_returns'
    row=repository.database.fetch_one("SELECT * FROM budget_reservations WHERE kind='research_model'")
    assert row['status']=='settled' and row['charged_aed']=='0.000150'


@pytest.mark.parametrize('invalid',[False,1.5,-1,'1'])
def test_research_invalid_search_credits_cannot_release_shared_budget(repository,prices,invalid):
    class Search:
        def execute(self,kind,**kwargs):
            return {'sources':[],'links':[],'credits':invalid}
    case=create_case(repository);mandate(repository,case,'2')
    model=ReplayModelService({'research_plan':{'action':'search','query':'fixture sourcing supplier','plan':['Search reviewed sources'],'rationale':'Find current fixture suppliers.'}})
    flow=ResearchFlow(repository,model,Search())
    flow.start(case,{'goal':'Find current suppliers for a fixture request','location':'Abu Dhabi','depth':'standard','request_key':'invalid-search-usage','max_requests':12,'minutes':5})
    flow.step(case)
    assert flow.step(case)['status']=='failed'
    row=repository.database.fetch_one("SELECT * FROM budget_reservations WHERE kind='research_search'")
    assert row['status']=='uncertain' and row['charged_aed']==row['reserved_aed']=='1.000000'
    with pytest.raises(ModelUnavailable,match='uncertain charges'):
        complete_with_budget(PaidFixture(),request(case),repository=repository,operation_key='after-invalid-search')


def test_recovery_retains_held_budget_and_reconciliation_requires_case_billing_evidence(client,prices,app_paths):
    case=client.post('/api/demo').json();repo=client.app.state.repository;mandate(repo,case['id'],'1')
    with repo.database.transaction() as conn:
        reservation=reserve(conn,case['id'],'interrupted','draft','0.5')
        conn.execute("UPDATE budget_reservations SET created_at='2000-01-01T00:00:00+00:00' WHERE id=?",(reservation,))
    recover(repo,SandboxMailbox(app_paths['mailbox']))
    row=repo.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?',(reservation,))
    assert row['status']=='uncertain' and row['charged_aed']=='0.5'
    base=f"/api/cases/{case['id']}"
    payload={'actual_aed':'0.1','billing_evidence_id':'missing','note':'Reviewed provider invoice'}
    assert client.post(base+f'/operating-budget/{reservation}/reconcile',json=payload).status_code==409
    repo.add_evidence(case['id'],{'claim_key':'unrelated_fact','claim_type':'supplier_fact','value':'EN 1335','evidence_status':'supported','source_label':'Reviewed product source','passage':'This source describes the product standard, not provider billing.'})
    nonbilling=next(r for r in repo.evidence(case['id']) if r['claim_key']=='unrelated_fact')
    payload['billing_evidence_id']=nonbilling['id']
    assert client.post(base+f'/operating-budget/{reservation}/reconcile',json=payload).status_code==409
    assert repo.get_case_view(case['id'])['operating_budget']['committed_aed']=='0.5'
    source=client.post(base+'/evidence',json={'claim_key':'provider_invoice','claim_type':'billing','value':'0.1 AED','evidence_status':'supported','source_label':'Synthetic invoice','passage':'Final charge for this fixture operation is AED 0.1.'})
    assert source.status_code==201
    evidence=next(r for r in repo.evidence(case['id']) if r['claim_key']=='provider_invoice')
    payload['billing_evidence_id']=evidence['id']
    response=client.post(base+f'/operating-budget/{reservation}/reconcile',json=payload)
    assert response.status_code==200,response.text
    assert response.json()['committed_aed']=='0.1'
    assert repo.database.fetch_one("SELECT id FROM audit_log WHERE event_type='budget_reconciled'")


@pytest.mark.parametrize('value',['-1','NaN','Infinity','not money'])
def test_invalid_case_budget_is_rejected_at_api_boundary(client,value):
    case=client.post('/api/demo').json()
    response=client.put(f"/api/cases/{case['id']}/authority",json={'mandate':{**case['mandate'],'operating_budget':value},'completion':case['completion'],'expected_version':1,'reason':'Fixture invalid budget'})
    assert response.status_code==422


def test_historical_unknown_usage_needs_an_explicit_billing_baseline(client):
    case=client.post('/api/demo').json();repo=client.app.state.repository
    repo.database.execute("INSERT INTO model_calls(id,case_id,provider,model_id,prompt_version,status,created_at) VALUES ('legacy-call',?,'old-provider','old-model','v1','failed','2026-10-01')",(case['id'],))
    assert repo.get_case_view(case['id'])['operating_budget']['legacy_usage_unknown']
    source=repo.add_evidence(case['id'],{'claim_key':'old_invoice','claim_type':'billing','value':'2 AED','evidence_status':'supported','source_label':'Reviewed historical invoice','passage':'All prior case model and research charges total AED 2.'})
    evidence=next(r for r in repo.evidence(case['id']) if r['claim_key']=='old_invoice')
    payload={'actual_aed':'2','billing_evidence_id':evidence['id'],'note':'Reviewed all historical case usage'}
    url=f"/api/cases/{case['id']}/operating-budget/legacy/reconcile"
    repo.add_evidence(case['id'],{'claim_key':'unrelated_fact','claim_type':'supplier_fact','value':'EN 1335','evidence_status':'supported','source_label':'Reviewed product source','passage':'This source describes the product standard, not provider billing.'})
    nonbilling=next(r for r in repo.evidence(case['id']) if r['claim_key']=='unrelated_fact')
    assert client.post(url,json={**payload,'billing_evidence_id':nonbilling['id']}).status_code==409
    result=client.post(url,json=payload)
    assert result.status_code==200,result.text
    assert result.json()['committed_aed']=='2' and not result.json()['legacy_usage_unknown']
    assert client.post(url,json=payload).status_code==409
    assert repo.database.fetch_one("SELECT provider FROM model_calls WHERE id='legacy-call'")['provider']=='old-provider'


@pytest.mark.parametrize('reported', [None, True, 1.5, -1, '100'])
@pytest.mark.parametrize('position', [0, 1])
def test_case_model_unknown_or_invalid_usage_keeps_charge_held(repository, prices, reported, position):
    case=create_case(repository);mandate(repository,case,'2')
    units=[100,50];units[position]=reported
    model=PaidFixture(units=tuple(units))
    response=complete_with_budget(model,request(case),repository=repository,operation_key='unknown-usage')
    assert response.content['reply']=='Fixture reply' and response.cost_aed is None
    row=repository.database.fetch_one('SELECT * FROM budget_reservations WHERE case_id=?',(case,))
    assert row['status']=='uncertain' and row['charged_aed']==row['reserved_aed']
    with pytest.raises(ModelUnavailable,match='uncertain charges'):
        complete_with_budget(model,request(case),repository=repository,operation_key='later-call')
    assert model.calls==1


@pytest.mark.parametrize('units', [(None,50), (100,None)])
def test_research_missing_usage_keeps_charge_held_without_invalid_count_failure(repository, prices, units):
    case=create_case(repository);mandate(repository,case,'2');model=PaidFixture(units=units)
    flow=ResearchFlow(repository,model,ReplaySearchAdapter([]))
    flow.start(case,{'goal':'Find current suppliers for a fixture request','location':'Abu Dhabi',
                    'depth':'standard','request_key':'missing-usage','max_requests':12,'minutes':5})
    result=flow.step(case)
    assert result['status']=='diminishing_returns' and result['usage']['estimated'] is True
    row=repository.database.fetch_one('SELECT * FROM budget_reservations WHERE case_id=?',(case,))
    assert row['status']=='uncertain' and row['charged_aed']==row['reserved_aed']
    with pytest.raises(ModelUnavailable,match='uncertain charges'):
        complete_with_budget(model,request(case),repository=repository,operation_key='later-call')
    assert model.calls==1


@pytest.mark.parametrize('units,exact,rounded', [
    ((1,0), '0.0000005', '0.000001'),
    ((0,0), '0', '0'),
])
def test_case_and_research_preserve_existing_cost_rounding(repository, prices, monkeypatch, units, exact, rounded):
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','0.5')
    case=create_case(repository);mandate(repository,case,'2')
    response=complete_with_budget(PaidFixture(units=units),request(case),
                                  repository=repository,operation_key='exact-cost')
    row=repository.database.fetch_one('SELECT * FROM budget_reservations WHERE case_id=?',(case,))
    assert row['status']=='settled' and Decimal(row['charged_aed'])==Decimal(exact)
    assert Decimal(response.cost_aed)==Decimal(exact)

    research_case=create_case(repository);mandate(repository,research_case,'2')
    flow=ResearchFlow(repository,PaidFixture(units=units),ReplaySearchAdapter([]))
    flow.start(research_case,{'goal':'Find current suppliers for a fixture request','location':'Abu Dhabi',
                             'depth':'standard','request_key':'rounded-cost','max_requests':12,'minutes':5})
    assert flow.step(research_case)['status']=='diminishing_returns'
    row=repository.database.fetch_one('SELECT * FROM budget_reservations WHERE case_id=?',(research_case,))
    assert row['status']=='settled' and Decimal(row['charged_aed'])==Decimal(rounded)
