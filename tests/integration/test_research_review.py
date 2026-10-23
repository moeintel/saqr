"""Offline fixtures establish release controls, not research quality or savings."""
from copy import deepcopy
import json
import pytest
from saqr.contracts.research import ResearchDecision, ResearchReview
from saqr.storage.database import json_text
from saqr.workflows.market_research import ResearchFlow, research_view
from saqr.workflows.research_methods import (final_review_items, review_is_current, research_item_id,
    merge_research_updates, evidence_packet)
from test_market_research_loop import start


def drafted(repository, **limits):
    case, flow, tool, model, payload = start(repository, **limits)
    for _ in range(8):
        result=flow.step(case)
        if (result['state'].get('pending') or {}).get('action')=='review':break
    assert result['state']['pending']['action'] == 'review'
    assert result['status'] == 'running'
    return case, flow, tool, model, result['state']


def save_state(repo, case, state):
    repo.database.execute("UPDATE market_research SET status='queued',state_json=? WHERE case_id=?", (json_text(state),case))


def verdict(state, support='supported'):
    items, _ = final_review_items(state)
    ids = state['review']['batches'][state['pending']['batch']]
    return ResearchReview(items=[{'item_id':item['item_id'], 'text_support':support,
        'evidence_refs':item['evidence_refs'], 'reason':'Explicit offline fixture verdict.'}
        for item in items if item['item_id'] in ids])


def test_finish_reuses_draft_and_review_has_fresh_context_with_one_evidence_copy(repository):
    case, flow, _, model, state = drafted(repository)
    request = flow._model_request(case, state)
    context = json.loads(request.prompt.split('\n',1)[1])
    assert request.task == 'research_review'
    assert 'rationale' not in context and 'completion_proposal' not in context
    assert {i['kind'] for i in final_review_items(state)[0]} == {'finding','identity','candidate_summary','coverage','open_point','retrieval_condition'}
    quote = state['candidates'][0]['passage']
    assert request.prompt.count(quote) == 1
    assert len(context['evidence']) == 1
    for packet in context['evidence']:
        assert context['contexts'][packet['context_ref']][packet['passage_start']:packet['passage_end']] == quote
    assert len(model.calls) == 2 # local search removed the old search-planning call
    done = flow.drive(case)
    assert done['status'] == 'ready_for_qualification' and done['state']['review_current']
    assert len(model.calls) == 4


@pytest.mark.parametrize('error', ['missing','duplicate','extra','unknown_citation','no_citation'])
def test_review_requires_complete_exact_item_set_and_own_evidence(repository, error):
    case, flow, _, _, state = drafted(repository)
    result = verdict(state)
    if error == 'missing': result.items.pop()
    if error == 'duplicate': result.items[-1] = result.items[0]
    if error == 'extra': result.items[-1].item_id = 'review_unknown'
    if error == 'unknown_citation': result.items[0].evidence_refs = ['e_unknown']
    if error == 'no_citation': result.items[0].evidence_refs = []
    with pytest.raises(ValueError): flow._apply_review(case, state, result)
    assert not review_is_current(state)


@pytest.mark.parametrize('support', ['unsupported','contradicted','unclear'])
def test_every_non_support_verdict_blocks_release_and_only_one_repair_is_allowed(repository, support):
    case, flow, _, _, state = drafted(repository)
    for _ in state['review']['batches']:
        status, _ = flow._apply_review(case, state, verdict(state, support))
    assert status == 'running' and state['phase'] == 'repair' and state['repair_cycles'] == 1
    assert not review_is_current(state)
    flow._begin_review(case, state)
    for _ in state['review']['batches']:
        status, _ = flow._apply_review(case, state, verdict(state, support))
    assert status == 'diminishing_returns' and state['phase'] == 'partial'
    assert state['repair_cycles'] == 1
    assert repository.database.fetch_all('SELECT * FROM interventions WHERE case_id=?',(case,))


def test_all_material_items_are_reviewed_across_checkpoints(repository):
    case, flow, _, model, state = drafted(repository)
    original = state['findings'][0]
    state['findings'] += [{**original, 'statement':f'Offline finding number {i} about stated photography.'} for i in range(8)]
    state['candidates'][0]['claims'] = [{'claim_key':'service', 'statement':original['statement'],
        'source_id':original['source_id'], 'passage':original['passage'], 'evidence_state':'supplier_stated'}]
    flow._begin_review(case, state)
    assert len(state['review']['batches']) == 3
    assert all(len(batch) <= 6 for batch in state['review']['batches'])
    save_state(repository, case, state)
    first = flow.step(case)
    assert first['state']['review']['complete'] is False
    done = ResearchFlow(repository, model, flow.search).drive(case)
    assert done['status'] == 'ready_for_qualification'
    assert len(done['state']['review']['results']) == len(final_review_items(done['state'])[0])
    assert all(len(request.prompt.encode()) <= 25000 for request in model.calls)


