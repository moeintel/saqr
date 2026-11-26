from test_market_research_loop import fixture_assessment
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest

from conftest import create_case
from saqr.controls.budget import reserve, settle, budget_view
from saqr.integrations.mailbox.sandbox import SandboxMailbox
from saqr.integrations.search.replay import ReplaySearchAdapter
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import ModelRequest, ModelResponse, ModelUnavailable, ReplayModelService, accounted_model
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
        if request.task=='research_plan':
            context=__import__('json').loads(request.prompt.split('\n',1)[1]);content=fixture_assessment(content,context)
        return ModelResponse(content, 'openai_compatible', self.model_id, '1', 1, *self.units,finish_reason='stop')


def mandate(repository, case, budget):
    data = repository.require_case(case)['mandate']
    repository.database.execute('UPDATE cases SET mandate_json=? WHERE id=?', (json_text({**data,'operating_budget':budget}),case))


def request(case):
    return ModelRequest(task='agent_conversation',agent='brief',prompt='Fixture only',response_schema={},case_id=case,max_output_tokens=100)


@pytest.fixture
def prices(monkeypatch):
    for key in ['SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION']:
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
    response=accounted_model(model, repository).complete(request(case), operation_key='turn-1')
    assert response.cost_aed=='0.00015'
    row=repository.database.fetch_one('SELECT * FROM budget_reservations')
    assert row['status']=='settled' and row['charged_aed']=='0.00015'
    with pytest.raises(ModelUnavailable,match='already reserved'):
        accounted_model(model, repository).complete(request(case), operation_key='turn-1')
    assert model.calls==1


@pytest.mark.parametrize('budget',['0','0.0001'])
def test_configured_model_cannot_call_when_case_allowance_is_insufficient(repository,prices,budget):
    case=create_case(repository);mandate(repository,case,budget);model=PaidFixture()
    with pytest.raises(ModelUnavailable,match='operating budget'):
        accounted_model(model, repository).complete(request(case), operation_key='turn-1')
    assert model.calls==0
    assert repository.database.fetch_all('SELECT * FROM budget_reservations')==[]


def test_uncertain_provider_charge_blocks_further_paid_work(repository,prices):
    case=create_case(repository);mandate(repository,case,'1');model=PaidFixture(fails=True)
    with pytest.raises(ModelUnavailable,match='Connection lost'):
        accounted_model(model, repository).complete(request(case), operation_key='lost')
    row=repository.database.fetch_one('SELECT * FROM budget_reservations')
    assert row['status']=='uncertain' and row['charged_aed']==row['reserved_aed']
    with pytest.raises(ModelUnavailable,match='uncertain charges'):
        accounted_model(model, repository).complete(request(case), operation_key='new-attempt')
    assert model.calls==1


def test_usage_above_bound_is_retained_and_blocks_more_calls(repository,prices):
    case=create_case(repository);mandate(repository,case,'1');model=PaidFixture(units=(100000,100))
    with pytest.raises(ModelUnavailable,match='exceeded'):
        accounted_model(model, repository).complete(request(case), operation_key='overrun')
    row=repository.database.fetch_one('SELECT * FROM budget_reservations')
    assert row['status']=='overrun' and row['charged_aed']=='0.1001'


def test_research_and_case_tools_compete_for_the_same_budget(repository,prices):
    case=create_case(repository);mandate(repository,case,'1')
    with repository.database.transaction() as conn:
        reserve(conn,case,'draft-in-flight','draft','0.9999')
    model=PaidFixture();flow=ResearchFlow(repository,model,ReplaySearchAdapter([]))
    flow.start(case,{'goal':'Find current suppliers for a fixture request','location':'Abu Dhabi','depth':'standard','request_key':'shared','max_requests':12,'minutes':5})
    flow.step(case) # required zero-model local retrieval
    assert flow.step(case)['status']=='limit'
    assert model.calls==0


@pytest.mark.parametrize('invalid',[True,1.5,-1,'100'])
def test_research_invalid_model_usage_keeps_the_full_shared_reservation(repository,prices,invalid):
    case=create_case(repository);mandate(repository,case,'2');model=PaidFixture(units=(invalid,50))
    flow=ResearchFlow(repository,model,ReplaySearchAdapter([]))
    flow.start(case,{'goal':'Find current suppliers for a fixture request','location':'Abu Dhabi','depth':'standard','request_key':'invalid-model-usage','max_requests':12,'minutes':5})
    flow.step(case) # required zero-model local retrieval
    assert flow.step(case)['status']=='failed'
    row=repository.database.fetch_one("SELECT * FROM budget_reservations WHERE kind='research_model'")
    assert row['status']=='uncertain' and row['charged_aed']==row['reserved_aed']
    with pytest.raises(ModelUnavailable,match='uncertain charges'):
        accounted_model(model, repository).complete(request(case), operation_key='after-invalid-usage')
    assert model.calls==1


