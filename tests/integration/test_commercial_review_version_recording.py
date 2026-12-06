"""Current review semantics bind case projection and the final quotation writer."""
from copy import deepcopy
import importlib

import pytest

from integration.test_commercial_advisory_currentness import draft
from saqr.language.extraction.commercial import REVIEW_VERSION
from saqr.model_service.service import ReplayModelService
from saqr.storage.database import read_json, json_text


def review(client, method='ai'):
    client.app.state.flow.model=ReplayModelService({'commercial_review':{'observations':[]}})
    return draft(client,method=method)


def set_version(repo, analysis_id, version, **extra):
    row=repo.database.fetch_one('SELECT model_json FROM agent_analyses WHERE id=?',(analysis_id,))
    model={**read_json(row['model_json']),**extra,'prompt_version':version}
    repo.database.execute('UPDATE agent_analyses SET model_json=? WHERE id=?',(json_text(model),analysis_id))


def snapshot(repo,cid):
    return {table:repo.database.fetch_all('SELECT * FROM '+table+' WHERE case_id=? ORDER BY rowid',(cid,))
            for table in ('agent_analyses','evidence','quotations','outbox','model_calls')}


@pytest.mark.parametrize('version',['commercial-review-v2','commercial-review-v3-complete-source','commercial-review-v4-exact-source-questions','commercial-review-v5-supporting-sources','commercial-review-v6-complete-qualifiers','commercial-review-v7-current-table-context','commercial-review-v8-material-decisions','commercial-review-v9-specific-unanswered-decisions','commercial-review-v10-uncertain-item-association'])
def test_obsolete_review_is_historical_in_case_view_and_cannot_be_recorded(client,version):
    repo,actor,cid,base,doc,analysis=review(client)
    set_version(repo,analysis['id'],version)
    before=snapshot(repo,cid)
    response=client.get(base);assert response.status_code==200,response.text
    projected=next(a for a in response.json()['agent_analyses'] if a['id']==analysis['id'])
    assert projected['is_stale'] is True and projected['status']=='proposed'
    assert projected['body']==analysis['body'] and projected['model']['prompt_version']==version
    assert client.get(base+'/agent-analyses/'+analysis['id']).json()['is_stale'] is True
    denied=client.post(base+'/agent-analyses/'+analysis['id']+'/record',json={
        'offer':analysis['body']['offer'],'review_note':'Attempt to record obsolete advisory review semantics.'})
    assert denied.status_code==409,denied.text
    assert 'current commercial review' in denied.json()['detail']
    assert snapshot(repo,cid)==before


@pytest.mark.parametrize('obsolete_version',['commercial-review-v4-exact-source-questions','commercial-review-v5-supporting-sources','commercial-review-v6-complete-qualifiers','commercial-review-v7-current-table-context','commercial-review-v8-material-decisions','commercial-review-v9-specific-unanswered-decisions','commercial-review-v10-uncertain-item-association'])
def test_final_writer_rechecks_version_after_a_current_analysis_read(client,monkeypatch,obsolete_version):
    repo,actor,cid,base,doc,analysis=review(client)
    module=importlib.import_module('saqr.api.app');original=module.get_analysis;observed={}
    def change_after_read(repository,case_id,analysis_id):
        current=original(repository,case_id,analysis_id)
        assert current['is_stale'] is False
        set_version(repo,analysis_id,obsolete_version)
        observed['before']=snapshot(repo,cid)
        return current
    monkeypatch.setattr(module,'get_analysis',change_after_read)
    denied=client.post(base+'/agent-analyses/'+analysis['id']+'/record',json={
        'offer':analysis['body']['offer'],'review_note':'The native writer must repeat the current review-version check.'})
    assert denied.status_code==409,denied.text
    assert 'current commercial review' in denied.json()['detail']
    assert snapshot(repo,cid)==observed['before']