@pytest.mark.parametrize('change', ['finding','identity','summary','coverage','source','new_source','model','prompt'])
def test_changed_final_set_or_evidence_invalidates_review_and_save(repository, change):
    case, flow, _, _, _ = drafted(repository)
    state = flow.drive(case)['state']
    candidate = deepcopy(state['candidates'][0])
    if change == 'finding': state['findings'][0]['statement'] += ' Guaranteed.'
    if change == 'identity': state['candidates'][0]['name'] = 'Different Studio'
    if change == 'summary': state['candidates'][0]['summary'] += ' Available now.'
    if change == 'coverage': state['coverage'][0]['status'] = 'needs_supplier'
    if change == 'source': state['sources'][-1]['text'] += ' Availability is not guaranteed.'
    if change == 'new_source': state['sources'].append({**state['sources'][-1], 'id':'new'})
    if change == 'model': state['runtime_model']['model_version'] = 'changed'
    if change == 'prompt': state['review']['fingerprint'] = 'old_prompt_fingerprint'
    save_state(repository, case, state)
    assert not research_view(repository, case)['state']['review_current']
    with pytest.raises(ValueError, match='current complete'):
        flow.save_candidate(case, **{k:candidate[k] for k in ('source_id','name','website','passage')})


def test_saved_reads_never_call_model_and_missing_legacy_review_stays_provisional(repository):
    case, flow, _, model, _ = drafted(repository)
    done = flow.drive(case); count = len(model.calls)
    state = done['state']; state.pop('review')
    repository.database.execute("UPDATE market_research SET status='ready_for_qualification',state_json=? WHERE case_id=?",(json_text(state),case))
    for _ in range(3): assert research_view(repository,case)['status'] == 'needs_review'
    assert len(model.calls) == count


def test_oversized_essential_review_plans_complete_scans_without_truncating_to_ready(repository):
    case, flow, _, _, state = drafted(repository,max_requests=40)
    source = state['sources'][-1]
    source['text'] = 'Conditions: ' + 'requires careful checking ' * 1300 + source['text']
    flow._begin_review(case, state)
    scans=[s for s in state['review']['plan']['steps'] if s['stage']=='scan']
    assert scans and scans[0]['start']==0 and scans[-1]['end']==len(source['text'])
    assert not review_is_current(state) and not state['review']['complete']
    assert all(len(flow._review_request(case,state,n,capacity=True).prompt.encode())<=25000
        for n in range(len(state['review']['batches'])))


def test_repair_requires_remaining_review_allowance_before_paid_attempt(repository):
    case, flow, _, model, state = drafted(repository, max_requests=6)
    for _ in state['review']['batches']:
        flow._apply_review(case, state, verdict(state, 'contradicted'))
    state['limits']['max_requests'] = 5 # current five requests leave no repair/re-review allowance
    save_state(repository, case, state)
    count = len(model.calls)
    assert flow.drive(case)['status'] == 'limit'
    assert len(model.calls) == count


def test_interrupted_review_reserves_usage_and_requires_explicit_resume(repository):
    case, flow, _, model, _ = drafted(repository)
    complete = model.complete
    def interrupted(request): raise KeyboardInterrupt('Uncertain remote review')
    model.complete = interrupted
    with pytest.raises(KeyboardInterrupt): flow.step(case)
    model.complete = complete
    repository.database.execute("UPDATE market_research SET lease_until='2000-01-01' WHERE case_id=?",(case,))
    count = len(model.calls)
    restarted = ResearchFlow(repository, model, flow.search)
    assert restarted.drive(case)['status'] == 'paused'
    assert restarted.drive(case) is None
    assert research_view(repository,case)['usage']['requests'] == 5
    assert len(model.calls) == count
    restarted.control(case, {'action':'resume'})
    assert restarted.drive(case)['status'] == 'ready_for_qualification'


