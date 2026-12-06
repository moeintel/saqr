"""Authored local packets only: no corpus, provider, runtime store or human claims."""
from copy import deepcopy
from hashlib import sha256
import json
import stat
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).parents[2]))
from evaluations.quotation_value import review as qv


@pytest.fixture
def packet(tmp_path):
    original = tmp_path/'authored-original.txt'
    original.write_text('Item A: GBP 100 plus VAT.\nPayment by return.\n')
    manifest = qv.draft()
    manifest['implementation'] = {'revision': 'authored-test-revision',
                                  'source_hashes': {'authored-code.py': 'a' * 64},
                                  'model_revision': 'no-model-executed'}
    manifest['baseline'] = {'description': 'Authored fixture output', 'competence_evidence': 'No baseline qualification claimed'}
    manifest['reviewers'] = [{'id': 'fixture-author', 'declared_kind': 'assistant',
                              'role': 'authored software-test judgments',
                              'evidence_note': 'Not a human, independent or empirical judgment'}]
    manifest['sources'] = [{
        'id': 'authored-source', 'stage': 'development', 'original_sha256': sha256(original.read_bytes()).hexdigest(),
        'original_path': str(original), 'url': None, 'origin': 'authored_fixture',
        'permission_basis': 'Authored temporary software-test file only', 'template_family': 'authored-family',
        'original_page_count': 2, 'pages': [
            {'page': 1, 'text': 'Item A: GBP 100 plus VAT.', 'rows': [{'cells': [{'text': 'GBP 100'}]}]},
            {'page': 2, 'text': 'Payment by return.'}],
        'reference_facts': [
            {'id': 'price', 'text': 'Printed price, not an eligible payable total',
             'source': {'page': 1, 'excerpt': 'GBP 100 plus VAT'}},
            {'id': 'payment', 'text': 'Keep the complete payment trigger',
             'source': {'page': 2, 'excerpt': 'Payment by return.'}}],
        'critical_fact_ids': ['price', 'payment'],
        'question_criteria': [{'id': 'payment-question', 'text': 'Does the question preserve the payment trigger?',
                               'source': {'page': 2, 'excerpt': 'Payment by return.'}}],
        'coverage_note': 'Two authored pages; declared page count is not verified recovery of a real document.'}]
    bound = qv.bind(manifest)
    outputs = {'schema_version': 'quotation-value-outputs-v1', 'manifest_digest': bound['manifest_digest'], 'records': [
        {'id': 'native-ai', 'source_id': 'authored-source', 'arm': 'ai', 'status': 'completed',
         'native_output': {'offer': {'text': 'Item A: GBP 100 plus VAT.', 'questions': ['Confirm the payment trigger?']}},
         'failure_reason': ''},
        {'id': 'native-fallback', 'source_id': 'authored-source', 'arm': 'fallback', 'status': 'failed',
         'native_output': None, 'failure_reason': 'Authored unsupported-format example; no model call'}]}
    pack, key = qv.make_pack(bound, outputs)
    return manifest, bound, outputs, pack, key, original


def judgments(pack):
    review = qv.review_template(pack)
    review['reviewer_id'] = 'fixture-author'
    for item in review['records']:
        source = next(x for x in pack['records'] if x['review_id'] == item['review_id'])
        completed = source['status'] == 'completed'
        for fact in item['fact_decisions']:
            fact.update(outcome='supported' if completed else 'unmeasurable', reason='Authored judgment for software verification only')
        for question in item['question_decisions']:
            question.update(outcome='met' if completed else 'unmeasurable', reason='Authored judgment for software verification only')
        item['whole_output_note'] = 'Authored complete-output check; failed body unavailable. No independent review.'
    return review


def test_default_inventory_has_no_sources_reviewers_approval_or_execution_authority():
    draft = qv.draft()
    assert draft['sources'] == draft['reviewers'] == []
    assert draft['status'] == qv.DRAFT and draft['execution_authority'] is False
    assert draft['threshold_status'] == 'PROPOSED_ONLY'
    assert {'known_development', 'previously_exposed', 'failed_candidate'} == {x['exposure'] for x in draft['contamination']}
    empty = qv.bind(draft)
    with pytest.raises(ValueError, match='empty draft'):
        qv.make_pack(empty, {})


def test_packet_is_anonymous_preserves_native_bodies_and_counts_failures_without_quality_claim(packet):
    _, bound, outputs, pack, key, _ = packet
    records, assignments = qv.check_pack(pack, key)
    assert len(records) == 2
    assert all('arm' not in row and 'id' not in row for row in records.values())
    for ident, row in records.items():
        assert row['native_output'] == assignments[ident]['native_output']
    before = deepcopy((pack, key, bound, outputs))
    summary = qv.summarize(pack, key, judgments(pack))
    assert summary['counts']['ai']['facts']['supported'] == 2
    assert summary['counts']['fallback']['outputs']['failed'] == 1
    assert summary['counts']['fallback']['facts']['unmeasurable'] == 2
    assert summary['independent_quality'] == 'NOT_ESTABLISHED'
    assert summary['product_gate_verdict'] == 'NOT_EVALUATED'
    assert summary['execution_authority'] is False
    assert (pack, key, bound, outputs) == before


