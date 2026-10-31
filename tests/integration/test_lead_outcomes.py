"""Lead sees native results without disclosing private evidence or stale verdicts."""
import json
from test_delegation_accounting import setup
from test_coordination_execution import confirm_quantity
from saqr.workflows.goal_runner import GoalRunner
from saqr.controls.operations import acting_as

def qualify(flow, case, actor):
    with acting_as(actor):
        return flow.qualify_case(case)


def test_qualification_unknown_reaches_lead_after_options_are_consumed(client):
    repo, view, actor, _, _ = setup(client)
    confirm_quantity(repo, view, actor)
    qualify(client.app.state.flow, view['id'], actor)
    prepared = GoalRunner(client.app.state.flow)._lead_packet(view['id'], actor)
    outcomes = prepared['context']['native_outcomes']
    assert outcomes['qualifications'][0]['status'] == 'unknown'
    assert outcomes['qualifications'][0]['conditions'] == [{'key': 'quantity', 'status': 'unknown'}]
    assert 'Authored supplier' not in json.dumps(outcomes)
    assert 'native_outcomes' in prepared['sources']


def test_private_support_withholds_outcome_lane_and_changes_basis(client):
    repo, view, actor, _, _ = setup(client)
    supplier = confirm_quantity(repo, view, actor)
    flow = client.app.state.flow
    qualify(flow, view['id'], actor)
    runner = GoalRunner(flow)
    before = runner._lead_packet(view['id'], actor)
    repo.add_evidence(view['id'], {'supplier_id': supplier, 'claim_key': 'quantity',
        'claim_type': 'capability', 'value': 2, 'evidence_status': 'supported',
        'source_label': 'PRIVATE-SENTINEL', 'passage': 'PRIVATE-SENTINEL',
        'scope': 'qualification', 'confidentiality': 'private'})
    qualify(flow, view['id'], actor)
    after = runner._lead_packet(view['id'], actor)
    assert after['context']['native_outcomes'] == {
        'visibility': 'retained_locally', 'qualifications': [], 'comparison': None}
    assert 'PRIVATE-SENTINEL' not in json.dumps(after['context'])
    assert before['basis'] != after['basis']


def test_source_changes_make_native_result_need_recheck(client):
    repo, view, actor, _, _ = setup(client)
    supplier = confirm_quantity(repo, view, actor)
    qualify(client.app.state.flow, view['id'], actor)
    repo.add_evidence(view['id'], {'supplier_id': supplier, 'claim_key': 'quantity',
        'claim_type': 'capability', 'value': 2, 'evidence_status': 'supplier_stated',
        'source_label': 'Synthetic reply', 'passage': 'Two units available.',
        'scope': 'qualification', 'confidentiality': 'case'})
    result = GoalRunner(client.app.state.flow)._lead_packet(view['id'], actor)['context']['native_outcomes']
    assert result['qualifications'][0]['status'] == 'needs_recheck'
    assert result['qualifications'][0]['conditions'] == []


def test_outreach_choice_links_to_its_native_supplier_result_but_private_lane_stays_unlinked(client):
    from saqr.model_service.service import ReplayModelService
    client.app.state.flow.model = ReplayModelService({})
    repo, view, actor, _, _ = setup(client, actions=['qualify_supplier','draft_outreach'])
    case = view['id']
    repo.revise_authority(case, {'allowed_actions':['draft_rfq'], 'purchase_authority':False},
                          view['completion'], 'Synthetic unsent drafting scope', view['active_authority_version'])
    supplier = confirm_quantity(repo, view, actor)
    qualify(client.app.state.flow, case, actor)
    runner = GoalRunner(client.app.state.flow)
    prepared = runner._lead_packet(case, actor)
    option = next(o for o in prepared['context']['options'] if 'unsent quotation' in o['description'])
    outcome = prepared['context']['native_outcomes']['qualifications'][0]
    assert option['supplier_ref'] == outcome['supplier_ref']
    assert supplier not in json.dumps(prepared['context'])
    assert 'Authored supplier' not in json.dumps(prepared['context'])
    repo.add_evidence(case, {'supplier_id':supplier, 'claim_key':'quantity', 'claim_type':'capability',
        'value':2, 'evidence_status':'supported', 'source_label':'Private source',
        'passage':'PRIVATE-SENTINEL supplies two units.', 'scope':'qualification', 'confidentiality':'private'})
    private = runner._lead_packet(case, actor)['context']
    assert private['native_outcomes']['visibility'] == 'retained_locally'
    assert private['options'] and all('supplier_ref' not in o for o in private['options'])
    assert 'PRIVATE-SENTINEL' not in json.dumps(private)