def test_research_valid_reported_model_usage_settles_actual_shared_charge(repository,prices):
    case=create_case(repository);mandate(repository,case,'2');model=PaidFixture()
    flow=ResearchFlow(repository,model,ReplaySearchAdapter([]))
    flow.start(case,{'goal':'Find current suppliers for a fixture request','location':'Abu Dhabi','depth':'standard','request_key':'valid-model-usage','max_requests':12,'minutes':5})
    flow.step(case) # required zero-model local retrieval
    assert flow.step(case)['status']=='diminishing_returns'
    row=repository.database.fetch_one("SELECT * FROM budget_reservations WHERE kind='research_model'")
    assert row['status']=='settled' and row['charged_aed']=='0.000150'


def test_retired_or_unknown_discovery_adapter_is_rejected_before_dispatch(repository,prices):
    class Search:
        def execute(self,*args,**kwargs):pytest.fail('Unknown discovery must not dispatch')
    with pytest.raises(ValueError,match='Unsupported discovery adapter'):
        ResearchFlow(repository,ReplayModelService({}),Search())
    assert not repository.database.fetch_all("SELECT * FROM budget_reservations WHERE kind='research_search'")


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
    repo.database.execute("INSERT INTO model_calls(id,case_id,provider,model_id,prompt_version,status,created_at,role_contract_version) VALUES ('legacy-call',?,'old-provider','old-model','v1','failed','2026-10-01',2)",(case['id'],))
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
    response=accounted_model(model, repository).complete(request(case), operation_key='unknown-usage')
    assert response.content['reply']=='Fixture reply' and response.cost_aed is None
    row=repository.database.fetch_one('SELECT * FROM budget_reservations WHERE case_id=?',(case,))
    assert row['status']=='uncertain' and row['charged_aed']==row['reserved_aed']
    with pytest.raises(ModelUnavailable,match='uncertain charges'):
        accounted_model(model, repository).complete(request(case), operation_key='later-call')
    assert model.calls==1


@pytest.mark.parametrize('units', [(None,50), (100,None)])
def test_research_missing_usage_keeps_charge_held_without_invalid_count_failure(repository, prices, units):
    case=create_case(repository);mandate(repository,case,'2');model=PaidFixture(units=units)
    flow=ResearchFlow(repository,model,ReplaySearchAdapter([]))
    flow.start(case,{'goal':'Find current suppliers for a fixture request','location':'Abu Dhabi',
                    'depth':'standard','request_key':'missing-usage','max_requests':12,'minutes':5})
    flow.step(case) # required zero-model local retrieval
    result=flow.step(case)
    assert result['status']=='diminishing_returns' and result['usage']['estimated'] is True
    row=repository.database.fetch_one("SELECT * FROM budget_reservations WHERE case_id=? AND kind='research_model'",(case,))
    assert row['status']=='uncertain' and row['charged_aed']==row['reserved_aed']
    with pytest.raises(ModelUnavailable,match='uncertain charges'):
        accounted_model(model, repository).complete(request(case), operation_key='later-call')
    assert model.calls==1


@pytest.mark.parametrize('units,exact,rounded', [
    ((1,0), '0.0000005', '0.000001'),
    ((0,0), '0', '0'),
])
def test_case_and_research_preserve_existing_cost_rounding(repository, prices, monkeypatch, units, exact, rounded):
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','0.5')
    case=create_case(repository);mandate(repository,case,'2')
    response=accounted_model(PaidFixture(units=units), repository).complete(request(case), operation_key='exact-cost')
    row=repository.database.fetch_one('SELECT * FROM budget_reservations WHERE case_id=?',(case,))
    assert row['status']=='settled' and Decimal(row['charged_aed'])==Decimal(exact)
    assert Decimal(response.cost_aed)==Decimal(exact)

    research_case=create_case(repository);mandate(repository,research_case,'2')
    flow=ResearchFlow(repository,PaidFixture(units=units),ReplaySearchAdapter([]))
    flow.start(research_case,{'goal':'Find current suppliers for a fixture request','location':'Abu Dhabi',
                             'depth':'standard','request_key':'rounded-cost','max_requests':12,'minutes':5})
    flow.step(research_case) # required zero-model local retrieval
    assert flow.step(research_case)['status']=='diminishing_returns'
    row=repository.database.fetch_one("SELECT * FROM budget_reservations WHERE case_id=? AND kind='research_model'",(research_case,))
    assert row['status']=='settled' and Decimal(row['charged_aed'])==Decimal(rounded)


