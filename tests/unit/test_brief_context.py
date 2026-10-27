"""Known context is a read-only projection, never an authority or a guessed value."""
from copy import deepcopy

import pytest

from saqr.contracts.goal_first import brief_context


def fact(key, value, **changes):
    return dict(id='fact-' + key, key=key, value=value, role='buyer_fact',
                state='unknown' if value is None else 'proposed', **changes)


@pytest.mark.parametrize('key', ['city', 'location', 'jurisdiction', 'research_area', 'delivery_location', 'delivery_area', 'event_city', 'event_location', 'CITY'])
def test_explicit_location_keys_reuse_exact_sourced_context(key):
    facts = [fact(key, 'Abu Dhabi')]; before = deepcopy(facts)
    assert brief_context(facts)['research_area'] == dict(status='known', value='Abu Dhabi', fact_ids=['fact-' + key])
    assert facts == before


@pytest.mark.parametrize('key', ['budget', 'event_budget', 'purchase_budget'])
@pytest.mark.parametrize('value', [1500, 0, 'AED 1500'])
def test_budget_aliases_reuse_known_value_without_numeric_conversion(key, value):
    assert brief_context([fact(key, value)])['purchase_budget']['value'] == value


@pytest.mark.parametrize('key,value', [('city', None), ('city', 'Not decided'), ('city', 123), ('budget', True), ('budget', {'amount': 1500})])
def test_unknown_or_inappropriate_types_do_not_become_known_context(key, value):
    field = 'research_area' if key == 'city' else 'purchase_budget'
    assert brief_context([fact(key, value)])[field]['status'] == 'unknown'


def test_conflicting_aliases_preserve_both_ids_and_require_review():
    for facts, field in [([fact('city', 'Abu Dhabi'), fact('location', 'Dubai')], 'research_area'),
                         ([fact('budget', 1500), fact('purchase_budget', 2000)], 'purchase_budget'),
                         ([fact('budget', 1500), fact('purchase_budget', None)], 'purchase_budget')]:
        before = deepcopy(facts)
        assert brief_context(facts)[field] == dict(status='conflict', value=None, fact_ids=[f['id'] for f in facts])
        assert facts == before


def test_repeated_identical_alias_values_are_unambiguous():
    assert brief_context([fact('city', 'Abu Dhabi'), fact('location', 'Abu Dhabi')])['research_area']['status'] == 'known'


def test_labels_research_instructions_and_operating_budget_cannot_grant_context():
    facts = [dict(fact('custom', 'Abu Dhabi'), label='City'),
             dict(fact('budget', 1500), role='research_instruction'), fact('operating_budget', 1500)]
    assert all(v['status'] == 'unknown' for v in brief_context(facts).values())