@pytest.mark.parametrize('method,compatibility',[('ai','current'),('deterministic','local'),('ai','non_review')])
def test_current_and_existing_local_review_paths_can_still_record(client,method,compatibility):
    repo,actor,cid,base,doc,analysis=review(client,method=method)
    if compatibility=='local':
        set_version(repo,analysis['id'],'commercial-review-v4-exact-source-questions')
    elif compatibility=='non_review':
        set_version(repo,analysis['id'],'commercial-extraction-v3-shared-pages',fact_method='model_extraction')
    else:assert analysis['model']['prompt_version']==REVIEW_VERSION
    projected=client.get(base).json()['agent_analyses'][0]
    assert projected['is_stale'] is False
    calls=deepcopy(repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(cid,)))
    saved=client.post(base+'/agent-analyses/'+analysis['id']+'/record',json={
        'offer':analysis['body']['offer'],'review_note':'Buyer records the unchanged source, preserving every financial HOLD.'})
    assert saved.status_code==201,saved.text
    assert len(repo.quotations(cid))==1
    assert repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(cid,))==calls
    assert not repo.database.fetch_all('SELECT * FROM outbox WHERE case_id=?',(cid,))


@pytest.mark.parametrize('obsolete_version',['commercial-review-v4-exact-source-questions','commercial-review-v5-supporting-sources','commercial-review-v6-complete-qualifiers','commercial-review-v7-current-table-context','commercial-review-v8-material-decisions','commercial-review-v9-specific-unanswered-decisions','commercial-review-v10-uncertain-item-association'])
def test_already_recorded_history_keeps_its_idempotent_return(client,obsolete_version):
    repo,actor,cid,base,doc,analysis=review(client)
    payload={'offer':analysis['body']['offer'],'review_note':'Buyer retains this source-backed version with unresolved financial checks.'}
    first=client.post(base+'/agent-analyses/'+analysis['id']+'/record',json=payload)
    assert first.status_code==201,first.text
    set_version(repo,analysis['id'],obsolete_version)
    before=snapshot(repo,cid)
    historical=client.get(base).json()['agent_analyses'][0]
    assert historical['status']=='recorded' and historical['is_stale'] is True
    again=client.post(base+'/agent-analyses/'+analysis['id']+'/record',json=payload)
    assert again.status_code==201,again.text
    assert (again.json()['id'],again.json()['revision'])==(first.json()['id'],first.json()['revision'])
    assert snapshot(repo,cid)==before


@pytest.mark.parametrize('obsolete_version',['commercial-review-v7-current-table-context','commercial-review-v8-material-decisions','commercial-review-v9-specific-unanswered-decisions','commercial-review-v10-uncertain-item-association'])
def test_unrecorded_history_needs_a_fresh_key_without_replaying_or_rewriting_old_usage(client,obsolete_version):
    repo,actor,cid,base,doc,analysis=review(client)
    set_version(repo,analysis['id'],obsolete_version)
    preserved=repo.database.fetch_one('SELECT * FROM agent_analyses WHERE id=?',(analysis['id'],))
    calls=repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=? ORDER BY rowid',(cid,))
    payload={'capability':'comparison','method':'ai','document_id':doc,
             'supplier_id':analysis['supplier_id'],'request_key':analysis['request_key']}
    endpoint=base+'/agents/commercial_intelligence/analyses'
    repeated=client.post(endpoint,json=payload)
    assert repeated.status_code==201,repeated.text
    assert repeated.json()['id']==analysis['id'] and repeated.json()['is_stale'] is True
    assert repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=? ORDER BY rowid',(cid,))==calls
    fresh=client.post(endpoint,json={**payload,'request_key':'fresh-uncertain-item-association-v10'})
    assert fresh.status_code==201,fresh.text
    assert fresh.json()['id']!=analysis['id'] and fresh.json()['is_stale'] is False
    assert fresh.json()['model']['prompt_version']==REVIEW_VERSION=='commercial-review-v11-verified-question-batches'
    assert fresh.json()['body']['assessment']['commercial_action']=='HOLD'
    assert fresh.json()['body']['offer']==analysis['body']['offer']
    assert repo.database.fetch_one('SELECT * FROM agent_analyses WHERE id=?',(analysis['id'],))==preserved
    current_calls=repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=? ORDER BY rowid',(cid,))
    assert len(current_calls)==len(calls)+1 and current_calls[:len(calls)]==calls
    assert not repo.quotations(cid) and not repo.database.fetch_all('SELECT * FROM outbox WHERE case_id=?',(cid,))
