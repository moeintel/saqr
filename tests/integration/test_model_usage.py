"""Offline coverage of the real recorder, adapter, scopes and aggregates."""
from dataclasses import replace
import json
import shutil
from pathlib import Path

import pytest

from conftest import create_case
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import ModelRequest, ModelUnavailable, complete_recorded
from saqr.storage.model_usage import begin_attempt, record_outcome, usage_fields, usage_view


def provider(monkeypatch, repository, replies):
    calls=[]
    class Response:
        def __enter__(self): return self
        def __exit__(self,*args): pass
        def read(self, size=-1): return json.dumps(replies[len(calls)-1]).encode()
    def transport(request, **kwargs):
        # The durable pending row must exist before transport can start.
        assert repository.database.fetch_one("SELECT id FROM model_calls WHERE status='running'")
        calls.append(json.loads(request.data))
        return Response()
    monkeypatch.setattr('saqr.model_service.providers.openai_compatible.urlopen',transport)
    return OpenAICompatibleProvider(base_url='https://offline.invalid',api_key='test-only',model_id='fixture'),calls


def reply(*,finish='stop',content='{}',input=120,output=45,**extra):
    return {'model':'resolved-fixture','choices':[{'finish_reason':finish,'message':{'content':content}}],
            'usage':{'prompt_tokens':input,'completion_tokens':output,**extra}}


def request(case,**extra):
    return ModelRequest('research_plan','Private prompt must not be stored',{},case_id=case,agent='research',**extra)


@pytest.mark.parametrize('response',[reply(finish='length',output=4096),reply(content='not JSON'),reply(content='[]')])
def test_failed_adapter_reply_preserves_reported_tokens_once(repository,monkeypatch,response):
    case=create_case(repository);model,calls=provider(monkeypatch,repository,[response])
    with pytest.raises(ModelUnavailable) as failure:
        complete_recorded(model,request(case),repository=repository,operation_key='first')
    record_outcome(repository,case,failure.value.attribution,'failed','Rejected reply')
    rows=repository.database.fetch_all('SELECT * FROM model_calls')
    assert len(rows)==len(calls)==1
    assert rows[0]['input_units']==120 and rows[0]['output_units']==response['usage']['completion_tokens']
    assert rows[0]['usage_state']=='reported' and rows[0]['status']=='failed'
    assert 'Private prompt' not in str(rows)


def test_timeout_stays_unknown_and_error_is_sanitized(repository,monkeypatch):
    case=create_case(repository)
    def timeout(*args,**kwargs): raise TimeoutError('Private URL token=secret')
    monkeypatch.setattr('saqr.model_service.providers.openai_compatible.urlopen',timeout)
    model=OpenAICompatibleProvider(base_url='https://offline.invalid',api_key='test',model_id='fixture')
    with pytest.raises(ModelUnavailable): complete_recorded(model,request(case),repository=repository,operation_key='lost')
    view=usage_view(repository,days=0)
    assert view['totals']['calls']==view['totals']['unknown']==1
    assert view['totals']['input_reports']==view['totals']['output_reports']==0
    assert view['calls'][0]['input_units'] is None and view['calls'][0]['output_units'] is None
    assert 'secret' not in str(view)


def test_explicit_retry_counts_both_and_duplicate_key_never_dispatches(repository,monkeypatch):
    case=create_case(repository);model,calls=provider(monkeypatch,repository,[reply(finish='length'),reply(output=60)])
    with pytest.raises(ModelUnavailable) as first:
        complete_recorded(model,request(case),repository=repository,operation_key='one')
    parent=first.value.attribution['attempt_id']
    second=complete_recorded(model,request(case,retry_of=parent),repository=repository,operation_key='two')
    record_outcome(repository,case,{'attempt_id':second.attempt_id},'succeeded')
    with pytest.raises(ModelUnavailable,match='already reserved'):
        complete_recorded(model,request(case,retry_of=parent),repository=repository,operation_key='two')
    view=usage_view(repository,days=0,status='failed',call_id=parent)
    assert len(calls)==2 and view['totals']['calls']==1
    # Retry detail remains visible even outside outcome/date filters, within access.
    assert {v['id'] for v in view['lineage']}=={parent,second.attempt_id}
    total=usage_view(repository,days=0)['totals']
    assert total['calls']==2 and total['failed']==1 and total['retries']==1
    assert total['reported_units']==120+45+120+60