@pytest.mark.parametrize('precision',[6,28,50])
def test_operating_cost_uses_exact_local_policy_and_independent_fraction_oracle(precision):
    from decimal import localcontext,ROUND_DOWN
    from fractions import Fraction
    from saqr.controls.budget import model_charge,collection_charge,research_charge
    a='0.33333333333333333333333333333333333334'
    with localcontext() as context:
        context.prec=precision;context.rounding=ROUND_DOWN
        result=model_charge(a,'0',3,0)
        assert Fraction(result)==Fraction(a)*3/1000000
        assert research_charge('0',a,'0',0,3,0)==Decimal('0.000002')
        assert Fraction(collection_charge('0','1',0,1))==Fraction(1,1048576)
        assert model_charge('1e-400','0',1,0)==Decimal('1e-406')
        assert research_charge('0','1e-400','0',0,1,0)==Decimal('0.000001')


@pytest.mark.parametrize('value',[1,1.0,True,None,{},[], 'NaN','Infinity','١.٢','1e1000001','1e-1000001','1'*513,'0'*4096+'1'])
def test_new_operating_inputs_require_bounded_exact_ascii_strings(value):
    from saqr.controls.budget import operating_amount,OperatingAccountingError
    with pytest.raises(OperatingAccountingError):operating_amount(value)


def test_operation_resources_have_positive_controls_and_no_tiny_floor():
    from saqr.controls.budget import operating_amount,exact_sum,exact_difference,model_charge,OperatingAccountingError
    assert operating_amount('1e-400')==Decimal('1e-400')
    assert operating_amount('-0E-999999')==0
    assert operating_amount('0'*4095+'1')==1
    assert model_charge('0.'+'1'*512,'0',1,0)==Decimal('0.'+'0'*6+'1'*512)
    assert exact_difference('1','1e-406')==Decimal('0.'+'9'*406)
    with pytest.raises(OperatingAccountingError):exact_difference('1','1e-606')
    with pytest.raises(OperatingAccountingError):exact_sum(['1e200','1e-400'])


def test_exact_full_budget_does_not_admit_rounded_excess(repository):
    from fractions import Fraction
    case=create_case(repository);mandate(repository,case,'1000000000000')
    values=['999999999999.9999999999980000','0.00000000000100004']
    for number,value in enumerate(values):
        with repository.database.transaction() as connection:
            ident=reserve(connection,case,'exact-ledger-'+str(number),'offline',value)
            settle(connection,ident,value)
    with repository.database.transaction() as connection:
        before=budget_view(connection,case)
        assert Fraction(before['remaining_aed'])==Fraction('1e12')-sum(map(Fraction,values))==Fraction('9.9996e-13')
        with pytest.raises(ValueError):reserve(connection,case,'excess','offline','1e-12')
        assert budget_view(connection,case)==before


def test_numeric_historical_budget_is_readable_but_cannot_fund_new_work(repository):
    case=create_case(repository);mandate(repository,case,1.25)
    with repository.database.transaction() as connection:
        result=budget_view(connection,case)
        assert result['accounting_status']=='unsupported'
        assert result['committed_aed'] is None and result['remaining_aed'] is None
        with pytest.raises(ValueError):reserve(connection,case,'unsafe','offline','0.1')
    assert repository.require_case(case)['mandate']['operating_budget']==1.25


def test_original_policy_and_rates_settle_once_and_overrun_does_not_grant_spend(repository):
    from saqr.controls.budget import policy_binding
    case=create_case(repository);mandate(repository,case,'10')
    original=policy_binding(['1','2'])
    with repository.database.transaction() as connection:
        ident=reserve(connection,case,'original-rates','model','0.5',binding=original)
        assert settle(connection,ident,'1000000000001',binding=original)=='overrun'
        stored=dict(connection.execute('SELECT * FROM budget_reservations WHERE id=?',(ident,)).fetchone())
        assert stored['charged_aed']=='1000000000001'
        settle(connection,ident,'0',binding=original)
        assert dict(connection.execute('SELECT * FROM budget_reservations WHERE id=?',(ident,)).fetchone())==stored
        with pytest.raises(ValueError):reserve(connection,case,'blocked-after-overrun','model','0.1',binding=original)
        assert budget_view(connection,case)['remaining_aed']=='0'