def test_declared_human_name_or_role_never_certifies_independence(packet):
    manifest, _, outputs, _, _, _ = packet
    manifest['reviewers'][0].update(declared_kind='human', role='claimed independent reviewer')
    bound = qv.bind(manifest); outputs['manifest_digest'] = bound['manifest_digest']
    pack, key = qv.make_pack(bound, outputs)
    report = qv.summarize(pack, key, judgments(pack))
    assert report['declared_reviewer']['declared_kind'] == 'human'
    assert report['independent_quality'] == 'NOT_ESTABLISHED'
    assert report['product_gate_verdict'] == 'NOT_EVALUATED'


@pytest.mark.parametrize('change', ['source_page', 'fact', 'critical', 'output', 'anonymous_output', 'anonymous_source'])
def test_changed_source_reference_or_output_bindings_are_rejected(packet, change):
    _, _, _, pack, key, _ = packet
    if change == 'source_page':key['bound_draft']['manifest']['sources'][0]['pages'][0]['text'] += ' changed'
    elif change == 'fact':key['bound_draft']['manifest']['sources'][0]['reference_facts'][0]['text'] += ' changed'
    elif change == 'critical':key['bound_draft']['manifest']['sources'][0]['critical_fact_ids'] = []
    elif change == 'output':key['outputs']['records'][0]['native_output'] = {'invented': 'GBP 1'}
    elif change == 'anonymous_output':pack['records'][0]['native_output'] = {'changed': True}
    else:pack['records'][0]['source_packet']['pages'][0]['text'] = 'changed'
    with pytest.raises(ValueError, match='binding changed|manifest binding changed'):
        qv.check_pack(pack, key)


def test_changing_original_file_after_binding_is_rejected(packet):
    _, _, _, pack, key, original = packet
    original.write_text('Changed original bytes')
    with pytest.raises(ValueError, match='Original source bytes changed'):
        qv.check_pack(pack, key)


def test_rehashing_changed_review_packet_does_not_bypass_native_binding(packet):
    _, _, _, pack, key, _ = packet
    pack['records'][0]['native_output'] = {'changed': True}
    key['pack_digest'] = qv.digest(pack)
    with pytest.raises(ValueError, match='native output was altered'):
        qv.check_pack(pack, key)


@pytest.mark.parametrize('change', ['missing_pair', 'duplicate_pair', 'duplicate_id', 'unknown_source'])
def test_complete_unique_ai_fallback_pairing_is_required(packet, change):
    _, bound, outputs, _, _, _ = packet
    if change == 'missing_pair':outputs['records'].pop()
    elif change == 'duplicate_pair':
        row = deepcopy(outputs['records'][0]); row['id'] = 'another'; outputs['records'].append(row)
    elif change == 'duplicate_id':outputs['records'][1]['id'] = outputs['records'][0]['id']
    else:outputs['records'][1]['source_id'] = 'unknown'
    with pytest.raises(ValueError, match='both AI and fallback|Duplicate|unpaired'):
        qv.make_pack(bound, outputs)


@pytest.mark.parametrize('change', ['missing_failed', 'duplicate_review', 'missing_fact', 'duplicate_fact', 'missing_question'])
def test_every_failed_output_reference_and_question_criterion_requires_review(packet, change):
    _, _, _, pack, key, _ = packet
    review = judgments(pack)
    if change == 'missing_failed':
        failed = next(x['review_id'] for x in pack['records'] if x['status'] == 'failed')
        review['records'] = [x for x in review['records'] if x['review_id'] != failed]
    elif change == 'duplicate_review':review['records'].append(deepcopy(review['records'][0]))
    elif change == 'missing_fact':review['records'][0]['fact_decisions'].pop()
    elif change == 'duplicate_fact':review['records'][0]['fact_decisions'].append(deepcopy(review['records'][0]['fact_decisions'][0]))
    else:review['records'][0]['question_decisions'] = []
    with pytest.raises(ValueError, match='Missing failed|Duplicate|every declared'):
        qv.summarize(pack, key, review)


def test_critical_omissions_cannot_be_hidden_and_extra_claims_count(packet):
    _, _, _, pack, key, _ = packet
    review = judgments(pack); row = review['records'][0]
    row['fact_decisions'][0].update(outcome='missing', reason='Authored material omission')
    with pytest.raises(ValueError, match='Critical omissions'):
        qv.summarize(pack, key, review)
    row['critical_omissions'] = [row['fact_decisions'][0]['id']]
    row['additional_claims'] = [{'text': 'Invented eligibility', 'outcome': 'unsupported', 'critical': True, 'source': None}]
    report = qv.summarize(pack, key, review)
    arm = next(x['arm'] for x in key['outputs']['records'] if x['id'] == next(a['output_id'] for a in key['assignments'] if a['review_id'] == row['review_id']))
    assert report['counts'][arm]['critical_omissions'] == 1
    assert report['counts'][arm]['additional_critical_errors'] == 1
    assert report['product_gate_verdict'] == 'NOT_EVALUATED'


