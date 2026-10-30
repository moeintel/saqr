"""Exact ledger -> authorized totals -> JSON -> browser/CSV acceptance proofs."""
from dataclasses import replace
import json
import subprocess
from pathlib import Path

import pytest

from conftest import create_case
from saqr.storage.database import utc_now
from saqr.storage.model_usage import usage_view, reconcile_usage
from saqr.storage.token_counts import api_token_count_strings, token_count_strings
from saqr.model_service.receipts import AccountingUnavailable
from saqr.model_service.service import ModelUnavailable
from test_accounted_model_service import setup

MAX = (1 << 63)-1


def seed(repo, case, key, *, input=MAX, output=3, agent='research', status='failed', parent=None, owner=None, dispatch='attempted', created=None):
    from saqr.contracts.roles import resolve
    role, capability = resolve(agent, None) if agent else (None, None)
    known = (input is not None,output is not None)
    state = 'reported' if all(known) else 'partial' if any(known) else 'unknown'
    columns=('id','case_id','provider','model_id','prompt_version','status','input_units','output_units',
             'reasoning_units','cached_input_units','provider_total_units','created_at','agent','task',
             'category','requested_by','retry_of','dispatch_state','usage_state','role_contract_version','capability')
    values=(key,case,'offline_fixture','exact-model','v1',status,input,output,output,input,None,
            created or utc_now(),role,'research_plan','Lab equipment' if case else None,owner,parent,dispatch,state,2,capability)
    repo.database.execute('INSERT INTO model_calls ('+','.join(columns)+') VALUES ('+','.join('?' for _ in columns)+')',values)
    return key


def test_sum_exceeds_storage_range_without_float_or_overflow(repository):
    case = create_case(repository)
    seed(repository,case,'one');seed(repository,case,'two',parent='one')
    expected = MAX*2
    view = usage_view(repository,days=0,limit=1)
    assert view['totals']['input_units'] == expected
    assert type(view['totals']['input_units']) is int
    assert view['totals']['output_units']==6
    assert view['totals']['reported_units']==view['totals']['failed_units']==expected+6
    assert view['totals']['calls']==2 and view['totals']['retries']==1
    assert len(view['calls'])==1
    for partition in [*view['groups'].values(),view['daily']]:
        assert sum(g['input_units'] for g in partition)==expected
        assert sum(g['failed_units'] for g in partition)==expected+6


def test_exact_group_sort_above_float_precision_and_storage_limit(repository):
    case = create_case(repository)
    # Brief sorts before research lexically; exact tokens must reverse that tie.
    seed(repository,case,'brief',input=MAX,output=1,agent='brief')
    seed(repository,case,'research',input=MAX,output=2,agent='research')
    view=usage_view(repository,days=0)
    assert [g['value'] for g in view['groups']['agent']]==['supplier_intelligence','lead']
    assert view['totals']['failed_units']==2*MAX+3


@pytest.mark.parametrize('filters',[{}, {'agent':'research'}, {'status':'completed'}, {'usage_state':'partial'}, {'case_id':'not_recorded'}, {'agent':'not_recorded'}, {'days':30}])
def test_authorized_partitions_include_unknown_pre_case_and_retries(repository,filters):
    visible=create_case(repository);hidden=create_case(repository,title='Hidden')
    seed(repository,visible,'original',status='failed')
    seed(repository,visible,'retry',status='completed',parent='original',output=None)
    seed(repository,visible,'unknown',input=None,output=None,agent=None)
    seed(repository,None,'precase',input=2**53+1,output=0,agent='brief',owner='owner')
    seed(repository,None,'other-owner',owner='someone-else')
    seed(repository,hidden,'hidden-case')
    seed(repository,visible,'local',dispatch='local')
    seed(repository,visible,'not-sent',dispatch='not_sent')
    seed(repository,visible,'old',input=2,output=1,created='2001-01-01T00:00:00+00:00')
    before=repository.database.fetch_all('SELECT * FROM model_calls ORDER BY id')
    view=usage_view(repository.scoped({visible}),principal_id='owner',limit=1,**({'days':0}|filters))
    assert 'Hidden' not in json.dumps(view) and hidden not in json.dumps(view)
    assert 'someone-else' not in json.dumps(view)
    for rows in [*view['groups'].values(),view['daily']]:
        for key in ('calls','input_units','output_units','input_reports','output_reports','unknown','partial','failed_units','retries'):
            assert sum(r[key] for r in rows)==view['totals'][key]
    if not filters:
        assert view['totals']['calls']==5 and view['totals']['unknown']==1 and view['totals']['partial']==1
        assert {g['value'] for g in view['groups']['agent']}=={'supplier_intelligence','lead',None}
        assert {g['value'] for g in view['groups']['case_id']}=={visible,None}
        assert view['totals']['input_units']==2*MAX+(2**53+1)+2
    assert before==repository.database.fetch_all('SELECT * FROM model_calls ORDER BY id')


