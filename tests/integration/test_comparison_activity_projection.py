from saqr.controls.operations import acting_as
from saqr.workflows.lead_outcomes import native_outcomes


def test_native_comparison_is_visible_and_goes_stale_without_promoting_buyer_authority(client):
    case=client.post('/api/demo').json(); repo=client.app.state.repository
    actor=client.app.state.access.ensure_development_principal().id
    with acting_as(actor): result=client.app.state.flow.compare_case(case['id'])
    assert result['status']=='decision_ready'
    outcomes=native_outcomes(repo,case['id'],{'quantity','lead_time_days','standard'})
    assert outcomes['comparison']=={'current':True,'status':'decision_ready','buyer_decision_required':True,
        'completion':{'qualified_supplier_count':2,'comparable_offer_count':1,
                      'minimum_qualified_suppliers':1,'minimum_comparable_quotes':1}}
    saved=repo.get_case_view(case['id'])
    assert saved['agent_activity']['comparison']['status']=='complete'
    assert 'buyer decision required' in saved['agent_activity']['comparison']['detail']
    repo.revise_requirements(case['id'],saved['requirements']['requirements'],[], 'Refresh buyer requirements',saved['active_requirement_version'])
    assert repo.get_case_view(case['id'])['agent_activity']['comparison']['status']=='changed'

    assert native_outcomes(repo,case['id'],set())['comparison']=={'current':False,'status':'needs_recheck','buyer_decision_required':True}