@pytest.mark.parametrize('failure',['rates','policy','missing','precision'])
def test_unsupported_settlement_keeps_original_reservation_and_raw_proof(repository,failure):
    from saqr.controls.budget import policy_binding
    from saqr.storage.database import read_json
    case=create_case(repository);mandate(repository,case,'10');original=policy_binding(['1','2'])
    with repository.database.transaction() as connection:
        ident=reserve(connection,case,'bound-'+failure,'model','0.5',binding=original)
        supplied=original;actual='0.1'
        if failure=='rates':supplied=policy_binding(['2','2'])
        if failure=='policy':supplied={**original,'contract':'0'*64}
        if failure=='missing':connection.execute("DELETE FROM audit_log WHERE event_type='operating_cost_policy_bound'")
        if failure=='precision':actual='1e-1000129'
        settle(connection,ident,actual,binding=supplied)
        held=dict(connection.execute('SELECT * FROM budget_reservations WHERE id=?',(ident,)).fetchone())
        assert held['status']=='uncertain' and held['charged_aed']=='0.5'
        audit=read_json(connection.execute("SELECT detail_json FROM audit_log WHERE event_type='operating_accounting_held'").fetchone()[0])
        assert audit['actual_aed']==actual and audit['error']
        assert budget_view(connection,case)['accounting_status']=='unsupported'
        assert budget_view(connection,case)['remaining_aed'] is None
        with pytest.raises(ValueError):reserve(connection,case,'no-new-work','model','0.1',binding=original)
        settle(connection,ident,'0',binding=original)
        assert dict(connection.execute('SELECT * FROM budget_reservations WHERE id=?',(ident,)).fetchone())==held
    reopened=CaseRepository(Database(repository.database.path))
    with reopened.database.read_snapshot() as connection:
        assert budget_view(connection,case)['needs_reconciliation']
    assert not repository.database.fetch_all('SELECT * FROM model_calls')


def test_historical_configuration_type_is_retained_but_not_new_authority():
    from saqr.contracts.supplier_index import IndexControl
    original={'maintenance_budget_aed':'1','request_cost_aed':0.125,'mib_cost_aed':'1e-400'}
    with pytest.raises(ValueError):IndexControl.model_validate(original)
    historical=IndexControl.model_validate(original,context={'historical_read':True})
    assert historical.window_requests==1000
    raw=historical.model_dump(mode='json')
    assert raw['request_cost_aed']==0.125 and type(raw['request_cost_aed']) is float
    assert raw['mib_cost_aed']=='1e-400'
    with pytest.raises(ValueError):historical.require_operating_prices()
    supported=IndexControl.model_validate({**original,'request_cost_aed':'0.125'})
    supported.require_operating_prices()
    assert supported.mib_cost_aed==Decimal('1e-400')
    with pytest.raises(ValueError):IndexControl.model_validate({**original,'historical_read':True})


def test_current_price_changes_do_not_reprice_a_dispatched_model(repository,prices,monkeypatch):
    case=create_case(repository);mandate(repository,case,'1')
    provider=PaidFixture();complete=provider.complete
    def response(request):
        monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','100')
        monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','100')
        return complete(request)
    provider.complete=response
    result=accounted_model(provider,repository).complete(request(case),operation_key='pinned-price')
    assert Decimal(result.cost_aed)==Decimal('0.00015')
    row=repository.database.fetch_one('SELECT * FROM budget_reservations')
    assert row['status']=='settled' and Decimal(row['charged_aed'])==Decimal('0.00015')
    assert provider.calls==1


@pytest.mark.parametrize('finish',[None,'tool_calls'])
def test_nonterminal_response_keeps_held_cost_and_positive_terminal_control(repository,prices,finish):
    from dataclasses import replace
    case=create_case(repository);mandate(repository,case,'1')
    provider=PaidFixture();complete=provider.complete
    provider.complete=lambda req:replace(complete(req),finish_reason=finish)
    result=accounted_model(provider,repository).complete(request(case),operation_key='nonterminal')
    assert result.cost_aed is None
    assert repository.database.fetch_one('SELECT status FROM budget_reservations')['status']=='uncertain'
    other_case=create_case(repository);mandate(repository,other_case,'1')
    positive=accounted_model(PaidFixture(),repository).complete(request(other_case),operation_key='terminal')
    assert positive.cost_aed is not None


