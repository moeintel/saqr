"""The readable master checklist preserves complete authored records and gates."""
from copy import deepcopy
from html import escape
from html.parser import HTMLParser
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
spec = importlib.util.spec_from_file_location('review_checklist', ROOT / 'docs/software-review/checklist.py')
renderer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(renderer)


class Rows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.current, self.groups, self.areas = [], [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for key, values in [('data-current-checklist-item', self.current),
                            ('data-current-project-group', self.groups),
                            ('data-current-delivery-area', self.areas)]:
            if tag == 'tr' and key in attrs:
                values.append(attrs[key])


def authored_status():
    return {
        'current_sprint': {'full_checklist': {
            'schema_version': 'software-review-current-checklist-v1',
            'done': [{'id': f'DONE-{i}', 'item': f'Authored done item {i}',
                      'outcome': f'Bounded source check {i}; not a quality result',
                      'evidence': [{'label': f'Authored evidence {i}',
                                    'href': f'/src/software-review/evidence/authored-{i}.json'}]}
                     for i in range(1, 8)],
            'remaining': [{'id': f'OPEN-{i}', 'item': f'Authored open item {i}',
                           'current': f'Unverified condition {i}', 'next_action': f'Explicit next action {i}',
                           'required_evidence': f'Complete gate receipt {i}'} for i in range(1, 10)],
        }},
        'remaining_groups': [{'id': f'GROUP-{i}', 'title': f'Authored group {i}',
                              'missing': f'Missing group proof {i}', 'next_action': f'Group next action {i}',
                              'required_gate_evidence': f'Group gate {i}'} for i in range(1, 8)],
        'delivery_areas': [{'area': f'Authored area {i}', 'status': 'Not qualified',
                            'limit': f'Area limit {i}', 'next_action': f'Area next action {i}',
                            'required_gate_evidence': f'Area gate {i}'} for i in range(1, 18)],
    }


def test_every_current_item_group_area_and_next_action_is_readable_without_truncation():
    value = authored_status()
    before = deepcopy(value)
    rendered = renderer.complete_current_checklist(value)
    rows = Rows()
    rows.feed(rendered)
    assert rows.current == [f'DONE-{i}' for i in range(1, 8)] + [f'OPEN-{i}' for i in range(1, 10)]
    assert rows.groups == [row['id'] for row in value['remaining_groups']]
    assert rows.areas == [row['area'] for row in value['delivery_areas']]
    for row in value['current_sprint']['full_checklist']['done']:
        assert row['outcome'] in rendered and row['evidence'][0]['href'] in rendered
    for row in (value['current_sprint']['full_checklist']['remaining'] +
                value['remaining_groups'] + value['delivery_areas']):
        assert row['next_action'] in rendered
        assert row.get('required_evidence', row.get('required_gate_evidence')) in rendered
    assert 'Dated programme history: the 26 November F01–F56' in rendered
    assert 'not today’s unfinished tasks or new acceptance evidence' in rendered
    assert value == before


def test_prior_status_without_adopted_full_data_has_no_new_projection():
    assert renderer.complete_current_checklist({'current_sprint': {}}) == ''


@pytest.mark.parametrize('change', ['duplicate', 'missing_done_evidence', 'missing_next_action',
                                  'missing_group', 'missing_area', 'unsupported_schema'])
def test_incomplete_or_ambiguous_current_data_cannot_silently_omit_a_record(change):
    value = authored_status()
    full = value['current_sprint']['full_checklist']
    if change == 'duplicate':
        full['remaining'][0]['id'] = full['done'][0]['id']
    elif change == 'missing_done_evidence':
        full['done'][0]['evidence'] = []
    elif change == 'missing_next_action':
        value['delivery_areas'][0].pop('next_action')
    elif change == 'missing_group':
        value['remaining_groups'].pop()
    elif change == 'missing_area':
        value['delivery_areas'].pop()
    else:
        full['schema_version'] = 'unknown-authored-version'
    with pytest.raises(ValueError):
        renderer.complete_current_checklist(value)


def test_source_text_is_escaped_and_private_or_script_links_are_not_public_evidence():
    value = authored_status()
    done = value['current_sprint']['full_checklist']['done'][0]
    done['item'] = '<script>Authored & untrusted</script>'
    assert escape(done['item']) in renderer.complete_current_checklist(value)
    assert done['item'] not in renderer.complete_current_checklist(value)
    for href in ['javascript:alert(1)', '/Users/fictional/private-receipt.json']:
        done['evidence'][0]['href'] = href
        with pytest.raises(ValueError):
            renderer.complete_current_checklist(value)