def test_explicit_updates_retain_work_resolve_exact_refs_and_protect_unknowns(repository):
    case, flow, _, _, state = drafted(repository)
    source = state['sources'][-1]; packet = evidence_packet(source, source['text'])
    state['evidence_refs'] = {packet['evidence_ref']: {'source_id':source['id'], 'passage':source['text']}}
    before = deepcopy(state)
    merge_research_updates(state, ResearchDecision(action='search', query='photography', rationale='Inspect current service evidence.'))
    assert state == before
    update = ResearchDecision(action='search',query='photography',rationale='Inspect current service evidence.',finding_updates=[{
        'statement':'The source states photography services.', 'evidence_ref':packet['evidence_ref']}])
    merge_research_updates(state, update)
    assert len(state['findings']) == 2 and state['findings'][-1]['passage'] == source['text']
    update.finding_updates[0].evidence_ref = 'e_stale'
    with pytest.raises(ValueError, match='missing or stale'): merge_research_updates(state, update)
    point = state['open_points'][0]
    removal = ResearchDecision(action='search',query='photography',rationale='Check the source again.',removals=[{
        'collection':'open_points','item_id':research_item_id('open_points',point),
        'reason':'The source explicitly resolves the dated condition.', 'evidence_refs':[packet['evidence_ref']]}])
    merge_research_updates(state, removal)
    assert state['resolution_history'][-1]['previous'] == point
    assert any(item['kind']=='resolution' for item in final_review_items(state)[0])
    with pytest.raises(ValueError, match='unknown saved item'): merge_research_updates(state, removal)


def test_development_comparison_rejects_unmatched_evidence_budget_and_self_labels():
    from pathlib import Path
    import runpy
    module = runpy.run_path(str(Path(__file__).parents[2]/'evaluations/research/run.py'))
    digest, compare = module['digest'], module['compare']
    evidence = [{'id':'public','passage':'Dated permitted fixture.'}]
    result = {'status':'partial','findings':[]}
    run = {'task':'same','model':{'id':'fixture'},'tools':['replay'],'total_allowance':{'requests':12},
        'source_permission_reviewed':True,'evidence_hash':digest(evidence),'result':result,
        'labels':{'reviewer_id':'fixture reviewer','independent':True,'reviewed_result_hash':digest(result),
            'supported_claims':0,'total_claims':0,'covered_mandatory':0,'total_mandatory':1,
            'identity_errors':0,'false_ready':0,'clarity_1_to_5':3},
        'actions':[{'kind':'model','usage_state':'estimated','input_tokens':None,'output_tokens':None,'cost_aed':None}],
        'elapsed_seconds':1}
    data = {'fixture':True,'pairs':[{'case_id':'fixture','frozen_evidence':evidence,'baseline':deepcopy(run),'lean':deepcopy(run)}]}
    report = compare(data)
    assert report['fixture'] and not report['quality_parity_established']
    assert report['aggregates']['lean']['reported_tokens'] is None
    assert report['aggregates']['lean']['cost_aed'] is None
    for key, value in [('evidence_hash','changed'),('total_allowance',{'requests':20}),('labels',{**run['labels'],'independent':False})]:
        changed = deepcopy(data);changed['pairs'][0]['lean'][key] = value
        with pytest.raises(ValueError): compare(changed)


def test_repair_context_includes_failed_wording_and_exact_evidence_without_previous_rationale(repository):
    case, flow, _, _, state = drafted(repository)
    for _ in state['review']['batches']:
        flow._apply_review(case, state, verdict(state, 'contradicted'))
    request = flow._model_request(case, state)
    context = json.loads(request.prompt.split('\n',1)[1])
    assert context['phase'] == 'repair'
    assert len(context['review_issues']) == len(final_review_items(state)[0])
    assert context['working_findings'][0]['item_id'].startswith('findings_')
    assert all(issue['final_item']['statement'] for issue in context['review_issues'])
    assert context['sources'][0]['text'] in state['sources'][-1]['text']
    assert 'rationale' not in context


def test_review_shrinks_batches_without_dropping_distant_conditions(repository):
    case, flow, _, _, state = drafted(repository)
    first = state['sources'][-1]
    first['text'] += '\n\n' + 'Background context. ' * 380 + '\n\nOnly available after written confirmation in October 2026.'
    second = {**first,'id':'second','url':'https://second.example.com','text':'Another source. ' * 460 + '\n\nNot available without confirmation.'}
    third = {**first,'id':'third','url':'https://third.example.com','text':'Third source. ' * 520 + '\n\nExceptions apply in October 2026.'}
    state['sources'] += [second,third]
    state['findings'] += [{'statement':'Availability is conditional.', 'source_id':s['id'], 'passage':s['text'][-70:]} for s in (second,third)]
    flow._begin_review(case,state)
    assert len(state['review']['batches']) > 1
    assert state['review']['batches'][0] != [item['item_id'] for item in final_review_items(state)[0]][:6]
    all_ids = [id for batch in state['review']['batches'] for id in batch]
    assert set(all_ids) == {item['item_id'] for item in final_review_items(state)[0]}
    for index in range(len(state['review']['batches'])):
        request = flow._review_request(case,state,index)
        assert len(request.prompt.encode()) <= 25000
    assert 'Only available after written confirmation' in flow._review_request(case,state,0).prompt