def test_retry_parent_cannot_cross_case_agent_or_task(repository,monkeypatch):
    case,other=create_case(repository),create_case(repository,title='Other case')
    model,calls=provider(monkeypatch,repository,[reply(finish='length')])
    with pytest.raises(ModelUnavailable) as first:
        complete_recorded(model,request(case),repository=repository,operation_key='one')
    parent=first.value.attribution['attempt_id']
    for bad in [request(other,retry_of=parent),ModelRequest('intake', 'Private prompt must not be stored', {},case_id=case,agent='lead',capability='brief',retry_of=parent),replace(request(case,retry_of=parent),task='research_review')]:
        with pytest.raises(ValueError,match='Retry must refer'):
            complete_recorded(model,bad,repository=repository,operation_key='forged')
    assert len(calls)==1


def test_legacy_unowned_attempt_preserves_snapshot_without_guessing_interruption(repository):
    from saqr.storage.database import Database
    from saqr.storage.repository import CaseRepository
    case=create_case(repository);model=OpenAICompatibleProvider(base_url='https://offline.invalid',api_key='test',model_id='fixture')
    category=repository.require_case(case)['category']
    attempt=begin_attempt(repository,request(case),model,'record-before-crash')
    repository.database.execute("UPDATE model_calls SET started_at='2000-01-01T00:00:00+00:00' WHERE id=?",(attempt,))
    repository.database.execute("UPDATE cases SET category='Changed category' WHERE id=?",(case,))
    fresh=CaseRepository(Database(repository.database.path))
    record=usage_view(fresh,days=0)['calls'][0]
    assert record['category']==category and record['requirement_version']==1
    assert record['status']=='running' and record['usage_state']=='unknown'
    assert record['recovery_unconfirmed'] and record['interrupted_at'] is None
    assert record['input_units'] is None
    assert usage_view(fresh,days=0,status='interrupted')['totals']['failed']==0
    assert usage_view(fresh,days=0)['coverage']['recovery_unconfirmed']==1


def test_recording_failure_prevents_model_invocation(repository,monkeypatch):
    case=create_case(repository)
    class Model:
        calls=0
        def complete(self,request): self.calls+=1
    model=Model()
    def unavailable(): raise RuntimeError('Storage unavailable')
    monkeypatch.setattr(repository.database,'transaction',unavailable)
    with pytest.raises(RuntimeError,match='Storage unavailable'):
        complete_recorded(model,request(case),repository=repository,operation_key='never-send')
    assert model.calls==0


def test_legacy_error_text_is_not_exposed_by_usage_projection(repository):
    case=create_case(repository)
    seed(repository,case,count=1)
    repository.database.execute("UPDATE model_calls SET error='Private URL token=secret',status='failed'")
    view=usage_view(repository,days=0)
    assert view['selected']['error']=='model_request_failed'
    assert 'secret' not in json.dumps(view)


@pytest.mark.parametrize('value',[None,True,-1,1.5,'100'])
def test_invalid_counts_are_never_zero_or_reported(value):
    data=usage_fields({'input_units':value,'output_units':10})
    assert data['input_units'] is None and data['output_units']==10 and data['usage_state']=='partial'


def test_provider_breakdowns_are_subsets_and_accounting_anomalies_are_flagged(repository,monkeypatch):
    case=create_case(repository);response=reply(output=45,total_tokens=999,prompt_tokens_details={'cached_tokens':20},completion_tokens_details={'reasoning_tokens':0})
    response['choices'][0]['message'].update(reasoning='Private reasoning',reasoning_content='Private reasoning')
    model,_=provider(monkeypatch,repository,[response])
    result=complete_recorded(model,request(case),repository=repository,operation_key='breakdown')
    view=usage_view(repository,days=0,call_id=result.attempt_id)
    assert view['totals']['reported_units']==165
    assert view['selected']['reasoning_units']==0 and view['selected']['cached_input_units']==20
    assert set(view['selected']['flags'])=={'provider_total_mismatch','reasoning_present_but_reported_zero'}
    assert 'Private reasoning' not in str(view)


def seed(repository,case,*,count=1,owner=None,agent='research',dispatch='attempted'):
    from saqr.contracts.roles import resolve
    role, capability = resolve(agent, None) if agent else (None, None)
    with repository.database.transaction() as c:
        from saqr.storage.database import utc_now
        for index in range(count):
            c.execute('''INSERT INTO model_calls(id,case_id,provider,model_id,prompt_version,status,input_units,output_units,created_at,agent,task,category,requested_by,dispatch_state,usage_state,role_contract_version,capability)
              VALUES (?,?, 'offline-fixture','fixture','v1','succeeded',100,20,?,?, 'research_plan','Lab equipment',?,?,'reported',2,?)''',
              (f'{case or owner}-{agent}-{dispatch}-{index}',case,utc_now(),role,owner,dispatch,capability))


