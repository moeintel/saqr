"""Current native Research through real wire parsing, with authored offline HTTP."""
import json
from decimal import Decimal

from saqr.contracts.research import ResearchStart
from saqr.controls.operations import acting_as
from saqr.prototype_workspace import ROBOT_CATEGORY, ROBOT_PURCHASE
from test_prototype_transport import configured


def authored_research_wire(body):
    context=json.loads(body['messages'][1]['content'].split('\n',1)[1])
    if 'items' in context:
        return '\n'.join(json.dumps({item['item_id']:{'text_support':'supported',
            'reason':'Authored offline verdict; not model-quality evidence.'}}) for item in context['items'])
    source=next(s for s in context['sources'] if s.get('supplier_name')=='Cedar Automation Lab')
    ref=source['quote_refs'][0]['ref']
    rows=[{'record':'header','action':{'kind':'finish'},'plan':context['plan'],
           'rationale':'The saved constructed supplier page supports a lead; date and availability remain unresolved.'},
          {'record':'assessment','retrieval_action_id':context['retrieval_receipt']['action_id'],
           'next_step':'partial','reason':'Review the saved lead without claiming availability or qualification.'}]
    for condition in context['research_conditions']:
        key=condition['key']; supported=key in {'area','purchase'}
        rows.append({'record':'condition','request_key':key,'area':context['plan'][0],
            'status':'supported' if supported else 'missing',
            'source_refs':[source['id']] if supported else [],
            'reason':'The passage states this service and area.' if supported else 'This condition remains unconfirmed.',
            'gap_owner':'none' if supported else 'public_source'})
    rows.extend([{'record':'supplier','supplier_key':'s1','candidate_ref':'',
                  'name':'Cedar Automation Lab','website':source['supplier_website'],
                  'summary':'Cedar Automation Lab supplies fictional R6 Scholar research robot arms in Abu Dhabi.',
                  'quote_ref':ref},
                 {'record':'finding_update','item_id':'','evidence_ref':ref,
                  'statement':'Cedar Automation Lab supplies fictional R6 Scholar research robot arms in Abu Dhabi.'},
                 {'record':'end'}])
    return '\n'.join(json.dumps(row) for row in rows)


def test_prototype_runs_current_wire_and_complete_review_with_native_partial(tmp_path, monkeypatch):
    app, manifest, sent=configured(tmp_path,monkeypatch,content=authored_research_wire)
    case=manifest['cases']['research'];repo=app.state.repository
    with app.state.prototype.validation_scope(), acting_as(manifest['actor']):
        app.state.flow.research.start(case,ResearchStart(goal=repo.require_case(case)['description'],
            source_mode='saved',automatic_public=False,location='Abu Dhabi',
            category_group=ROBOT_CATEGORY,specific_purchase=ROBOT_PURCHASE,
            request_key='current-wire',max_requests=12,minutes=10,max_cost_aed='3').model_dump(mode='json'),manifest['actor'])
        before=repo.get_case_view(case)['research']['state']
        result=app.state.flow.research.drive(case)
    assert result['status']=='diminishing_returns', result['reason']
    state=result['state']
    assert state['unified'] and state['request_facts_policy']
    assert state['review']['complete'] and state['review_current']
    assert len(state['candidates']) == 1 and state['findings']
    assert result['report']['status']=='Partial'
    assert not result['report']['recommendation']['handover_available']
    assert state['deadline']==before['deadline'] and state['limits']==before['limits']
    calls=repo.database.fetch_all('SELECT task,prompt_version,usage_state,status FROM model_calls ORDER BY rowid')
    assert calls[0]['prompt_version']=='market-research-structured-v8-records-native'
    assert any(c['task']=='research_review' for c in calls)
    assert all(c['usage_state']=='reported' and c['status']=='succeeded' for c in calls),calls
    assert all(body.get('stream_options')=={'include_usage':True} for body in sent)
    assert app.state.prototype.snapshot()['unsettled_requests']==0
    assert Decimal(app.state.prototype.snapshot()['charged_aed'])==Decimal('0.000055')*len(sent)
    assert repo.database.fetch_one('SELECT count(*) n FROM index_jobs')['n']==0
    assert repo.database.fetch_one('SELECT count(*) n FROM outbox')['n']==0


def test_changed_corpus_is_rejected_before_any_provider_request(tmp_path,monkeypatch):
    import pytest
    from saqr.model_service.service import ModelRequest,ModelUnavailable
    app,manifest,sent=configured(tmp_path,monkeypatch,content=authored_research_wire)
    app.state.repository.database.execute("UPDATE index_documents SET content_hash='UNAPPROVED-SOURCE-SENTINEL'")
    with app.state.prototype.validation_scope(), acting_as(manifest['actor']):
        with pytest.raises(ModelUnavailable,match='corpus changed'):
            app.state.flow.model.complete(ModelRequest('research_plan','Approved authored request',{'type':'object'},
                case_id=manifest['cases']['research'],agent='research'),operation_key='corpus-guard')
    assert sent==[] and app.state.prototype.snapshot()['requests']==0


