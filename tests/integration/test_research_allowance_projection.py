"""The report reflects explicit allowance changes without rewriting admission history."""
from copy import deepcopy

import pytest

from test_unified_research_v2 import hybrid, unified_fixture_flow


@pytest.mark.parametrize('requests,minutes', [(24, 0), (16, 3), (24, 3)])
def test_report_uses_current_reviewed_limits_and_deadline(hybrid, repository, requests, minutes):
    target, flow = unified_fixture_flow(hybrid, repository)
    before = flow.drive(target)
    original_authorization = deepcopy(before['state']['unified']['authorization'])
    original_hash = before['state']['unified']['authorization_hash']
    original_usage = deepcopy(before['usage'])

    current = flow.control(target, {
        'action': 'increase', 'max_requests': requests, 'additional_minutes': minutes,
        'reason': 'Explicit authored review of the remaining request and time allowance.',
    })

    assert current['state']['limits']['max_requests'] == requests
    allowance = current['report']['request']['allowance']
    assert allowance['limits'] == current['state']['limits']
    assert allowance['deadline'] == current['state']['deadline']
    assert current['usage'] == original_usage
    assert current['state']['unified']['authorization'] == original_authorization
    assert current['state']['unified']['authorization_hash'] == original_hash
    assert not current['report']['recommendation']['handover_available']
    # A report consumer cannot change either current controls or the frozen admission.
    allowance['limits']['max_requests'] = 199
    assert current['state']['limits']['max_requests'] == requests
    assert original_authorization['limits']['max_requests'] == 16