def test_reconciliation_mismatch_never_produces_a_zero_total(repository):
    case=create_case(repository);seed(repository,case,'known',input=10,output=3)
    view=usage_view(repository,days=0)
    view['groups']['agent'][0]['input_units']+=1
    with pytest.raises(AccountingUnavailable,match='reconciliation'):
        reconcile_usage(view['totals'],view['groups'],view['daily'])
    assert repository.database.fetch_one('SELECT input_units FROM model_calls')['input_units']==10


def test_new_connections_empty_groups_and_read_snapshot_are_exact(repository):
    for _ in range(2):
        with repository.database.read_snapshot() as connection:
            assert connection.execute('SELECT exact_token_sum(?,?)',(MAX,MAX)).fetchone()[0]==str(2*MAX)
    empty=usage_view(repository,days=0)
    assert empty['totals']['reported_units']==0 and empty['totals']['input_reports']==0
    assert all(not rows for rows in empty['groups'].values())


def test_api_projects_all_token_fields_and_preserves_storage(client):
    repo=client.app.state.repository;case=create_case(repo)
    seed(repo,case,'api-exact',input=2**53+1,output=3)
    repo.database.execute('''INSERT INTO agent_conversations(id,case_id,agent,request_key,message,reply,model_json,context_fingerprint,status,created_at,role_contract_version,capability)
      VALUES ('chat-exact',?,'lead','chat-key','Offline message','Offline reply',?,'fixture','succeeded',?,2,'brief')''',
      (case,json.dumps({'input_units':MAX,'output_units':None,'provider_total_units':MAX,'latency_ms':17}),utc_now()))
    before=repo.database.fetch_one('SELECT * FROM model_calls')
    usage=client.get('/api/model-usage?days=0').json()
    assert usage['totals']['input_units']==str(2**53+1)
    assert usage['totals']['output_units']=='3'
    assert usage['totals']['reported_units']==str(2**53+4)
    assert usage['totals']['failed_units']==str(2**53+4)
    assert type(usage['totals']['calls']) is int and type(usage['pagination']['total']) is int
    for row in [*usage['calls'],usage['selected'],*usage['lineage']]:
        assert row['input_units']==str(2**53+1) and row['reasoning_units']=='3'
        assert row['cached_input_units']==str(2**53+1) and row['provider_total_units'] is None
    record=client.get('/api/system-record',params={'case_id':case}).json()
    assert record['model_calls'][0]['input_units']==str(2**53+1)
    case_view=client.get('/api/cases/'+case).json()
    metadata=case_view['agent_conversations'][0]['model']
    assert metadata['input_units']==str(MAX) and metadata['output_units'] is None and metadata['latency_ms']==17
    assert before==repo.database.fetch_one('SELECT * FROM model_calls')
    assert json.loads(repo.database.fetch_one('SELECT model_json FROM agent_conversations')['model_json'])['input_units']==MAX


def test_serialization_is_nonmutating_and_preserves_non_token_types():
    source={'model':{'input_units':MAX,'output_units':None},'totals':{'reported_units':2*MAX,'calls':2},'latency_ms':17,'charged_units':MAX,'enabled':True}
    projected=api_token_count_strings(source)
    assert projected['model']=={'input_units':str(MAX),'output_units':None}
    assert projected['totals']=={'reported_units':str(2*MAX),'calls':2}
    assert projected['charged_units']==MAX and projected['enabled'] is True and source['model']['input_units']==MAX