def test_old_workspace_reopen_never_silently_adopts_new_research_path(tmp_path):
    from saqr.prototype_workspace import workspace,configure_research
    from saqr.integrations.search.replay import DisabledSearchAdapter
    app=workspace(tmp_path)
    configure_research(app,{'cases':{}})
    assert isinstance(app.state.flow.search,DisabledSearchAdapter)


def test_all_native_prototype_journeys_use_one_accounted_run_without_external_actions(tmp_path,monkeypatch):
    from saqr.prototype_workspace import validate
    def answer(body):
        prompt=body['messages'][1]['content']
        if 'Return JSON RECORDS' in body['messages'][0]['content'] or 'short item labels' in body['messages'][0]['content']:
            return authored_research_wire(body)
        if 'Review EVERY supplied material statement' in prompt:
            ctx=json.loads(prompt.rsplit('\n',1)[1])
            return {key:{'text_support':'supported','reason':'Authored engineering control.'} for key in ctx['items']}
        if 'procurement and commercial leader' in prompt:
            ctx=json.loads(prompt.rsplit('\n',1)[1]);options=ctx['options']
            qualified={q['supplier_ref'] for q in ctx['native_outcomes']['qualifications'] if q['current'] and q['status']=='qualified'}
            selected=next((o for o in options if o['description'].startswith('Check current supplier')),
                          next((o for o in options if o.get('supplier_ref') in qualified),None))
            schema=json.loads(body['messages'][0]['content'].split(': ',1)[1])
            return {'kind':'execute' if selected else 'hold','basis':schema['properties']['basis']['const'],
                'option_id':selected['option_id'] if selected else None,'claims':[],'buyer_question':None,
                'reason':selected['description'] if selected else 'Review the current constraints before admitting another work item.'}
        schema=json.loads(body['messages'][0]['content'].split(': ',1)[1])
        if 'reply' in schema.get('properties',{}):
            return {'reply':'Review the constructed inputs and unresolved supplier terms.','source_ids':[]}
        return {'text':'Please confirm the requested quantity and delivery terms.','source_ids':[]}
    app,manifest,sent=configured(tmp_path,monkeypatch,content=answer)
    results=validate(app,manifest,tmp_path/'workflow-proof.json')
    assert len(results)==10
    assert all(row['status'] in {'completed','needs_buyer','partial'} for row in results),[(r['step'],r['status'],r.get('reason')) for r in results]
    research=results[-1]
    assert research['status']=='partial' and research['result']['state']['review_current']
    lead=next(r for r in results if r['step']=='Lead autonomous native coordination')
    assert lead['status']=='needs_buyer'
    repo=app.state.repository;case=manifest['cases']['brief']
    view=repo.get_case_view(case)
    assert all(s['qualification_checked_at'] for s in view['suppliers'])
    assert view['latest_decision_package']['status']=='decision_ready'
    drafts=repo.database.fetch_all("SELECT supplier_id,status FROM generation_drafts WHERE case_id=? AND surface='rfq'",(case,))
    assert drafts and all(d['status']=='proposed' for d in drafts)
    assert repo.database.fetch_one('SELECT count(*) n FROM outbox')['n']==0
    assert repo.database.fetch_one("SELECT count(*) n FROM messages WHERE direction='inbound' AND status='needs_review'")['n']==1
    assert app.state.prototype.snapshot()['requests']==len(sent)
    assert app.state.prototype.snapshot()['unsettled_requests']==0


import pytest
from datetime import UTC, datetime, timedelta
from saqr.storage.database import json_text, read_json

@pytest.mark.parametrize('seconds,added', [(45,1),(-20,1),(-20,0)])
def test_paused_unified_minutes_extend_only_the_explicit_window(tmp_path,monkeypatch,seconds,added):
    app,manifest,sent=configured(tmp_path,monkeypatch,content=authored_research_wire)
    repo=app.state.repository;case=manifest['cases']['research'];flow=app.state.flow.research
    with acting_as(manifest['actor']):
        flow.start(case,ResearchStart(goal=repo.require_case(case)['description'],source_mode='saved',
            automatic_public=False,location='Abu Dhabi',category_group='Marketing & Media',
            specific_purchase='Event photography',request_key='paused-window',max_requests=12,minutes=10).model_dump(mode='json'),manifest['actor'])
        state=read_json(repo.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
        deadline=datetime.now(UTC)+timedelta(seconds=seconds)
        state.update(deadline=deadline.isoformat(),remaining_seconds=120)
        repo.database.execute("UPDATE market_research SET status='limit',state_json=? WHERE case_id=?",(json_text(state),case))
        before=datetime.now(UTC)
        result=flow.control(case,{'action':'increase','additional_minutes':added,'reason':'Explicit synthetic minutes within original whole-run cap'})
        after=datetime.now(UTC);saved=result['state']
    assert result['status']=='limit' and sent==[]
    assert saved['limits']==state['limits'] and app.state.prototype.snapshot()['requests']==0
    if not added:
        assert saved['deadline']==state['deadline'] and saved['remaining_seconds']==0
    elif seconds > 0:
        assert datetime.fromisoformat(saved['deadline'])==deadline+timedelta(minutes=added)
        assert 60 < saved['remaining_seconds'] <= 105
    else:
        assert before+timedelta(minutes=added) <= datetime.fromisoformat(saved['deadline']) <= after+timedelta(minutes=added)
        assert saved['remaining_seconds']==60