def test_reviewed_billing_reconciliation_rejects_expired_and_numeric_evidence(repository):
    from saqr.controls.budget import reconcile
    case=create_case(repository);mandate(repository,case,'1')
    with repository.database.transaction() as connection:
        ident=reserve(connection,case,'unknown-bill','model','0.5')
        settle(connection,ident,None)
    source=repository.add_evidence(case,{'claim_key':'bill','claim_type':'billing','value':0.1,
        'source_label':'Fictional invoice','passage':'Final charge AED 0.1.','evidence_status':'supported'})
    before=repository.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?',(ident,))
    with pytest.raises(ValueError):reconcile(repository,case,ident,'0.1',source,'Reviewed fixture')
    repository.database.execute("UPDATE evidence SET value_json=?,valid_until='2000-01-01' WHERE id=?",(json_text('0.1 AED'),source))
    with pytest.raises(ValueError):reconcile(repository,case,ident,'0.1',source,'Reviewed fixture')
    assert repository.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?',(ident,))==before
    repository.database.execute('UPDATE evidence SET valid_until=NULL WHERE id=?',(source,))
    reconcile(repository,case,ident,'0.1',source,'Reviewed fixture')
    assert repository.database.fetch_one('SELECT status,charged_aed FROM budget_reservations WHERE id=?',(ident,))=={'status':'settled','charged_aed':'0.1'}


def test_ascii_padding_and_normalized_operands_use_the_approved_resources():
    from saqr.controls.budget import operating_amount,exact_sum,exact_multiply,model_charge
    for text in ['\u00a01','1\u3000','１.０']:
        with pytest.raises(ValueError):operating_amount(text)
    padded='1.'+'0'*4094
    assert len(padded)==4096
    assert exact_sum([padded,'1'])==2
    assert exact_multiply(padded,2)==2
    assert model_charge(padded,'0',1,0)==Decimal('0.000001')
    assert model_charge('1e-1000000','0',1,0)==Decimal('1e-1000006')
    assert model_charge('1e1000000','0',1,0)==Decimal('1e999994')


def test_live_case_measurements_preserve_full_values_under_low_ambient_precision(repository):
    from decimal import localcontext
    from fractions import Fraction
    from pathlib import Path
    from saqr.storage.case_measurements import case_measurements
    assert Path(case_measurements.__code__.co_filename).resolve()==Path(__file__).resolve().parents[2]/'backend/src/saqr/storage/case_measurements.py'
    case=create_case(repository);mandate(repository,case,'10')
    values=['1.23456789012345678901234567890123456789','0.12345678901234567890123456789012345678']
    for n,value in enumerate(values):
        with repository.database.transaction() as con:
            ident=reserve(con,case,'live-measurement-'+str(n),'offline',value)
            settle(con,ident,value)
    for precision in [6,28,50]:
        with localcontext() as ctx:
            ctx.prec=precision
            measured=case_measurements(repository,case)
            assert Fraction(measured['settled_aed'])==sum(map(Fraction,values))
            assert measured['held_aed']=='0' and measured['full_cost_aed'] is None


def test_financial_reservation_requires_the_original_native_transaction(repository):
    import sqlite3
    case=create_case(repository)
    connection=sqlite3.connect(repository.database.path,isolation_level=None)
    try:
        with pytest.raises(ValueError):reserve(connection,case,'no-transaction','model','0')
        assert not repository.database.fetch_all('SELECT * FROM budget_reservations')
    finally:connection.close()


def test_invalid_postdispatch_body_retains_observed_bytes_and_original_reservation(repository,monkeypatch):
    from test_automatic_supplier_discovery import automatic
    from saqr.storage.database import read_json
    flow,fixture,job,config=automatic(repository,monkeypatch)
    def oversized(payload):return {'status':200,'headers':{},'body':b'x'*(payload['max_bytes']+1)}
    flow.collection_fetch=oversized
    done=flow.step(job['id'])
    row=repository.database.fetch_one('SELECT * FROM index_requests WHERE job_id=?',(job['id'],))
    original=read_json(row['reserved_json']);observed=read_json(row['charged_json'])
    assert row['status']=='uncertain' and not row['usage_known']
    assert observed['observed_bytes']==original['bytes']+1
    assert original['operating_policy']['policy']=='operating-aed-exact-v1'
    assert done['usage']['reserved_bytes']==original['bytes']
    # An ordinary complete response remains a supported positive control.
    other=flow.start({**job['input'],'request_key':'supported-response'},actor='other-test')
    flow.collection_fetch=fixture
    flow.step(other['id'])
    complete=repository.database.fetch_one("SELECT * FROM index_requests WHERE job_id=?",(other['id'],))
    assert complete['status']=='received' and complete['usage_known']