def test_capture_failure_retry_and_replay_preserve_exact_usage(repository,monkeypatch):
    payload={'usage':{'prompt_tokens':MAX,'completion_tokens':3},'choices':[{'finish_reason':'length','message':{'content':'{}'}}]}
    gateway,request,sends,_=setup(repository,monkeypatch,payload=payload)
    for index in range(2):
        with pytest.raises(ModelUnavailable) as failure:
            gateway.complete(request if not index else replace(request,retry_of=first),operation_key='exact-'+str(index))
        if not index:first=failure.value.attribution['attempt_id']
        else:assert failure.value.attribution['not_sent'] is True
    before=repository.database.fetch_all('SELECT * FROM model_calls ORDER BY id')
    assert gateway.receipts.recover()==gateway.receipts.recover()==0
    assert before==repository.database.fetch_all('SELECT * FROM model_calls ORDER BY id')
    view=usage_view(repository,days=0)
    # The exact oversized first report remains intact. The new rolling work
    # allowance blocks the explicit retry before transport, even at zero price.
    assert len(sends)==view['totals']['calls']==1 and view['totals']['retries']==0
    assert view['totals']['input_units']==MAX and view['totals']['failed_units']==MAX+3
    assert len(list(gateway.receipts.path.glob('model_*.json')))==1


def test_actual_api_json_to_node_ui_and_csv_roundtrip(client):
    repo=client.app.state.repository;case=create_case(repo)
    seed(repo,case,'one');seed(repo,case,'two',parent='one',agent=None)
    seed(repo,case,'partial',input=7,output=None);seed(repo,case,'unknown',input=None,output=None)
    response=client.get('/api/model-usage?days=0')
    assert response.status_code==200
    web=Path(__file__).parents[2]/'web'
    script='''import {renderUsageAnalyst,usageSummaryCsv} from './src/components/usage-analyst.js';
import {tokenSubtotal,tokenDigits} from './src/components/token-counts.js';
let raw='';for await(const part of process.stdin)raw+=part;
const data=JSON.parse(raw);const page=renderUsageAnalyst({data});const csv=usageSummaryCsv(data);
const exact=tokenDigits(tokenSubtotal(data.totals.input_units,data.totals.output_units));
if(!page.includes('18,446,744,073,709,551,621'))throw Error('UI precise subtotal missing');
if(!csv.includes('"18446744073709551621"'))throw Error('CSV input subtotal rounded');
if(!page.includes('Not reported'))throw Error('Unknowns disappeared');
console.log(JSON.stringify({input:data.totals.input_units,total:exact,csv_exact:true,ui_exact:true,unknown:data.totals.unknown,retries:data.totals.retries}));'''
    result=subprocess.run(['node','--input-type=module','-e',script],input=response.text,text=True,cwd=web,capture_output=True,check=True)
    out=json.loads(result.stdout)
    assert out=={'input':str(2*MAX+7),'total':str(2*MAX+13),'csv_exact':True,'ui_exact':True,'unknown':1,'retries':1}


def test_projection_preserves_opaque_buyer_source_values():
    opaque={'input_units':3,'model':{'output_units':7},'totals':{'reported_units':9}}
    case={'requirements':[{'value':opaque}],'evidence':[{'value':opaque}],'quotations':[{'terms':opaque}],
          'agent_analyses':[{'body':opaque,'model':{'input_units':MAX,'failed_attempt':{'output_units':MAX}}}],
          'research':{'state':{'sources':[{'content':opaque}]},'actions':[{'result':{'model':{'input_units':MAX},'content':opaque}}]}}
    projected=api_token_count_strings({'case':case})['case']
    assert projected['requirements'][0]['value']==opaque
    assert projected['evidence'][0]['value']==opaque
    assert projected['quotations'][0]['terms']==opaque
    assert projected['agent_analyses'][0]['body']==opaque
    assert projected['agent_analyses'][0]['model']['failed_attempt']['output_units']==str(MAX)
    assert projected['research']['state']==case['research']['state']
    assert projected['research']['actions'][0]['result']['content']==opaque
    assert projected['research']['actions'][0]['result']['model']['input_units']==str(MAX)
    assert case['agent_analyses'][0]['model']['input_units']==MAX