def test_case_app_totals_cover_full_history_not_paginated_rows(repository):
    one,other=create_case(repository),create_case(repository,title='Other case')
    seed(repository,one,count=151);seed(repository,other,count=2,agent='brief')
    view=usage_view(repository,days=0,limit=10,offset=100)
    assert len(view['calls'])==10 and view['totals']['calls']==153
    assert view['totals']['input_units']==15300 and view['totals']['reported_units']==18360
    assert sum(g['calls'] for g in view['groups']['agent'])==153
    assert usage_view(repository,case_id=one,days=0)['totals']['calls']==151


def test_case_grants_and_pre_case_ownership_filter_all_aggregates(repository):
    one,other=create_case(repository),create_case(repository,title='Hidden case')
    seed(repository,one,count=2);seed(repository,other,count=4)
    seed(repository,None,owner='owner');seed(repository,None,owner='other')
    scoped=repository.scoped({one});view=usage_view(scoped,principal_id='owner',days=0)
    assert view['totals']['calls']==3 and {c['case_id'] for c in view['calls']}=={one,None}
    assert other not in str(view)
    with pytest.raises(KeyError): usage_view(scoped,principal_id='owner',case_id=other,days=0)
    hidden=repository.database.fetch_one('SELECT id FROM model_calls WHERE case_id=?',(other,))['id']
    with pytest.raises(KeyError): usage_view(scoped,principal_id='owner',call_id=hidden,days=0)


def test_replays_and_no_dispatch_attempts_are_separate_from_live_tokens(repository):
    case=create_case(repository)
    seed(repository,case,dispatch='local');seed(repository,case,dispatch='not_sent')
    view=usage_view(repository,days=0)
    assert view['totals']['calls']==0 and view['coverage']['excluded_local_or_not_sent']==2


def test_historical_import_is_once_and_never_turns_reservations_into_tokens(tmp_path):
    from saqr.storage.database import Database,json_text,utc_now
    from saqr.storage.repository import CaseRepository
    migrations=Path(__file__).parents[2]/'backend/migrations';old=tmp_path/'old';old.mkdir()
    for path in migrations.glob('*.sql'):
        if path.name<'016':shutil.copyfile(path,old/path.name)
    db=Database(tmp_path/'history.sqlite',migrations_path=old);db.migrate();repo=CaseRepository(db);case=create_case(repo)
    for key,result in [('known',{'model':{'provider':'openai_compatible','model_id':'history','input_units':100,'output_units':20}}),('lost',{})]:
        db.execute('''INSERT INTO research_actions(id,case_id,request_key,kind,status,input_json,result_json,reserved_units,charged_units,started_at)
         VALUES (?,?,?,'model','failed','{}',?,10000,10000,?)''',(key,case,key,json_text(result),utc_now()))
    upgraded=Database(db.path);upgraded.migrate();upgraded.migrate();view=usage_view(CaseRepository(upgraded),days=0)
    assert view['totals']['calls']==2 and view['totals']['reported_units']==120 and view['totals']['unknown']==1
    assert all(c['category'] is None for c in view['calls'])
    assert upgraded.fetch_one('SELECT COUNT(*) n FROM model_calls')['n']==2
    assert upgraded.fetch_one("SELECT charged_units FROM research_actions WHERE id='lost'")['charged_units']==10000


def test_usage_api_reuses_roles_and_case_grants(tmp_path):
    from security.test_settings_center import client_for,sign_in
    client=client_for(tmp_path);repo=client.app.state.repository;case=create_case(repo);other=create_case(repo,title='Private case')
    seed(repo,case,count=2);seed(repo,other,count=3)
    sign_in(client,'buyer','buyer',case_id=case)
    result=client.get('/api/model-usage?days=0&limit=1')
    assert result.status_code==200 and result.json()['totals']['calls']==2 and len(result.json()['calls'])==1
    assert client.get('/api/model-usage',params={'case_id':other}).status_code==404
    sign_in(client,'administrator','workspace_admin')
    assert client.get('/api/model-usage').status_code==403
