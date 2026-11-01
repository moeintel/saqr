"""Current identity and grants must govern late result publication."""
import pytest

from conftest import create_case
from test_identity_access import secure_client, sign_in


@pytest.mark.parametrize('action', ['qualify', 'compare'])
@pytest.mark.parametrize('change', ['grant', 'role', 'identity'])
def test_late_revocation_blocks_legacy_result(tmp_path, monkeypatch, action, change):
    with secure_client(tmp_path) as client:
        repo = client.app.state.repository
        case_id = create_case(repo)
        case = repo.require_case(case_id)
        repo.revise_authority(case_id, {**case['mandate'], 'allowed_actions': ['compare_offers']},
                              case['completion'], 'Allow authored comparison', 1)
        supplier = repo.add_supplier(case_id, name='Authored supplier', website=None)
        repo.add_evidence(case_id, dict(supplier_id=supplier, claim_key='lead_time_days', claim_type='capability',
            value={'value': 5, 'unit': 'days', 'subject_kind': 'case', 'subject_ref': supplier,
                   'case_id': case_id, 'requirement_version': 1},
            evidence_status='supported', source_label='Authored source', passage='Delivery in 5 days', scope='case'))
        _, csrf = sign_in(client, subject='integrity-buyer', role='buyer', case_id=case_id, access_level='owner')
        principal = repo.database.fetch_one("SELECT id FROM principals WHERE subject='integrity-buyer'")['id']
        flow = client.app.state.flow
        original = flow._evaluation_inputs

        def revoke_after_read(cid):
            result = original(cid)
            if change == 'grant':
                client.app.state.access.revoke_case(principal, cid)
            elif change == 'role':
                client.app.state.access.remove_role(principal, 'buyer')
            else:
                repo.database.execute("UPDATE principals SET status='disabled' WHERE id=?", (principal,))
            return result

        monkeypatch.setattr(flow, '_evaluation_inputs', revoke_after_read)
        response = client.post(f'/api/cases/{case_id}/{action}', headers={'X-CSRF-Token': csrf})
        assert response.status_code == 403, response.text
        assert not repo.suppliers(case_id)[0]['qualification_checked_at']
        assert repo.database.fetch_one('SELECT count(*) AS n FROM decision_packages WHERE case_id=?', (case_id,))['n'] == 0


@pytest.mark.parametrize('action,method', [('qualify','record_qualification'), ('compare','record_decision_package')])
def test_revocation_after_commit_withholds_response_content(tmp_path, monkeypatch, action, method):
    with secure_client(tmp_path) as client:
        repo = client.app.state.repository
        case_id = create_case(repo); case = repo.require_case(case_id)
        repo.revise_authority(case_id, {**case['mandate'], 'allowed_actions':['compare_offers']},
                              case['completion'], 'Authored comparison permission', 1)
        repo.add_supplier(case_id, name='Protected supplier', website=None)
        _, csrf = sign_in(client, subject='late-read-buyer', role='buyer', case_id=case_id, access_level='owner')
        principal = repo.database.fetch_one("SELECT id FROM principals WHERE subject='late-read-buyer'")['id']
        original = getattr(repo, method)
        def revoke_after_commit(*args, **kwargs):
            value = original(*args, **kwargs)
            client.app.state.access.revoke_case(principal, case_id)
            return value
        monkeypatch.setattr(repo, method, revoke_after_commit)
        response = client.post(f'/api/cases/{case_id}/{action}', headers={'X-CSRF-Token':csrf})
        assert response.status_code == 403, response.text
        assert 'Protected supplier' not in response.text and 'assessments' not in response.json()
        assert repo.suppliers(case_id)[0]['qualification_checked_at']


@pytest.mark.parametrize('change', ['grant', 'role', 'identity'])
def test_goal_first_result_rechecks_current_authority(client, monkeypatch, change):
    from test_delegation_accounting import setup
    from test_coordination_execution import confirm_quantity
    from saqr.controls.operations import acting_as
    repo, view, actor, _, _ = setup(client, max_work_items=2)
    sid = confirm_quantity(repo, view, actor)
    flow = client.app.state.flow; original = flow._evaluation_inputs
    def revoke(cid):
        inputs = original(cid)
        if change == 'grant': client.app.state.access.revoke_case(actor, cid)
        elif change == 'role':
            client.app.state.access.remove_role(actor, 'buyer')
            client.app.state.access.remove_role(actor, 'operator')
        else: repo.database.execute("UPDATE principals SET status='disabled' WHERE id=?", (actor,))
        return inputs
    monkeypatch.setattr(flow, '_evaluation_inputs', revoke)
    with acting_as(actor), pytest.raises(PermissionError):
        flow.qualify_case(view['id'])
    assert not repo.require_supplier(view['id'], sid)['qualification_checked_at']


def test_coordinated_late_revocation_cannot_publish(client, monkeypatch):
    from test_delegation_accounting import setup
    from test_coordination_execution import confirm_quantity, ExecuteReplay
    from saqr.workflows.goal_runner import GoalRunner
    flow = client.app.state.flow; flow.model = ExecuteReplay()
    repo, view, actor, _, _ = setup(client, max_work_items=2)
    sid = confirm_quantity(repo, view, actor)
    original = flow._evaluation_inputs
    def revoke(cid):
        inputs = original(cid)
        client.app.state.access.revoke_case(actor, cid)
        return inputs
    monkeypatch.setattr(flow, '_evaluation_inputs', revoke)
    GoalRunner(flow).advance(view['id'])
    assert not repo.require_supplier(view['id'], sid)['qualification_checked_at']
    assert not repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?', (view['id'],))
