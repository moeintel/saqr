"""Offline finite coordination through native admission, writes and intervention records."""
import json
from types import SimpleNamespace

import pytest

from saqr.storage.database import read_json, json_text
from saqr.storage.working_brief import WorkingBrief
from saqr.model_service.service import ModelResponse
from saqr.workflows.goal_runner import GoalRunner
from saqr.workflows import coordination_acc
from saqr.workflows.lead_decision import HOLD_REASON
from test_delegation_accounting import setup, parent
from test_lead_decisions import LeadReplay


def confirm_quantity(repo, view, actor):
    case = view['id']; service = WorkingBrief(repo)
    statement=service.statement(case,dict(request_key='numeric-buyer-wording',expected_draft_version=1,message='Quantity 2 units.'),actor)
    service.patch(case, dict(request_key='quantity',expected_draft_version=service.projection(case)['draft_version'],
        facts=[dict(key='quantity',label='Quantity',role='supplier_requirement',value=2,
                    origin='buyer_statement',sources=[dict(kind='statement',id=statement['statement_id'],passage='Quantity 2 units.')],
                    requirement=dict(key='quantity',label='Quantity',value=2,mandatory=True,operator='gte',value_type='number',unit='units'))],questions=[]),actor)
    state=service.projection(case)
    command=dict(request_key='confirm-proposal',expected_draft_version=state['draft_version'],
        expected_confirmed_requirement_version=None,expected_native_requirement_version=view['active_requirement_version'],selected_fact_ids=[state['facts'][0]['id']])
    decision=service.propose_confirmation(case,command,actor)
    confirm={**command,**decision,'request_key':'confirm-quantity','expected_decision_version':decision['decision_version'],'correction_note':'Buyer confirmed these exact constraints'}
    confirm.pop('parameters_digest');confirm.pop('decision_version')
    service.confirm(case,confirm,actor)
    return repo.add_supplier(case,name='Authored supplier',website=None)


class ExecuteReplay(LeadReplay):
    def complete(self,request):
        self.requests.append(request)
        context=json.loads(request.prompt.rsplit('\n',1)[1])
        assert context['confirmed_buyer_constraints'][0]['value']==2
        if self.mutate:self.mutate()
        return ModelResponse({'kind':'execute','basis':request.response_schema['properties']['basis']['const'],
            'option_id':next(option['option_id'] for option in context['options'] if option['description'].startswith('Check current supplier evidence')),'claims':[],'buyer_question':None,'reason':HOLD_REASON},'development_replay','fixture','1',1)


def test_native_qualification_charges_once_and_retains_independent_evidence_gates(client):
    model=ExecuteReplay();client.app.state.flow.model=model
    repo,view,actor,_,_=setup(client,max_work_items=2)
    supplier=confirm_quantity(repo,view,actor)
    runner=GoalRunner(client.app.state.flow)
    outcome=runner.advance(view['id'])
    assert outcome['status']=='queued',outcome
    assert repo.require_supplier(view['id'],supplier)['qualification_checked_at']
    checks=repo.get_case_view(view['id'])['qualifications']
    assert checks[0]['gates'][0]['status']=='unknown' # A model choice grants no evidence.
    assert parent(repo,view['id'])['work_items_used']==1
    actions=repo.database.fetch_all("SELECT * FROM actions WHERE action_type='qualify_supplier'")
    assert len(actions)==1 and actions[0]['status']=='completed'
    assert len(model.requests)==1
    assert repo.database.fetch_all('SELECT * FROM interventions WHERE case_id=?',(view['id'],))


def test_pause_during_selected_work_prevents_native_publication_without_refund(client,monkeypatch):
    model=ExecuteReplay();client.app.state.flow.model=model
    repo,view,actor,_,_=setup(client,max_work_items=2)
    supplier=confirm_quantity(repo,view,actor)
    runner=GoalRunner(client.app.state.flow);native=runner._execute_goal_option
    def pause(case,option,**kwargs):
        repo.database.execute("UPDATE working_briefs SET control_state='paused',control_version=control_version+1 WHERE case_id=?",(case,))
        return native(case,option,**kwargs)
    monkeypatch.setattr(runner,'_execute_goal_option',pause)
    outcome=runner.advance(view['id'])
    assert outcome['status']=='paused',outcome
    assert repo.require_supplier(view['id'],supplier)['qualification_checked_at'] is None
    assert parent(repo,view['id'])['work_items_used']==1
    assert len(model.requests)==1


@pytest.mark.parametrize('response,expected',[('continue','completed'),('reconstruct_context','completed'),('revise_action','completed'),('retrieve_re_ground','held'),('clarify','held'),('escalate','held'),('stop','held')])
def test_seven_acc_routes_record_the_actual_intervention(client,monkeypatch,response,expected):
    repo,view,actor,_,_=setup(client,max_work_items=2)
    confirm_quantity(repo,view,actor)
    runner=GoalRunner(client.app.state.flow);option=next(iter(runner._lead_packet(view['id'],actor)['bound'].values()))
    calls=[]
    def inspect(*args):
        choice='continue' if calls and response=='reconstruct_context' else response
        calls.append(choice)
        return {'flags':[],'acceptable':choice=='continue'},{'response':choice,'reason':'Authored routing challenge'},{'eligible':True,'blockers':[]}
    monkeypatch.setattr(coordination_acc,'inspect',inspect)
    result=coordination_acc.intervene(runner,view['id'],actor,option)
    assert result['status']==expected
    assert len(calls)==(2 if response=='reconstruct_context' else 1)
    row=repo.database.fetch_one('SELECT * FROM interventions WHERE case_id=? ORDER BY rowid DESC',(view['id'],))
    assert row['response']==response
    assert read_json(row['result_json'])['status']==expected
    assert parent(repo,view['id'])['work_items_used']==0


def test_native_qualification_to_comparison_continues_without_another_model_decision(client):
    model=ExecuteReplay();client.app.state.flow.model=model
    repo,view,actor,_,_=setup(client,max_work_items=2,actions=['qualify_supplier','compare_offers'])
    case=view['id']
    repo.revise_authority(case,{'allowed_actions':['compare_offers'],'purchase_authority':False},
                          {'minimum_comparable_quotes':1},'Synthetic buyer comparison scope',view['active_authority_version'])
    supplier=confirm_quantity(repo,view,actor)
    # A retained incomplete offer may be compared, but cannot become a ready result.
    from saqr.controls.operations import acting_as
    with acting_as(actor):
        repo.add_quotation(case,{'supplier_id':supplier,'currency':'AED','unit_price':'100','quantity':'2'})
    runner=GoalRunner(client.app.state.flow)
    first=runner.advance(case)
    assert first['status']=='queued',first
    assert parent(repo,case)['work_items_used']==1
    assert len(model.requests)==1
    second=runner.advance(case)
    assert second['status']=='queued',second
    package=repo.get_case_view(case)['latest_decision_package']
    assert package and package['status']!='ready'
    assert parent(repo,case)['work_items_used']==2
    assert parent(repo,case)['decisions_used']==1 and len(model.requests)==1
    actions=repo.database.fetch_all("SELECT action_type,status FROM actions WHERE case_id=? AND action_type IN ('qualify_supplier','compare_offers') ORDER BY rowid",(case,))
    assert [a['action_type'] for a in actions]==['qualify_supplier','compare_offers']
    assert actions[0]['status']=='completed' and actions[1]['status']=='partial'
    assert runner.advance(case)['status']=='needs_buyer'
    assert parent(repo,case)['work_items_used']==2 and len(model.requests)==1