@pytest.mark.parametrize('tamper',['action','lease','state_rates','binding'])
def test_research_native_origin_requires_original_active_authority(repository,prices,tamper):
    from saqr.storage.database import read_json
    case=create_case(repository);mandate(repository,case,'2')
    provider=PaidFixture();flow=ResearchFlow(repository,provider,ReplaySearchAdapter([]))
    flow.start(case,{'goal':'Find current suppliers for an offline integrity check','location':'Abu Dhabi',
        'request_key':'origin-'+tamper,'max_requests':12,'minutes':5,'depth':'standard'})
    flow.step(case)
    gateway=flow.model;original=gateway.complete
    def changed(req,**kwargs):
        with repository.database.transaction() as con:
            if tamper=='action':con.execute("UPDATE research_actions SET status='failed' WHERE id=?",(kwargs['operation_key'],))
            elif tamper=='lease':con.execute("UPDATE market_research SET lease_until='2000-01-01' WHERE case_id=?",(case,))
            elif tamper=='state_rates':
                state=read_json(con.execute('SELECT state_json FROM market_research WHERE case_id=?',(case,)).fetchone()[0]);state['price_rates']=['0','2','2']
                con.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),case))
            else:con.execute("DELETE FROM audit_log WHERE event_type='operating_cost_policy_bound' AND case_id=?",(case,))
        return original(req,**kwargs)
    gateway.complete=changed
    result=flow.step(case)
    assert provider.calls==0
    assert result['status'] not in {'completed','running'}
    # No fabricated provider receipt is a substitute for a valid native origin.
    assert not repository.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(case,))


def test_prototype_freezes_prices_and_old_policy_history_cannot_rearm(tmp_path,monkeypatch):
    from test_prototype_transport import configured
    from saqr.controls.operations import acting_as
    from saqr.prototype import PrototypeAllowance
    from fractions import Fraction
    app,manifest,sent=configured(tmp_path,monkeypatch)
    repo=app.state.repository;case=manifest['cases']['outreach'];gateway=app.state.flow.model
    complete=gateway._provider.complete
    def changed(req):
        monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','100')
        monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','100')
        return complete(req)
    gateway._provider.complete=changed
    with app.state.prototype.validation_scope(),acting_as(manifest['actor']):
        gateway.complete(ModelRequest('rfq','Constructed RFQ',{},case_id=case,agent='outreach'),operation_key='frozen-prototype')
    state=app.state.prototype.snapshot();assert Fraction(state['charged_aed'])==Fraction(55,1000000)
    native=repo.database.fetch_one('SELECT charged_aed,status FROM budget_reservations')
    assert native['status']=='settled' and Fraction(native['charged_aed'])==Fraction(55,1000000)
    assert len(sent)==1
    attempts=repo.database.fetch_all('SELECT * FROM prototype_attempts')
    repo.database.execute("DELETE FROM prototype_inputs WHERE case_id='@operating_cost_policy'")
    reopened=PrototypeAllowance(repo);assert reopened.snapshot()['accounting_status']=='unsupported'
    assert reopened.snapshot()['charged_aed'] is None
    with pytest.raises(Exception):reopened.arm_once()
    assert repo.database.fetch_all('SELECT * FROM prototype_attempts')==attempts
    assert len(sent)==1


def test_only_received_declared_brief_function_frames_are_terminal(repository):
    from saqr.model_service.service import terminal_model_usage
    provider=OpenAICompatibleProvider(base_url='https://offline.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    model=accounted_model(provider,repository)
    legacy=ModelRequest('intake','Offline registered function',{},agent='brief',prompt_version='goal-first-brief-v14')
    frame={'finish_reason':'tool_calls'}
    assert terminal_model_usage(model,legacy,frame,received=True)
    assert not terminal_model_usage(model,legacy,frame,received=False)
    generic=ModelRequest('agent_conversation','Offline advisory',{},agent='brief')
    assert not terminal_model_usage(model,generic,frame,received=True)
    assert not terminal_model_usage(model,legacy,{'finish_reason':None},received=True)