@pytest.mark.parametrize('kind', ['reference_facts', 'question_criteria'])
def test_reference_facts_and_question_criteria_need_exact_native_page_excerpt(packet, kind):
    manifest, _, _, _, _, _ = packet
    manifest['sources'][0][kind][0]['source']['excerpt'] = 'Payment tomorrow, not the original'
    with pytest.raises(ValueError, match='exact provided source page'):
        qv.bind(manifest)


def test_supported_additional_claim_needs_a_real_source_excerpt(packet):
    _, _, _, pack, key, _ = packet
    review = judgments(pack)
    review['records'][0]['additional_claims'] = [{'text': 'Authored claim', 'outcome': 'supported', 'critical': False,
                                                 'source': {'page': 2, 'excerpt': 'not in the packet'}}]
    with pytest.raises(ValueError, match='exact provided source page'):
        qv.summarize(pack, key, review)


@pytest.mark.parametrize('change', ['source_id', 'failed_url', 'remove_history'])
def test_known_exposures_and_failed_candidates_cannot_be_relabelled_unseen(packet, change):
    manifest, _, _, _, _, _ = packet
    manifest['sources'][0]['stage'] = 'pilot'
    if change == 'source_id':manifest['sources'][0]['id'] = '01-be-solutions-microsoft'
    elif change == 'failed_url':manifest['sources'][0]['url'] = manifest['contamination'][3]['url']
    else:manifest['contamination'].pop()
    with pytest.raises(ValueError, match='cannot be silently admitted|Preserve known exposures'):
        qv.bind(manifest)


def test_source_page_completeness_and_duplicate_originals_are_checked(packet):
    manifest, _, _, _, _, _ = packet
    original = deepcopy(manifest['sources'][0])
    manifest['sources'][0]['pages'].pop()
    with pytest.raises(ValueError, match='every declared source page'):
        qv.bind(manifest)
    manifest['sources'][0] = original
    duplicate = deepcopy(manifest['sources'][0]); duplicate['id'] = 'second-copy'; manifest['sources'].append(duplicate)
    with pytest.raises(ValueError, match='duplicate original source hash'):
        qv.bind(manifest)


@pytest.mark.parametrize('claim', ['approved_state', 'execution', 'reviewer_boolean', 'successor_without_predecessor'])
def test_declarations_cannot_create_approval_or_independence(packet, claim):
    manifest, _, _, _, _, _ = packet
    if claim == 'approved_state':manifest['status'] = 'APPROVED'
    elif claim == 'execution':manifest['execution_authority'] = True
    elif claim == 'reviewer_boolean':manifest['reviewers'][0]['independent'] = True
    else:manifest['version'] = 2
    with pytest.raises(ValueError):qv.bind(manifest)


def test_duplicate_json_keys_are_rejected(tmp_path):
    path = tmp_path/'duplicate.json'; path.write_text('{"id": "first", "id": "second"}')
    with pytest.raises(ValueError, match='Duplicate JSON'):
        qv.load(path)


def test_offline_cli_round_trip_private_outputs_and_no_overwrite(packet, tmp_path, capsys):
    manifest, _, outputs, _, _, _ = packet
    fresh = tmp_path/'new-draft.json'; qv.main(['draft', '--output', str(fresh)])
    assert qv.load(fresh)['sources'] == []
    with pytest.raises(FileExistsError):qv.main(['draft', '--output', str(fresh)])
    source = tmp_path/'input.json'; source.write_text(json.dumps(manifest))
    bound = tmp_path/'bound.json'; qv.main(['bind', '--input', str(source), '--output', str(bound)])
    output = tmp_path/'outputs.json'; output.write_text(json.dumps(outputs))
    folder = tmp_path/'review'; qv.main(['pack', '--manifest', str(bound), '--outputs', str(output), '--output-dir', str(folder)])
    assert stat.S_IMODE((folder/'custodian-key.json').stat().st_mode) == 0o600
    with pytest.raises(FileExistsError):qv.main(['pack', '--manifest', str(bound), '--outputs', str(output), '--output-dir', str(folder)])
    qv.main(['check', '--pack', str(folder/'review-pack.json'), '--key', str(folder/'custodian-key.json')])
    assert json.loads(capsys.readouterr().out)['bound_output_records'] == 2
    judged = tmp_path/'judged.json'; judged.write_text(json.dumps(judgments(qv.load(folder/'review-pack.json'))))
    report = tmp_path/'counts.json'
    qv.main(['summary', '--pack', str(folder/'review-pack.json'), '--key', str(folder/'custodian-key.json'),
             '--review', str(judged), '--output', str(report)])
    assert qv.load(report)['independent_quality'] == 'NOT_ESTABLISHED'
    with pytest.raises(ValueError, match='outside the repository'):
        qv.save(qv.ROOT/'forbidden-review.json', {})
